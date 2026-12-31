"""Đồng hồ logic Lamport và vector. Chỉ có phép toán, không có thread."""
N = 3                                       # số tiến trình P0, P1, P2


def happens_before(a, b):
    """a -> b khi mọi thành phần của a <= b và có ít nhất một thành phần nhỏ hơn hẳn."""
    return all(x <= y for x, y in zip(a, b)) and a != b


def concurrent(a, b):
    """a || b khi không bên nào xảy ra trước bên nào."""
    return a != b and not happens_before(a, b) and not happens_before(b, a)


class Clock:
    """Cặp đồng hồ của một tiến trình."""

    def __init__(self, pid):
        self.pid = pid
        self.lamport = 0
        self.vector = [0] * N

    def tick(self):
        """Sự kiện cục bộ và sự kiện gửi."""
        self.lamport += 1
        self.vector[self.pid] += 1

    def receive(self, lamport, vector):
        """Lấy max với đồng hồ trong thông điệp, rồi mới tính bản thân sự kiện nhận."""
        self.lamport = max(self.lamport, lamport) + 1
        self.vector = [max(mine, theirs) for mine, theirs in zip(self.vector, vector)]
        self.vector[self.pid] += 1

    def stamp(self):
        return self.lamport, list(self.vector)      # bản sao, để không ai sửa được đồng hồ từ ngoài
