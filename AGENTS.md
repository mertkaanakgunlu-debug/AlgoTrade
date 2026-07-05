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

## Agent Context & Operation Rules

- **Read project memory files first**: Before coding, always read `docs/PROJECT_STATE.md`, `docs/SESSION_HANDOFF.md`, `docs/ARCHITECTURE_DECISIONS.md`, and `docs/CURRENT_PHASE.md`.
- **Do not scan the whole repository by default**: Use `docs/FILE_INDEX.md` to locate target files. Only read necessary files for the task.
- **Update SESSION_HANDOFF.md & CURRENT_PHASE.md**: At the end of every agent session, update the handoff and phase documents to reflect completed work and next steps.
- **Strict safety guards**: Never bypass the Risk Engine or the OMS. Direct strategy-to-exchange orders are blocked. Live trading must remain disabled by default.
- **No Float Math**: Use `Decimal` for all money, quantities, balances, and PnL metrics.
- **Testing is mandatory**: Never mark a task or phase as complete unless the unit/integration tests pass cleanly.
- **Never expose secrets**: Redact credentials in logs and never commit API keys or passwords.
- **"session sonu" trigger**: When the user says "session sonu", the agent must run all tests, verify quality gates (pytest, ruff, pyright), update all context tracking files (`SESSION_HANDOFF.md`, `CURRENT_PHASE.md`, `AlgoTakip.md`), stage and commit changes, and output a concise, copy-pasteable prompt to initialize the next session successfully.

