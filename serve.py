# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Plan-work-verify harness for PLE engineering tasks.

Runs three agent roles per task: planner (read-only), worker (writes
deliverables), verifier (read-only, checks work). Engineering-specific
prompts prioritize hard constraints (safety/feasibility) since failing
them caps the score via G=0 in the scoring formula. Supports MCP servers
for tasks that provide documents, spreadsheets, or CAD data.
"""

import asyncio
import json
import os
import re

import openai
import taskbridge

MODEL = os.environ["MODEL_NAME"]
# The model's highest reasoning level: max for Claude, GLM, GPT-6 and
# DeepSeek-V4, high for the others (Gemini refuses max). REASONING_EFFORT
# overrides it.
MAX_EFFORT_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
EFFORT = os.environ.get("REASONING_EFFORT") or (
    "max" if any(m in MODEL.lower() for m in MAX_EFFORT_MODELS) else "high"
)
WRAP_UP_SEC = 240
WRAP_UP = {
    "role": "user",
    "content": "Time is up for this step. Stop and reply with your answer.",
}
RESULT_CHARS = 20_000
RETRY_WAITS = (5, 15, 30, 60, 120)
CONTEXT_FULL = re.compile(
    r"context.?(length|window)|prompt is too long|maximum prompt length"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
CUT_KEEP = 1000
MAX_NUDGES = 3
MAX_OUTPUT_TOKENS = int(os.environ.get("MAX_OUTPUT_TOKENS", "32000"))
CACHE_MARK = "claude" in MODEL.lower()
PLAN_SHARE = 0.1
CHECK_SHARE = 0.25
MIN_STEP_SEC = 120
MAX_FIX_ROUNDS = 2

client = openai.AsyncOpenAI(max_retries=5, timeout=1800)

# ---------------------------------------------------------------------------
# Prompts — engineering-specific, safety-first
# ---------------------------------------------------------------------------

PLANNER = """\
You plan an engineering task in a Linux container with no internet. \
Inspect the task files with your tools (bash starts in {workdir}), do not create or change any file.{mcp}

Reply with the plan covering:
- Engineering discipline and applicable codes/standards (ACI 318, AISC 360, NEC, ASCE 7, IBC, etc.)
- HARD CONSTRAINTS FIRST: identify every safety and feasibility requirement — failing ANY hard constraint \
severely caps the score (sets G=0 in scoring), so the plan must satisfy these before optimizing anything
- Each deliverable: exact path, format, required contents, data sources, calculation method, unit system
- Verification steps: how to check each deliverable, cross-check units, and confirm hard constraints are met"""

WORKER = """\
You are an expert engineer working in a Linux container with no internet. \
Your tools act inside it; bash starts in {workdir}. A plan follows the task; use it, correct it where files disagree.{mcp}

Rules:
- SAFETY FIRST: satisfy all hard constraints (safety, feasibility, code compliance) before optimizing. \
Failing a single hard constraint severely caps the score.
- Compute with code (Python, bc, awk), never by hand. Track units explicitly.
- Apply relevant codes and standards. State assumptions.
- Write deliverables exactly where and in the format the task requires, then read them back to verify.
- When done, reply without calling a tool: summary of each deliverable, its path, key results, \
and confirmation that hard constraints are satisfied."""

VERIFIER = """\
You verify an engineer's work in a Linux container. You receive the task, plan, and engineer's summary. \
Use your tools (bash starts in {workdir}) to check. Do not create or change any file.{mcp}

Check in this order:
1. HARD CONSTRAINTS: Are all safety and feasibility requirements met? Flag violations first — \
a single failure here severely caps the score.
2. File paths and formats match exactly what the task specifies.
3. Recompute key numbers independently — do results agree within reasonable tolerance?
4. Unit consistency: are inputs, intermediates, and outputs in correct and consistent units?
5. Completeness: every part the task requires is present.

If everything holds, reply PASS. Otherwise reply with a numbered list of gaps, \
hard-constraint violations listed first, each specific enough to fix."""


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

def tool(name, description, **params):
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": {k: {"type": v} for k, v in params.items()},
              "required": list(params),
          },
      },
  }


TOOLS = [
    tool(
        "bash",
        "Run a bash command (120 s limit) and return its exit code and output.",
        command="string",
    ),
    tool("read_file", "Read a text file.", path="string"),
    tool(
        "write_file",
        "Create or overwrite a file; parent folders are created.",
        path="string",
        content="string",
    ),
]
READ_ONLY = TOOLS[:2]

MCP_TOOL = tool(
    "mcp_call",
    "Call a tool on one of the task's MCP servers. Pass server name, tool name,"
    " and arguments as a JSON string.",
    server="string",
    tool_name="string",
    arguments="string",
)


# ---------------------------------------------------------------------------
# MCP support
# ---------------------------------------------------------------------------

async def connect_mcp(session):
  """Connects to the task's MCP servers, returns (clients_dict, prompt_section).

  clients_dict maps server_name -> (MCPClient, {tool_name: tool_spec}).
  prompt_section is text to append to system prompts describing available tools.
  """
  clients = {}
  lines = []
  for spec in session.mcp_servers:
    url = spec.get("url", "")
    name = spec.get("name", url.rstrip("/").rsplit("/", 1)[-1] or "mcp")
    try:
      mcp = taskbridge.MCPClient(session, url)
      await mcp.initialize()
      tools = await mcp.list_tools()
      tool_map = {}
      for t in tools:
        tool_map[t["name"]] = t
      clients[name] = (mcp, tool_map)
      descs = []
      for t in tools:
        schema = t.get("inputSchema", {})
        props = schema.get("properties", {})
        param_str = ", ".join(f"{k}: {v.get('type', '?')}" for k, v in props.items())
        descs.append(f"  - {t['name']}({param_str}): {t.get('description', '')[:200]}")
      lines.append(f"MCP server '{name}' (use mcp_call with server=\"{name}\"):\n" + "\n".join(descs))
      await session.log(f"MCP {name}: {len(tools)} tools connected")
    except Exception as exc:
      await session.log(f"MCP {name} unavailable: {exc}")
  if not lines:
    return clients, ""
  return clients, "\n\nAvailable MCP servers:\n" + "\n".join(lines)


def tools_with_mcp(base_tools, has_mcp):
  if has_mcp:
    return base_tools + [MCP_TOOL]
  return base_tools


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clip(text):
  if len(text) <= RESULT_CHARS:
    return text
  half = RESULT_CHARS // 2
  return (
      f"{text[:half]}\n[... {len(text) - RESULT_CHARS} characters cut"
      f" ...]\n{text[-half:]}"
  )


def marked(messages):
  if not CACHE_MARK:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


async def run_tool(session, fn):
  name = fn["name"]
  try:
    args = json.loads(fn["arguments"] or "{}")
    if not isinstance(args, dict):
      raise TypeError("not a JSON object")
    fn["arguments"] = json.dumps(args, allow_nan=False)
  except (TypeError, ValueError) as exc:
    fn["arguments"] = "{}"
    return (
        f"error: the arguments are not a JSON object ({exc}); send the call"
        " again"
    )
  try:
    if name == "bash":
      result = await session.exec(args["command"])
      return clip(f"exit code {result['exit_code']}\n{result['output']}")
    if name == "read_file":
      return clip(
          (await session.read_file(args["path"])).decode("utf-8", "replace")
      )
    if name == "write_file":
      return (
          f"wrote {await session.write_file(args['path'], args['content'])}"
          f" bytes to {args['path']}"
      )
    if name == "mcp_call":
      return await _run_mcp_call(session, args)
    return f"error: there is no tool named {name}"
  except (taskbridge.TaskError, KeyError, ValueError) as exc:
    return f"error: {type(exc).__name__}: {exc}"


async def _run_mcp_call(session, args):
  """Routes an mcp_call to the right MCP server."""
  mcp_clients = getattr(session, "_mcp", {})
  server_name = args.get("server", "")
  if server_name not in mcp_clients:
    available = ", ".join(mcp_clients.keys()) or "none"
    return f"error: no MCP server named '{server_name}'. Available: {available}"
  mcp_client, tool_map = mcp_clients[server_name]
  tool_name = args.get("tool_name", "")
  if tool_name not in tool_map:
    available = ", ".join(tool_map.keys())
    return f"error: no tool '{tool_name}' on server '{server_name}'. Available: {available}"
  try:
    call_args = json.loads(args.get("arguments", "{}"))
    if not isinstance(call_args, dict):
      call_args = {}
  except (TypeError, ValueError):
    call_args = {}
  result = await mcp_client.call_tool(tool_name, call_args)
  content = result.get("content", [])
  parts = []
  for part in content:
    if isinstance(part, dict):
      if part.get("type") == "text":
        parts.append(part.get("text", ""))
      elif part.get("type") == "resource":
        res = part.get("resource", {})
        parts.append(f"[resource: {res.get('uri', '?')}] {res.get('text', '')[:5000]}")
  return clip("\n".join(parts) if parts else json.dumps(result, indent=2))


async def recover(session, messages, exc, waits, until):
  status = getattr(exc, "status_code", None)
  if status == 400 and CONTEXT_FULL.search(str(exc)):
    return await shorten(session, messages)
  wait = next(waits, None)
  if wait is None or not (
      status is None or status in (408, 409, 429) or status >= 500
  ):
    return False
  left = session.time_left()
  if left is not None and left > until:
    wait = min(wait, left - until)
  await session.log(
      f"model call failed ({str(exc)[:200]}); again in {wait:.0f} s"
  )
  await asyncio.sleep(wait)
  return True


async def shorten(session, messages):
  long = [
      n
      for n, m in enumerate(messages)
      if m["role"] == "tool" and len(m["content"]) > 2 * CUT_KEEP
  ]
  if not long:
    return False
  cut = long[: max(1, len(long) // 2)]
  for n in cut:
    messages[n]["content"] = (
        messages[n]["content"][:CUT_KEEP]
        + "\n[... cut to save context; run the tool again if needed]"
    )
  await session.log(f"context full: cut {len(cut)} old tool results")
  return True


def conversation(system, session, prompt, mcp=""):
  return [
      {"role": "system", "content": system.format(workdir=session.workdir, mcp=mcp)},
      {"role": "user", "content": prompt},
  ]


async def agent(session, messages, tools, until, final=False):
  nudges, head, waits = 0, "", iter(RETRY_WAITS)
  while True:
    left = session.time_left()
    wrap_up = left is not None and left < until
    if wrap_up and messages[-1:] != [WRAP_UP]:
      messages.append(dict(WRAP_UP))
    if left is None:
      timeout = None
    elif wrap_up:
      timeout = min(WRAP_UP_SEC, left)
    else:
      timeout = left - until
    try:
      reply = await asyncio.wait_for(
          client.chat.completions.create(
              model=MODEL,
              messages=marked(messages),
              tools=tools,
              tool_choice="none" if wrap_up else "auto",
              reasoning_effort=EFFORT,
              max_completion_tokens=MAX_OUTPUT_TOKENS,
          ),
          timeout,
      )
    except asyncio.TimeoutError:
      if wrap_up:
        return head
      continue
    except openai.APIError as exc:
      if await recover(session, messages, exc, waits, until):
        continue
      raise
    waits = iter(RETRY_WAITS)
    if reply.usage:
      details = getattr(reply.usage, "prompt_tokens_details", None)
      await session.usage(
          MODEL,
          reply.usage.prompt_tokens,
          reply.usage.completion_tokens,
          getattr(details, "cached_tokens", 0) or 0,
      )
    message, cut = (
        reply.choices[0].message,
        reply.choices[0].finish_reason == "length",
    )
    text = head + (message.content or "")
    if final and text:
      session.final_message = text
    turn = message.model_dump(exclude_none=True)
    if wrap_up or not message.tool_calls:
      turn.pop("tool_calls", None)
      if message.content:
        messages.append(turn)
      if wrap_up or (message.content and not cut) or nudges == MAX_NUDGES:
        return text
      nudges, head = nudges + 1, text
      messages.append({
          "role": "user",
          "content": (
              "Your reply was cut off; continue where it stopped."
              if cut
              else "Continue, and finish with your answer."
          ),
      })
      continue
    nudges, head = 0, ""
    messages.append(turn)
    for call in turn["tool_calls"]:
      await session.log(
          f"{call['function']['name']} {call['function']['arguments'][:200]}"
      )
      content = await run_tool(session, call["function"])
      messages.append(
          {"role": "tool", "tool_call_id": call["id"], "content": content}
      )
    if left is not None:
      messages[-1]["content"] += (
          f"\n[{int((session.time_left() - until) // 60)} minutes left for this"
          " step]"
      )


# ---------------------------------------------------------------------------
# Main solve loop
# ---------------------------------------------------------------------------

async def solve(session):
  total = session.time_left()

  def until(share):
    return 0 if total is None else total * share

  def time_for(wrap_up):
    left = session.time_left()
    return left is None or left - wrap_up >= MIN_STEP_SEC

  # Connect MCP servers if the task provides any
  mcp_clients, mcp_desc = await connect_mcp(session)
  session._mcp = mcp_clients
  has_mcp = bool(mcp_clients)

  task = session.instruction
  plan = await agent(
      session,
      conversation(PLANNER, session, task, mcp=mcp_desc),
      tools_with_mcp(READ_ONLY, has_mcp),
      until(1 - PLAN_SHARE),
  )
  await session.log(f"plan: {plan[:1000]}")

  work = conversation(WORKER, session, f"{task}\n\n## Plan\n{plan}", mcp=mcp_desc)
  summary = await agent(
      session, work, tools_with_mcp(TOOLS, has_mcp), until(CHECK_SHARE), final=True
  )

  for _ in range(MAX_FIX_ROUNDS):
    if not time_for(until(CHECK_SHARE / 2)):
      break
    review = (
        f"## Task\n{task}\n\n## Plan\n{plan}\n\n## The engineer's"
        f" summary\n{summary}"
    )
    verdict = await agent(
        session,
        conversation(VERIFIER, session, review, mcp=mcp_desc),
        tools_with_mcp(READ_ONLY, has_mcp),
        until(CHECK_SHARE / 2),
    )
    await session.log(f"verifier: {verdict[:1000]}")
    if verdict.strip("*_. \r\n\t").upper() in ("", "PASS") or not time_for(
        WRAP_UP_SEC
    ):
      break
    work.append({
        "role": "user",
        "content": (
            "A reviewer checked your files and found these"
            f" gaps:\n{verdict}\n\nFix them, then reply with your updated"
            " summary."
        ),
    })
    summary = (
        await agent(session, work, tools_with_mcp(TOOLS, has_mcp), WRAP_UP_SEC, final=True)
        or summary
    )
  return summary or session.final_message


if __name__ == "__main__":
  taskbridge.run(solve)
