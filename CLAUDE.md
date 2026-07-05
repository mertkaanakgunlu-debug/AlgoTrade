# CLAUDE.md — AlgoTrade Project Rules

This is a low-latency event-driven algorithmic trading platform.

## Build and Test Commands

Run the following commands to verify project health:
```bash
# Run all tests
pytest

# Lint and format check
ruff check src/ tests/

# Type check
pyright src/
```

## Safety Rules (Non-Negotiable)

- **LIVE_TRADING=false** must remain disabled by default. Live mode can only be enabled by configuration with an explicit manual unlock.
- **Never log API keys, secrets, tokens, or credentials.** Ensure structlog redaction processors are active.
- **Never bypass the Risk Engine.** Every single order path MUST go through `Strategy -> OrderIntent -> Risk Engine -> OMS -> Execution Adapter`. No shortcuts.
- **Unknown order state blocks trading.** If any order is in `UNKNOWN` status, OMS must block all new order submissions until reconciled.
- **Stale market data blocks trading.** If market data is older than `max_data_staleness_ms` (default 5s), the Risk Engine must reject all new order intents.
- **Emergency stop blocks all orders.** If the emergency stop is active, all order intents are rejected. The emergency stop must be triggerable from both API and CLI (`scripts/emergency_stop.py`).
- **Withdrawal-enabled API keys are strictly forbidden.**
- **Reconciliation on startup/reconnect.** The system must reconcile local order state with the exchange state on startup and after reconnection.

## Development Rules

- **Use Decimal** for all price, quantity, and financial calculations. Float arithmetic is strictly prohibited.
- **Use UTC timestamps** for all events, logs, and database entries.
- **Make small, test-driven changes.** Write unit tests before or alongside production code.
- **Enforce type hints.** Keep pyright type check green.
- **Update AlgoTakip.md** at the end of each phase.
