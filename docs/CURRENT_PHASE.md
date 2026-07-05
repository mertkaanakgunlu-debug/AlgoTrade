# Current Phase

## Phase 2: Event Bus + Storage

This phase covers setting up the core messaging backbone and the persistence layer to record and replay trading events.

## Completed Tasks
- **Task 2.1 — Async Event Bus**: Fully implemented in [bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/src/algotrade/events/bus.py) with typed channels, wildcard dispatching, subscription queues, and drop-oldest drop policy on queue full.
- Wrote full unit test coverage under [test_event_bus.py](file:///C:/Users/mertk/Desktop/AlgoTrade/tests/unit/test_event_bus.py).

## In-Progress Task
- None (Phase 1 completed, context system setup in progress).

## Next Exact Task
- **Task 2.2 — NDJSON Event Writer**

## Acceptance Criteria for Task 2.2
1. **Serialization**: Events published to the event bus must be correctly serialized to newline-delimited JSON (NDJSON) files.
2. **File Paths**: Log files must be structured and partitioned by date:
   `{data_dir}/normalized/{exchange}/{symbol}/yyyy-mm-dd.ndjson`
   If an event is global (e.g. `SystemStateEvent`), place it in `{data_dir}/system/yyyy-mm-dd.ndjson`.
3. **Buffering**: Implement an async buffer that periodically flushes written events to disk to prevent disk thrashing.
4. **Resilience**: The writer must handle concurrent write workloads and recover gracefully from disk-write failures without throwing unhandled exceptions that halt the main loop.
5. **Quality Gates**: Ruff, Pyright, and Pytest must run clean (0 warnings/errors) with at least 90% unit test coverage on the writer.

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
