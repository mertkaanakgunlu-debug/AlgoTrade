# Risk Model Specification

The Risk Engine is the primary line of defense. Every single `OrderIntent` must be evaluated against all rules in priority order.

## Priority Order of Rules

1. **Kill Switch**: If emergency stop/kill switch is activated, deny all orders and trigger `KILL_SYSTEM`.
2. **Daily Loss Limit**: Checks if daily realized/unrealized loss exceeds strategy limit. Action: `HALT_STRATEGY`.
3. **Total Position Notional**: Checks total exposure across all assets. Action: `REJECT`.
4. **Symbol Position Notional**: Checks exposure on specific asset. Action: `REJECT`.
5. **Strategy Position Notional**: Checks exposure by a single strategy. Action: `REJECT`.
6. **Order Notional**: Validates if single order is too large. Action: `REJECT` or `MODIFY` (size reduction).
7. **Open Orders Count**: Checks total active orders in OMS. Action: `REJECT`.
8. **Order Frequency (Rate Limit)**: Limits orders submitted per minute. Action: `REJECT`.
9. **Consecutive Losses**: Triggers if strategy has too many consecutive losing trades. Action: `HALT_STRATEGY`.
10. **Min Balance Check**: Halts if account equity falls below a safe minimum threshold. Action: `HALT_STRATEGY`.
11. **Market Data Staleness**: Rejects if the time delta since last update exceeds `max_data_staleness_ms` (default 5s). Action: `REJECT`.
12. **Exchange Errors**: Halts trading on a symbol if API error count exceeds safe limit. Action: `HALT_SYMBOL`.
13. **Leverage Limit**: Rejects leverage requests above allowed setting. Action: `REJECT`.

## Actions Matrix

- **APPROVE**: Order is forwarded to OMS.
- **REJECT**: Order is blocked, strategy is notified.
- **MODIFY**: Order size or price is adjusted to comply with limits.
- **HALT_STRATEGY**: Current strategy is paused.
- **HALT_SYMBOL**: Trading on symbol is paused.
- **KILL_SYSTEM**: Active orders canceled, all trading stopped.
