# File Index

This index maps existing files and planned directories to prevent unnecessary folder scanning.

## Config & Initialization
- `pyproject.toml`: Project metadata, dependencies, and testing configurations.
- `ruff.toml`: Code formatter and linter rules.
- `pyrightconfig.json`: Configuration settings for static type checking.
- `.python-version`: Specifies Python 3.12 interpreter version.
- `.gitattributes`: Configures Git line endings (eol=lf) for standard formats.
- `.gitignore`: Ignore file for virtualenvs, caches, generated reports, databases, and logs.
- `configs/default.yaml`: Baseline yaml parameters containing default trading metrics.
- `configs/paper.yaml`: Configuration overrides for paper trading.
- `configs/testnet.yaml`: Configuration overrides for Binance Spot Testnet.
- `configs/live.example.yaml`: Environment example for live mode (never commit actual keys).

## Core Application Source (`src/algotrade/`)

### Core Events
- [base.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/base.py): Base class defining UUID, UTC timestamp, and immutability for all events.
- [market.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/market.py): Trade, ticker, kline, and order book level definitions.
- [signal.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/signal.py): Strategy signals and order intents.
- [risk.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/risk.py): Decisions returned by the Risk Engine.
- [order.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/order.py): Mutable order entity, execution reports, and partial fill events.
- [system.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/system.py): Websocket stream connection updates and system state.
- [bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/bus.py): asyncio.Queue-based multi-channel subscription event broker.

### Configuration Loader
- [settings.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/config/settings.py): AppSettings definitions powered by pydantic-settings.
- [loader.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/config/loader.py): Helper validating safety rules, loading yaml, and merging environments.

### Structured Logging
- [setup.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/logging/setup.py): structured structlog logger wrapper initialization.
- [redaction.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/logging/redaction.py): regex-free key and value logger redactor processor.

### Common Utilities
- [types.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/common/types.py): StrEnum enums for connection states, sides, modes, and statuses.
- [ids.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/common/ids.py): Client order ID and correlation ID uuid-based generators.
- [clock.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/common/clock.py): Injectable real and mock UTC clock interface.
- [errors.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/common/errors.py): Custom class exception definitions.
- [decimal_utils.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/utils/decimal_utils.py): Safe float-to-decimal converting and rounding functions.

### Planned Modules (Empty packages - planned / not implemented yet)
- `src/algotrade/market_data/`: planned / not implemented yet. WebSocket connection, normalization, heartbeat check.
- `src/algotrade/strategies/`: planned / not implemented yet. Signal generators and crossover models.
- `src/algotrade/risk/`: planned / not implemented yet. Static and dynamic risk rules evaluator.
- `src/algotrade/oms/`: planned / not implemented yet. Order lifecycle transition manager.
- `src/algotrade/execution/`: planned / not implemented yet. Adapters for paper and Binance testnet APIs.
- `src/algotrade/portfolio/`: planned / not implemented yet. Balances, positions, realized/unrealized PnL.
- `src/algotrade/storage/`: package containing persistent data adapters.
  - [writer.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/writer.py): persistent date-partitioned NDJSON writer for all events.
  - Reader & Replay: planned / not implemented yet.
- `src/algotrade/backtest/`: planned / not implemented yet. Historical event loop replay backtester.
- `src/algotrade/paper/`: planned / not implemented yet. Paper trading pipeline coordinator.
- `src/algotrade/monitoring/`: planned / not implemented yet. System performance and latency tracker.

## Scripts & CLI
- [health_check.py](file:///C:/Users/mertk/Desktop/AlgoTrade/scripts/health_check.py): Verifies configuration validity, directory structures, and logging formats.

## Testing Suite (`tests/`)
- `tests/conftest.py`: Empty setup fixture file.
- `tests/unit/test_clock.py`: Unit tests validating clock progression and setting.
- `tests/unit/test_config.py`: Unit tests validating config yaml loading, overriding, and safety checks.
- `tests/unit/test_decimal_utils.py`: Unit tests validating safe Decimal casting and quantization.
- `tests/unit/test_event_bus.py`: Unit tests validating async EventBus routing, wildcards, and drop behaviors.
- `tests/unit/test_events.py`: Unit tests validating Pydantic serialization roundtrip, types, and model immutability.
- `tests/unit/test_ids.py`: Unit tests validating order and correlation ID generation formats.
- `tests/unit/test_secret_redaction.py`: Unit tests validating sensitive string replacement and dictionary key mask logs.
- [test_storage.py](file:///C:/Users/mertk/Desktop/AlgoTrade/tests/unit/test_storage.py): Unit tests verifying NDJSONEventWriter file paths, buffering, draining, and error tolerance.
- `tests/integration/`: planned / not implemented yet.
- `tests/replay/`: planned / not implemented yet.
- `tests/e2e/`: planned / not implemented yet.

## Documentation (`docs/`)
- [architecture.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/architecture.md): High-level outline of modules and decoupling.
- [risk_model.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/risk_model.md): Description of the priority-ordered risk rules.
- [order_state_machine.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/order_state_machine.md): Order transition statuses and constraints.
- [backtest_caveats.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/backtest_caveats.md): Details list of optimism bias sources in backtesting.
- [live_transition_checklist.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/live_transition_checklist.md): Mandatory checkpoints to pass before running with real funds.
- [PROJECT_STATE.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/PROJECT_STATE.md): Compact summary of technology stack and implementation milestones.
- [SESSION_HANDOFF.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/SESSION_HANDOFF.md): Session state loader card containing current next task and validation status.
- [ARCHITECTURE_DECISIONS.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/ARCHITECTURE_DECISIONS.md): ADR documentation log.
- [CURRENT_PHASE.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/CURRENT_PHASE.md): Checklist of current tasks and next steps.
- [FILE_INDEX.md](file:///C:/Users/mertk/Desktop/AlgoTrade/docs/FILE_INDEX.md): This directory indexing map.
