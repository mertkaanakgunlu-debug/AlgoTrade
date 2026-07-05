import time
from uuid import uuid4


def generate_client_order_id(strategy_id: str) -> str:
    """
    Generate a unique, idempotent client order ID.
    Format: <strategy_id>_<timestamp_ms>_<random_hex>
    """
    clean_strategy = strategy_id.replace("_", "-").replace(" ", "-")
    timestamp_ms = int(time.time() * 1000)
    rand_part = uuid4().hex[:8]
    return f"{clean_strategy}_{timestamp_ms}_{rand_part}"


def generate_correlation_id() -> str:
    """Generate a unique correlation ID for tracking event flows."""
    return f"corr_{uuid4().hex}"
