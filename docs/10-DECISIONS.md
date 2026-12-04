# Quyết định sau khi đọc official kit

## 1. Model: google-cloud/claude-opus-5-5

SỬA LẠI quyết định trước (Gemini 4 Argon).

Claude Opus 5.5 CÓ trong 11 Google-sponsored models → DÙNG ĐƯỢC!
- Score cao nhất trên PLE: 48.3%
- Gemini 4 Argon chỉ 40.6% → chênh 8 điểm
- Cả 2 đều miễn phí trên eval server

Quyết định: **google-cloud/claude-opus-5-5**
Fallback: google-cloud/gemini-4-argon (nếu Claude quá chậm/đắt)

Lưu ý khi dùng Claude:
- reasoning_effort: "max"
- max_tokens: 32000
- KHÔNG set temperature, top_p, top_k
- KHÔNG set thinking budget hoặc thinking: disabled
- KHÔNG dùng tool_choice: "required" (chỉ "auto" hoặc "none")
- PHẢI mark cache_control trên system prompt + newest message
- Chạy qua OpenAI Chat Completions API (env: OPENAI_BASE_URL)

## 2. Bắt đầu từ sample `plan-verify`

Tại sao không `minimal`:
- minimal chỉ có 1 loop, không phân biệt plan/work/verify
- plan-verify đã có 3 roles, time budgeting, fix rounds
- Đây là chiến lược đã được chứng minh tốt hơn

Tại sao không viết từ đầu:
- taskbridge.py ĐÃ implement protocol v1 hoàn chỉnh
- Viết lại = waste time, chỉ cần focus vào agent logic

Kế hoạch: copy plan-verify, đổi model sang claude-opus-5-5,
rồi cải tiến prompts + thêm engineering-specific logic.

## 3. Cải tiến so với plan-verify gốc

Cần thêm:
1. **Engineering-specific system prompts** — discipline detection,
   code references (ACI, AISC, NEC, ASCE), unit checking
2. **Safety-first verify** — verifier focus vào safety checks trước
3. **MCP support** — plan-verify không dùng MCP, nhưng một số tasks có
   MCP servers cho documents/spreadsheets/CAD
4. **Smarter budget** — plan-verify dùng time share cố định,
   có thể tối ưu dựa trên task complexity

## 4. Workflow

```
1. Copy plan-verify → repo root
2. Đổi model → claude-opus-5-5
3. Setup prerequisites (Docker, uv, HF token, GCP project)
4. Chạy kit check → fix errors
5. Chạy 1-2 dev tasks → baseline score
6. Cải tiến prompts
7. Chạy full 29 dev tasks → artifacts/
8. Viết writeup
9. Submit
```

## 5. Prerequisites cần setup NGAY

- [ ] Docker Desktop installed + running
- [ ] uv installed: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- [ ] HuggingFace account → accept PLE dataset terms → tạo read token
      https://huggingface.co/datasets/google/physical-engineerings-last-exam
- [ ] Google Cloud project → gcloud auth login
- [ ] Export env vars:
      ```
      export HF_TOKEN=<hf token>
      export VERTEXAI_PROJECT=<gcp project>
      ```
