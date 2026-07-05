---
name: algotrade-dev
description: Use this skill when working on the AlgoTrade low-latency event-driven trading platform, especially events, risk, OMS, backtesting, paper trading, Binance testnet, portfolio accounting, latency instrumentation, safety-critical trading code, or project handoff.
---

# AlgoTrade Development Skill

## Always Read First

Before coding, read only:

1. AGENTS.md
2. docs/PROJECT_STATE.md
3. docs/SESSION_HANDOFF.md
4. docs/ARCHITECTURE_DECISIONS.md
5. docs/CURRENT_PHASE.md
6. docs/FILE_INDEX.md
7. pyproject.toml

Do not read the whole repository by default.

## Core Rules

- Use docs/FILE_INDEX.md to locate files.
- Write or update tests before/with implementation.
- Keep changes small and reviewable.
- Never bypass Risk Engine.
- Never bypass OMS.
- Never enable live trading by default.
- Never log secrets.
- Use Decimal for prices, quantities, balances, fees, and PnL.
- Do not perform broad refactors unless explicitly requested.
- Do not modify unrelated modules while completing a task.
- Update project memory files at the end of every session.
- **"session sonu" trigger**: When the user requests a handoff by typing "session sonu", execute quality gates (pytest, ruff, pyright), update handoff docs (`SESSION_HANDOFF.md`, `CURRENT_PHASE.md`, `AlgoTakip.md`), commit changes, and provide the exact next-session startup prompt.


## Task Workflow

For every implementation task:

1. Identify the exact target files.
2. Read only the target files and their tests.
3. Write or update tests.
4. Implement the minimal code needed.
5. Run relevant tests.
6. Update docs/SESSION_HANDOFF.md.
7. Update docs/CURRENT_PHASE.md.
8. Update AlgoTakip.md.
9. If architecture changed, update docs/ARCHITECTURE_DECISIONS.md.
10. Report what changed and what remains.

## Forbidden Shortcuts

- Do not submit orders directly from a strategy.
- Do not submit orders directly from paper/testnet/live adapters without OMS.
- Do not add live trading credentials to config files.
- Do not store secrets in the repository.
- Do not skip tests for safety-critical code.
- Do not mark a phase complete if tests are failing.
