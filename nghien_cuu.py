"""Kịch bản nghiên cứu hiệu năng hàm daily_report bằng cProfile với 3.000 đơn.

Cách chạy:
    python -m cProfile -s cumtime nghien_cuu.py
"""
import random
from bao_cao_ngay import daily_report

rng = random.Random(42)
SO_DON = 3000
SO_KHACH = 750  # Giữ tỉ lệ 4 đơn/khách như bài toán 200.000 đơn / 50.000 khách

orders = [
    {
        "code": f"DH{i}",
        "buyer": f"k{rng.randint(1, SO_KHACH)}",
        "amount": rng.randint(1, 2000) * 1000,
    }
    for i in range(SO_DON)
]

daily_report(orders)
