# PLE Competition — Tổng quan

## Cuộc thi là gì

Google Agent Harness on Physical-Engineering's Last Exam (PLE)
- Platform: Kaggle
- Link: https://www.kaggle.com/competitions/physical-engineerings-last-exam
- Prize: $250K / $100K / $50K (tổng $400K)
- Start: 9 Nov 2026
- Deadline: 5 Jan 2027
- Còn lại: ~32 ngày

## Mục tiêu

Xây 1 **agent harness mã nguồn mở** (Python) ghép với Google-sponsored model,
giải 85 task kỹ thuật (cơ khí, điện, xây dựng, kết cấu).

## PLE benchmark

- 85 tasks: 30 mechanical, 27 electrical, 18 civil, 10 structural
- Mỗi task có ~61 file (spec, bản vẽ, data, code...)
- Agent chạy trong Linux container cô lập, KHÔNG có internet
- Kết nối evaluator qua WebSocket protocol v1
- Giới hạn: 60 model calls + 5 giờ / task

## Cách chấm điểm

2 tầng:
1. **Automated scripts** — kiểm tra output định lượng
2. **LLM judge** — chấm bài mở theo expert rubric

Quy tắc QUAN TRỌNG NHẤT:
> Deliverable phải pass TẤT CẢ hard safety & feasibility check
> → Mới được tính điểm optimization (cost/performance)
> Fail safety gate = 0 điểm cho cả task

## Nộp gì

1. Public GitHub repo (MIT hoặc Apache 2.0)
2. `submission.yaml` — model, install cmd, serve cmd
3. `serve.py` — WebSocket server entrypoint
4. `artifacts/` — output 29 dev tasks
5. Kit check pass
6. Kaggle Writeup ≤ 2000 words, 3 hình, 5 rubric criteria

## Kết quả hiện tại (không có agent nào > 50%)

| Model             | Score  | Harness     |
|-------------------|--------|-------------|
| Claude Opus 5.5   | 48.3%  | Claude Code |
| GPT 6 Astra       | 45.8%  | Native      |
| Gemini 4 Argon    | 40.6%  | Native      |
| Best community    | ~50.6% | Custom      |

Phát hiện: model quan trọng hơn harness rất nhiều
(chênh 50 pts theo model, chỉ ~3 pts theo harness)
