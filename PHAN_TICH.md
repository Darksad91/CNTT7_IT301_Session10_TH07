# Phân tích và thiết kế: cáp treo Vinpearl

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1` (`str`) | Danh sách vé (`CTxxxx, ...`) hoặc `(hàng chờ trống)`; dòng `Đang chờ <k>/<sức chứa> khách` (thêm ` (đầy)` nếu đầy) | Bẫy 1: hiển thị đúng thứ tự sau quay vòng (`b, c, d`) |
| 2. Khách xếp hàng | Chọn `2`, `Số khách` (`str` số nguyên `1..10`) | `Đã cấp vé CTxxxx.` (1 khách) hoặc `Đã cấp vé CTxxxx đến CTyyyy.` (nhiều khách) | Bẫy 2 (không đủ chỗ): `Lỗi: Hàng chờ chỉ còn <r> chỗ` (không thêm ai). Bẫy 5 (ngoài `1..10` hoặc không phải số): `Lỗi: Số khách phải từ 1 đến 10` |
| 3. Cabin rời ga | Chọn `3` (`str`) | `Cabin chở: CTxxxx, ...` (tối đa 6 khách đầu hàng) | Bẫy 5 (hàng trống): `Lỗi: Không có khách đang chờ` |
| 4. Chọn giải pháp | Chọn `4`, sau đó `1` hoặc `2` (`str`) | `Đang dùng giải pháp <1\|2>, giữ <k> khách.` | Bẫy 3: giữ nguyên toàn bộ vé và thứ tự. Bẫy 5 (nhập khác `1`, `2`): `Lựa chọn không hợp lệ.` |
| 5. Đo so sánh | Chọn `5` (`str`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho `n = 20000, 40000, 80000` | Bẫy 4: Giải pháp 2 xử lý 100.000 chỗ (2 vòng) trong < 1 giây |
| 6. Thoát / Menu sai | Chọn `6` hoặc chuỗi khác (`str`) | `Cáp treo dừng hoạt động. Tạm biệt!` | Bẫy 5 (menu chính sai): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Khởi tạo ga mẫu `station = make_station(QueueV1)` (sức chứa 12, có sẵn 8 khách `CT0001`..`CT0008`).
2. Lặp vô hạn:
   - In menu 6 chức năng (`show_menu()`).
   - Đọc lựa chọn từ người dùng:
     - `1`: in danh sách vé hiện có và trạng thái số khách.
     - `2`: đọc `Số khách`, gọi `join(station, n_text)`; nếu `ValueError` thì in `Lỗi: <thông báo>`.
     - `3`: gọi `board(station)`; nếu `ValueError` thì in `Lỗi: <thông báo>`.
     - `4`: in menu phụ, đọc `1` hoặc `2`, gọi `switch(station, QueueV1/QueueV2)`; sai thì báo `Lựa chọn không hợp lệ.`.
     - `5`: gọi `benchmark((20000, 40000, 80000))` và in bảng kết quả.
     - `6`: in lời tạm biệt và thoát vòng lặp.
     - Khác `1..6`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Hai giải pháp

### Giải pháp 1 (`QueueV1` — List động)

- **Ý tưởng**: Lưu các phần tử trong một `list` Python bình thường (`_items`). Thêm vào cuối dùng `append()`, lấy ở đầu dùng `pop(0)`.
- **Sơ đồ vùng lưu trữ sau từng thao tác (Bẫy 1, `capacity = 3`)**:
  - Ban đầu: `[]`
  - `enqueue('a')`: `['a']`
  - `enqueue('b')`: `['a', 'b']`
  - `enqueue('c')`: `['a', 'b', 'c']`
  - `dequeue()` -> `'a'`: `['b', 'c']` *(dời `b`, `c` sang trái 1 ô)*
  - `enqueue('d')`: `['b', 'c', 'd']`
- **Mã giả**:
  ```text
  enqueue(x): nếu size == capacity báo lỗi đầy; ngược lại thêm x vào cuối list
  dequeue():  nếu size == 0 báo lỗi rỗng; ngược lại xóa và trả về phần tử ở chỉ số 0
  ```
- **Số phần tử bị dời mỗi lần lấy (`dequeue`)**: Khi hàng có $k$ phần tử, `pop(0)` phải dời **$k - 1$** phần tử còn lại sang trái 1 vị trí $\implies O(n)$.

### Giải pháp 2 (`QueueV2` — Hàng đợi vòng / Circular Queue)

- **Ý tưởng**: Cấp phát một lần duy nhất mảng cố định `_buffer = [None] * capacity`. Dùng 3 biến nguyên `_head` (vị trí đầu), `_tail` (vị trí trống kế tiếp ở cuối) và `_count` (số phần tử hiện có). Khi chạm cuối mảng, chỉ số quay vòng về đầu bằng phép chia lấy dư `% capacity`.
- **Sơ đồ vùng lưu trữ sau từng thao tác (Bẫy 1, `capacity = 3`)**:
  - Ban đầu: `_buffer = [None, None, None]`, `head = 0, tail = 0, count = 0`
  - `enqueue('a')`: `['a', None, None]`, `head = 0, tail = 1, count = 1`
  - `enqueue('b')`: `['a', 'b', None]`, `head = 0, tail = 2, count = 2`
  - `enqueue('c')`: `['a', 'b', 'c']`, `head = 0, tail = 0, count = 3`
  - `dequeue()` -> `'a'`: `[None, 'b', 'c']`, `head = 1, tail = 0, count = 2`
  - `enqueue('d')`: `['d', 'b', 'c']`, `head = 1, tail = 1, count = 3` *(đọc từ `head`: `b, c, d`)*
- **Mã giả**:
  ```text
  enqueue(x): nếu count == capacity báo lỗi đầy
              buffer[tail] = x; tail = (tail + 1) % capacity; count += 1
  dequeue():  nếu count == 0 báo lỗi rỗng
              x = buffer[head]; buffer[head] = None; head = (head + 1) % capacity; count -= 1; trả về x
  ```
- **Số phần tử bị dời mỗi lần lấy (`dequeue`)**: **0** phần tử (chỉ cập nhật chỉ số `head`) $\implies O(1)$.

## 4. So sánh

| Tiêu chí | Giải pháp 1 (`QueueV1`) | Giải pháp 2 (`QueueV2`) |
|---|---|---|
| Tốc độ (`enqueue` / `dequeue`) | `enqueue` $O(1)$, `dequeue` $O(n)$ (chậm dần khi $n$ lớn) | Cả hai đều $O(1)$ (ổn định theo thời gian) |
| Bộ nhớ | $O(k)$ theo số khách hiện có ($k \le \text{capacity}$) | $O(\text{capacity})$ cố định ngay từ lúc khởi tạo |
| Độ dễ đọc | Rất dễ đọc, tận dụng sẵn `append`/`pop(0)` | Cần hiểu phép quay vòng `% capacity` và 3 biến trạng thái |
| Dễ bảo trì | Dễ sửa nhưng tiềm ẩn nghẽn hiệu năng khi mở rộng | Rõ ràng, tách biệt ranh giới sức chứa, dễ mở rộng |
| Phù hợp ngày lễ | Không phù hợp (độ trễ tăng bậc hai với lượng khách lớn) | Rất phù hợp (hàng chục nghìn khách vẫn phản hồi tức thì) |

Phiên bản Python, máy đo: Python 3.15.2, Windows 64-bit (Intel64).

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 20.000 | 81.8 | 28.7 |
| 40.000 | 339.7 | 60.8 |
| 80.000 | 1660.9 | 106.6 |

**Lựa chọn và lý do**: Chọn **Giải pháp 2 (`QueueV2`)**. Khi `n` tăng gấp đôi từ `40.000` lên `80.000`, Giải pháp 1 chậm đi gần 5 lần (~1,66 giây) do phải dời phần tử trong `pop(0)`, còn Giải pháp 2 chỉ tăng tuyến tính (~1,75 lần, 106,6 ms) vì mọi thao tác `enqueue`/`dequeue` đều đạt $O(1)$.
