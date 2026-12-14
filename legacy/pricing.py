"""Розрахунок вартості замовлення.

Підсумок складається з чотирьох кроків: сума позицій, знижка за типом клієнта,
промокод, доставка. Кожен крок це окрема функція нижче.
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


def _line_total(item):
    quantity, price = item["quantity"], item["price"]
    # Умова записана через not (... > 0), а не через <= 0: так NaN не потрапляє в підсумок.
    if not (quantity > 0 and price > 0):
        return 0
    line = price * quantity
    if quantity >= BULK_QUANTITY:
        line = line - line * BULK_DISCOUNT
    return line


def _items_subtotal(items):
    total = 0
    for item in items:
        total = total + _line_total(item)
    return total


def _apply_customer_discount(total, customer_type):
    discount = CUSTOMER_DISCOUNTS.get(customer_type)
    if discount is None:
        return total
    if total > LARGE_ORDER_TOTAL:
        return total - total * discount.large_order
    if total > MEDIUM_ORDER_TOTAL:
        return total - total * discount.medium_order
    return total


def _apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        return total - SPRING_AMOUNT_OFF
    return total


def _delivery_cost(total, region):
    cheaper = total > CHEAPER_DELIVERY_TOTAL
    if region == "local":
        return 0
    if region == "national":
        return 0 if cheaper else NATIONAL_DELIVERY
    # Будь-який інший регіон рахується як міжнародний.
    return INTERNATIONAL_DELIVERY_CHEAPER if cheaper else INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)
