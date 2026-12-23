"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def is_number(text):
    """True nếu text chỉ gồm các chữ số 0-9."""
    return text.isascii() and text.isdigit()


def comes_before(first, second, mode):
    """True nếu suất first phải đứng trước suất second theo cách xếp mode."""
    if mode == "gio":
        # Giờ dạng HH:MM đủ 2 chữ số nên so sánh chuỗi là đúng thứ tự thời gian
        return (first[2], first[0]) < (second[2], second[0])
    # Ghế giảm dần (đổi dấu), cùng số ghế thì mã tăng dần
    return (-first[3], first[0]) < (-second[3], second[0])


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    time_text = text.strip()
    error = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"
    # Đúng 5 ký tự: 2 chữ số giờ, dấu ':', 2 chữ số phút
    if len(time_text) != 5 or time_text[2] != ":":
        raise ValueError(error)
    hour_text, minute_text = time_text[:2], time_text[3:]
    if not (is_number(hour_text) and is_number(minute_text)):
        raise ValueError(error)
    if not (8 <= int(hour_text) <= 23 and int(minute_text) <= 59):
        raise ValueError(error)
    return time_text


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    wanted = code.strip().upper()
    for show in shows:
        if show[0].upper() == wanted:
            return show
    raise ValueError(f"Không có suất {wanted}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    new_code = code.strip().upper()
    # Mã không được trống và không được trùng
    if not new_code or any(show[0].upper() == new_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {new_code}")
    film_name = film.strip()
    if not film_name:
        raise ValueError("Tên phim không được để trống")
    start_time = check_time(time_text)
    seats = seats_text.strip()
    if not is_number(seats) or int(seats) > 200:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    # Chỉ thêm khi mọi dữ liệu đều hợp lệ
    shows.append([new_code, film_name, start_time, int(seats)])
    return new_code


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    rows = shows[:]  # bản chép, không sửa lịch gốc
    passes = 0
    swapped = True   # cờ: lượt trước có đổi chỗ hay không
    end = len(rows) - 1
    while rows and swapped:
        swapped = False
        passes += 1
        for j in range(end):
            if comes_before(rows[j + 1], rows[j], mode):
                rows[j], rows[j + 1] = rows[j + 1], rows[j]
                swapped = True
        end -= 1     # phần tử cuối đã đúng chỗ
    return rows, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    qty = qty_text.strip()
    if not is_number(qty) or not 1 <= int(qty) <= 10:
        raise ValueError("Số vé phải từ 1 đến 10")
    if int(qty) > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")
    show[3] -= int(qty)
    return show[3]
