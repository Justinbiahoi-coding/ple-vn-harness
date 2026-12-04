# Ghi chú từ PLE Official Kit (google-research/ple)

Repo đã clone tại: `kit/ple/`

## Cấu trúc kit

```
kit/ple/
├── README.md                 # Quick start guide
├── docs/
│   ├── protocol.md           # WebSocket protocol v1 (ĐÃ ĐỌC)
│   ├── models.md             # 11 models + env vars (ĐÃ ĐỌC)
│   ├── rules.md              # Scoring rules (ĐÃ ĐỌC)
│   ├── artifacts.md          # Artifact format
│   └── local-models.md       # Self-hosted models
├── kit/                      # Kit check tooling
│   ├── check.py
│   ├── protocol.py
│   ├── build.py
│   ├── spec.py
│   └── model_proxy/          # LiteLLM proxy config
├── eval/
│   ├── run.py                # Dev-set evaluator
│   └── dev_set.yaml          # 29 dev tasks list
├── sample_submissions/
│   ├── taskbridge.py         # SHARED protocol implementation (Python)
│   ├── minimal/              # <250 LOC, single loop
│   ├── plan-verify/          # 3 roles: plan, work, verify
│   ├── custom-openai/        # Full-featured: MCP, streaming, compaction
│   ├── node-protocol/        # JavaScript implementation
│   ├── hermes-opus/          # Hermes Agent adapter
│   ├── pi-opus/              # Pi agent adapter
│   └── agy-gemini/           # Antigravity CLI adapter
└── pyproject.toml
```

## 11 Google-sponsored models (CHÍNH XÁC)

| model_api                          | Model                      | APIs           |
|------------------------------------|----------------------------|----------------|
| google-cloud/gemini-4-argon        | Gemini 4 Argon             | OpenAI + Gemini|
| google-cloud/gemini-4-carbon       | Gemini 4 Carbon            | OpenAI + Gemini|
| google-cloud/gemini-4-neon         | Gemini 4 Neon              | OpenAI + Gemini|
| google-cloud/gemini-4-hydrogen     | Gemini 4 Hydrogen          | OpenAI + Gemini|
| google-cloud/gemini-3.8-flash      | Gemini 3.8 Flash           | OpenAI + Gemini|
| google-cloud/gemini-3.1-pro-preview| Gemini 3.1 Pro (preview)   | OpenAI + Gemini|
| google-cloud/claude-opus-5-5       | Claude Opus 5.5            | OpenAI + Anthropic|
| google-cloud/gpt-oss-120b          | gpt-oss 120B               | OpenAI         |
| google-cloud/glm-5.2               | GLM 5.2                    | OpenAI         |
| google-cloud/gemma-4-26b           | Gemma 4 26B A4B            | OpenAI         |
| google-cloud/llama-4-maverick      | Llama 4 Maverick 17B 128E  | OpenAI         |

NOTE: Claude Opus 5.5 CÓ trong danh sách Google-sponsored! Đây là tin tốt.

## Protocol v1 — Tóm tắt chính xác

### Luồng:
1. Evaluator connect WS → gửi `{"type": "task", ...}`
2. Harness gửi requests: `exec`, `read_file`, `write_file`, `http`
3. Evaluator trả `{"type": "result", "id": ...}`
4. Harness gửi `{"type": "done", "final_message": "..."}`

### Giới hạn:
- Max 8 requests song song
- Frame max 16 MiB (UTF-8 JSON)
- exec output max 100 KB
- read/write file max 10 MB
- Exec timeout default 120s, max 600s
- Agent timeout: 6 giờ (21600s)
- 20 malformed frames → task ends

### Env vars nhận được:
- MODEL_NAME, MODEL_BASE_URL, MODEL_API_KEY
- OPENAI_BASE_URL, OPENAI_API_KEY (luôn = MODEL_*)
- ANTHROPIC_* (chỉ Claude)
- GOOGLE_GEMINI_* (chỉ Gemini)
- PORT

## Scoring (CHÍNH XÁC)

Mỗi task: 0 đến 1

Cho tasks có constraints + objective:
```
s = 0.4 * p + 0.6 * G * O'

p = fraction of constraints met
G = 1 nếu ALL hard constraints (safety/feasibility) met, 0 otherwise
O' = clip((O - O_naive) / (1 - O_naive), 0, 1)
```

→ Fail hard constraint → G=0 → score chỉ được tối đa 0.4 * p
→ KHÔNG phải 0, nhưng bị cap rất thấp

Run score = mean across all tasks (task không có result = 0)

## Sample submissions — phân tích

### minimal (NÊN BẮT ĐẦU TỪ ĐÂY)
- 1 file serve.py < 250 LOC
- 3 tools: bash, read_file, write_file
- 1 loop duy nhất: gọi model → model trả tool calls → chạy → lặp
- Context compaction: cut old tool results khi context full
- Retry: exponential backoff (5, 15, 30, 60, 120s)
- Wrap-up: 240s trước deadline, force model trả lời không tool
- Claude cache: mark system prompt + newest message

### plan-verify (CẢI TIẾN TỐT)
- 3 roles: planner (read-only) → worker → verifier (read-only)
- Time budget: plan 10%, work 75%, check+fix 25%
- Verifier: fresh context, chỉ có task + plan + summary
- Fix rounds: max 2, chỉ nếu còn đủ thời gian (MIN_STEP_SEC=120s)
- Verifier trả "PASS" hoặc danh sách gaps

## Prerequisites

- Docker
- uv (Python package manager)
- HuggingFace token (gated dataset)
- Google Cloud project (cho model proxy)

## Commands

```bash
# Install
uv tool install harbor==0.20.0 --with websockets

# Kit check
uv run python -m kit check ../my-harness

# Run dev set (29 tasks)
uv run python eval/run.py ../my-harness

# Start model proxy
gcloud auth application-default login
export VERTEXAI_PROJECT=<project> MODEL_PROXY_KEY=$(openssl rand -hex 24)
kit/model_proxy/start.sh &
export MODEL_PROXY_URL=http://localhost:4000
```
