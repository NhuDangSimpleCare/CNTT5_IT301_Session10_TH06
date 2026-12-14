# Phân tích và thiết kế: màn hình bếp Jollibee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem màn hình | Không nhập thêm (`board`: `Board`) | Liệt kê từng đơn theo thứ tự từ cũ đến mới dạng `JBxxx \| <tên món>`, dòng cuối `Đang hiện <k>/6 đơn`. | Khi màn hình trống (`k = 0`) hoặc chưa đủ 6 đơn: vẫn hiển thị bình thường, dòng cuối `Đang hiện 0/6 đơn` (hoặc `<k>/6 đơn`). |
| 2. Thêm đơn | `text`: `str` (tên món sau khi bỏ khoảng trắng hai đầu có độ dài 1–40 ký tự) | In `Đã thêm <mã>: <tên món>.` với mã `JB` + 3 chữ số tăng dần theo `board.issued`. | - **Bẫy 1 (đủ 6 đơn):** đơn cũ nhất tự rời màn hình, in thêm dòng `<mã cũ> rời màn hình.`.<br>- **Bẫy 2 (sau khi làm xong 1 đơn rồi thêm):** màn hình còn chỗ (`len < 6`), không đẩy đơn nào ra và không in dòng `rời màn hình`.<br>- **Bẫy 4 (tên món trống, toàn khoảng trắng, hoặc dài > 40 ký tự):** không tăng `issued`, không sửa `orders`, in `Lỗi: Tên món phải có từ 1 đến 40 ký tự`. |
| 3. Bếp làm xong đơn | `text`: `str` (mã đơn; bỏ khoảng trắng hai đầu và viết hoa, ví dụ `" jb004 "` -> `"JB004"`) | Bỏ đơn khỏi màn hình và in `Đã xong <mã>: <tên món>.`. | - **Bẫy 4 (mã không có trên màn hình, đã làm xong trước đó, hoặc đã rời màn hình):** in `Lỗi: Đơn <mã> không có trên màn hình` (không làm dừng chương trình). |
| 4. Đo ba cách giữ N đơn gần nhất | Không nhập thêm (`SIZES = (1000, 2000, 4000)`, `m = 20.000`) | Bảng `n \| del items[0] (ms) \| cắt lát (ms) \| deque (ms)` cho 3 kích thước `N`. | - **Bẫy 3 (`m < N`):** cả 3 hàm `keep_last_*` giữ đủ toàn bộ `m` phần tử theo đúng thứ tự thêm vào. |
| 5. Thoát & chọn sai | `choice`: `str` (`"1"`–`"5"`) | Chọn `5`: in `Bếp đóng ca. Tạm biệt!` và thoát vòng lặp. | - **Bẫy 4 (chọn ngoài `"1"`–`"5"` hoặc chữ/rỗng):** in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu. |

## 2. Luồng chương trình

```text
Khởi tạo board = make_board()   # 5 đơn mẫu JB001..JB005 trong deque(maxlen=6)
Lặp vô hạn:
    Hiển thị menu (show_menu)
    Đọc choice = input("Chọn chức năng (1-5): ").strip()
    Nếu choice == "1":
        Duyệt từng (code, item) trong board.orders -> in "<code > | <item>"
        In "Đang hiện <len(board.orders)>/6 đơn"
    Nếu choice == "2":
        Đọc text = input("Món: ")
        Gọi order, dropped = add_order(board, text)
        Nếu hợp lệ:
            In "Đã thêm <order[0]>: <order[1]>."
            Nếu dropped khác None -> in "<dropped[0]> rời màn hình."
        Nếu ValueError -> in "Lỗi: <thông báo>"
    Nếu choice == "3":
        Đọc text = input("Mã đơn: ")
        Gọi code, item = finish(board, text)
        Nếu hợp lệ -> in "Đã xong <code>: <item>."
        Nếu ValueError -> in "Lỗi: <thông báo>"
    Nếu choice == "4":
        Gọi rows = bench_window((1000, 2000, 4000))
        In tiêu đề và từng dòng "n | del_ms | slice_ms | deque_ms"
    Nếu choice == "5":
        In "Bếp đóng ca. Tạm biệt!" -> thoát vòng lặp
    Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Ba cách giữ N phần tử gần nhất

| Cách | Mỗi lần thêm (Big-O theo N) | m lần thêm | Giải thích |
|---|---|---|---|
| `del items[0]` | $O(N)$ | $O(m \cdot N)$ | Khi đủ $N$ phần tử, `del items[0]` phải dịch chuyển toàn bộ $N - 1$ phần tử còn lại sang trái 1 vị trí trong mảng động của `list`. |
| cắt lát (`items[-n:]`) | $O(N)$ | $O(m \cdot N)$ | Sau mỗi lần `append`, phép cắt lát cấp phát một `list` mới và sao chép tối đa $N$ tham chiếu (kể cả khi `len(items) <= N`), tạo nhiều cấp phát/thu hồi bộ nhớ nên hằng số lớn hơn `del items[0]`. |
| `deque(maxlen=N)` | $O(1)$ | $O(m)$ | `collections.deque` cài đặt bằng danh sách liên kết hai chiều các khối cố định; khi đầy, `append` tự động đẩy bỏ phần tử đầu và ghi phần tử mới ở cuối trong thời gian $O(1)$ không phụ thuộc $N$. |

Phiên bản Python, máy đo: Python 3.14.6, Windows 64-bit (AMD64), đo với `m = 20.000` phần tử (trung bình 3 lần chạy bằng `timeit`).

| N | del items[0] (ms) | cắt lát (ms) | deque (ms) |
|---|---|---|---|
| 1.000 | 5.47 | 31.38 | 0.39 |
| 2.000 | 10.24 | 74.15 | 0.41 |
| 4.000 | 16.82 | 113.26 | 0.45 |

- **Hệ số tăng khi `N` gấp đôi:**
  - `del items[0]`: `5.47 -> 10.24` (**x1,87 lần**), `10.24 -> 16.82` (**x1,64 lần**) — tăng gần tuyến tính theo $N$ (nhỏ hơn 2 một chút vì số bước đã đầy là $m - N$ giảm nhẹ khi $N$ tăng trong khi $m = 20.000$ cố định).
  - `cắt lát`: `31.38 -> 74.15` (**x2,36 lần**), `74.15 -> 113.26` (**x1,53 lần**) — chậm nhất do vừa phải sao chép $O(N)$ phần tử vừa phải cấp phát `list` mới ở mọi bước; tại $N = 4.000$ chậm hơn `deque` khoảng **250 lần**.
  - `deque(maxlen=N)`: `0.39 -> 0.41` (**x1,05 lần**), `0.41 -> 0.45` (**x1,10 lần**) — gần như **không đổi (~1 lần)** dù $N$ tăng gấp 4 lần, đúng với lý thuyết $O(1)$ mỗi lần thêm và $O(m)$ tổng cộng.

## 4. `finish` và kết luận

- **Vì sao `finish` dùng `remove` trên `deque` vẫn chấp nhận được với màn hình 6 đơn:**
  - Tìm kiếm tuyến tính và `deque.remove(order)` đều có độ phức tạp $O(N)$ theo số đơn đang hiện trên màn hình.
  - Tuy nhiên, màn hình bếp Jollibee bị giới hạn cứng bởi `SCREEN_SIZE = 6`, tức $N \le 6$ là một hằng số rất nhỏ ($O(6) = O(1)$). Mỗi lần bếp bấm xong đơn chỉ duyệt tối đa 6 phần tử và dịch chuyển tối đa vài tham chiếu, mất chưa tới vài micro-giây nên hoàn toàn tức thời và mã nguồn gọn gàng, dễ bảo trì.
- **Nếu $N = 100.000$ thì sao:**
  - Lúc đó `finish` (duyệt tuyến tính + `deque.remove`) sẽ trở thành $O(N)$ thực sự: mỗi lần xóa một đơn ở giữa phải duyệt tới 100.000 phần tử và dịch phần còn lại, rất chậm nếu thao tác xóa diễn ra thường xuyên.
  - Khi cần vừa giữ $N$ phần tử gần nhất vừa xóa theo mã trong $O(1)$, nên chuyển sang `dict` (Python 3.7+ giữ nguyên thứ tự chèn) hoặc `OrderedDict`: xóa theo mã bằng `del d[code]` mất $O(1)$ trung bình, và xóa phần tử cũ nhất khi đủ $N$ bằng `popitem(last=False)` cũng $O(1)$.
- **Kết luận cho Jollibee:**
  - **Với màn hình bếp (6 đơn):** dùng `deque(maxlen=6)` kết hợp `finish` duyệt trực tiếp là lựa chọn tối ưu vì gọn, tự động đẩy đơn cũ nhất và tốc độ tức thời.
  - **Với hệ thống báo cáo giữ $N$ sự kiện gần nhất ($N$ hàng nghìn):** bắt buộc chuyển từ `list` (`del items[0]` hoặc cắt lát) sang `deque(maxlen=N)` vì giảm độ phức tạp từ $O(m \cdot N)$ xuống $O(m)$, nhanh hơn hàng chục đến hàng trăm lần và không chậm đi khi $N$ tăng lớn.
