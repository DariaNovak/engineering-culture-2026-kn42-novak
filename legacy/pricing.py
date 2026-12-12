"""Розрахунок вартості замовлення зі знижками та доставкою."""

BULK_QUANTITY = 10
BULK_RATE = 0.05
LOW_THRESHOLD = 500
HIGH_THRESHOLD = 1000
# Ставки для сум понад нижній і верхній пороги відповідно.
CUSTOMER_RATES = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}
WELCOME_RATE = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50
DELIVERY_THRESHOLD = 800
NATIONAL_FEE = 60
INTERNATIONAL_FEE = 150
REDUCED_INTERNATIONAL_FEE = 100


def _subtotal(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if quantity <= 0 or item["price"] <= 0:
            continue
        line = item["price"] * quantity
        if quantity >= BULK_QUANTITY:
            line -= line * BULK_RATE
        total += line
    return total


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_RATES.get(customer_type)
    if rates is None:
        return total
    low_rate, high_rate = rates
    if total > HIGH_THRESHOLD:
        return total - total * high_rate
    if total > LOW_THRESHOLD:
        return total - total * low_rate
    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        return total - total * WELCOME_RATE
    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        return total - SPRING_DISCOUNT
    return total


def _delivery_fee(total, region):
    if region == "local":
        return 0
    reduced = total > DELIVERY_THRESHOLD
    if region == "national":
        return 0 if reduced else NATIONAL_FEE
    return REDUCED_INTERNATIONAL_FEE if reduced else INTERNATIONAL_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    """Поріг доставки перевіряємо після всіх знижок, округлюємо лише результат."""
    total = _subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total += _delivery_fee(total, region)
    return round(max(total, 0), 2)
