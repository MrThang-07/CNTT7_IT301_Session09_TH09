# Phân tích và thiết kế: báo cáo ca Petrolimex

Ký hiệu: n = số lần bơm trong nhật ký, k = số lần bơm từ ngưỡng trở lên (k ≤ n).

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem nhật ký bơm | Không nhập thêm | Mỗi lần bơm một dòng `B00001 \| RON95 \| 35.5 lít` | Không có lỗi dữ liệu (nhật ký rỗng thì không in dòng nào) |
| 2. Ghi lần bơm | Nhiên liệu (chuỗi, không phân biệt hoa thường, bỏ khoảng trắng); số lít (chuỗi, `12,5` hoặc `12.5`) | `Đã ghi B00007: RON95 42.7 lít.` | Nhiên liệu ngoài RON95/E5/DO: `Lỗi: Nhiên liệu phải là RON95, E5 hoặc DO`; số lít ngoài 0,1-200, quá 1 chữ số thập phân, chữ, rỗng, `12.`, `.5`: `Lỗi: Số lít phải từ 0.1 đến 200, tối đa 1 chữ số thập phân`; lỗi thì không cấp mã |
| 3. Báo cáo ca | Ngưỡng (chuỗi số lít, cùng quy tắc với số lít) | Dòng tổng `RON95: 85.5 lít \| E5: 25.7 lít \| DO: 240.0 lít`; `Lần bơm nhiều nhất: B00002` (bằng nhau lấy lần đầu); `Từ 50.0 lít trở lên: B00002, B00004, B00005` (tính cả lần bơm đúng bằng ngưỡng). Nhật ký rỗng in `không có` ở hai dòng sau | Ngưỡng sai (ví dụ `0`): `Lỗi: Số lít phải từ 0.1 đến 200, tối đa 1 chữ số thập phân` |
| 4. Đo bản cũ và bản mới | Không nhập; n = 500, 1.000, 2.000 | Bảng `n \| bản cũ (ms) \| bản mới (ms)` | Không có lỗi dữ liệu |
| 5. Thoát | Không nhập | `Đã chốt ca. Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Luồng chương trình:

```
log = make_log()
lặp mãi:
    in menu; đọc lựa chọn
    thử:
        "1": duyệt từ head, in từng lần bơm
        "2": đọc nhiên liệu, đọc số lít, record(...), in "Đã ghi ..."
        "3": ngưỡng = parse_liters(nhập); (tổng, lớn nhất, danh sách) = report_fast(log, ngưỡng); in 3 dòng
        "4": in tiêu đề; với mỗi (n, ms cũ, ms mới) của benchmark(SIZES) in một dòng
        "5": in lời chào, thoát
        khác: in thông báo menu sai
    bắt ValueError: in "Lỗi: <thông báo>"   (không dừng chương trình)
```

Hàm nghiệp vụ không dùng `input()`/`print()`.

## 2. Phân tích report_slow

| Dòng lệnh | Số node đi qua hoặc phần tử bị chép mỗi lần | Tổng theo n | Lý do |
|---|---|---|---|
| log.count() | n node, nhưng chỉ gọi 1 lần (`range(...)` tính một lần) | n | Duyệt hết danh sách để đếm; chi phí nhỏ so với phần còn lại |
| log.get(i) | i bước `next` (đi từ head đến chỉ số i) | 0 + 1 + ... + (n-1) = n(n-1)/2 | Danh sách liên kết đơn không truy cập trực tiếp theo chỉ số; mỗi lần phải đi lại từ đầu. Đây là nguyên nhân chính |
| totals = ... | Cắt hai đoạn tuple và nối: chép 3 phần tử (hằng số) | 3n | Tuple luôn 3 phần tử nên không phụ thuộc n; chỉ tốn thời gian tạo tuple mới mỗi vòng |
| over = over + [code] | Chép toàn bộ over hiện có (j phần tử khi đã có j mã) rồi thêm 1 | 0 + 1 + ... + (k-1) = k(k-1)/2 | `+` tạo list mới mỗi lần thay vì thêm vào list cũ. Nếu ngưỡng thấp (k ≈ n) thì cũng là bậc hai |

Big-O thời gian: **O(n²)** (từ `get`, cộng thêm O(k²) từ `over + [code]`, mà k ≤ n nên vẫn O(n²)).
Bộ nhớ phụ: tại một thời điểm chỉ giữ list `over` cũ và mới, nên **O(k) ⊆ O(n)**; nhưng tổng lượng bộ nhớ được cấp phát và bỏ đi liên tục là O(k²), làm bộ gom rác bận.

## 3. Thiết kế report_fast và số đo

Ý tưởng: duyệt danh sách **một lượt** bằng con trỏ `node` từ `head` đến hết, không dùng chỉ số, `get`, `count`:

```
node = head
trong khi node còn:
    (mã, nhiên liệu, dl) = node.value
    cộng dl vào tổng của nhiên liệu đó (vị trí theo FUELS)
    nếu dl > lớn nhất hiện có (nghiêm ngặt): ghi nhận mã này   -> bằng nhau giữ lần đầu
    nếu dl >= ngưỡng: over.append(mã)                           -> thêm tại chỗ, O(1)
    node = node.next
trả (tuple(tổng), lớn nhất, over)
```

Mỗi node đi qua đúng một lần, mỗi bước O(1): **O(n) thời gian**, bộ nhớ phụ ngoài kết quả **O(1)** (kết quả `over` có O(k) phần tử). Không sửa nhật ký, chỉ đọc. Kết quả khớp `report_slow` trên 200 nhật ký ngẫu nhiên; 200.000 lần bơm chạy dưới 1 giây.

Phiên bản Python, máy đo: Python 3.12.3, Linux x86_64 (1 nhân CPU, môi trường soạn bài), trung bình 5 lần mỗi ô rồi lấy trung bình 3 đợt, ngưỡng 1000 decilít. Khi nộp, bạn nên chạy lại chức năng 4 trên máy của mình và thay số.

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 1,5 | 0,04 |
| 1.000 | 7,3 | 0,08 |
| 2.000 | 30,9 | 0,17 |

Nhận xét: n gấp đôi thì bản cũ tăng khoảng 4 lần (1,5 → 7,3 → 30,9; hơi lệch vì nhiễu đo), đúng với O(n²); bản mới tăng khoảng 2 lần (0,04 → 0,08 → 0,17), đúng với O(n). Ở n = 2.000, bản mới nhanh hơn bản cũ khoảng 180 lần.

## Nghiên cứu mở rộng

Node thường lưu thuộc tính ở đâu: mỗi đối tượng của lớp thường có một từ điển riêng `__dict__`, tên thuộc tính (`value`, `next`) là khóa và giá trị là giá trị tương ứng. Tài liệu Python mô tả mặc định này tốn chỗ khi một lớp có rất ít thuộc tính mà tạo ra rất nhiều đối tượng, như hàng trăm nghìn node.

`__slots__` thay đổi gì, đánh đổi:

- Khai báo `__slots__ = ("value", "next")` làm Python dành sẵn chỗ cho đúng các thuộc tính này trong từng đối tượng (thông qua descriptor ở mức lớp) và không tạo `__dict__` và `__weakref__` cho từng đối tượng. Nhờ vậy tiết kiệm bộ nhớ, truy cập thuộc tính cũng nhanh và an toàn hơn đôi chút.
- Đánh đổi: không gán được thuộc tính mới ngoài danh sách (báo `AttributeError`); không tham chiếu yếu (weak reference) được trừ khi thêm `"__weakref__"`; lớp con vẫn có `__dict__` nếu không tự khai báo `__slots__`; không dùng được với một số thứ cần `__dict__` như `functools.cached_property`; không đặt giá trị mặc định bằng thuộc tính lớp trùng tên slot.
- Lưu ý: từ Python 3.11 trở đi Python đã tối ưu `__dict__` (giá trị thuộc tính được lưu gọn trong chính đối tượng cho đến khi có ai truy cập `__dict__`), nên chênh lệch bộ nhớ trên thực tế nhỏ hơn so với con số cộng `getsizeof` dưới đây. Một bình luận trên diễn đàn Python cũng nói tốc độ tăng nhờ `__slots__` ngày nay rất ít.

Kết quả nghien_cuu.py (Python 3.12.3, Linux x86_64):

| Đại lượng | Node thường | Node có `__slots__` |
|---|---|---|
| `sys.getsizeof` một node (node thường cộng cả `__dict__`) | 344 byte | 48 byte |
| Bộ nhớ đỉnh `tracemalloc` khi tạo 100.000 node | 11.995.680 byte (khoảng 120 byte mỗi node) | 8.792.744 byte (khoảng 88 byte mỗi node) |

Nhận xét: node thường tốn gấp khoảng 1,36 lần ở bộ nhớ đỉnh. Con số `getsizeof` (344 so với 48) lệch nhiều hơn vì phép đo đó cộng cả `__dict__` được tạo ra khi mình truy cập `node.__dict__`; còn `tracemalloc` đo bộ nhớ thật khi tạo 100.000 node và phần dùng chung (list giữ node, số nguyên `value`) chia đều cho cả hai loại.

Nguồn đã đọc:

1. Tài liệu Python, Data model, mục `object.__slots__`: https://docs.python.org/3/reference/datamodel.html#slots
2. Python Wiki, "UsingSlots": https://wiki.python.org/moin/UsingSlots
3. Diễn đàn Python, "Documentation on __slots__ is confusing" (nhận xét về tốc độ hiện nay): https://discuss.python.org/t/documentation-on-slots-is-confusing-is-it-a-class-or-object-variable/106279
