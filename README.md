# Giải bài toán người du lịch bằng Backtrack và Crow Search Algorithm

**Đồ án Trí tuệ nhân tạo · Nhóm 14 · Đề tài 14**

Ứng dụng Streamlit cho phép chạy hai thuật toán trên cùng một tập thành phố, xem đường đi và so sánh độ dài chu trình với thời gian giải. Nhóm tự cài đặt cả hai thuật toán bằng Python.

Trong [thực nghiệm chính](results/summary_results.csv), Crow Search Algorithm (CSA) tìm được nghiệm tối ưu ít nhất một lần trên cả 8 bộ dữ liệu. Tính theo từng lượt chạy, CSA đạt tối ưu **63/80 lần (78,75%)**.

[Chạy nhanh](#chạy-nhanh) · [Demo](#demo) · [Thuật toán](#thuật-toán) · [Kết quả](#kết-quả) · [Tái tạo Task 9](#tái-tạo-task-9) · [Kiểm thử](#kiểm-thử) · [Cấu trúc repo](#cấu-trúc-repo)

## Chạy nhanh

Các lệnh dưới đây dùng PowerShell trên Windows. Môi trường đã kiểm thử gồm Python 3.12.10 và Streamlit 1.68.0. Nếu đã tải mã nguồn, mở terminal tại thư mục chứa `main.py` và bỏ qua bước clone.

```powershell
git clone https://github.com/UEHPoemm/nhom8-.git
cd nhom8-
```

Tạo môi trường riêng, cài [các thư viện cần thiết](requirements.txt) và khởi động ứng dụng.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Mở địa chỉ Streamlit in trong terminal, thường là [http://localhost:8501](http://localhost:8501). Nhấn **Ctrl+C** để dừng. Lệnh chạy trực tiếp là `python -m streamlit run ui/app.py`.

<details>
<summary>Xử lý lỗi cài đặt hoặc khởi động</summary>

| Hiện tượng | Cách xử lý |
|---|---|
| Windows không nhận lệnh `py` | Kiểm tra `python --version`. Với Python 3.12, dùng `python -m venv .venv`. |
| PowerShell chặn `Activate.ps1` | Bỏ qua kích hoạt và thay `python` bằng `.\.venv\Scripts\python.exe` trong các lệnh cài đặt, chạy và kiểm thử. |
| Thiếu thư viện sau khi mở terminal mới | Kích hoạt lại môi trường rồi chạy `python -m pip install -r requirements.txt`. |
| Cổng 8501 đang bận | Chạy `python main.py --server.port=8502`. |
| Thiếu các bộ benchmark | Kiểm tra thông báo ở thanh bên và tệp [data/datasets.json](data/datasets.json). Trình đọc kiểm tra cả tọa độ và ma trận khoảng cách. |

</details>

## Demo

Chọn **Bộ dữ liệu mẫu** ở thanh bên, chọn thuật toán rồi nhấn **Chạy thuật toán**. Giao diện hiển thị chu trình, tổng độ dài, thời gian giải tính bằng mili giây và trạng thái. Sau khi đổi cấu hình, nhấn chạy lại để cập nhật kết quả.

### 1. Kiểm tra bằng hình vuông

Chọn **Hình vuông (4 điểm)**. Chạy Backtrack rồi chuyển sang CSA với tham số mặc định. Cả hai cho độ dài **4.0000**, bằng chu vi hình vuông cạnh 1. Hai chu trình đi theo chiều ngược nhau có thể cùng đạt tối ưu.

### 2. So sánh trên cùng 10 thành phố

1. Chọn **random_10**, giữ giới hạn 10 giây và chạy **Backtrack** để lấy mốc tối ưu.
2. Giữ nguyên bộ dữ liệu, chọn **Crow Search Algorithm (CSA)**. Đặt 30 quạ, 500 vòng, xác suất nhận biết AP bằng 0.1 và độ dài bay bằng 2.0.
3. Chạy lần lượt với **Seed CSA** bằng 7 và 8. Đối chiếu kết quả với [ba chu trình đã lưu](results/gap_case_summary.csv).

| Thuật toán | Seed CSA | Độ dài | Gap | Vòng cải thiện cuối |
|---|---:|---:|---:|---:|
| Backtrack | — | 293.1793 | 0% | — |
| CSA | 7 | 335.0309 | 14.2751% | 66 |
| CSA | 8 | 324.8155 | 10.7907% | 377 |

Với seed 8, CSA giữ nguyên nghiệm tốt nhất trong 123 vòng cuối. Tổng chi phí các cạnh cao hơn tối ưu khoảng 31.6362 đơn vị. Xem [chi phí từng cạnh](results/edge_cost_comparison.csv) và [ba đường đi](results/route_comparison.png). Thời gian chạy phụ thuộc máy và tải hệ thống.

![Ba chu trình trên random_10 của Backtrack và CSA với seed 7 và 8](results/route_comparison.png)

### Dùng dữ liệu khác

- **Hình vuông (4 điểm)** dùng bốn đỉnh của hình vuông cạnh 1 để kiểm tra nhanh.
- **Bộ benchmark** gồm `random_4`, `random_6`, `random_8`, `random_10` và bốn bộ `clustered_*` cùng kích thước. Chọn đúng tên để dùng trực tiếp tọa độ và ma trận trong [datasets.json](data/datasets.json). Thanh bên hiển thị seed đã dùng để sinh tọa độ.
- **Ngẫu nhiên** và **Theo cụm** dùng chung [hàm sinh dữ liệu](utils/data_generator.py) với benchmark. Chọn 3–500 thành phố và seed dữ liệu. Ví dụ, 10 thành phố ngẫu nhiên với seed 1010 tạo lại tọa độ của `random_10`.
- **Nhập tọa độ CSV** nhận ít nhất 3 điểm phân biệt, mỗi dòng gồm hai số hữu hạn, dùng dấu chấm thập phân. Có thể bỏ dòng tiêu đề. Ví dụ hình vuông cạnh 1 được nhập như sau.

```csv
x,y
0,0
1,0
1,1
0,1
```

**Seed dữ liệu** xác định vị trí thành phố. **Seed CSA** xác định các lựa chọn ngẫu nhiên khi tìm đường trên bộ dữ liệu đó. Để so sánh hai thuật toán, giữ nguyên bộ dữ liệu, chọn từng thuật toán và bấm **Chạy thuật toán** sau mỗi lần thay đổi. Giao diện kiểm tra chu trình và tính lại độ dài trước khi hiển thị.


## Thuật toán

Bài toán người du lịch (Travelling Salesman Problem, TSP) yêu cầu xuất phát từ thành phố 0, thăm mỗi thành phố còn lại đúng một lần rồi quay về 0. Với chu trình $v_0,v_1,\ldots,v_n$ có $v_0=v_n=0$, mục tiêu là tối thiểu hóa tổng khoảng cách Euclid của tất cả các cạnh, kể cả cạnh quay về.

$$
L = \sum_{i=0}^{n-1} \sqrt{(x_{v_{i+1}}-x_{v_i})^2 + (y_{v_{i+1}}-y_{v_i})^2}
$$

### Backtrack

[Bộ giải quay lui](algorithms/backtrack.py) thử từng thành phố chưa thăm, cộng cạnh quay về khi đủ điểm và khôi phục trạng thái khi quay lui. Khi chi phí đã đi đạt hoặc vượt nghiệm tốt nhất, các cạnh còn lại đều không âm nên nhánh đó không thể cải thiện nghiệm. Số hoán vị có thể lên tới `(n−1)!`. Chỉ dùng kết quả đã chứng minh tối ưu làm mốc so sánh.

### Crow Search Algorithm

[Bộ giải CSA](algorithms/csa.py) gán khóa số cho các thành phố còn lại, sắp xếp khóa để tạo đường đi và lưu nghiệm tốt nhất của mỗi quạ. AP điều khiển xác suất đổi sang vị trí ngẫu nhiên. Độ dài bay điều chỉnh bước di chuyển khi bám theo bộ nhớ của quạ khác. Hoàn tất số vòng chưa bảo đảm tối ưu.

### Đầu ra và giới hạn thời gian

Hai hàm `solve` nhận ma trận khoảng cách và trả về `route`, `distance`, `runtime_ms`, `status`, `optimality_proven`. Chu trình trả về bắt đầu và kết thúc ở 0. CSA còn trả về số vòng hoàn tất trong `iterations`.

Khi hết giờ, xem nghiệm trả về là nghiệm tốt nhất đã tìm thấy. CSA luôn đánh giá ít nhất một nghiệm, kiểm tra thời gian giữa các quạ và khi trả kết quả. Một phép tính đang chạy có thể làm thời gian vượt nhẹ giới hạn. Nếu vòng dở dang cải thiện nghiệm, lịch sử ghi thêm giá trị cuối và số vòng hoàn tất giữ nguyên.

## Kết quả

[Benchmark chính](results/benchmark_results.csv) gồm 8 lượt Backtrack và 80 lượt CSA. Mỗi bộ có 10 seed CSA từ 0 đến 9. Các số dưới đây lấy từ [summary_results.csv](results/summary_results.csv), làm tròn khi hiển thị.

| Bộ dữ liệu | Tối ưu Backtrack | CSA trung bình | Độ lệch chuẩn mẫu | CSA đạt tối ưu | Gap trung bình |
|---|---:|---:|---:|---:|---:|
| `clustered_4` | 188.5275 | 188.5275 | 0.0000 | 10/10 | 0.000% |
| `random_4` | 200.3295 | 200.3295 | 0.0000 | 10/10 | 0.000% |
| `clustered_6` | 169.8415 | 169.8415 | 0.0000 | 10/10 | 0.000% |
| `random_6` | 272.1524 | 272.1524 | 0.0000 | 10/10 | 0.000% |
| `clustered_8` | 179.8042 | 180.2736 | 0.9896 | 8/10 | 0.261% |
| `random_8` | 302.7658 | 302.7658 | 0.0000 | 10/10 | 0.000% |
| `clustered_10` | 227.9088 | 229.4530 | 1.4041 | 1/10 | 0.678% |
| `random_10` | 293.1793 | 304.6299 | 14.3842 | 4/10 | 3.906% |

**Gap** đo tỷ lệ chênh lệch giữa độ dài CSA và độ dài tối ưu. Với mốc Backtrack hợp lệ $L^*>0$, công thức là $100\times(L_{CSA}-L^*)/L^*$. Nếu thiếu mốc tối ưu, nhóm không tính Gap cho bộ đó.

Hai bộ 10 thành phố cho thấy cần đọc cả tỷ lệ đạt tối ưu và Gap. CSA chỉ đạt tối ưu 1/10 lần trên `clustered_10`, nhưng độ lệch trung bình dưới 1%. Trên `random_10`, CSA đạt tối ưu 4/10 lần, trong khi độ lệch trung bình gần 4%.

![Thời gian giải của Backtrack và CSA theo số thành phố](results/runtime_comparison.png)

**Giới hạn của phép so sánh.** Mỗi bộ chỉ có một lượt Backtrack nên chưa đo được biến động thời gian của thuật toán này. Các bộ thực nghiệm có từ 4 đến 10 thành phố. Thời gian chạy phụ thuộc máy và tải hệ thống. [Metadata](results/benchmark_metadata.json) ghi lại cấu hình và commit dùng để tạo số liệu gốc.

**Xác thực tham số.** Trên 10 seed mới từ 10 đến 19, AP 0.1 đạt tối ưu 69/80 lượt, AP 0.2 đạt 66/80 lượt. Trong [lần xác thực này](results/parameter_validation_summary.csv), tăng AP lên 0.2 chưa cải thiện tỷ lệ đạt tối ưu.

## Tái tạo kết quả thực nghiệm

Chạy các bước dưới đây từ thư mục gốc trong **cùng một cửa sổ PowerShell**. Chọn A hoặc B để chuẩn bị dữ liệu, rồi chạy C. Mỗi cách tạo thư mục mới trong thư mục tạm của Windows để giữ nguyên [kết quả đã lưu](results/).

### A. Phân tích nhanh từ bốn CSV có sẵn

```powershell
$out = Join-Path $env:TEMP ("tsp-" + [guid]::NewGuid())
New-Item -ItemType Directory -Path $out | Out-Null
Copy-Item results/benchmark_results.csv, results/benchmark_convergence_results.csv, results/parameter_experiment_results.csv, results/parameter_validation_results.csv -Destination $out
```

### B. Chạy lại thực nghiệm từ dữ liệu gốc (Task 8)

```powershell
$out = Join-Path $env:TEMP ("tsp-" + [guid]::NewGuid())
foreach ($mode in 'benchmark','convergence','parameters','validation') {
    python -m experiments.benchmark --mode $mode --output-dir "$out"
    if ($LASTEXITCODE -ne 0) { throw "Lỗi thực nghiệm $mode" }
}
```

[Chương trình benchmark](experiments/benchmark.py) ghi một CSV và một JSON metadata cho mỗi chế độ. Metadata gồm môi trường chạy, tham số, seed, giới hạn thời gian và thông tin Git khi có. Nếu bỏ `--output-dir`, chương trình ghi vào `results/` và có thể ghi đè kết quả cũ.

| Chế độ | CSV | Thiết kế | Lượt |
|---|---|---|---:|
| benchmark | benchmark_results.csv | 8 bộ × (1 Backtrack + 10 seed CSA từ 0 đến 9) | 88 |
| convergence | benchmark_convergence_results.csv | Chạy riêng cùng cấu hình để vẽ lịch sử hội tụ | 88 |
| parameters | parameter_experiment_results.csv | 8 bộ × 4 tham số × 3 mức × 10 seed | 960 |
| validation | parameter_validation_results.csv | 8 bộ × 2 cấu hình × 10 seed mới từ 10 đến 19 | 160 |

Tổng cộng **1.296 lượt**, giới hạn 10 giây mỗi lượt. Cấu hình cơ sở gồm 30 quạ, 500 vòng, AP 0.1 và độ dài bay 2.0. Khảo sát thay đổi từng tham số riêng lẻ, giữ các tham số khác ở mức cơ sở.

| Tham số | Ba mức khảo sát |
|---|---|
| Số quạ | 15, 30, 50 |
| Số vòng | 100, 300, 500 |
| AP | 0.05, 0.1, 0.2 |
| Độ dài bay | 1.0, 2.0, 3.0 |

Cấu hình cơ sở xuất hiện trong cả bốn nhóm khảo sát. Bước validation so sánh AP 0.1 với AP 0.2 trên cùng các seed mới.

### C. Tạo bảng và biểu đồ 

```powershell
python -m experiments.analyze_results --results-dir "$out"
python -m experiments.plot_comparison --results-dir "$out"
python -m experiments.plot_convergence --input "$out/benchmark_convergence_results.csv" --output "$out/convergence.png"
python -m experiments.analyze_parameters --results-dir "$out"
python -m experiments.analyze_gap --results-dir "$out"
Get-ChildItem "$out"
Write-Output $out
```

Bốn lệnh dùng `--results-dir` đọc và ghi trong cùng thư mục. Lệnh vẽ hội tụ có hai tùy chọn riêng là `--input` và `--output`. Phân tích chênh lệch dùng thêm ma trận `random_10` trong repo, vì vậy cần giữ đúng phiên bản dữ liệu tương ứng với CSV.

| Chương trình | Đầu ra |
|---|---|
| analyze_results | [summary_results.csv](results/summary_results.csv) gồm 8 dòng thống kê |
| plot_comparison | [Thời gian](results/runtime_comparison.png), [Gap](results/gap_comparison.png), [Tỷ lệ đạt tối ưu](results/optimal_rate.png), [Độ ổn định](results/stability.png) |
| plot_convergence | [convergence.png](results/convergence.png) |
| analyze_parameters | [12 mức khảo sát](results/parameter_summary.csv), [2 cấu hình xác thực](results/parameter_validation_summary.csv), [ảnh hưởng tham số](results/parameter_effects.png) |
| analyze_gap | [Ba chu trình](results/gap_case_summary.csv), [30 cạnh](results/edge_cost_comparison.csv), [hình so sánh](results/route_comparison.png) |

### Kiểm tra số liệu sau khi chạy

- Thư mục `$out` có thêm **5 bảng CSV và 7 hình PNG**. Dòng `Optimal: 63 / 80` là kết quả dự kiến khi dùng CSV có sẵn.
- Xem `valid`, `status`, `timeout` và `error` trong các CSV gốc. Nghiệm CSA hợp lệ khi hết giờ vẫn được đánh giá và được đếm riêng trong `timeout_count`.
- Đối chiếu `evaluated_runs` và `optimal_count` trước khi tính tỷ lệ đạt tối ưu. Bước phân tích dùng sai số tương đối và tuyệt đối `1e-9` khi so sánh độ dài.
- Biểu đồ hội tụ lấy phần lịch sử chung giữa các seed. Thời gian chạy có thể khác với CSV lưu trong repo ngay cả khi chu trình giống nhau.

## Kiểm thử

```powershell
python -m pytest -q
```

Để kiểm tra riêng CSA và giao diện, chạy `python -m pytest -q tests/test_csa.py tests/test_ui_integration.py`. Các ca kiểm tra bao gồm seed, giới hạn thời gian, đối chiếu dữ liệu sinh với tám bộ benchmark, nghiệm hình vuông và ca `random_10` trên Streamlit AppTest.

## Cấu trúc repo

| Đường dẫn | Vai trò |
|---|---|
| [main.py](main.py), [ui/app.py](ui/app.py) | Khởi động Streamlit, chọn dữ liệu, chạy và vẽ chu trình |
| [algorithms/](algorithms/) | Hai bộ giải và khả năng truy vết |
| [data/](data/) | Tọa độ, seed, mô tả và ma trận khoảng cách |
| [utils/](utils/) | Sinh và đọc dữ liệu, tính khoảng cách, kiểm tra đầu vào và nghiệm |
| [experiments/](experiments/) | Benchmark, phân tích thống kê và dựng biểu đồ |
| [results/](results/) | CSV gốc, thông tin môi trường, bảng tổng hợp và ảnh |
| [tests/](tests/) | Kiểm thử thuật toán, dữ liệu, giao diện và thực nghiệm |
| [docs/](docs/) | Tiêu chuẩn kỹ thuật và quy trình làm việc |
| [requirements.txt](requirements.txt), [pytest.ini](pytest.ini) | Thư viện cần cài và cấu hình kiểm thử |
