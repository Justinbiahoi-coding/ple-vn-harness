# Vấn đề 4: Tool System

## Mô tả

Agent cần tools để tương tác với task container.
Tools là cách DUY NHẤT agent có thể đọc file, chạy code, ghi output.

## Tools cần implement

### 1. shell_exec (CRITICAL)
Chạy lệnh bash trong container.

```python
def shell_exec(command: str, timeout: int = 30) -> str:
    """
    Chạy lệnh bash, trả về stdout + stderr.
    Timeout mặc định 30s để tránh hang.
    """
```

Dùng cho:
- `ls`, `find` — khám phá file
- `cat`, `head` — đọc file nhỏ
- `python3 script.py` — chạy tính toán
- `grep` — tìm kiếm trong file
- Bất kỳ lệnh nào có trong container

Rủi ro:
- Command treo (infinite loop) → cần timeout
- Output quá dài → cần truncate
- Exit code khác 0 → cần report lỗi

### 2. file_read (CRITICAL)
Đọc nội dung file.

```python
def file_read(path: str, max_lines: int = 500) -> str:
    """
    Đọc file, giới hạn max_lines để tránh context quá dài.
    Hỗ trợ: .txt, .md, .csv, .json, .py, .yaml
    Binary files (.pdf, .xlsx): cần convert hoặc dùng tools riêng.
    """
```

Vấn đề đặc biệt:
- **PDF files**: Task engineering hay có PDF spec
  → Cần `pdftotext` hoặc `python3 -c "import PyPDF2..."`
  → Phụ thuộc container có cài gì
- **Excel/CSV**: Data tables
  → `python3 -c "import pandas; df = pd.read_csv(...)"`
- **Image files**: Bản vẽ kỹ thuật
  → Khó xử lý, có thể cần skip hoặc dùng description từ spec

### 3. file_write (CRITICAL)
Ghi deliverable ra đúng path.

```python
def file_write(path: str, content: str) -> str:
    """
    Ghi file. Tự tạo thư mục cha nếu cần.
    QUAN TRỌNG: Path phải chính xác theo task requirement.
    """
```

Deliverable types phổ biến:
- Engineering memo (.md, .txt)
- Calculation workbook (.csv, .xlsx)
- Equipment schedule (.csv)
- Design summary (.json, .yaml)
- Code/script files (.py)

### 4. python_calc (CRITICAL)
Chạy Python code cho tính toán kỹ thuật.

```python
def python_calc(code: str) -> str:
    """
    Chạy Python code snippet, trả về output.
    Thực chất là shell_exec("python3 -c '...'") nhưng
    wrap lại cho gọn và xử lý multiline code.
    """
```

Libraries có thể có trong container:
- `math`, `cmath` — cơ bản
- `numpy` — array operations
- `scipy` — engineering formulas
- `pandas` — data processing
- `json`, `csv` — file I/O

Libraries KHÔNG có (do no internet):
- Không install thêm được
- Phải dùng những gì container có sẵn

### 5. list_dir (IMPORTANT)
Liệt kê file/thư mục.

```python
def list_dir(path: str = "/task") -> str:
    """Shortcut cho shell_exec('find path -type f')"""
```

### 6. search_file (NICE TO HAVE)
Tìm kiếm pattern trong file.

```python
def search_file(path: str, pattern: str) -> str:
    """Shortcut cho shell_exec('grep -n pattern path')"""
```

## Tool format cho LLM

Agent gửi tool calls theo format JSON:

```json
{
  "tool": "shell_exec",
  "args": {
    "command": "python3 -c \"import math; print(math.sqrt(2))\""
  }
}
```

Model response parse → gọi tool → trả kết quả về model.

## Vấn đề cần giải quyết

### Binary files (PDF, XLSX, images)
Engineering tasks có RẤT NHIỀU file binary:
- PDF: spec documents, code references
- XLSX: data sheets, schedules  
- DWG/DXF: CAD drawings (rất khó xử lý)
- Images: diagrams, photos

Chiến lược:
1. Kiểm tra container có `pdftotext`, `python3 + PyPDF2` không
2. Nếu có → convert PDF thành text
3. XLSX → pandas read
4. Images/CAD → skip, dùng text descriptions từ spec
5. Ghi fallback: nếu không đọc được binary → thông báo cho agent

### Shell escape / injection
Agent prompt model, model sinh command → cần sanitize?
- Thực tế: container cô lập, không có internet
- Risk thấp, nhưng vẫn nên timeout mọi command

### Output truncation
Shell command có thể trả về hàng nghìn dòng.
- Giới hạn output: 500 lines hoặc 10K chars
- Thông báo "[truncated]" nếu vượt quá
- Agent có thể dùng `head -n 50` nếu cần ít hơn

## TODO
- [ ] Implement shell_exec với timeout + truncation
- [ ] Implement file_read với binary detection
- [ ] Implement file_write với auto mkdir
- [ ] Implement python_calc wrapper
- [ ] Test tools trong Docker container giống PLE
- [ ] Xác nhận container có những Python libs nào
- [ ] Handle binary files (PDF, XLSX)
