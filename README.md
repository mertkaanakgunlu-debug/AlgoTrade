# AlgoTrade

Low-Latency Event-Driven Algorithmic Trading Platform.

## Core Principles

1. **Safety First**: Independent Risk Engine, strict Order Management System (OMS) state machine, default paper trading mode, and emergency stop kill-switch.
2. **Correctness Before Speed**: Use `Decimal` for all pricing and quantities, full deterministic event-replay, UTC timestamps, and clock drift monitoring.
3. **Modular and Extensible**: Decoupled market data streams, event-bus architecture, and interchangeable execution adapters (paper, testnet, live).
4. **Instrumented**: Latency measured at every hop to guide future optimization (e.g. migration to Rust execution engine).

## Tech Stack

- **Python 3.12+** (running under `uv`)
- **asyncio** event loop core
- **Pydantic v2** models for validation and events
- **FastAPI + Jinja2 + Vanilla JS** dashboard
- **structlog** for structured JSON logging
- **NDJSON / SQLite** storage layer
- **pytest** for testing

## Installation & Setup

1. Install `uv` if not already installed.
2. Clone the repository.
3. Sync the virtual environment:
   ```bash
   uv sync
   ```
4. Copy `.env.example` to `.env` and fill in credentials (for testnet only).

## Verification

To run tests and check code quality:
```bash
pytest
ruff check src/ tests/
pyright src/
```
