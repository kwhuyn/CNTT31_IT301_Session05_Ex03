# Phân tích lỗi: hàng chờ đặt xe tại sân bay

## 1. Chạy tay kịch bản với mã hiện tại

| Thao tác | Nội dung hàng sau thao tác | Kết quả trả về |
|---|---|---|
| join YC01..YC04 | `['YC01', 'YC02', 'YC03', 'YC04']` | Không trả về (thêm 4 mã vào cuối hàng) |
| serve() lần 1 | `['YC01', 'YC02', 'YC03']` | `'YC04'` |
| serve() lần 2 | `['YC01', 'YC02']` | `'YC03'` |
| position("YC04") | `['YC01', 'YC02']` | Lỗi `ValueError: 'YC04' is not in list` (dừng chương trình) |

Thao tác làm sai thứ tự: Phương thức `serve()` đang gọi `self._items.pop()` không truyền tham số nên lấy và xóa phần tử ở cuối danh sách (LIFO - vào sau ra trước) thay vì phần tử ở đầu danh sách (FIFO - vào trước ra trước).

## 2. serve đúng; Big-O; hàng 300 và 200.000 người

 Mã sửa dùng `match...case`: kiểm tra `len(self._items)` bằng `0` thì trả về `None`, trường hợp còn lại gọi `self._items.pop(0)`.
 Độ phức tạp thời gian (Big-O): Thao tác `pop(0)` trên Python `list` có độ phức tạp O(n) vì sau khi xóa phần tử tại chỉ số `0`, toàn bộ n - 1 phần tử phía sau phải dịch chuyển sang trái 1 vị trí trong bộ nhớ.
 Với hàng 300 người: n = 300 rất nhỏ, máy tính dịch chuyển 299 tham chiếu mất chưa tới vài micro-giây nên hệ thống vẫn phản hồi tức thì, không gây giật lag.
 Với hàng 200.000 người: Mỗi lần phục vụ một khách phải dịch chuyển 199.999 phần tử. Nếu phục vụ liên tục toàn bộ hàng chờ, tổng chi phí lên tới O(n^2) (khoảng 20 tỷ phép dời phần tử), làm chậm đáng kể hệ thống và gây nghẽn màn hình quầy điều phối.

## 3. position: vì sao nhỏ hơn một; mã không có

 Vì sao nhỏ hơn thực tế 1 đơn vị: Chỉ số (index) của `list` trong Python bắt đầu đếm từ `0` (người đứng đầu hàng có index là `0`), trong khi số thứ tự hiển thị cho hành khách đếm từ `1`. Hàm cũ trả về trực tiếp `self._items.index(code)` mà chưa cộng thêm `1`.
 Khi mã không có trong hàng: Hàm `index(code)` của `list` không trả về giá trị đặc biệt mà ném ngoại lệ `ValueError`, làm sập chương trình ngay lập tức. Bản sửa kiểm tra `code in self._items` bằng `match...case`: nếu `True` thì trả về `self._items.index(code) + 1`, nếu `False` thì trả về `None`.

## 4. cancel

 Khi nào báo lỗi: Khi hành khách bấm hủy một mã không tồn tại hoặc mã đã được phục vụ trước đó, lệnh `self._items.remove(code)` không tìm thấy phần tử trong `list` nên ném ra lỗi `ValueError`.
 Cách sửa để trả `False`: Sử dụng `match code in self._items:`: nhánh `case True:` thực hiện `self._items.remove(code)` rồi trả về `True`; nhánh `case False:` trả về `False` mà không gọi `remove()`.

## 5. Số phần tử phải xét trong trường hợp xấu nhất

 Với `position(code)`: Trong trường hợp xấu nhất (mã cần tìm nằm ở cuối hàng hoặc không tồn tại trong hàng), toán tử `in` duyệt tối đa n phần tử, sau đó `index()` duyệt thêm tối đa n phần tử, tổng cộng xét 2n phần tử (độ phức tạp O(n)).
 Với `cancel(code)`: Trong trường hợp xấu nhất (mã nằm ở cuối hàng hoặc không tồn tại), toán tử `in` duyệt tối đa $n$ phần tử; nếu ở cuối hàng thì `remove()` duyệt thêm n phần tử để tìm (và không cần dồn phần tử phía sau), tổng cộng xét tối đa 2n phần tử (độ phức tạp O(n)).

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Hàng rỗng `[]`, gọi `serve()`, `position("YC01")`, `cancel("YC01")` | `serve()` trả `None`, `position` trả `None`, `cancel` trả `False` | `serve()` trả `None`, `position` trả `None`, `cancel` trả `False` (Đạt) |
| Hàng `['YC01', 'YC02']`, gọi `cancel("YC09")` (hủy mã không có) | Trả về `False`, hàng giữ nguyên `['YC01', 'YC02']` | Trả về `False`, hàng giữ nguyên `['YC01', 'YC02']` (Đạt) |
| Hàng `['YC01', 'YC02', 'YC03']`, kiểm tra mã đứng đầu `"YC01"` với `position("YC01")` và `serve()` | `position("YC01")` trả `1`, `serve()` trả `'YC01'` | `position("YC01")` trả `1`, `serve()` trả `'YC01'` (Đạt) |
| Hàng `['YC01', 'YC02', 'YC03']`, kiểm tra mã đứng cuối `"YC03"` với `position("YC03")` và `cancel("YC03")` | `position("YC03")` trả `3`, `cancel("YC03")` trả `True` | `position("YC03")` trả `3`, `cancel("YC03")` trả `True` (Đạt) |