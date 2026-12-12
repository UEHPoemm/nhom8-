import math


def validate_solver_options(start, time_limit):
    """Kiểm tra điểm xuất phát và giới hạn thời gian của API solve()."""
    if isinstance(start, bool) or not isinstance(start, int) or start != 0:
        raise ValueError("Điểm xuất phát phải là thành phố 0.")
    if time_limit is not None and (
        isinstance(time_limit, bool)
        or not isinstance(time_limit, (int, float))
        or time_limit < 0
        or (isinstance(time_limit, float) and not math.isfinite(time_limit))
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
            if value < 0 or (isinstance(value, float) and not math.isfinite(value)):
                raise ValueError("Khoảng cách phải hữu hạn và không âm.")
            if i == j and value != 0:
                raise ValueError("Đường chéo chính phải bằng 0.")
            if j < i and value != matrix[j][i]:
                raise ValueError("Ma trận khoảng cách phải đối xứng.")

    return True


def validate_tour(tour, number_of_cities, *, start=0):
    """Validate a closed tour that visits every city once and starts at start."""
    if not isinstance(tour, (list, tuple)):
        raise ValueError("Chu trình phải là list hoặc tuple.")
    if number_of_cities < 1:
        raise ValueError("Cần ít nhất một thành phố.")
    if len(tour) != number_of_cities + 1:
        raise ValueError("Chu trình phải có n+1 phần tử.")
    if any(isinstance(city, bool) or not isinstance(city, int) for city in tour):
        raise ValueError("Mã thành phố phải là số nguyên.")
    if tour[0] != start or tour[-1] != start:
        raise ValueError(f"Chu trình phải xuất phát và quay về thành phố {start}.")
    if set(tour[:-1]) != set(range(number_of_cities)):
        raise ValueError("Chu trình phải đi qua mỗi thành phố đúng một lần.")

    return True


def calculate_tour_cost(tour, distance_matrix):
    """Validate both inputs and sum the edges of the closed tour."""
    validate_distance_matrix(distance_matrix)
    validate_tour(tour, len(distance_matrix))
    return sum(distance_matrix[a][b] for a, b in zip(tour, tour[1:]))
