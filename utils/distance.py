
import math


def euclidean_distance(point_a, point_b):
    """
    Tinh khoang cach Euclid giua hai diem 2D.
    """

    dx = point_a[0] - point_b[0]
    dy = point_a[1] - point_b[1]

    return math.sqrt(dx ** 2 + dy ** 2)


def build_distance_matrix(coordinates):
    """
    Tao ma tran khoang cach Euclid tu danh sach toa do.

    coordinates: Danh sach cac diem (x, y)
    return: Ma tran khoang cach
    """

    if not isinstance(coordinates, (list, tuple)):
        raise ValueError("Toa do phai la danh sach cac diem.")

    if len(coordinates) < 2:
        raise ValueError("Can it nhat 2 diem de tao ma tran.")

    # Kiem tra tung toa do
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
