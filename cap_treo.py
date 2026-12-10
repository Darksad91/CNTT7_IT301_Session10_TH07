"""Nghiệp vụ hàng chờ lên cáp treo Vinpearl có sức chứa giới hạn.

Khu chờ chứa tối đa capacity khách; khách đến trước lên cabin trước, mỗi cabin chở CABIN khách.
Hai cách cài cùng giao diện: QueueV1, QueueV2. Không dùng collections.deque.
"""
import timeit

CABIN = 6
FULL_MESSAGE = "Hàng chờ đã đầy"


class QueueV1:
    """Giải pháp 1. Hàng đợi có sức chứa capacity. enqueue khi đầy báo ValueError(FULL_MESSAGE); dequeue, peek khi rỗng
    báo IndexError("hàng đợi rỗng"); items() trả list từ đầu hàng tới cuối hàng (không làm đổi hàng đợi)."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._items = []  # Danh sách lưu các phần tử theo thứ tự từ đầu đến cuối hàng.

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self.is_full():
            raise ValueError(FULL_MESSAGE)
        self._items.append(value)

    def dequeue(self):
        """Lấy đầu hàng."""
        if not self._items:
            raise IndexError("hàng đợi rỗng")
        return self._items.pop(0)

    def peek(self):
        """Xem đầu hàng."""
        if not self._items:
            raise IndexError("hàng đợi rỗng")
        return self._items[0]

    def size(self):
        """Số phần tử."""
        return len(self._items)

    def is_full(self):
        """True nếu đã đủ capacity."""
        return len(self._items) == self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        return list(self._items)


class QueueV2:
    """Giải pháp 2: cùng giao diện, cùng kết quả, cách làm khác, mọi thao tác trừ items() là O(1): khu chờ 100.000 chỗ,
    200.000 lượt thêm và 200.000 lượt lấy trong 1 giây. Chỉ tạo list lưu trữ một lần trong __init__; sau đó không append,
    pop, insert, del, cắt lát trên list đó."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._buffer = [None] * capacity  # Vùng lưu trữ cố định cho hàng đợi vòng.
        self._head = 0                    # Chỉ số phần tử đầu hàng.
        self._tail = 0                    # Chỉ số vị trí trống kế tiếp ở cuối hàng.
        self._count = 0                   # Số phần tử hiện có trong hàng đợi.

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self._count == self.capacity:
            raise ValueError(FULL_MESSAGE)
        self._buffer[self._tail] = value
        self._tail = (self._tail + 1) % self.capacity
        self._count += 1

    def dequeue(self):
        """Lấy đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        value = self._buffer[self._head]
        self._buffer[self._head] = None
        self._head = (self._head + 1) % self.capacity
        self._count -= 1
        return value

    def peek(self):
        """Xem đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        return self._buffer[self._head]

    def size(self):
        """Số phần tử."""
        return self._count

    def is_full(self):
        """True nếu đã đủ capacity."""
        return self._count == self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        return [
            self._buffer[(self._head + offset) % self.capacity]
            for offset in range(self._count)
        ]


class Station:
    """Có sẵn. Ga cáp treo: hàng chờ queue và số vé đã cấp."""

    def __init__(self, queue):
        self.queue = queue
        self.issued = 0


def join(station, n_text):
    """n khách (1 đến 10) cùng xếp hàng, cấp vé "CT" + 4 chữ số. Sai báo ValueError("Số khách phải từ 1 đến 10");
    không đủ chỗ cho cả nhóm báo ValueError("Hàng chờ chỉ còn <r> chỗ") và không thêm ai. Trả về list vé."""
    cleaned_text = str(n_text).strip()
    if not cleaned_text.isascii() or not cleaned_text.isdigit():
        raise ValueError("Số khách phải từ 1 đến 10")
    group_size = int(cleaned_text)
    if not 1 <= group_size <= 10:
        raise ValueError("Số khách phải từ 1 đến 10")

    remaining_slots = station.queue.capacity - station.queue.size()
    if group_size > remaining_slots:
        raise ValueError(f"Hàng chờ chỉ còn {remaining_slots} chỗ")

    issued_tickets = []
    for _ in range(group_size):
        station.issued += 1
        ticket_code = f"CT{station.issued:04d}"
        station.queue.enqueue(ticket_code)
        issued_tickets.append(ticket_code)
    return issued_tickets


def board(station):
    """Một cabin rời ga: lấy tối đa CABIN khách đầu hàng, trả về list vé. Hàng trống báo ValueError("Không có khách đang chờ")."""
    current_size = station.queue.size()
    if current_size == 0:
        raise ValueError("Không có khách đang chờ")
    board_count = min(CABIN, current_size)
    return [station.queue.dequeue() for _ in range(board_count)]


def switch(station, cls):
    """Chuyển ga sang hàng chờ lớp cls (cùng capacity), giữ nguyên khách và thứ tự. Trả về hàng chờ mới."""
    new_queue = cls(station.queue.capacity)
    for ticket_code in station.queue.items():
        new_queue.enqueue(ticket_code)
    station.queue = new_queue
    return new_queue


def make_station(cls=QueueV1):
    """Có sẵn. Ga mẫu: sức chứa 12, đã có 8 khách."""
    station = Station(cls(12))
    join(station, "5")
    join(station, "3")
    return station


def workload(cls, n):
    """Có sẵn. Hàng chờ n chỗ: thêm đầy, lấy hết, làm hai vòng."""
    queue = cls(n)
    for _ in range(2):
        for k in range(n):
            queue.enqueue(k)
        while queue.size() > 0:
            queue.dequeue()


def benchmark(sizes):
    """Với từng n: đo (ms) workload trên QueueV1 và QueueV2. Trả về list bộ (n, ms 1, ms 2)."""
    results = []
    for n in sizes:
        time_v1_ms = timeit.timeit(lambda size=n: workload(QueueV1, size), number=1) * 1000
        time_v2_ms = timeit.timeit(lambda size=n: workload(QueueV2, size), number=1) * 1000
        results.append((n, time_v1_ms, time_v2_ms))
    return results
