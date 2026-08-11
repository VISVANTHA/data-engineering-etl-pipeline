# -*- coding: utf-8 -*-
def process_order(order):
    total = 0
    for item in order:
        total += item["price"] * item["qty"]
    if total > 100:
        total *= 0.9
    return total
