# Live Transition Gated Checklist

Transitioning to live capital is governed strictly by metrics and validation checks, not dates or schedules. Live trading cannot be unlocked unless every condition below is checked.

## 1. System Stability & Operational Metrics
- [ ] **Paper Trading Stability**: Run paper trading continuously for at least 2 weeks without a system crash.
- [ ] **Zero Critical Bugs**: No unresolved critical or high-severity errors in the logging registry.
- [ ] **Auto-Reconnect Success**: Verify network drops are handled correctly and reconnect within 5 seconds without manual restart.
- [ ] **Startup Reconciliation**: Reconnecting recovers the current state of any pending orders.

## 2. Risk Controls & Fail-safes
- [ ] **Risk Engine Coverage**: All 13 risk rules are active and verified.
- [ ] **Emergency Stop Execution**: The emergency stop CLI and UI cancel all open orders and halt trading within 1 second.
- [ ] **Rate Limiting Checks**: The token-bucket rate limiter successfully handles exchange API speed limits.
- [ ] **Data Staleness Detection**: System pauses and rejects orders if websocket updates lag by more than 5s.

## 3. Account Safety & Configuration
- [ ] **Withdrawal Disabled**: The live API key used MUST have withdrawals disabled in exchange settings.
- [ ] **Default Safe Mode**: `LIVE_TRADING=false` by default. Enabling requires manual environment unlock configuration.
- [ ] **Daily Loss Caps**: Realized/unrealized losses are capped and tested.
- [ ] **Low Initial Capital**: The maximum risk parameters for initial deployment must not exceed minimum trial capital.

## 4. State Machine Verification
- [ ] **No Deadlocks**: Order state transition test suite has 100% path coverage.
- [ ] **Idempotent Client IDs**: Duplicated requests are blocked and flagged.
- [ ] **Reconciliation Audit**: Discrepancies between local positions and exchange positions trigger automatic halts.
