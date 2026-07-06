# Project State

## Project Goal
To design and build a safe, testable, modular event-driven algorithmic trading platform for crypto testnets first, with an architecture designed to support a future Rust execution engine migration.

## Non-Goals
- Design a real high-frequency trading (HFT) system (e.g., colocation, direct market access, binary protocols).
- Bypass risk controls or OMS safeguards.
- Assume live trading is enabled by default.
- Optimize performance/latency before latency metrics are instrumented and measured.

## Current Architecture
The system follows a strict forward-only pipeline:
```
Market Data → Event Bus → Strategy → OrderIntent → Risk Engine → OMS → Execution Adapter → Portfolio/PnL
```
- **Not real HFT**: No low-level binary protocols or colocation is targeted.
- **Live trading disabled**: Enforced by settings default, lock variables, and safety gates.
- **Testnet/Paper-first**: Binance testnet and virtual paper engine must be fully validated before any live capital.
- **Mandatory Risk & OMS**: No order can bypass the Risk Engine or OMS. Direct execution is physically decoupled.

## Completed Phases
- **Phase 0 — Repository & Safety Foundation**: Directory skeletons, tool config, safety docs, yaml settings template.
- **Phase 1 — Core Types, Config & Logging**: Common enums, immutable events, clock, safe settings loader, structured logging with secret redaction, and `EventBus` class.
- **Phase 2 — Event Bus + Storage**: Storage engine implementation (NDJSON event writer, reader, replay, SQLite metadata tracking).
- **Phase 3 — Market Data Collector**: Live WebSocket client normalization and health monitoring.

## Current Phase
- **Phase 4 — Portfolio / Accounting**: Position tracking, realized/unrealized PnL, asset balances, and trade matching.

## Current Implementation Status
- Basic skeleton, config, events, logging, clock, event bus, storage engine, and normalized live Binance market feed are fully implemented and verified.
- Tests (44 cases) are 100% green. Ruff and Pyright checks are 100% clean.

## Chosen Technology Decisions
- **Python 3.12**: Baseline Python interpreter running under the `uv` toolchain.
- **Pydantic v2**: For strong typing, validation, and serialization of all events.
- **structlog**: Structured JSON logging with custom key and value secret redactors.
- **asyncio**: Async core event loop.
- **FastAPI / Jinja2 / Vanilla JS**: Scheduled dashboard and control UI.

## Safety Rules
- `live_trading=false` by default; requires explicit setting and manual config unlock.
- Secrets/API keys are redacted in log files.
- `UNKNOWN` order states block all subsequent order intents.
- Stale market data (>5s) rejects order creation.

## Known Missing Modules (Planned / Not Implemented Yet)
- `portfolio/`: Position tracking, PnL accounting, balances.
- `risk/`: Priority-ordered 13-rule evaluator.
- `oms/`: Order lifecycle FSM, duplicate detector, reconciliation.
- `execution/`: Paper fill simulator, Binance testnet REST/WS adapter.
- `backtest/`: Candle/trade loop feed, spread/slippage fill model, backtest reporting.
- `monitoring/`: Latency tracker, histograms, queue monitoring.
- `apps/`: FastAPI dashboard, CLI emergency stop launcher.

## Current Next Milestone
Implement virtual portfolio manager and position tracker (`portfolio/` package) to support tracking open positions, realized/unrealized PnL, and base/quote asset balances.
