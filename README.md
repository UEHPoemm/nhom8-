# Ứng dụng TSP: Backtrack và Crow Search Algorithm

Ứng dụng giải bài toán người du lịch (TSP) bằng hai thuật toán: Backtrack và Crow Search Algorithm (CSA). Hai thuật toán nhận cùng dạng ma trận khoảng cách và giao diện tính lại độ dài chu trình để đối chiếu với kết quả của solver.

## Yêu cầu

- Python 3.12 (đã kiểm thử trên Python 3.12.10)
- Git và `pip`

## Cài đặt trên Windows

Mở PowerShell tại thư mục bạn muốn lưu dự án rồi chạy:

```powershell
git clone https://github.com/UEHPoemm/nhom8-.git
cd nhom8-
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Nếu máy không có lệnh `py`, kiểm tra `python --version` rồi dùng `python -m venv .venv` nếu phiên bản là 3.12.

## Chạy giao diện

```powershell
python -m streamlit run ui/app.py
```

Mở địa chỉ Streamlit in trong terminal, mặc định là `http://localhost:8501`. Chọn dữ liệu mẫu hoặc nhập tọa độ CSV, chọn Backtrack hoặc CSA, rồi bấm **Chạy thuật toán**. Có thể chỉnh giới hạn thời gian và các tham số CSA trong thanh bên.

CSV cần ít nhất 3 điểm 2D có tọa độ hữu hạn và phân biệt. Mỗi dòng chứa một cặp `x,y`, dòng tiêu đề là tùy chọn. Ví dụ mẫu hình vuông:

```csv
x,y
0,0
1,0
1,1
0,1
```

Cả hai thuật toán cho độ dài `4.0000` với mẫu này. Giao diện hiển thị chu trình xuất phát và quay về thành phố 0, tổng độ dài, thời gian chạy và trạng thái. Sau khi đổi tọa độ hoặc cấu hình, bấm **Chạy thuật toán** để cập nhật kết quả.

Backtrack tăng rất nhanh theo số thành phố; giao diện cảnh báo khi số điểm lớn và solver có giới hạn thời gian. CSA là thuật toán gần đúng nên không khẳng định đã tìm được tối ưu.

## So sánh hiệu năng

```powershell
python -m experiments.benchmark
```

Benchmark dùng 8 bộ dữ liệu trong `data/datasets.json`. Mỗi bộ chạy Backtracking một lần và CSA với 10 seed từ 0 đến 9, tổng cộng 88 lượt. Giới hạn được cấu hình là 10 giây mỗi lượt.

- `results/benchmark_results.csv` ghi độ dài chu trình, thời gian chạy, tính hợp lệ, trạng thái timeout và số vòng lặp CSA.
- `results/benchmark_metadata.json` ghi cấu hình chạy, thông tin môi trường và commit Git nếu có.

## Kiểm thử

```powershell
python -m pytest
```

## Cấu trúc chính

- `algorithms/backtrack.py` và `algorithms/csa.py` chứa hai bộ giải TSP.
- `ui/app.py` là điểm chạy giao diện Streamlit.
- `data/datasets.json` chứa các bộ dữ liệu thực nghiệm.
- `experiments/benchmark.py` chạy thực nghiệm và xuất kết quả.
- `utils/` chứa các hàm tính khoảng cách, đọc và kiểm tra dữ liệu. `utils/solver_result.py` định nghĩa và đối chiếu kết quả chung của hai bộ giải.
- `tests/` chứa kiểm thử thuật toán, dữ liệu và giao diện.
- [Đặc tả kỹ thuật](docs/TECHNICAL_SPEC.md) mô tả dữ liệu, đầu ra và quy trình thực nghiệm.
