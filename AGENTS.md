# AGENTS.md — Workspace Agent Rules

These rules apply to all AI coding agents working on the AlgoTrade project.

## Quality Standards

- **Write tests first or concurrently.** Do not commit production code without corresponding test coverage in `tests/unit` or `tests/integration`.
- **Run quality gates after every change:**
  ```bash
  pytest
  ruff check src/ tests/
  pyright src/
  ```
- **Do not ignore type errors or lint warnings.** Fix them or use explicit, narrow overrides (e.g. `# type: ignore` or `# noqa` with explanations) only when absolutely necessary.

## Architectural Boundaries

- **Strategy Engine** must only generate `OrderIntent` events. It must never call the Execution Adapter directly.
- **OMS** is the single source of truth for order lifecycle. No other component should modify order states.
- **Risk Engine** is strategy-independent and is the mandatory gatekeeper between Strategy and OMS.
- **Decimal arithmetic** is required. Avoid float division/multiplication for asset pricing or sizing.

## Safety Controls

- Default environment must always be `SystemMode.PAPER` or `SystemMode.TESTNET` with `LIVE_TRADING=false`.
- Never print or log env variables that contain credentials.
- Ensure that mock adapters are used for unit and integration testing. Real network calls are forbidden in unit tests.
