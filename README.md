# PLE Agent Harness

Agent harness for [Google — Agent Harness on Physical-Engineering's Last Exam](https://www.kaggle.com/competitions/physical-engineerings-last-exam) (Kaggle).

**Model:** Claude Opus 5.5 (google-cloud/claude-opus-5-5)
**Architecture:** Plan → Work → Verify with fix rounds
**Based on:** PLE kit `plan-verify` sample, with engineering-specific prompts and MCP support

## How it works

1. **Planner** (read-only, 10% time) — inspects task files, identifies discipline/codes, plans deliverables with safety constraints first
2. **Worker** (75% time) — executes the plan, writes deliverables, satisfies hard constraints before optimizing
3. **Verifier** (read-only, 15% time) — checks deliverables against task, recomputes key numbers, flags gaps
4. Up to 2 fix rounds if the verifier finds issues

## Files

```
serve.py              # Plan-work-verify harness (WebSocket server)
taskbridge.py         # Protocol implementation (from PLE kit)
submission.yaml       # Competition config
requirements.txt      # Python dependencies
artifacts/            # Dev-set evaluation outputs (after running eval)
docs/                 # Problem analysis and decisions
kit/ple/              # Official PLE kit (cloned)
```

## Prerequisites

- Docker Desktop (running)
- uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- gcloud CLI: `brew install google-cloud-sdk` then `gcloud auth application-default login`
- HuggingFace token (accept terms at huggingface.co/datasets/google/physical-engineerings-last-exam)
- Google Cloud project with Vertex AI

## Setup

```bash
# Environment
export HF_TOKEN=<your-hf-token>
export VERTEXAI_PROJECT=<your-gcp-project>
export MODEL_PROXY_KEY=$(openssl rand -hex 24)

# Start model proxy
cd kit/ple && kit/model_proxy/start.sh &
export MODEL_PROXY_URL=http://localhost:4000

# Kit check
cd kit/ple && uv run python -m kit check ../../

# Run dev set (29 tasks)
cd kit/ple && uv run python eval/run.py ../../
```

## License

MIT
