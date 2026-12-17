# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Kiểm tra giao dịch | Tài khoản nhận; số tiền dạng chuỗi | Nếu bị chặn: `CHẶN: tài khoản <số> nằm trong danh sách cảnh báo`; nếu không: `Cho phép chuyển <tiền>đ tới <số>` | Tài khoản sai: `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`; tiền sai: `Lỗi: Số tiền phải là số nguyên từ 10000 trở lên` |
| 2. Thêm tài khoản cảnh báo | Tài khoản dạng chuỗi | `Đã thêm <số>. Danh sách có <n> tài khoản.` | Sai định dạng: lỗi tài khoản; trùng (kể cả viết khác kiểu): `Lỗi: Tài khoản đã có trong danh sách cảnh báo` |
| 3. Kiểm tra một lô | Các tài khoản cách nhau bằng dấu phẩy | `Chặn <b>/<t>: <danh sách số bị chặn>` theo đúng thứ tự nhập | Có phần tử rỗng hoặc sai định dạng: lỗi tài khoản |
| 4. Đo tra cứu | Không nhập dữ liệu; dùng `SIZES=(10000,20000,40000)` và 2.000 truy vấn | Bảng `n | list (ms) | set (ms)` | Không có lỗi dữ liệu; dữ liệu dựng ngoài phần tính giờ |
| 5. Thoát | Chọn `5` | `Đã đóng công cụ kiểm tra. Tạm biệt!` | Chọn ngoài 1-5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Tạo `index` bằng `build_index(make_blacklist())`; đây là set các tài khoản đã chuẩn hóa.
2. Vòng lặp in menu và đọc lựa chọn. Mỗi lựa chọn được xử lý riêng; lỗi dữ liệu được bắt tại `main()` và in thành `Lỗi: <thông báo>`.
3. Chức năng 1: chuẩn hóa tài khoản, ép số tiền sang `int`, kiểm tra `amount >= 10000`, rồi kiểm tra `account in index`.
4. Chức năng 2: chuẩn hóa tài khoản, kiểm tra trùng trong set, rồi thêm nếu chưa có.
5. Chức năng 3: tách chuỗi bằng dấu phẩy, chuẩn hóa từng phần, đếm phần tử và giữ các số bị chặn theo thứ tự nhập.
6. Chức năng 4: với từng `n`, dựng list/set và các truy vấn trước khi gọi `timeit`; chỉ đo vòng lặp `account in list` hoặc `account in set`.
7. Chọn 5 thì thoát vòng lặp; lựa chọn sai thì in thông báo và quay lại menu.

## 3. Số đo trên máy của bạn

| n | list (ms) | set (ms) | Tỉ lệ khi n gấp đôi |
|---|---|---|---|
| 10000 | 508.45 | 0.437 | - |
| 20000 | 1058.42 | 0.485 | list 2.08x; set 1.11x |
| 40000 | 2671.34 | 0.501 | list 2.52x; set 1.03x |

Số đo được chạy trên máy hiện tại với `bench((10000, 20000, 40000), queries=2000)`. Các truy vấn là số không có trong dữ liệu, nên `in` trên list phải duyệt gần hết danh sách. Set giữ thời gian gần như không đổi; tỉ lệ list có dao động do môi trường chạy, nhưng xu hướng tăng gần tuyến tính khi n gấp đôi.

## 4. Big-O của in trên list và set

| Cách tra | Trung bình | Xấu nhất | Tổng chi phí q truy vấn trên n phần tử |
|---|---|---|---|
| `in` trên list | O(n) | O(n) | O(qn) |
| `in` trên set | O(1) | O(n) | O(q) trung bình |

Kết luận về độ phức tạp: list phải duyệt từng phần tử cho truy vấn không có trong danh sách; set dùng băm nên tra gần như tức thì. Với `q=2.000`, việc đổi từ list sang set làm chi phí tra giảm từ O(2.000n) xuống O(2.000) theo kỳ vọng.

## 5. Kết luận gửi ban quản lý

Nên chuyển danh sách cảnh báo sang set. Với dữ liệu 40.000 số và 2.000 truy vấn, đo trên máy hiện tại: list mất khoảng 2.671 s, trong khi set chỉ mất khoảng 0.501 ms. Set không chỉ nhanh hơn rất nhiều mà còn giữ thời gian tra gần ổn định khi n tăng gấp đôi. Việc tạo set chỉ cần làm một lần khi khởi động; các lần tra sau dùng set, phù hợp với yêu cầu tra hàng triệu lần mỗi ngày.
