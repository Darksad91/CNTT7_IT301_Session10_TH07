"""Chương trình menu dòng lệnh hàng chờ cáp treo Vinpearl. Chạy: python main.py"""
from cap_treo import QueueV1, QueueV2, make_station, join, board, switch, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINPEARL - CÁP TREO =====")
    print("1. Xem hàng chờ")
    print("2. Khách xếp hàng")
    print("3. Cabin rời ga")
    print("4. Chọn giải pháp hàng chờ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station(QueueV1)  # Khởi tạo ga mẫu mặc định dùng QueueV1.

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        if choice == "1":
            waiting_tickets = station.queue.items()
            if waiting_tickets:
                print(", ".join(waiting_tickets))
            else:
                print("(hàng chờ trống)")
            full_suffix = " (đầy)" if station.queue.is_full() else ""
            print(f"Đang chờ {station.queue.size()}/{station.queue.capacity} khách{full_suffix}")

        elif choice == "2":
            group_input = input("Số khách: ")
            try:
                issued_tickets = join(station, group_input)
                if len(issued_tickets) == 1:
                    print(f"Đã cấp vé {issued_tickets[0]}.")
                else:
                    print(f"Đã cấp vé {issued_tickets[0]} đến {issued_tickets[-1]}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            try:
                boarded_tickets = board(station)
                print(f"Cabin chở: {', '.join(boarded_tickets)}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            print("1. Giải pháp 1  2. Giải pháp 2")
            queue_choice = input("Chọn giải pháp: ").strip()
            if queue_choice == "1":
                switch(station, QueueV1)
                print(f"Đang dùng giải pháp 1, giữ {station.queue.size()} khách.")
            elif queue_choice == "2":
                switch(station, QueueV2)
                print(f"Đang dùng giải pháp 2, giữ {station.queue.size()} khách.")
            else:
                print("Lựa chọn không hợp lệ.")

        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n_size, ms_v1, ms_v2 in benchmark(SIZES):
                print(f"{n_size} | {ms_v1:.1f} | {ms_v2:.1f}")

        elif choice == "6":
            print("Cáp treo dừng hoạt động. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
