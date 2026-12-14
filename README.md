# Ứng dụng TSP: Backtrack và Crow Search Algorithm

Ứng dụng giải bài toán người du lịch (TSP) bằng hai thuật toán: Backtrack và Crow Search Algorithm (CSA). Hai thuật toán nhận cùng dạng ma trận khoảng cách và giao diện tính lại độ dài chu trình để đối chiếu với kết quả của solver.

## Yêu cầu

- Python 3.10 trở lên
- `pip`

## Cài đặt trên Windows

Mở PowerShell tại thư mục dự án:

```powershell
cd "E:\Tri tue nhan tao\nhom8-"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Nếu PowerShell không nhận `python`, thử thay bằng `py`.

## Chạy giao diện

```powershell
python -m streamlit run ui/app.py
```

Streamlit sẽ in địa chỉ cục bộ; mở địa chỉ đó trong trình duyệt. Chọn dữ liệu mẫu hoặc nhập tọa độ CSV (mỗi dòng `x,y`), chọn Backtrack hoặc CSA, cấu hình giới hạn thời gian và tham số CSA nếu cần, rồi bấm **Chạy thuật toán**. Điểm xuất phát được cố định ở thành phố 0. Kết quả hiển thị chu trình khép kín, tổng độ dài, thời gian chạy, trạng thái và biểu đồ.

Backtrack tăng rất nhanh theo số thành phố; giao diện cảnh báo khi số điểm lớn và solver có giới hạn thời gian. CSA là thuật toán gần đúng nên không khẳng định đã tìm được tối ưu.

## So sánh hiệu năng

```powershell
python -m experiments.benchmark
```

Benchmark chạy Backtracking một lần và CSA với 10 seed cho mỗi bộ dữ liệu, với giới hạn 10 giây mỗi lượt. Kết quả lưu trong `results/benchmark_results.csv` và cấu hình trong `results/benchmark_metadata.json`.

## Kiểm thử

```powershell
python -m pytest
```

## Cấu trúc chính

- `algorithms/backtrack.py`: solver Backtrack.
- `algorithms/csa.py`: solver CSA.
- `ui/app.py`: giao diện Streamlit và kiểm tra kết quả solver.
- `utils/`: tính khoảng cách, kiểm tra dữ liệu và định dạng kết quả chung.
- `tests/`: kiểm thử solver, dữ liệu và tích hợp giao diện.
