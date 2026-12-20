
# Giải bài toán TSP bằng Backtracking và Crow Search Algorithm

**Đồ án học phần Trí tuệ nhân tạo – UEH**  
**Nhóm 8 – Đề tài 14**  
**Giảng viên hướng dẫn: TS. Đặng Ngọc Hoàng Thành**

## 1. Giới thiệu

Dự án nghiên cứu và triển khai hai thuật toán giải bài toán người du lịch (Travelling Salesman Problem – TSP):

- **Backtracking:** Tìm kiếm chính xác kết hợp cắt nhánh.
- **Crow Search Algorithm (CSA):** Tối ưu hóa metaheuristic kết hợp Random Keys Encoding.

Chương trình được xây dựng bằng Python và Streamlit, hỗ trợ trực quan hóa lời giải và so sánh hiệu quả của hai thuật toán trên cùng bộ dữ liệu.

## 2. Chức năng chính

- Giải bài toán TSP bằng Backtracking và CSA.
- Sử dụng dữ liệu mẫu, sinh dữ liệu ngẫu nhiên, theo cụm hoặc nhập CSV.
- Tùy chỉnh các tham số của thuật toán.
- Trực quan hóa chu trình di chuyển.
- Hiển thị độ dài chu trình, thời gian thực thi và trạng thái lời giải.
- Chạy thực nghiệm, thống kê và xây dựng biểu đồ so sánh.

## 3. Công nghệ sử dụng

- Python 3.12
- Streamlit
- Matplotlib
- Pytest
- Git và GitHub

Danh sách thư viện: [requirements.txt](requirements.txt).

## 4. Cài đặt và khởi chạy

Các lệnh dưới đây sử dụng PowerShell trên Windows.

### Bước 1: Tải mã nguồn

```powershell
git clone https://github.com/UEHPoemm/nhom8-.git
cd nhom8-
```

### Bước 2: Tạo môi trường ảo

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Bước 3: Cài đặt thư viện

```powershell
python -m pip install -r requirements.txt
```

### Bước 4: Khởi chạy chương trình

```powershell
python main.py
```

Truy cập ứng dụng tại:

http://localhost:8501

## 5. Hướng dẫn sử dụng

1. Lựa chọn bộ dữ liệu đầu vào.
2. Lựa chọn Backtracking hoặc Crow Search Algorithm.
3. Thiết lập các tham số tương ứng.
4. Nhấn **Chạy thuật toán**.
5. Quan sát chu trình và các chỉ tiêu kết quả.

Để kiểm tra nhanh, sử dụng bộ dữ liệu hình vuông gồm 4 thành phố. Độ dài chu trình tối ưu là 4.

Để so sánh hai thuật toán, sử dụng cùng một bộ dữ liệu và giữ nguyên tọa độ các thành phố.

### Minh họa kết quả

![So sánh chu trình Backtracking và CSA](results/route_comparison.png)

## 6. Thực nghiệm

Thực nghiệm được tiến hành trên tám bộ dữ liệu có kích thước từ 4 đến 10 thành phố, thuộc hai dạng phân bố ngẫu nhiên và theo cụm.

### Chạy thực nghiệm

```powershell
python -m experiments.benchmark --mode benchmark
python -m experiments.benchmark --mode convergence
python -m experiments.benchmark --mode parameters
python -m experiments.benchmark --mode validation
```

### Tổng hợp kết quả và tạo biểu đồ

```powershell
python -m experiments.analyze_results
python -m experiments.plot_comparison
python -m experiments.plot_convergence --input results/benchmark_convergence_results.csv --output results/convergence.png
python -m experiments.analyze_parameters
python -m experiments.analyze_gap
```

Kết quả được lưu trong thư mục [results/](results/).

Lưu ý: Các lệnh thực nghiệm có thể ghi đè kết quả đã lưu. Sử dụng tùy chọn `--output-dir` khi cần lưu kết quả vào thư mục riêng.

### Kết quả thực nghiệm chính

- Backtracking xác định được nghiệm tối ưu trên 8/8 bộ dữ liệu.
- CSA đạt nghiệm tối ưu trong 63/80 lượt chạy (78,75%).

Kết quả chi tiết:

- [Bảng tổng hợp](results/summary_results.csv)
- [Thời gian thực thi](results/runtime_comparison.png)
- [Tỷ lệ đạt tối ưu](results/optimal_rate.png)
- [Quá trình hội tụ](results/convergence.png)
- [Ảnh hưởng của tham số](results/parameter_effects.png)

## 7. Kiểm thử

Chạy toàn bộ bộ kiểm thử:

```powershell
python -m pytest -q
```

Các kiểm thử bao gồm tính đúng đắn của thuật toán, xử lý dữ liệu, tính hợp lệ của chu trình và tích hợp giao diện.

## 8. Cấu trúc mã nguồn

```text
nhom8-/
├── algorithms/
│   ├── backtrack.py
│   └── csa.py
├── data/
├── docs/
├── experiments/
├── results/
├── tests/
├── ui/
│   └── app.py
├── utils/
├── main.py
├── pytest.ini
├── requirements.txt
└── README.md
```

| Thành phần | Chức năng |
|---|---|
| algorithms/ | Cài đặt Backtracking và CSA |
| data/ | Dữ liệu TSP |
| docs/ | Tài liệu kỹ thuật |
| experiments/ | Chạy và phân tích thực nghiệm |
| results/ | Số liệu và biểu đồ kết quả |
| tests/ | Kiểm thử chương trình |
| ui/ | Giao diện Streamlit |
| utils/ | Các hàm xử lý và kiểm tra dữ liệu |
| main.py | Khởi chạy ứng dụng |

## 9. Thành viên thực hiện

| STT | Họ và tên | Nhiệm vụ chính |
|---|---|---|
| 1 | Đinh Duy Thống | Quản lý dự án, mô hình hóa TSP và báo cáo |
| 2 | Nguyễn Ngọc Mỹ Duyên | Chuẩn hóa dữ liệu và chạy thực nghiệm |
| 3 | Nguyễn Quang Linh | Cài đặt CSA và chuẩn bị thuyết trình |
| 4 | Trần Duy | Phát triển giao diện và tích hợp hệ thống |
| 5 | Phan Nhựt Đăng Khoa | Cài đặt Backtracking và phân tích kết quả |

---

Đồ án học phần Trí tuệ nhân tạo  
Đại học Kinh tế Thành phố Hồ Chí Minh (UEH)
