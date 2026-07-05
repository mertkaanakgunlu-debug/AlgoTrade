# Current Phase

## Phase 2: Event Bus + Storage

This phase covers setting up the core messaging backbone and the persistence layer to record and replay trading events.

## Completed Tasks
- **Task 2.1 — Async Event Bus**: Fully implemented in [bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/bus.py) with typed channels, wildcard dispatching, subscription queues, and drop-oldest drop policy on queue full.
- Wrote full unit test coverage under [test_event_bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/tests/unit/test_event_bus.py).

- **Task 2.2 — NDJSON Event Writer**: Fully implemented in [writer.py](file:///c:/Users/mertk/Desktop/AlgoTrade/src/algotrade/storage/writer.py) with buffered writing, date-partitioned file structure, background thread writes via `asyncio.to_thread`, queue draining on shutdown, and resilience to file system failures.
- Wrote full unit test coverage under [test_storage.py](file:///c:/Users/mertk/Desktop/AlgoTrade/tests/unit/test_storage.py).

## In-Progress Task
- None

## Next Exact Task
- **Task 2.3 — NDJSON Event Reader & Replay**

## Acceptance Criteria for Task 2.3
1. **Replay Ability**: Events must be read back from the partitioned NDJSON files and dispatched back to the event bus in original order and chronological spacing (or fast-forward mode).
2. **SQLite Metadata**: Track partition files and date ranges in SQLite for rapid metadata discovery and schema versioning checks.
3. **Quality Gates**: Ruff, Pyright, and Pytest must run clean (0 warnings/errors) with robust test coverage.

## Relevant Files for the Next Task
- [settings.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/config/settings.py) (needs to define storage paths)
- `src/algotrade/storage/writer.py` (Implementation target)
- `tests/unit/test_storage.py` (Test suite target)

## Tests to Run
```bash
# Run pytest including PYTHONPATH setup
$env:PYTHONPATH = "src"
uv run pytest tests/unit/test_storage.py
```

## Things That Must NOT be Changed
- Do not modify Pydantic settings loading behaviors or security guards in [loader.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/config/loader.py).
- Do not alter the immutable class definition of `BaseEvent` in [base.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/base.py) or `TradeEvent` in [market.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/market.py).
