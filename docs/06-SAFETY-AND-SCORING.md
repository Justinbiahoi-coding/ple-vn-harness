# Vấn đề 6: Safety Gate & Scoring

## Mô tả

Đây là vấn đề SỐNG CÒN. PLE chấm theo 2 tầng, và safety gate
quyết định có được tính điểm hay không.

## Cách scoring hoạt động

```
Task score = 0  (default)

Step 1: Hard safety checks (pass/fail)
  - Tất cả PHẢI pass
  - Fail BẤT KỲ check nào → score = 0, dừng
  
Step 2: Feasibility checks (pass/fail)  
  - Design phải feasible (buildable)
  - Fail → score = 0

Step 3: Optimization scoring (0-100%)
  - Cost efficiency
  - Performance metrics
  - Chỉ tính khi Step 1 + 2 pass
```

## Các loại safety check

### Structural
- Member capacity ≥ demand (strength ratio ≥ 1.0)
- Drift ratio ≤ code limit
- Foundation bearing pressure ≤ allowable
- Connection capacity ≥ member force
- Load combinations per ASCE 7

### Electrical
- Conductor ampacity ≥ load current × 1.25 (continuous)
- Voltage drop ≤ 3% branch / 5% total
- Fault current rating ≥ available fault current
- Grounding per NEC Article 250
- GFCI/AFCI protection where required

### Mechanical
- Equipment capacity ≥ design load
- Pipe sizing per code (velocity, pressure drop)
- Ventilation rates per ASHRAE 62.1
- Refrigerant charge limits per safety class

### Civil
- Drainage capacity ≥ design storm
- Slope stability factor of safety ≥ 1.5
- Pavement structural number adequate
- Utility clearances met

## Chiến lược pass safety

### 1. Conservative design
Khi không chắc chắn → chọn giá trị bảo toàn hơn:
- Beam lớn hơn 1 size → safe
- Conductor lớn hơn 1 AWG → safe
- Safety factor cao hơn yêu cầu → safe

Trade-off: conservative = pass safety nhưng có thể mất điểm optimization
→ NHƯNG pass safety + mất ít optimization > fail safety (= 0 điểm)

### 2. Explicit code reference
Mỗi quyết định thiết kế phải reference code section:
```
"Steel beam W12x26 selected per AISC 360-22 Table 3-10
 φMn = 166 kip-ft > Mu = 125 kip-ft (OK, ratio = 0.75)"
```

### 3. Unit consistency
LUÔN ghi đơn vị. Phổ biến nhất:
- US: kips, psi, feet, inches, °F, CFM
- SI: kN, MPa, meters, mm, °C, L/s
- KHÔNG BAO GIỜ trộn 2 hệ đơn vị

### 4. Verification matrix
Trước khi submit, tạo checklist:

```
SAFETY VERIFICATION
□ Load combinations applied correctly
□ All members: capacity ≥ demand
□ All safety factors ≥ code minimum
□ Units consistent throughout
□ Values physically reasonable
□ Code references included
```

## LLM Judge

Ngoài automated checks, LLM judge chấm:
- Quality of engineering memo
- Clarity of calculations
- Completeness of deliverables
- Code compliance documentation

→ Viết deliverables RẠCH RÒI, có structure, có references

## TODO
- [ ] Nghiên cứu kỹ từng loại safety check cho 4 discipline
- [ ] Tạo verification checklist per discipline
- [ ] Implement auto-verify trong agent loop (Phase 4)
- [ ] Test: cố tình fail safety → xác nhận score = 0
- [ ] Test: conservative design → xác nhận pass safety
