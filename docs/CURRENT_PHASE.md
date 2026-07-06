# Current Phase

## Phase 4: Portfolio / Accounting

This phase covers position tracking, realized and unrealized PnL calculation, asset balances, and trade matching for portfolio accounting.

## Completed Tasks
- **Phase 0 — Repository & Safety Foundation**: Directory skeletons, tool config, safety docs, yaml settings template.
- **Phase 1 — Core Types, Config & Logging**: Common enums, immutable events, clock, safe settings loader, structured logging with secret redaction, and `EventBus` class.
- **Phase 2 — Event Bus + Storage**: Storage engine implementation (NDJSON event writer, reader, replay, SQLite metadata tracking).
  - **Task 2.1 — Async Event Bus**: Fully implemented in [bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/bus.py) with typed channels, wildcard dispatching, subscription queues, and drop-oldest drop policy.
  - **Task 2.2 — NDJSON Event Writer**: Fully implemented in [writer.py](file:///c:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/writer.py) with buffering, partitioning, and thread pool writes.
  - **Task 2.3 — NDJSON Event Reader & Replay**: Fully implemented in [reader.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/reader.py) and [metadata.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/metadata.py) with SQLite tracking, event class dynamic mapping, and paced chronological event replaying.
- **Phase 3 — Market Data Collector**: Live WebSocket client normalization and health monitoring.
  - **Task 3.1 — Binance Live WebSocket Client & Normalization**: Fully implemented in [client.py](file:///c:/Users/mertk/Desktop/AlgoTrade/src/algotrade/market_data/client.py) with combined streams, automatic reconnection with backoff, heartbeat/data staleness monitor, clock drift detection, and safety halt triggers.

## In-Progress Task
- None

## Next Exact Task
- **Task 4.1 — Portfolio Manager & Position Tracker**

## Acceptance Criteria for Task 4.1
1. **Asset Balances**: Track virtual/real balances across currencies, updated by fills.
2. **Position Tracking**: Calculate open position size, average entry price, and realized/unrealized PnL using Decimal math.
3. **Quality Gates**: Pytest, Ruff, and Pyright checks must pass clean.

## Things That Must NOT be Changed
- Do not bypass Risk Engine or OMS.
- Do not modify Pydantic settings loading behaviors or security guards in [loader.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/config/loader.py).
- Do not alter the immutable class definition of `BaseEvent` in [base.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/base.py) or `TradeEvent` in [market.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/market.py).
