"""Перевіряємо публічний розрахунок без залежності від допоміжних функцій."""

import pytest

from legacy.pricing import calculate_order_total


def test_empty_order_has_zero_local_total():
    assert calculate_order_total([], "regular", None, "local") == 0


@pytest.mark.parametrize("price, quantity", [(20, 0), (20, -2), (-10, 2), (0, 10)])
def test_invalid_line_does_not_reduce_valid_total(price, quantity):
    items = [{"price": price, "quantity": quantity}, {"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100


def test_nine_units_have_no_bulk_discount():
    items = [{"price": 20, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 180


def test_bulk_discount_starts_at_ten_and_precedes_customer_discount():
    # 520 − 26 = 494, отже поріг 500 вже не перевищено.
    items = [{"price": 52, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 494


def test_bulk_discount_applies_to_each_line_separately():
    items = [{"price": 10, "quantity": 6}, {"price": 20, "quantity": 4}]
    assert calculate_order_total(items, "regular", None, "local") == 140


@pytest.mark.parametrize(
    "customer, price, expected",
    [
        ("regular", 500, 500),
        ("regular", 501, 475.95),
        ("regular", 1000, 950),
        ("regular", 1001, 900.90),
        ("vip", 500, 500),
        ("vip", 501, 450.90),
        ("vip", 1000, 900),
        ("vip", 1001, 850.85),
        ("staff", 500, 500),
        ("staff", 501, 425.85),
        ("staff", 1000, 850),
        ("staff", 1001, 800.80),
        ("guest", 1200, 1200),
    ],
)
def test_customer_discount_thresholds(customer, price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, customer, None, "local") == expected


@pytest.mark.parametrize(
    "code, price, expected",
    [("SPRING", 300, 300), ("SPRING", 301, 251), ("WELCOME", 200, 190), ("OTHER", 200, 200)],
)
def test_promo_code_rules(code, price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, "regular", code, "local") == expected


def test_spring_discount_follows_customer_discount():
    items = [{"price": 600, "quantity": 1}]
    assert calculate_order_total(items, "vip", "SPRING", "local") == 490


@pytest.mark.parametrize(
    "region, price, expected",
    [
        ("national", 799, 859),
        ("national", 800, 860),
        ("national", 801, 801),
        ("international", 799, 949),
        ("international", 800, 950),
        ("international", 801, 901),
    ],
)
def test_delivery_threshold_is_strict(region, price, expected):
    items = [{"price": price, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, region) == expected


def test_welcome_can_restore_national_delivery_fee():
    # 840 × 0,95 = 798, тому доставка коштує 60.
    items = [{"price": 840, "quantity": 1}]
    assert calculate_order_total(items, "guest", "WELCOME", "national") == 858


def test_round_only_after_adding_lines():
    items = [{"price": 1.234, "quantity": 1}, {"price": 2.234, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 3.47
