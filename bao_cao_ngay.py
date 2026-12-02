"""Báo cáo cuối ngày của sàn Shopee. Hàm daily_report là bản đang chạy; bạn viết daily_report_fast."""


def daily_report(orders):
    """Có sẵn: bản đang chạy. orders là list dict {"code", "buyer", "amount"}. Không sửa hàm này."""
    total = 0
    for o in orders:
        total += o["amount"]

    buyers = []
    for o in orders:
        if o["buyer"] not in buyers:
            buyers.append(o["buyer"])

    best_buyer, best_spent = None, -1
    for b in buyers:
        spent = 0
        for o in orders:
            if o["buyer"] == b:
                spent += o["amount"]
        if spent > best_spent:
            best_buyer, best_spent = b, spent

    big = []
    for o in orders:
        average = sum(x["amount"] for x in orders) / len(orders)
        if o["amount"] > 2 * average:
            big.append(o["code"])

    orders.sort(key=lambda o: o["amount"], reverse=True)
    return {"total": total, "buyers": len(buyers), "best_buyer": best_buyer,
            "big_orders": big, "largest": orders[0]["code"]}


def daily_report_fast(orders):
    """Bản bạn viết: cùng kết quả với daily_report, chạy 200.000 đơn trong 3 giây, không sửa orders (xem đề, mục 2)."""
    if not orders:
        return {
            "total": 0,
            "buyers": 0,
            "best_buyer": None,
            "big_orders": [],
            "largest": None,
        }

    # 1. Tính tổng doanh thu và tìm đơn giá trị cao nhất (giữ đơn đứng trước nếu bằng nhau)
    total = 0
    largest_code = orders[0]["code"]
    largest_amount = orders[0]["amount"]
    for o in orders:
        amount = o["amount"]
        total += amount
        if amount > largest_amount:
            largest_amount = amount
            largest_code = o["code"]

    # 2. Tìm các đơn lớn bất thường (> 2 * trung bình), giữ nguyên thứ tự trong orders
    n = len(orders)
    average = total / n
    threshold = 2 * average
    big_orders = [o["code"] for o in orders if o["amount"] > threshold]

    # 3. Gom các đơn theo từng khách bằng cách sắp xếp bản sao (buyer, index, amount)
    #    Không sửa list orders và không dùng set/dict/collections để gom khách.
    buyer_entries = [(o["buyer"], idx, o["amount"]) for idx, o in enumerate(orders)]
    buyer_entries.sort()

    num_buyers = 0
    best_buyer = None
    best_spent = -1
    best_first_idx = n

    i = 0
    while i < n:
        cur_buyer = buyer_entries[i][0]
        cur_first_idx = buyer_entries[i][1]
        cur_spent = 0
        while i < n and buyer_entries[i][0] == cur_buyer:
            cur_spent += buyer_entries[i][2]
            i += 1

        num_buyers += 1
        if cur_spent > best_spent or (
            cur_spent == best_spent and best_buyer is not None and cur_first_idx < best_first_idx
        ):
            best_buyer = cur_buyer
            best_spent = cur_spent
            best_first_idx = cur_first_idx

    return {
        "total": total,
        "buyers": num_buyers,
        "best_buyer": best_buyer,
        "big_orders": big_orders,
        "largest": largest_code,
    }


if __name__ == "__main__":
    def sample():
        return [
            {"code": "DH01", "buyer": "an", "amount": 300000},
            {"code": "DH02", "buyer": "binh", "amount": 1500000},
            {"code": "DH03", "buyer": "an", "amount": 200000},
            {"code": "DH04", "buyer": "chi", "amount": 250000},
            {"code": "DH05", "buyer": "binh", "amount": 100000},
            {"code": "DH06", "buyer": "dung", "amount": 1600000},
            {"code": "DH07", "buyer": "an", "amount": 150000},
        ]
    orders = sample()
    print("Bản đang chạy:", daily_report(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    orders = sample()
    print("Bản của bạn:  ", daily_report_fast(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    print("Ngày chưa có đơn:", daily_report_fast([]))
