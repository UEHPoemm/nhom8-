# Giải bài toán người du lịch (TSP) bằng Backtrack và Crow Search Algorithm

Đồ án Trí tuệ nhân tạo của Nhóm 8. Ứng dụng Streamlit cho phép chạy Backtrack và Crow Search Algorithm (CSA) trên cùng một tập thành phố, xem chu trình trên đồ thị và so sánh tổng quãng đường, thời gian giải và trạng thái của từng lần chạy.

## Cài đặt

Dự án sử dụng Python 3.12. Các lệnh dưới đây dùng PowerShell trên Windows. Nếu đã tải mã nguồn, mở thư mục chứa `main.py` và bỏ qua bước tải repo.

```powershell
git clone https://github.com/UEHPoemm/nhom8-.git
cd nhom8-
```

Tạo môi trường ảo và cài các thư viện trong [requirements.txt](requirements.txt).

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Chạy ứng dụng

```powershell
python main.py
```

Mở địa chỉ Streamlit hiển thị trong terminal, thường là [http://localhost:8501](http://localhost:8501). Nhấn **Ctrl+C** trong terminal để dừng ứng dụng.

1. Chọn một trong [8 bộ dữ liệu thực nghiệm](data/datasets.json), tạo dữ liệu theo seed hoặc nhập CSV. CSV cần ít nhất 3 điểm phân biệt, mỗi dòng gồm hai tọa độ `x,y`. Có thể bỏ dòng tiêu đề.
2. Chọn **Backtrack** hoặc **Crow Search Algorithm (CSA)**, đặt giới hạn thời gian và các tham số tương ứng.
3. Nhấn **Chạy thuật toán**. Để so sánh, giữ nguyên dữ liệu, đổi thuật toán rồi chạy lại.

Để kiểm tra nhanh, chọn **Hình vuông (4 điểm)**. Với cấu hình mặc định, cả hai thuật toán cho chu trình dài `4.0000`, xuất phát và quay về thành phố 0. Khi hết giờ, ứng dụng hiển thị nghiệm tốt nhất đã tìm thấy. CSA có thể hoàn tất mà chưa đạt tối ưu.

## Kiểm thử

Chạy [bộ kiểm thử](tests/) từ thư mục gốc của dự án.

```powershell
python -m pytest -q
```

## Tái tạo kết quả thực nghiệm

Thư mục [results/](results/) chứa dữ liệu gốc, cấu hình chạy, [bảng tổng hợp](results/summary_results.csv), [biểu đồ hội tụ](results/convergence.png) và [so sánh chu trình trên random_10](results/route_comparison.png).

Để tạo lại bảng và biểu đồ của Task 9, chọn **một** trong hai cách chuẩn bị dữ liệu dưới đây, sau đó chạy bước phân tích trong cùng cửa sổ PowerShell. Kết quả mới được lưu trong thư mục tạm `$out` để giữ nguyên các tệp trong repo.

### Cách 1. Dùng số liệu có sẵn

```powershell
$out = Join-Path $env:TEMP ("tsp-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $out | Out-Null
Copy-Item results/benchmark_results.csv, results/benchmark_convergence_results.csv, results/parameter_experiment_results.csv, results/parameter_validation_results.csv -Destination $out
```

### Cách 2. Chạy lại toàn bộ 1.296 lượt thực nghiệm

```powershell
$out = Join-Path $env:TEMP ("tsp-" + [guid]::NewGuid())
foreach ($mode in 'benchmark','convergence','parameters','validation') {
    python -m experiments.benchmark --mode $mode --output-dir "$out"
    if ($LASTEXITCODE -ne 0) { throw "Lỗi thực nghiệm $mode" }
}
```

### Tạo bảng và biểu đồ

```powershell
python -m experiments.analyze_results --results-dir "$out"
python -m experiments.plot_comparison --results-dir "$out"
python -m experiments.plot_convergence --input "$out/benchmark_convergence_results.csv" --output "$out/convergence.png"
python -m experiments.analyze_parameters --results-dir "$out"
python -m experiments.analyze_gap --results-dir "$out"
Write-Output $out
```

Bước phân tích tạo 5 bảng CSV và 7 biểu đồ PNG. Với số liệu có sẵn, lệnh đầu tiên in `Optimal: 63 / 80`, nghĩa là CSA đạt độ dài tối ưu trong 63 trên 80 lượt chạy của thực nghiệm chính.
