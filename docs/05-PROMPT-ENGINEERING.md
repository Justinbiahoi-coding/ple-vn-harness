# Vấn đề 5: Prompt Engineering

## Mô tả

System prompt quyết định cách agent suy nghĩ. Với budget 60 calls,
prompt phải hướng agent đi đúng hướng NGAY TỪ ĐẦU.

## System prompt cần chứa gì

### 1. Identity + Role
```
You are a licensed professional engineer agent. You solve engineering
tasks by reading specifications, performing calculations, and producing
deliverable files that pass safety review.
```

### 2. Discipline awareness
Agent cần biết 4 discipline và đặc thù mỗi ngành:

**Mechanical Engineering** (30 tasks):
- HVAC design, pipe sizing, equipment selection
- Codes: ASHRAE, ASME
- Deliverables: equipment schedules, calc sheets

**Electrical Engineering** (27 tasks):
- Power distribution, lighting, grounding
- Codes: NEC (NFPA 70), IEEE
- Deliverables: panel schedules, circuit calcs

**Civil Engineering** (18 tasks):
- Grading, drainage, utilities, roadway
- Codes: ASCE 7, local building codes
- Deliverables: site plans, drainage calcs

**Structural Engineering** (10 tasks):
- Steel/concrete design, foundations
- Codes: ACI 318, AISC 360, IBC
- Deliverables: member sizing, connection design

### 3. Safety-first mindset
```
CRITICAL: Every deliverable must pass safety checks BEFORE optimization
points count. A design that fails any safety gate scores ZERO.

Always:
- Check load combinations (dead, live, wind, seismic, snow)
- Apply required safety factors per governing code
- Verify units consistency (SI or Imperial, never mix)
- Check magnitudes are physically reasonable
- Reference the specific code section for each decision
```

### 4. Budget discipline
```
You have 60 model calls total. Allocate wisely:
- Explore: 3 calls (understand the task)
- Plan: 2 calls (make a specific plan)
- Work: 43 calls (produce deliverables)
- Verify: 8 calls (self-check)
- Fix: 3 calls (correct errors)
- Wrap: 1 call (submit)

If you have < 5 calls remaining, STOP working and write whatever
you have to the deliverable files. Partial work > empty files.
```

### 5. Deliverable format instructions
```
When writing deliverable files:
- Write to the EXACT path specified in the task
- Include all required sections
- Show calculations with intermediate steps
- Reference code sections (e.g., "per ACI 318-19 §9.5.2.1")
- State assumptions clearly
- Include units on every number
```

## Prompt per phase

### Explore prompt
```
Read the task directory and understand what is being asked.
Report:
1. Task discipline (mechanical/electrical/civil/structural)
2. List of all files in the task directory
3. What deliverables are required (file names and paths)
4. Key input data locations
```

### Plan prompt
```
Based on your exploration, create a specific plan:
1. List each deliverable with its exact output path
2. For each deliverable, list the calculations needed
3. Identify which input files provide the data
4. Allocate your remaining budget across deliverables
5. Identify the governing engineering code for each calculation
```

### Work prompt (mỗi iteration)
```
Execute the next step of your plan.
Current progress: [deliverable X of Y]
Remaining budget: [N calls]
If a calculation seems wrong (physically unreasonable), 
re-check before writing to file.
```

### Verify prompt
```
Verify ALL deliverables:
1. Does each file exist at the correct path?
2. Are units consistent throughout?
3. Are safety factors applied correctly per code?
4. Are values physically reasonable?
5. Are all required sections present?
Report issues. If budget remains, fix the most critical ones.
```

## Discipline-specific prompt additions

Có thể thêm context tùy discipline được detect ở Phase 1:

Structural:
```
Key checks: member capacity > demand, drift limits,
connection design, foundation bearing pressure
```

Electrical:
```
Key checks: conductor sizing per NEC, voltage drop < 3%,
fault current rating, grounding resistance
```

## Rủi ro

1. **Prompt quá dài** → tốn tokens, slow first response
   → Giữ system prompt < 2000 tokens
2. **Prompt quá chung** → agent không biết bắt đầu từ đâu
   → Phase-specific prompts giúp focus
3. **Model không biết engineering codes** → hallucinate code sections
   → Prompt nhắc: "Reference actual code, state if unsure"
4. **Discipline detection sai** → dùng prompt sai
   → Detect từ task README, không đoán

## TODO
- [ ] Viết system prompt v1
- [ ] Viết prompt cho mỗi phase
- [ ] Viết discipline-specific additions (4 bộ)
- [ ] Test prompt trên 1 task mỗi discipline
- [ ] Iterate dựa trên failure analysis
- [ ] Giữ tổng system prompt < 2000 tokens
