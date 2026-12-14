"""Chương trình menu dòng lệnh màn hình bếp Jollibee. Chạy: python main.py"""
from man_hinh_bep import SCREEN_SIZE, make_board, add_order, finish, bench_window

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== JOLLIBEE - MÀN HÌNH BẾP =====")
    print("1. Xem màn hình")
    print("2. Thêm đơn")
    print("3. Bếp làm xong đơn")
    print("4. Đo ba cách giữ N đơn gần nhất")
    print("5. Thoát")


def view_board(board):
    """In danh sách đơn đang hiện trên màn hình bếp."""
    for code, item in board.orders:
        print(f"{code} | {item}")
    print(f"Đang hiện {len(board.orders)}/{SCREEN_SIZE} đơn")


def handle_add(board):
    """Đọc tên món và thêm đơn mới vào màn hình bếp."""
    text = input("Món: ")
    try:
        order, dropped = add_order(board, text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã thêm {order[0]}: {order[1]}.")
    if dropped is not None:
        print(f"{dropped[0]} rời màn hình.")


def handle_finish(board):
    """Đọc mã đơn đã làm xong và bỏ khỏi màn hình."""
    text = input("Mã đơn: ")
    try:
        code, item = finish(board, text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã xong {code}: {item}.")


def handle_benchmark():
    """Chạy đo ba cách giữ N đơn gần nhất và in bảng kết quả."""
    rows = bench_window(SIZES)
    print("n | del items[0] (ms) | cắt lát (ms) | deque (ms)")
    for n, del_ms, slice_ms, deque_ms in rows:
        print(f"{n} | {del_ms:.1f} | {slice_ms:.1f} | {deque_ms:.1f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    board = make_board()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            view_board(board)
        elif choice == "2":
            handle_add(board)
        elif choice == "3":
            handle_finish(board)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Bếp đóng ca. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
