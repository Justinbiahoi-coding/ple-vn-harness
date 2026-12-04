# Vấn đề 1: Chọn model nào

## Ràng buộc

- Cuộc thi YÊU CẦU dùng Google-sponsored model
- 13 model miễn phí trên evaluation server
- Hoặc dùng API key riêng (tốn tiền)
- Hoặc self-hosted model server

## Danh sách model (dự đoán từ Google ecosystem)

### Tier 1 — Mạnh nhất
- **Gemini 4 Argon** — 40.6% trên PLE benchmark, model Google mạnh nhất hiện tại
- **Gemini 2.5 Pro** — reasoning model mạnh, thinking tokens

### Tier 2 — Nhanh / rẻ
- **Gemini 2.5 Flash** — nhanh, rẻ, phù hợp cho tool calls đơn giản
- **Gemini 3.5 Flash Lite** — siêu rẻ

### Tier 3 — Open models
- **Gemma 4 27B** — open-source, chạy được local
- **Gemma 3 family** — các size khác nhau

## Phân tích

### Gemini 4 Argon (KHUYÊN DÙNG)
- Ưu: Score cao nhất trong Google models (40.6%)
- Ưu: Miễn phí trên eval server
- Ưu: Reasoning mạnh cho engineering tasks
- Nhược: Có thể chậm, tốn tokens
- Nhược: 60 call limit → mỗi call phải có giá trị cao

### Chiến lược 2 model (nếu cho phép)
- Heavy reasoning (plan, verify): Gemini 4 Argon
- Fast execution (file read, simple checks): Gemini 2.5 Flash
- Tiết kiệm budget bằng cách dùng model rẻ cho task đơn giản

## Quyết định

**Primary: Gemini 4 Argon**
- Lý do: score cao nhất, miễn phí, reasoning tốt
- Fallback: Gemini 2.5 Pro nếu Argon quá chậm

## TODO
- [ ] Xác nhận danh sách 13 model chính xác trên Kaggle
- [ ] Test Gemini 4 Argon API response time
- [ ] Test Gemini 2.5 Flash API response time
- [ ] So sánh chất lượng reasoning trên 1-2 dev task
- [ ] Quyết định có dùng 2 model hay không
