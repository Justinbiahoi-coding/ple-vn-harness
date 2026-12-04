# Vấn đề 8: Timeline & Milestones

## Overview
- Bắt đầu: 4 Dec 2026 (hôm nay)
- Deadline: 5 Jan 2027
- Còn: 32 ngày

## Tuần 1: Setup & Protocol (4-10 Dec)

### Day 1-2: Setup
- [x] Tạo repo GitHub
- [x] Viết docs chi tiết
- [ ] Join competition trên Kaggle
- [ ] Download PLE Competition Kit
- [ ] Đọc docs/protocol.md từ kit
- [ ] Setup Google AI Studio → lấy Gemini API key
- [ ] Test Gemini API: gửi 1 prompt, nhận response

### Day 3-4: WebSocket Server
- [ ] Implement serve.py (WebSocket server skeleton)
- [ ] Implement taskbridge.py (message parsing)
- [ ] Test: connect WebSocket, nhận/gửi message

### Day 5-7: First Connection
- [ ] Kết nối serve.py với Gemini API
- [ ] Implement basic tool: shell_exec
- [ ] Chạy kit check → fix errors
- [ ] Chạy 1 dev task thủ công → xem output format

**Milestone: Kit check pass, 1 dev task chạy được**

## Tuần 2: Agent Core (11-17 Dec)

### Day 8-10: Agent Loop
- [ ] Implement 5 phases (explore/plan/work/verify/wrap)
- [ ] Implement budget tracker
- [ ] Implement all tools (shell, file_read, file_write, python_calc)
- [ ] Test phase 1+2 trên 2-3 dev tasks

### Day 11-14: Work Phase
- [ ] Implement ReAct loop cho work phase
- [ ] Implement context compaction
- [ ] Implement deadline-aware wrap-up
- [ ] Chạy 5-10 dev tasks → đo baseline score

**Milestone: Baseline score trên 5+ dev tasks**

## Tuần 3: Optimize (18-24 Dec)

### Day 15-17: Failure Analysis
- [ ] Chạy full 29 dev tasks
- [ ] Phân loại failures: safety, feasibility, missing, wrong
- [ ] Identify patterns: discipline nào khó nhất, tại sao

### Day 18-21: Improvements
- [ ] Tune system prompt dựa trên failures
- [ ] Thêm discipline-specific prompts
- [ ] Cải thiện verify phase (unit check, safety check)
- [ ] Retry/backoff logic cho API calls
- [ ] Optimize budget allocation

**Milestone: Score cải thiện so với baseline**

## Tuần 4: Polish & Writeup (25-31 Dec)

### Day 22-24: Final Runs
- [ ] Chạy full 29 dev tasks với optimized agent
- [ ] Ghi kết quả vào artifacts/
- [ ] Thu thập data cho writeup (scores, costs, failures)

### Day 25-28: Writeup & Figures
- [ ] Vẽ hình 1: Architecture diagram
- [ ] Vẽ hình 2: Score vs. cost plot
- [ ] Vẽ hình 3: Failure breakdown chart
- [ ] Viết Kaggle writeup (≤ 2000 words, 5 criteria)

### Day 29-31: Clean Up
- [ ] Clean code, thêm docstrings
- [ ] Viết README (install, run, config)
- [ ] Double-check submission.yaml
- [ ] Kit check lần cuối

**Milestone: Writeup xong, code clean**

## Tuần 5: Submit (1-5 Jan)

### Day 32: Final Submit
- [ ] Nộp trên ple-bench.com
- [ ] Submit Kaggle writeup
- [ ] Verify: GitHub repo public, license OK

**Milestone: DONE**

## Risk Buffer

Tuần 5 (1-5 Jan) có 4 ngày buffer cho:
- Bug fixes cuối cùng
- Kit check fail → fix
- Writeup revisions
- API issues
