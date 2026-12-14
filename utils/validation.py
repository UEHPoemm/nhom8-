import math

def validate_distance_matrix(matrix):
    """
    Kiem tra ma tran khoang cach TSP.
    """

    if not isinstance(matrix, (list, tuple)):
        raise ValueError("Ma tran phai la list hoac tuple.")

    n = len(matrix)

    if n < 2:
        raise ValueError("Ma tran phai co it nhat 2 thanh pho.")

    for i in range(n):

        if not isinstance(matrix[i], (list, tuple)):
            raise ValueError("Moi hang cua ma tran phai la list hoac tuple.")

        if len(matrix[i]) != n:
            raise ValueError("Ma tran phai co kich thuoc vuong.")

        for j in range(n):

            value = matrix[i][j]

            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("Gia tri trong ma tran phai la so.")

            if value < 0:
                raise ValueError("Khoang cach khong duoc am.")

            if i == j and value != 0:
                raise ValueError("Duong cheo chinh phai bang 0.")

            if value != matrix[j][i]:
                raise ValueError("Ma tran khoang cach phai doi xung.")

    return True


def validate_tour(tour, number_of_cities):
    """
    Kiem tra chu trinh TSP.
    Chu trinh phai di qua moi thanh pho dung mot lan
    va quay ve thanh pho dau tien.
    """

    if not isinstance(tour, (list, tuple)):
        raise ValueError("Chu trinh phai la list hoac tuple.")

    if number_of_cities < 2:
        raise ValueError("Can it nhat 2 thanh pho.")

    if len(tour) != number_of_cities + 1:
        raise ValueError("Chu trinh phai co n+1 phan tu.")

    if tour[0] != tour[-1]:
        raise ValueError("Chu trinh phai quay ve diem dau.")

    visited = tour[:-1]

    for city in visited:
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


def validate_solver_options(start, time_limit):
    """Validate the starting city and time limit for a solver."""
    if isinstance(start, bool) or not isinstance(start, int) or start != 0:
        raise ValueError("Điểm xuất phát phải là thành phố 0.")

    if time_limit is not None and (
        isinstance(time_limit, bool)
        or not isinstance(time_limit, (int, float))
        or not math.isfinite(time_limit)
        or time_limit < 0
    ):
        raise ValueError("Giới hạn thời gian phải là số hữu hạn, không âm.")
