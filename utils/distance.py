
import math


MIN_DATASET_CITIES = 3


def euclidean_distance(point_a, point_b):
    """
    Tinh khoang cach Euclid giua hai diem 2D.   
    """
    dx = point_a[0] - point_b[0]
    dy = point_a[1] - point_b[1]

    distance = math.hypot(dx, dy)
    if not math.isfinite(distance):
        raise ValueError("Khoảng cách Euclid phải hữu hạn.")
    return distance


def validate_coordinates(coordinates):
    """Kiểm tra danh sách tọa độ Euclid 2D."""
    if not isinstance(coordinates, (list, tuple)):
        raise ValueError("Toa do phai la danh sach cac diem.")

    if not coordinates:
        raise ValueError("Cần ít nhất một điểm để tạo ma trận.")

    for i, point in enumerate(coordinates):

        if not isinstance(point, (list, tuple)):
            raise ValueError(f"Diem {i} khong hop le.")

        if len(point) != 2:
            raise ValueError(f"Diem {i} phai co 2 toa do x, y.")

        for value in point:

            if isinstance(value, bool):
                raise ValueError(f"Toa do diem {i} khong hop le.")

            if not isinstance(value, (int, float)):
                raise ValueError(f"Toa do diem {i} phai la so.")

            if not math.isfinite(value):
                raise ValueError(f"Toa do diem {i} phai la so huu han.")

def validate_dataset_coordinates(coordinates):
    """Áp dụng quy tắc chung cho dữ liệu nhập và bộ dữ liệu thực nghiệm."""
    validate_coordinates(coordinates)
    if len(coordinates) < MIN_DATASET_CITIES:
        raise ValueError(f"Cần ít nhất {MIN_DATASET_CITIES} thành phố.")
    if len({tuple(point) for point in coordinates}) != len(coordinates):
        raise ValueError("Có thành phố bị trùng tọa độ.")


def build_distance_matrix(coordinates):
    """Tạo ma trận khoảng cách Euclid đối xứng từ tọa độ 2D."""
    validate_coordinates(coordinates)
    n = len(coordinates)

    # Khoi tao ma tran n x n
    matrix = [[0.0] * n for _ in range(n)]

    # Tinh khoang cach giua cac cap diem
    for i in range(n):
        for j in range(i + 1, n):

            distance = euclidean_distance(
                coordinates[i],
                coordinates[j]
            )

            matrix[i][j] = distance
            matrix[j][i] = distance

    return matrix
