# AlgoTrade System Architecture

## Overview

AlgoTrade is a low-latency event-driven algorithmic trading platform built on Python's async core. The system follows a strict pipeline where no signal or intent can bypass safety boundaries.

```
Market Data -> Strategy -> OrderIntent -> Risk Engine -> OMS -> Execution Adapter -> Exchange
                                                                    ↓
                                                            ExecutionReport
                                                                    ↓
                                                        OMS -> Portfolio -> Dashboard
```

## System Modules

### 1. Market Data Collector & Normalizer
- Connects to exchange stream (e.g. Binance Spot Testnet WebSocket).
- Standardizes diverse data formats into typed immutable Pydantic events.
- Tracks clock drift and event sequence ids.
- Restarts/re-snapshots on order book delta gaps.

### 2. Event Bus
- An in-process, typed async event broker with backpressure controls.
- Ensures messages are distributed to subscribers in order.

### 3. Strategy Engine
- Receives events and updates its internal state.
- Emits `OrderIntent` events.
- Strictly decoupled from execution details and cannot trade directly.

### 4. Risk Engine
- Evaluates `OrderIntent` against 13 static and dynamic rules.
- Fully independent of strategies.
- Emits `RiskDecision` (APPROVE, REJECT, MODIFY, HALT_STRATEGY, HALT_SYMBOL, KILL_SYSTEM).

### 5. Order Management System (OMS)
- Coordinates the order lifecycle through a strict 11-state transition machine.
- Enforces idempotency via client order ID checks.
- Blocks new trades if any order is in `UNKNOWN` state.

### 6. Execution Adapter
- Normalizes interaction with external APIs (paper engine, testnet REST/WebSocket).
- Enforces rate limiting.

### 7. Portfolio Engine & Accounting
- Tracks asset balances and position sizes in real-time.
- Tracks realized/unrealized PnL and maker/taker commissions.
