from decimal import Decimal

import pytest

from algotrade.utils.decimal_utils import quantize_value, to_decimal


def test_to_decimal_valid():
    assert to_decimal(10) == Decimal("10")
    assert to_decimal("10.5") == Decimal("10.5")
    assert to_decimal(Decimal("10.5")) == Decimal("10.5")
    assert to_decimal(None) == Decimal("0")
    assert to_decimal(0.1) == Decimal("0.1")


def test_to_decimal_invalid():
    with pytest.raises(ValueError):
        to_decimal("not_a_number")


def test_quantize_value():
    val = Decimal("10.126")
    step = Decimal("0.01")
    assert quantize_value(val, step) == Decimal("10.13")

    val = Decimal("10.124")
    assert quantize_value(val, step) == Decimal("10.12")

    # Step size of 0.05
    val = Decimal("10.12")
    step = Decimal("0.05")
    assert quantize_value(val, step) == Decimal("10.10")

    val = Decimal("10.13")
    assert quantize_value(val, step) == Decimal("10.15")


def test_quantize_value_invalid_step():
    with pytest.raises(ValueError):
        quantize_value(Decimal("10.0"), Decimal("0"))
    with pytest.raises(ValueError):
        quantize_value(Decimal("10.0"), Decimal("-0.1"))
