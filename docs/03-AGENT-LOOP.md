# Vấn đề 3: Agent Loop (cốt lõi của harness)

## Mô tả

Agent loop là phần QUAN TRỌNG NHẤT — quyết định cách agent suy nghĩ và hành
động để giải từng task. Mỗi task có budget 60 calls, phải phân bổ hợp lý.

## 5 Phases

### Phase 1: EXPLORE (2-3 calls)
Mục đích: Hiểu task, biết có gì trong container

```
Call 1: ls -la /task/        → biết cấu trúc thư mục
Call 2: cat /task/README.md  → đọc task description
Call 3: cat /task/spec.pdf   → đọc spec (nếu cần)
```

Output: danh sách file, task description, deliverables cần tạo

### Phase 2: PLAN (1-2 calls)
Mục đích: Lập kế hoạch cụ thể

Agent phải trả lời:
1. Task thuộc discipline nào? (mechanical/electrical/civil/structural)
2. Cần tạo những deliverable nào? Ghi vào path nào?
3. Cần tính toán gì? Dùng công thức/code gì?
4. File nào trong container chứa input data?
5. Phân bổ budget: bao nhiêu calls cho work, verify, fix?

### Phase 3: WORK — ReAct Loop (40-45 calls)
Mục đích: Thực hiện từng deliverable

Cho mỗi deliverable:
```
Reason: "Tôi cần tính tải trọng beam theo ASCE 7..."
Act:    shell_exec("python3 calc_beam.py")
Observe: "Moment = 125.3 kN.m, Shear = 42.1 kN"
Reason: "Kết quả hợp lý, ghi vào memo..."
Act:    file_write("/task/output/beam_calc.md", content)
Observe: "File written successfully"
```

Nguyên tắc:
- Mỗi call phải tiến gần hơn tới deliverable
- Không lặp lại cùng 1 hành động
- Nếu stuck > 2 calls → chuyển sang deliverable khác
- Dùng Python cho tính toán (numpy, scipy nếu có trong container)

### Phase 4: VERIFY (5-8 calls)
Mục đích: Tự kiểm tra trước khi nộp

Checklist verify:
- [ ] Tất cả deliverable files tồn tại đúng path?
- [ ] Đơn vị đúng (SI vs Imperial, kN vs lbs)?
- [ ] Safety factors đủ theo code (ACI, AISC, NEC, ASCE)?
- [ ] Giá trị hợp lý (beam 10m không thể moment 1 kN.m)?
- [ ] File format đúng (PDF, CSV, TXT theo yêu cầu)?
- [ ] Tính toán chính xác (recalculate key values)?

### Phase 5: WRAP-UP (1-2 calls)
Mục đích: Tổng kết, đảm bảo mọi thứ OK

- Ghi summary
- Confirm tất cả file đã ghi
- Gửi task_complete

## Budget allocation mẫu (60 calls)

| Phase   | Calls | %    | Mục đích                        |
|---------|-------|------|----------------------------------|
| Explore | 3     | 5%   | Đọc task, list files             |
| Plan    | 2     | 3%   | Lập kế hoạch                     |
| Work    | 43    | 72%  | Thực hiện deliverables           |
| Verify  | 8     | 13%  | Kiểm tra safety + correctness   |
| Fix     | 3     | 5%   | Sửa lỗi nếu verify phát hiện   |
| Wrap    | 1     | 2%   | Gửi kết quả                     |

## Context compaction

Vấn đề: Sau 20-30 calls, context window model sẽ rất dài
(mỗi call ≈ 1-5K tokens → 30 calls ≈ 30-150K tokens)

Giải pháp: Compact context mỗi 10-15 calls
- Tóm tắt calls trước thành 1 block ngắn
- Giữ nguyên: plan, deliverable paths, kết quả quan trọng
- Bỏ: raw file content đã xử lý, shell output dài

## Deadline-aware wrap-up

Khi budget còn ít (< 5 calls hoặc < 30 phút):
1. Dừng work ngay
2. Ghi tất cả deliverable đang có (dù chưa hoàn hảo)
3. Quick verify
4. Submit — partial score > no score

## Rủi ro

1. **Plan sai** → toàn bộ work phase lãng phí
   → Mitigation: plan phase phải xác nhận deliverable paths chính xác
2. **Stuck loop** → cùng 1 lỗi lặp lại
   → Mitigation: detect repetition, force next deliverable
3. **Budget hết giữa chừng** → chưa ghi file
   → Mitigation: ghi file sớm, refine sau
4. **Context quá dài** → model hallucinates
   → Mitigation: compact mỗi 10-15 calls

## TODO
- [ ] Implement agent loop skeleton (agent/solver.py)
- [ ] Implement 5 phases
- [ ] Budget tracker (đếm calls + thời gian)
- [ ] Context compaction logic
- [ ] Deadline-aware wrap-up
- [ ] Stuck detection + escape
- [ ] Test trên 1 dev task
