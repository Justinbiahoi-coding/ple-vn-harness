# Vấn đề 2: WebSocket Protocol v1

## Mô tả

Agent harness giao tiếp với evaluator qua WebSocket.
- Port: `$PORT` (mặc định 8765)
- Protocol: serve protocol v1 (định nghĩa trong google-research/ple)
- serve.py là WebSocket server, evaluator là client

## Flow giao tiếp

```
Evaluator                          Agent (serve.py)
   |                                    |
   |--- connect ws://localhost:8765 --->|
   |                                    |
   |--- task_start {task_id, ...} ----->|
   |                                    |
   |<--- model_request {prompt} --------|  (agent gọi model)
   |--- model_response {content} ------>|
   |                                    |
   |<--- tool_call {shell, args} -------|  (agent dùng tool)
   |--- tool_result {output} ---------->|
   |                                    |
   |    ... (loop 60 calls max) ...     |
   |                                    |
   |<--- task_complete {summary} -------|
   |                                    |
   |--- disconnect ------------------->|
```

## Message format (cần xác nhận từ docs)

Dự đoán dựa trên repos tham khảo:

```json
// Evaluator → Agent: bắt đầu task
{
  "type": "task_start",
  "task_id": "mech_001",
  "container_id": "...",
  "model_credentials": { "api_key": "...", "model": "gemini-4-argon" },
  "budget": { "max_calls": 60, "max_time_seconds": 18000 }
}

// Agent → Evaluator: gọi model
{
  "type": "model_request",
  "messages": [...],
  "tools": [...]
}

// Agent → Evaluator: task xong
{
  "type": "task_complete",
  "summary": "...",
  "deliverables": ["path/to/file1.pdf", "path/to/calc.xlsx"]
}
```

## Các thành phần cần implement

### serve.py
- WebSocket server listen trên `$PORT`
- Nhận `task_start` → khởi tạo agent session
- Quản lý message loop
- Handle cancel, timeout, errors

### taskbridge.py
- Protocol message parsing
- Session state management
- HTTP relay cho local container tools
- MCP client (nếu cần)
- Streaming model calls
- Retry with backoff

## Rủi ro

1. **Protocol chưa chắc chắn** — cần đọc docs/protocol.md từ PLE kit
2. **Concurrency** — evaluator có thể gửi cancel giữa chừng
3. **Size limits** — message có giới hạn kích thước
4. **Timeout** — cần handle gracefully khi hết budget

## TODO
- [ ] Download PLE Competition Kit
- [ ] Đọc docs/protocol.md chính xác
- [ ] Implement serve.py skeleton (WebSocket server)
- [ ] Implement taskbridge.py (message handling)
- [ ] Test kết nối với kit's mock evaluator (nếu có)
- [ ] Handle edge cases: cancel, timeout, error messages
