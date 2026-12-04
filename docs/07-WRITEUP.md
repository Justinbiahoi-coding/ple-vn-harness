# Vấn đề 7: Kaggle Writeup

## Yêu cầu

- Tối đa 2000 words
- 5 rubric criteria, tổng 100 điểm
- 3 hình bắt buộc
- Viết trên Kaggle (Kaggle Writeup format)

## 5 Rubric Criteria

### 1. Insight & Failure Analysis (25 pts) — QUAN TRỌNG NHẤT
Dạy điều gì non-obvious về engineering agents?

Cần:
- Phân loại failure modes trên 29 dev tasks
- Ví dụ cụ thể: task nào fail, tại sao
- Pattern: loại task nào khó nhất, tại sao
- Insight: cái gì model giỏi, cái gì dở

Ví dụ insight hay:
- "Agent fails 80% structural tasks but only 30% electrical 
   because structural requires multi-step iterative design"
- "Unit conversion errors account for 40% of safety gate failures"
- "Agent performs best when spec explicitly states deliverable format"

Hình: **Failure breakdown chart** (29 dev tasks)
- Bar chart: pass/fail theo discipline
- Hoặc: failure type distribution (safety, feasibility, missing file)

### 2. Efficiency & Scaling (20 pts)
Agent tốn bao nhiêu để đạt score?

Cần:
- Plot score vs. compute budget
- So sánh: 20 calls vs 40 calls vs 60 calls
- Token usage analysis
- Runtime analysis
- Nếu dùng 2 models → so sánh cost

Hình: **Score vs. Cost plot**
- X: compute budget (calls, tokens, hoặc runtime)
- Y: dev-set score
- Cho thấy diminishing returns ở đâu

### 3. Architecture Design (20 pts)
Mô tả kiến trúc agent.

Cần:
- High-level architecture
- Phase descriptions
- Tool system
- Context management strategy
- Budget allocation strategy

Hình: **Architecture diagram**
- Flow chart hoặc block diagram
- Evaluator ↔ serve.py ↔ Agent Core ↔ Container

### 4. Reproducibility (20 pts)
Người khác có thể chạy được không?

Cần:
- Kit check pass
- Artifacts đầy đủ (29 dev tasks)
- README rõ ràng: install, config, run
- requirements.txt chính xác
- submission.yaml đúng format

### 5. Open-Source Impact (15 pts)
Mã nguồn có giá trị cho cộng đồng không?

Cần:
- Code clean, readable
- Modular: có thể swap model, tools
- Documented: docstrings, comments ở chỗ cần
- MIT/Apache 2.0 license

## Chiến lược viết

2000 words chia:
- Intro: 150 words
- Architecture (criterion 3): 400 words + 1 hình
- Agent Loop + Safety strategy: 400 words
- Efficiency analysis (criterion 2): 300 words + 1 hình
- Failure analysis (criterion 1): 500 words + 1 hình
- Reproducibility notes (criterion 4): 150 words
- Conclusion: 100 words

## TODO
- [ ] Chạy 29 dev tasks → thu thập data
- [ ] Phân tích failure patterns
- [ ] Vẽ 3 hình (matplotlib/plotly)
- [ ] Viết draft writeup
- [ ] Review: đủ 5 criteria không
- [ ] Word count ≤ 2000
- [ ] Submit trên Kaggle
