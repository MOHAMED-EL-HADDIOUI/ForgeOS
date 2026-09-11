"""Regression suite for the demo target. Pre-fix: 2 failures (the 100% cases)."""

import pytest

from orders import calculate_total, create_order


def test_no_discount():
    assert calculate_total(100.0, 0) == 100.0


def test_partial_discount():
    assert calculate_total(200.0, 25) == 150.0


def test_full_discount_is_free():
    assert calculate_total(99.99, 100) == 0.0


def test_create_order_full_discount():
    order = create_order([{"price": 50.0, "qty": 2}], discount_pct=100)
    assert order["total"] == 0.0


def test_invalid_discount_rejected():
    with pytest.raises(ValueError):
        calculate_total(10.0, 101)
