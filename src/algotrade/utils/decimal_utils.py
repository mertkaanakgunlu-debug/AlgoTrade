from decimal import ROUND_HALF_UP, Decimal
from typing import Any


def to_decimal(val: Any) -> Decimal:
    """Safely convert any value to Decimal."""
    if val is None:
        return Decimal("0")
    if isinstance(val, Decimal):
        return val
    if isinstance(val, float):
        # Convert float to string first to avoid precision issues
        return Decimal(str(val))
    try:
        return Decimal(val)
    except Exception as e:
        raise ValueError(f"Cannot convert {val} to Decimal: {e}") from e


def quantize_value(
    val: Decimal,
    step: Decimal,
    rounding: str = ROUND_HALF_UP,
) -> Decimal:
    """Quantize a Decimal value to the nearest step size."""
    if step <= Decimal("0"):
        raise ValueError("Step size must be greater than zero.")
    # Calculate nearest multiple of step
    remainder = val % step
    if remainder == Decimal("0"):
        return val

    # We can quantize using quantize() if the step is a power of 10
    # Otherwise, division and rounding is safer and more general
    num_steps = (val / step).to_integral_value(rounding=rounding)
    return num_steps * step
