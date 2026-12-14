import sys


def validate_solver_options(start, time_limit):
    """Kiểm tra điểm xuất phát và giới hạn thời gian của API solve()."""
    if isinstance(start, bool) or not isinstance(start, int) or start != 0:
        raise ValueError("Điểm xuất phát phải là thành phố 0.")
    if time_limit is not None and (
        isinstance(time_limit, bool)
        or not isinstance(time_limit, (int, float))
        or not 0 <= time_limit <= sys.float_info.max
    ):
        raise ValueError("Giới hạn thời gian phải là số hữu hạn, không âm.")


def validate_distance_matrix(matrix):
    """Validate a finite, symmetric TSP distance matrix with a zero diagonal."""
    if not isinstance(matrix, (list, tuple)) or not matrix:
        raise ValueError("Ma trận phải là list hoặc tuple không rỗng.")

    n = len(matrix)
    if any(not isinstance(row, (list, tuple)) or len(row) != n for row in matrix):
        raise ValueError("Ma trận khoảng cách phải vuông n x n.")

    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Giá trị trong ma trận phải là số.")
            if not 0 <= value <= sys.float_info.max:
                raise ValueError("Khoảng cách phải hữu hạn và không âm.")
            if i == j and value != 0:
                raise ValueError("Đường chéo chính phải bằng 0.")
            if j < i and value != matrix[j][i]:
                raise ValueError("Ma trận khoảng cách phải đối xứng.")

    return True


def validate_tour(tour, number_of_cities, *, start=0):
    """
    Kiem tra chu trinh TSP.
    Chu trinh phai di qua moi thanh pho dung mot lan
    va quay ve thanh pho dau tien.
    """

    if not isinstance(tour, (list, tuple)):
        raise ValueError("Chu trinh phai la list hoac tuple.")

    if number_of_cities < 1:
        raise ValueError("Can it nhat 1 thanh pho.")

    if len(tour) != number_of_cities + 1:
        raise ValueError("Chu trinh phai co n+1 phan tu.")

    if tour[0] != start or tour[-1] != start:
        raise ValueError("Chu trinh phai quay ve diem dau.")

    visited = tour[:-1]

    for city in tour:
        if isinstance(city, bool) or not isinstance(city, int):
            raise ValueError("Ma thanh pho phai la so nguyen.")

    if len(set(visited)) != number_of_cities:
        raise ValueError("Chu trinh co thanh pho bi lap.")

    if set(visited) != set(range(number_of_cities)):
        raise ValueError("Chu trinh khong di qua day du thanh pho.")

    return True


def calculate_tour_cost(tour, distance_matrix):
    """
    Tinh tong chi phi cua chu trinh TSP.
    """

    validate_distance_matrix(distance_matrix)

    number_of_cities = len(distance_matrix)

    validate_tour(tour, number_of_cities)

    total_cost = 0

    for i in range(len(tour) - 1):
        current_city = tour[i]
        next_city = tour[i + 1]

        total_cost += distance_matrix[current_city][next_city]

    return total_cost
