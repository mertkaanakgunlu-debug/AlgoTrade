# Current Phase

## Phase 3: Market Data Collector

This phase covers setting up normalized live WebSocket market feeds, connection status updates, heartbeat verification, and drift checks.

## Completed Tasks
- **Phase 0 — Repository & Safety Foundation**: Directory skeletons, tool config, safety docs, yaml settings template.
- **Phase 1 — Core Types, Config & Logging**: Common enums, immutable events, clock, safe settings loader, structured logging with secret redaction, and `EventBus` class.
- **Phase 2 — Event Bus + Storage**: Storage engine implementation (NDJSON event writer, reader, replay, SQLite metadata tracking).
  - **Task 2.1 — Async Event Bus**: Fully implemented in [bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/bus.py) with typed channels, wildcard dispatching, subscription queues, and drop-oldest drop policy.
  - **Task 2.2 — NDJSON Event Writer**: Fully implemented in [writer.py](file:///c:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/writer.py) with buffering, partitioning, and thread pool writes.
  - **Task 2.3 — NDJSON Event Reader & Replay**: Fully implemented in [reader.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/reader.py) and [metadata.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/metadata.py) with SQLite tracking, event class dynamic mapping, and paced chronological event replaying.

## In-Progress Task
- None

## Next Exact Task
- **Task 3.1 — Binance Live WebSocket Client & Normalization**

## Acceptance Criteria for Task 3.1
1. **Live Feed**: Connect to Binance WebSocket API, parse and normalize live trades, tickers, klines, and depth streams to normalized events.
2. **Heartbeats & Drift Checks**: Detect stale connections (>5s since last heartbeat) or high clock drift, automatically triggers reconnect or system mode transition.
3. **Quality Gates**: Ruff, Pyright, and Pytest must run clean (0 warnings/errors) with robust test coverage.

## Things That Must NOT be Changed
- Do not bypass Risk Engine or OMS.
- Do not modify Pydantic settings loading behaviors or security guards in [loader.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/config/loader.py).
- Do not alter the immutable class definition of `BaseEvent` in [base.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/base.py) or `TradeEvent` in [market.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/market.py).
