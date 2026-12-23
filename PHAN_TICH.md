# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem suất chiếu | Cách xếp: `1` hoặc `2` (chuỗi) | Mỗi suất một dòng `mã \| giờ \| phim \| n ghế trống` (0 ghế: `Hết vé`), cuối là `(xếp xong sau k lượt)` | Chọn khác 1, 2: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| 2. Thêm suất | Mã, tên phim, giờ, số ghế (chuỗi) | `Đã thêm suất <mã>` | `Lỗi: Mã suất trống hoặc đã có: <mã>`; `Lỗi: Tên phim không được để trống`; `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`; `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3. Đặt vé | Mã suất, số vé (chuỗi) | `Đặt vé thành công. Còn k ghế` | `Lỗi: Không có suất <mã>`; `Lỗi: Số vé phải từ 1 đến 10`; `Lỗi: Suất <mã> chỉ còn k ghế` |
| 4. Thoát | Không | `Tạm biệt!` | Chọn ngoài 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Xử lý các bẫy:

| Bẫy | Input ví dụ | Output |
|---|---|---|
| Cùng khóa | S1 và S5 cùng 42 ghế | S1 đứng trước S5 |
| Dừng sớm | Lịch đã xếp / lệch một cặp kề nhau | 1 lượt / 2 lượt (lệch cặp kiểu khác có thể khác) |
| Giờ sai | `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ | Báo lỗi giờ chiếu, không thêm suất |
| Đặt quá số ghế | Suất hết vé; 0 hoặc 11 vé; mã không có | Báo lỗi tương ứng, số ghế giữ nguyên |
| Không sửa lịch gốc | Xem hai cách liên tiếp | Lịch gốc vẫn theo thứ tự nhập |

## 2. Luồng chương trình (cả menu phụ)

```text
shows = make_shows()
lặp mãi:
    in menu chính, đọc lựa chọn
    thử:
        nếu "1": in menu phụ, đọc cách xếp
                 nếu "1": xếp theo giờ và in
                 nếu "2": xếp theo ghế trống và in
                 ngược lại: báo lựa chọn menu phụ không hợp lệ
        nếu "2": đọc mã, tên phim, giờ, số ghế -> add_show
        nếu "3": đọc mã, số vé -> book
        nếu "4": in "Tạm biệt!", dừng
        ngược lại: báo lựa chọn không hợp lệ
    nếu ValueError: in "Lỗi: <thông báo>"
    nếu hết dữ liệu nhập hoặc Ctrl+C: in "Tạm biệt!", dừng
```

## 3. Hàm so sánh cho hai cách xếp

Hàm `comes_before(a, b, mode)` trả `True` khi suất `a` đứng trước suất `b`:

- Theo giờ (`"gio"`): `(giờ_a, mã_a) < (giờ_b, mã_b)`. Giờ luôn đủ dạng `HH:MM` nên so sánh chuỗi đúng thứ tự thời gian.
- Theo ghế trống (`"ghe"`): `(-ghế_a, mã_a) < (-ghế_b, mã_b)`. Đổi dấu để ghế nhiều đứng trước, mã vẫn tăng dần.

Mã được so sánh theo chuỗi, nên `S10` đứng trước `S2`.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

Giải thuật:

1. Chép list gốc thành `rows`; `passes = 0`.
2. Bắt đầu một lượt: `swapped = False`, tăng `passes`.
3. So sánh từng cặp kề nhau trong đoạn chưa xếp; nếu phần tử sau phải đứng trước thì đổi chỗ và đặt `swapped = True`.
4. Thu ngắn đoạn chưa xếp 1 phần tử.
5. Nếu `swapped` là `True` thì quay lại bước 2, ngược lại dừng.
6. Trả `(rows, passes)`. List rỗng trả `([], 0)`.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["rows = bản chép, passes = 0"]
    B --> C{"rows rỗng?"}
    C -- Đúng --> Z([Trả rows, passes])
    C -- Sai --> D["swapped = False, passes += 1, j = 0"]
    D --> E{"j < end?"}
    E -- Đúng --> F{"rows[j+1] đứng trước rows[j]?"}
    F -- Đúng --> G["Đổi chỗ, swapped = True"]
    F -- Sai --> H["j += 1"]
    G --> H
    H --> E
    E -- Sai --> I["end -= 1"]
    I --> J{"swapped?"}
    J -- Đúng --> D
    J -- Sai --> Z
```

Chạy tay xếp theo giờ. Ban đầu: `S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)`.

| Lượt | Các lần đổi chỗ | List sau lượt | Cờ `swapped` |
|---|---|---|---|
| 1 | S1↔S2, S1↔S3, S1↔S4 | S2, S3, S4, S1, S5 | True |
| 2 | S3↔S4 | S2, S4, S3, S1, S5 | True |
| 3 | không | S2, S4, S3, S1, S5 | False → dừng |

Lượt 3 không đổi chỗ vẫn phải chạy vì sau lượt 2 cờ còn là `True`: chương trình chưa biết list đã xếp xong. Chỉ khi đi hết một lượt mà không cặp nào sai thứ tự mới chắc chắn được.
