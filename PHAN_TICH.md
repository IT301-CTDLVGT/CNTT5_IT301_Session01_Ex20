# Phân tích và thiết kế: tối ưu báo cáo cuối ngày

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `daily_report` *(bản đang chạy, không sửa)* | `orders: list[dict]`, mỗi phần tử có dạng `{"code": str, "buyer": str, "amount": int \| float}` | `dict` gồm 5 khóa: `total` (`int \| float`), `buyers` (`int`), `best_buyer` (`str`), `big_orders` (`list[str]`), `largest` (`str`) | - **Bẫy 1 (2 khách chi bằng nhau):** chọn khách xuất hiện trước trong `orders`.<br>- **Bẫy 2 (2 đơn cao nhất bằng nhau):** chọn đơn đứng trước trong `orders` (do Timsort ổn định).<br>- **Bẫy 3 (không sửa `orders`):** **vi phạm** — gọi `orders.sort(...)` làm đảo thứ tự list gốc.<br>- **Bẫy 4 (`orders = []`):** **gây lỗi `IndexError`** ở `orders[0]["code"]`.<br>- **Bẫy 5 (200.000 đơn, 50.000 khách):** quá chậm ($O(n^2)$), chạy hàng chục phút đến nhiều giờ. |
| `daily_report_fast` *(bản tối ưu)* | `orders: list[dict]`, mỗi phần tử có dạng `{"code": str, "buyer": str, "amount": int \| float}` | `dict` gồm 5 khóa giống hệt `daily_report`: `{"total", "buyers", "best_buyer", "big_orders", "largest"}` | - **Bẫy 1 (2 khách chi bằng nhau):** chọn khách có chỉ số xuất hiện đầu tiên nhỏ hơn trong `orders` (ví dụ `binh` thắng `dung`).<br>- **Bẫy 2 (2 đơn cao nhất bằng nhau):** chọn đơn đứng trước trong `orders` (dùng phép so sánh chặt `>`).<br>- **Bẫy 3 (không sửa `orders`):** giữ nguyên 100% thứ tự và nội dung của `orders`.<br>- **Bẫy 4 (`orders = []`):** trả về `{'total': 0, 'buyers': 0, 'best_buyer': None, 'big_orders': [], 'largest': None}`.<br>- **Bẫy 5 (200.000 đơn, 50.000 khách):** không dùng `set`/`dict`/`collections` để gom khách; chạy trong ~0,38 giây (< 3 giây). |

## 2. Các phần của bản đang chạy

Gọi $n = \text{len}(\text{orders})$ là số đơn hàng và $k$ là số khách hàng khác nhau ($1 \le k \le n$).

| Phần | Số bước theo n, k | Big-O | Cách viết lại | Big-O sau khi viết lại |
|---|---|---|---|---|
| Tổng tiền | $n$ bước cộng dồn qua vòng `for o in orders` | $O(n)$ | Duyệt 1 vòng `for` qua `orders`, cộng dồn `total` đồng thời kết hợp tìm đơn cao nhất. | $O(n)$ |
| Đếm khách | Với mỗi đơn trong $n$ đơn, tìm tuyến tính `o["buyer"] not in buyers` trên danh sách dài tối đa $k$ phần tử → tối đa $n \cdot k$ phép so sánh (xấu nhất $k = n$ tốn $\frac{n(n-1)}{2}$ bước) | $O(n \cdot k)$ *(tối đa $O(n^2)$)* | Tạo danh sách bản sao `buyer_entries = [(o["buyer"], idx, o["amount"]) for idx, o in enumerate(orders)]`, sắp xếp bằng `buyer_entries.sort()` để các đơn cùng khách nằm liền nhau, rồi duyệt 1 lượt đếm số nhóm khách. | $O(n \log n)$ |
| Khách chi nhiều nhất | Vòng lặp ngoài chạy $k$ lần (theo `buyers`), vòng lặp trong duyệt toàn bộ $n$ đơn → chính xác $k \cdot n$ bước lặp | $O(n \cdot k)$ *(khi $k = \Theta(n)$ là $O(n^2)$)* | Kết hợp trong chính 1 lượt duyệt qua `buyer_entries` đã sắp xếp: cộng dồn `cur_spent` theo từng nhóm khách liên tiếp, giữ `cur_first_idx` của phần tử đầu nhóm để xử lý đồng hạng, rồi cập nhật `best_buyer`. | $O(n)$ *(tính gộp bước sắp xếp chung với Đếm khách là $O(n \log n)$)* |
| Đơn lớn | Vòng lặp ngoài chạy $n$ lần, mỗi lần lại gọi `sum(x["amount"] for x in orders)` duyệt lại toàn bộ $n$ đơn → chính xác $n \cdot n = n^2$ bước | $O(n^2)$ | Dùng lại `total` đã có, tính `average = total / n` và `threshold = 2 * average` đúng 1 lần ngoài vòng lặp, rồi duyệt 1 lượt qua `orders` lọc các mã đơn có `o["amount"] > threshold`. | $O(n)$ |
| Đơn cao nhất | Sắp xếp toàn bộ `orders` tại chỗ bằng Timsort (`orders.sort(...)`) tốn khoảng $c \cdot n \log_2 n$ phép so sánh (trung bình/xấu nhất), sau đó lấy `orders[0]["code"]` | $O(n \log n)$ | Duyệt 1 lượt tuyến tính qua `orders` (gộp cùng vòng tính tổng), lưu `largest_amount` và `largest_code`, chỉ cập nhật khi gặp `amount > largest_amount`; không sắp xếp và không sửa `orders`. | $O(n)$ |

**Phần làm báo cáo chạy cả đêm:**

Có **3 phần bậc hai** là nguyên nhân chính khiến bản đang chạy không thể hoàn thành kịp với $n = 200.000, k = 50.000$:

1. **Đơn lớn ($O(n^2)$ — nặng nhất):** tính lại tổng doanh thu `sum(...)` trên toàn bộ $n$ đơn ở **mọi** lần lặp, tạo ra $n^2 = 200.000^2 = 4 \times 10^{10}$ phép duyệt phần tử (kèm 40 tỷ lần gọi generator).
2. **Khách chi nhiều nhất ($O(n \cdot k)$):** vòng lặp lồng nhau duyệt đủ $k \cdot n = 50.000 \times 200.000 = 10^{10}$ bước.
3. **Đếm khách ($O(n \cdot k)$):** dùng toán tử `not in` trên `list` để kiểm tra trùng khách, phải quét tuyến tính tới $50.000$ phần tử cho mỗi đơn trong $200.000$ đơn (hàng tỷ phép so sánh chuỗi).

Nếu chỉ sửa phần Đơn lớn mà không tối ưu hai phần gom khách thì $10^{10}$ bước lặp vẫn khiến báo cáo chạy hàng giờ.

## 3. Đo bản đang chạy bằng timeit

Dữ liệu đo được tạo ngẫu nhiên (cố định `seed=42`) với tỉ lệ $k = n / 4$ khách hàng — tương ứng đúng tỉ lệ 200.000 đơn / 50.000 khách (4 đơn/khách) trong đề bài. Vì `daily_report` tự sửa thứ tự list `orders` tại chỗ, mỗi lần đo dùng `timeit.repeat(stmt="daily_report(data)", setup="data = list(base)", repeat=3, number=1)` và lấy thời gian nhỏ nhất trong 3 lần chạy.

| n | Thời gian (giây) | Tỉ lệ so với lần trước |
|---|---|---|
| 1.000 *(k = 250)* | 0,0615 | — |
| 2.000 *(k = 500)* | 0,2451 | 3,98× |
| 4.000 *(k = 1.000)* | 1,0084 | 4,11× |

**Kiểm chứng Big-O bằng tỉ lệ thời gian:**

- Khi $n$ tăng gấp $2$ lần ($1.000 \to 2.000 \to 4.000$, đồng thời $k = n/4$ tăng gấp $2$ lần), tỉ lệ thời gian đo được là **3,98×** và **4,11×**, rất sát với $2^2 = 4\times$.
- Kết quả thực nghiệm khẳng định độ phức tạp thời gian của `daily_report` là $O(n^2)$ (khi $k = \Theta(n)$).
- Ngoại suy sang $n = 200.000$ (gấp $50\times$ so với $n = 4.000$): thời gian chạy sẽ tăng khoảng $50^2 = 2.500$ lần, tức khoảng $2.500\text{ giây} \approx 42\text{ phút}$ trên máy đo (và có thể kéo dài nhiều giờ trên máy cấu hình thấp hơn hoặc khi số khách $k$ tiến gần $n$).
- Trong khi đó, đo `daily_report_fast` trên đúng 200.000 đơn / 50.000 khách (`seed=2`, giống `kiem_tra.py`) chỉ mất **0,3847 giây** — nhanh hơn yêu cầu 3 giây gần 8 lần.

**Phiên bản Python và máy đo:**

- Python: `Python 3.14.0 (64-bit, MSC v.1944, AMD64)`
- Hệ điều hành: `Windows 11 (10.0.26200)`
- Phần cứng: CPU `Intel64 Family 6 Model 158 Stepping 10` (12 luồng logic)

## 4. Giữ đúng bẫy 1 và bẫy 2

- **Bẫy 1 (Hai khách có tổng chi tiêu bằng nhau — chọn khách xuất hiện trước trong `orders`):**
  - Nếu chỉ sắp xếp theo tên khách (`buyer`), thứ tự chữ cái (ví dụ `"an"` đứng trước `"zoe"`) có thể ngược với thứ tự xuất hiện thật trong `orders`.
  - Để giữ nguyên thông tin vị trí gốc mà không dùng `dict`/`set`, ta xây dựng danh sách bản sao gồm các tuple `(o["buyer"], idx, o["amount"])`, trong đó `idx` là chỉ số của đơn trong `orders` (`0, 1, ..., n - 1`).
  - Khi gọi `buyer_entries.sort()`, Python so sánh tuple từ trái sang phải: các đơn có cùng `buyer` được gom liền nhau, và bên trong mỗi nhóm khách, các tuple được sắp xếp tăng dần theo `idx`. Vì vậy, phần tử đầu tiên của mỗi nhóm luôn mang `cur_first_idx = buyer_entries[i][1]` — chính là **vị trí xuất hiện đầu tiên** của khách đó trong `orders`.
  - Sau khi cộng dồn tổng chi tiêu `cur_spent` của từng khách, ta chỉ cập nhật `best_buyer` khi:
    - `cur_spent > best_spent`, **hoặc**
    - `cur_spent == best_spent` (với `best_buyer is not None`) **và** `cur_first_idx < best_first_idx`.
  - Nhờ điều kiện so sánh chỉ số xuất hiện đầu tiên này, khi hai khách chi bằng nhau (như `binh` xuất hiện tại vị trí 1 và `dung` xuất hiện tại vị trí 5 đều chi 1.600.000đ), khách xuất hiện trước luôn được chọn bất kể tên theo bảng chữ cái.

- **Bẫy 2 (Hai đơn cùng giá trị cao nhất — chọn đơn đứng trước trong `orders`):**
  - Bản đang chạy gọi `orders.sort(key=lambda o: o["amount"], reverse=True)`. Vì thuật toán Timsort của Python là thuật toán sắp xếp **ổn định (stable)**, các đơn cùng `amount` giữ nguyên thứ tự tương đối ban đầu nên `orders[0]` luôn là đơn đứng trước.
  - Ở bản mới, ta duyệt `orders` đúng theo chiều từ trái sang phải (`0` đến `n - 1`), khởi tạo `largest_code = orders[0]["code"]`, `largest_amount = orders[0]["amount"]`, và chỉ cập nhật khi `amount > largest_amount` (dấu lớn hơn **ngặt**, không dùng `>=`). Do đó nếu gặp đơn sau có cùng giá trị cao nhất, kết quả không bị ghi đè và luôn giữ đúng đơn xuất hiện sớm nhất.

## 5. Độ phức tạp cả báo cáo

| | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản đang chạy (`daily_report`) | $O(n^2 + n \cdot k) = O(n^2)$ *(vì $k \le n$)* | $O(n)$ *(gồm list `buyers` $O(k)$, list `big` tối đa $O(n)$, và bộ nhớ phụ của Timsort khi `orders.sort(...)` tối đa $O(n)$)* |
| Bản mới (`daily_report_fast`) | $O(n \log n)$ *(chi phối bởi bước sắp xếp `buyer_entries`; các bước còn lại đều là $O(n)$)* | $O(n)$ *(gồm danh sách `buyer_entries` $O(n)$, bộ nhớ phụ của Timsort $O(n)$, và danh sách `big_orders` tối đa $O(n)$)* |

## Nghiên cứu mở rộng

**cProfile: các cột và cách đọc:**

`cProfile` là bộ đo hiệu năng tích hợp sẵn (viết bằng C để giảm tối đa độ trễ đo so với `profile` thuần Python) dùng để thống kê số lần gọi và thời gian tiêu tốn của từng hàm trong chương trình. Khi chạy lệnh `python -m cProfile -s cumtime <tệp>`, tùy chọn `-s cumtime` sắp xếp bảng kết quả giảm dần theo thời gian tích lũy (`cumtime`). Bảng kết quả gồm 6 cột:

1. **`ncalls`**: Số lần hàm được gọi. Nếu hiển thị dạng `a/b` (ví dụ `4/1`), hàm có gọi đệ quy: `a` là tổng số lần gọi, còn `b` là số lần gọi gốc (primitive calls, không tính các lời gọi đệ quy bên trong).
2. **`tottime`**: Tổng thời gian CPU chạy **riêng bên trong thân hàm đó**, **không bao gồm** thời gian dành cho các hàm con mà nó gọi. Cột này giúp tìm ra hàm tự thân đang chạy chậm (ví dụ chứa vòng lặp nặng).
3. **`percall` (cột thứ nhất, đứng sau `tottime`)**: Bằng `tottime / ncalls` — thời gian trung bình tự thân cho mỗi lần gọi hàm.
4. **`cumtime`**: Tổng thời gian tích lũy từ lúc bước vào hàm cho đến khi thoát khỏi hàm, **bao gồm cả** thời gian chạy của mọi hàm con được gọi bên trong. Cột này hữu ích nhất để lần theo nhánh nghiệp vụ nào đang chiếm phần lớn tổng thời gian chương trình.
5. **`percall` (cột thứ hai, đứng sau `cumtime`)**: Bằng `cumtime / primitive_calls` — thời gian tích lũy trung bình cho mỗi lần gọi gốc.
6. **`filename:lineno(function)`**: Tên tệp mã nguồn, số dòng và tên hàm (hoặc biểu thức như `<genexpr>`, `<lambda>`, hay hàm tích hợp C như `{built-in method builtins.sum}`).

*Cách đọc nhanh:* Thường sắp theo `cumtime` trước để xác định hàm/luồng cấp cao tốn nhiều thời gian nhất, rồi nhìn xuống các hàm con có `tottime` và `ncalls` lớn để tìm đúng dòng mã gây nghẽn cổ chai.

**5 dòng đầu của bảng cProfile** (chạy `python -m cProfile -s cumtime nghien_cuu.py` với 3.000 đơn, 750 khách):

```plaintext
         9051510 function calls (9051486 primitive calls) in 2.354 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
      4/1    0.000    0.000    2.354    2.354 {built-in method builtins.exec}
        1    0.003    0.003    2.354    2.354 nghien_cuu.py:1(<module>)
        1    0.105    0.105    2.335    2.335 bao_cao_ngay.py:4(daily_report)
     3000    1.214    0.000    2.228    0.001 {built-in method builtins.sum}
  9003000    1.014    0.000    1.014    0.000 bao_cao_ngay.py:26(<genexpr>)
```

**Có khớp với phân tích ở mục 2 không:**

**Khớp với phân tích ở mục 2, đồng thời làm rõ thêm đặc điểm đo của `cProfile`:**

- Loại trừ hai khung khởi chạy chương trình ở trên cùng (`builtins.exec` và `nghien_cuu.py:1(<module>)`), **3 hàm/dòng tốn thời gian nhất** lần lượt là:
  1. `bao_cao_ngay.py:4(daily_report)` (`cumtime = 2,335s`, `tottime = 0,105s`): chiếm tới 99,2% thời gian cả kịch bản.
  2. `{built-in method builtins.sum}` (`ncalls = 3.000`, `tottime = 1,214s`, `cumtime = 2,228s`): được gọi 3.000 lần bên trong vòng lặp lọc đơn lớn ở dòng 26.
  3. `bao_cao_ngay.py:26(<genexpr>)` (`ncalls = 9.003.000`, `tottime = 1,014s`, `cumtime = 1,014s`): biểu thức sinh `x["amount"] for x in orders` bị gọi $3.000 \times (3.000 + 1) = 9.003.000$ lần (3.000 phần tử cộng 1 lần dừng `StopIteration` ở mỗi lượt).
- **Điểm khớp:** Phần **Đơn lớn** ở dòng 26 (độ phức tạp $O(n^2)$) đúng là nút cổ chai lớn nhất: riêng lời gọi `sum(...)` cùng `<genexpr>` chiếm $2,228 / 2,335 \approx 95,4\%$ tổng thời gian `daily_report` dưới `cProfile`. (Khi tự đo tách từng phần không bật `cProfile` với cùng 3.000 đơn, tổng thời gian thực là ~0,67s, trong đó phần Đơn lớn vẫn đứng đầu với ~0,47s ≈ 70%.)
- **Lưu ý quan trọng khi đọc bảng:** Hai phần bậc hai khác ở mục 2 là **Khách chi nhiều nhất** ($O(n \cdot k)$, dòng 16–22) và **Đếm khách** ($O(n \cdot k)$, dòng 11–13) không xuất hiện thành dòng riêng trong bảng `cProfile` vì chúng là các vòng lặp `for` viết trực tiếp trong thân hàm `daily_report` (không gọi hàm con nào khác); toàn bộ thời gian của chúng được gộp chung vào cột `tottime = 0,105s` của dòng `bao_cao_ngay.py:4(daily_report)` (trong đo thực tế không có `cProfile`, phần Khách chi nhiều nhất chiếm ~0,18s và Đếm khách chiếm ~0,016s). Đồng thời, vì `cProfile` phải ghi nhận mỗi lần gọi hàm nên hơn 9 triệu lời gọi `<genexpr>` chịu chi phí đo (profiler overhead) rất lớn, kéo tổng thời gian từ ~0,67s lên 2,354s. Do đó, kết hợp **phân tích Big-O** ở mục 2 với **đo thực tế bằng `cProfile`** giúp nhìn thấy trọn vẹn cả ba nút cổ chai cần tối ưu.

**Nguồn đã đọc:**

1. Python Software Foundation — *The Python Profilers (`cProfile` và `profile`, định nghĩa các cột thống kê `pstats`)*: https://docs.python.org/3/library/profile.html
2. Python Software Foundation — *Sorting Techniques / Sorting HOW TO (tính ổn định của thuật toán Timsort trong Python)*: https://docs.python.org/3/howto/sorting.html
3. Python Software Foundation — *`timeit` — Measure execution time of small code snippets*: https://docs.python.org/3/library/timeit.html
4. Tham khảo AI để giải thích chi tiết cách đọc cột `ncalls` dạng `a/b`, sự khác nhau giữa `tottime` và `cumtime`, và hiện tượng profiler overhead của `cProfile` với generator expression; sau đó tự viết [nghien_cuu.py](nghien_cuu.py), tự chạy kiểm chứng thực tế trên máy và viết lại bằng lời của mình.
