# TIÊU CHUẨN KỸ THUẬT – NHÓM 14

## 1. Đề tài
Ứng dụng thuật toán Backtrack và Crow Search Algorithm cho bài toán TSP.

## 2. Quy định bắt buộc
- Tự cài đặt thuật toán Backtrack và CSA từ đầu.
- Không sử dụng thư viện giải thuật có sẵn.
- Phân tách hàm chức năng rõ ràng.
- Khai thác chuyên sâu hai thuật toán được giao.
- Mỗi thành viên phải hiểu và giải thích được mã nguồn.

## 3. Công nghệ
- Python 3.12
- Visual Studio Code
- GitHub
- Streamlit
- NumPy, Pandas, Matplotlib, Pytest

## 4. Tiêu chuẩn dữ liệu
- Thành phố được đánh số từ 0.
- Sử dụng ma trận khoảng cách Euclid.
- Bộ dữ liệu JSON, dữ liệu CSV nhập qua giao diện và mẫu demo có ít nhất 3 thành phố với tọa độ 2D hữu hạn, phân biệt. Các hàm xử lý ma trận và solver có thể hỗ trợ ca nhỏ hơn để kiểm thử.
- Cố định thành phố xuất phát là 0.
- Đi qua mỗi thành phố đúng một lần trước khi quay về điểm xuất phát.

## 5. Tiêu chuẩn đầu ra
Các bộ giải dùng chung kiểu `SolverResult` trong `utils/solver_result.py`.
Hàm `solve(distance_matrix, *, start=0, time_limit=None, ...)` nhận ma trận
khoảng cách vuông, hữu hạn, không âm, đối xứng và có đường chéo bằng 0.
Trong project, ma trận được tạo từ tọa độ Euclid 2D và điểm xuất phát là 0.
`time_limit` là số hữu hạn, không âm, tính bằng giây, với `None` là không giới hạn.

- `route` là chu trình dạng `[0, ..., 0]` với `n + 1` phần tử, mỗi thành phố xuất hiện đúng một lần trước cạnh quay về.
- `distance` là tổng chiều dài chu trình, gồm cạnh quay về thành phố 0.
- `runtime_ms` là thời gian chạy thuật toán tính bằng mili giây, không gồm thời gian nhập dữ liệu, tạo ma trận và vẽ.
- `status` là `completed` khi thuật toán dừng theo điều kiện thông thường hoặc `timeout` khi hết giờ. Khi hết giờ, trả về chu trình hợp lệ tốt nhất đã tìm được.
- `optimality_proven` chỉ là `True` khi bộ giải đã chứng minh tối ưu. CSA trả về `False`. Kết quả timeout có giá trị `False`.
- Đầu vào sai gây lỗi `ValueError` thay vì trả về một kết quả tìm kiếm.

###  Backtracking

- Tệp `algorithms/backtrack.py` cung cấp `solve(distance_matrix, *, start=0, time_limit=None) -> SolverResult`.
- Dùng `validate_solver_options` và `validate_distance_matrix` trong `utils/validation.py` để kiểm tra đầu vào.
- Có một chu trình hợp lệ trước khi bắt đầu duyệt. Khi hết giờ, trả về chu trình tốt nhất đã tìm thấy với `status="timeout"` và `optimality_proven=False`.
- Khi duyệt xong hoặc đã loại an toàn tất cả nhánh còn lại, trả về `status="completed"` và `optimality_proven=True`.
- Kiểm thử nghiệm tối ưu trên hình vuông cạnh 1 (chi phí 4), so sánh với vét cạn trên bộ nhỏ và kiểm tra kết quả khi `time_limit=0`.

## 6. Quy trình thực nghiệm
- Hai thuật toán sử dụng chung dữ liệu.
- Thực nghiệm trên cùng cấu hình máy.
- CSA chạy tối thiểu 10 seed cho mỗi bộ dữ liệu so sánh.
- Ghi nhận đầy đủ kết quả và timeout.
- Phân tích chất lượng nghiệm, hiệu năng và độ ổn định.

## 7. Quy trình GitHub
- Mỗi thành viên làm việc trên branch riêng.
- Không tự ý sửa code của thành viên khác.
- Kiểm thử trước khi tạo Pull Request.
- Review trước khi merge vào main.

## 8. Tiêu chí đánh giá
- Chương trình: 4 điểm.
- Báo cáo: 4 điểm.
- Trình bày và hỏi đáp: 2 điểm.
- Turnitin cấu hình mặc định dưới 30%.
- Đính kèm kết quả Turnitin cuối báo cáo.