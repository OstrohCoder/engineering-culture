"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

from typing import NamedTuple

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

MEDIUM_ORDER_TOTAL = 500
LARGE_ORDER_TOTAL = 1000


class CustomerDiscount(NamedTuple):
    large_order: float
    medium_order: float


CUSTOMER_DISCOUNTS = {
    "regular": CustomerDiscount(large_order=0.1, medium_order=0.05),
    "vip": CustomerDiscount(large_order=0.15, medium_order=0.1),
    "staff": CustomerDiscount(large_order=0.2, medium_order=0.15),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_AMOUNT_OFF = 50

# Вище цієї суми доставка дешевша: по країні безкоштовна, за кордон 100 замість 150.
CHEAPER_DELIVERY_TOTAL = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
INTERNATIONAL_DELIVERY_CHEAPER = 100


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        if item["quantity"] > 0:
            if item["price"] > 0:
                line = item["price"] * item["quantity"]
                if item["quantity"] >= BULK_QUANTITY:
                    line = line - line * BULK_DISCOUNT
                total = total + line

    discount = CUSTOMER_DISCOUNTS.get(customer_type)
    if discount is not None:
        if total > LARGE_ORDER_TOTAL:
            total = total - total * discount.large_order
        elif total > MEDIUM_ORDER_TOTAL:
            total = total - total * discount.medium_order

    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING":
        if total > SPRING_MIN_TOTAL:
            total = total - SPRING_AMOUNT_OFF

    if region == "local":
        delivery = 0
    elif region == "national":
        if total > CHEAPER_DELIVERY_TOTAL:
            delivery = 0
        else:
            delivery = NATIONAL_DELIVERY
    else:
        if total > CHEAPER_DELIVERY_TOTAL:
            delivery = INTERNATIONAL_DELIVERY_CHEAPER
        else:
            delivery = INTERNATIONAL_DELIVERY

    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
