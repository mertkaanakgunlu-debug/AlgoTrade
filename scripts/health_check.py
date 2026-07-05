#!/usr/bin/env python
import os
import sys

import structlog

# Add src to sys.path so we can run scripts from repository root
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from algotrade.config.loader import load_config
from algotrade.logging.setup import setup_logging


def run_health_check() -> int:
    print("Starting AlgoTrade Health Check...")

    # 1. Load config
    try:
        settings = load_config()
        print(f"[OK] Configuration loaded successfully. Mode: {settings.system_mode}")
    except Exception as e:
        print(f"[FAIL] Failed to load configuration: {e}")
        return 1

    # 2. Setup logging
    try:
        setup_logging(settings)
        logger = structlog.get_logger()
        logger.info("health_check_started", status="ok", system_mode=settings.system_mode)
        print("[OK] Logging system initialized.")
    except Exception as e:
        print(f"[FAIL] Failed to initialize logging: {e}")
        return 1

    # 3. Verify safety guards
    if settings.live_trading:
        print("[WARN] SAFETY ALERT: Live trading is active in configuration!")
        return 1
    else:
        print("[OK] Safety validation passed: Live trading is disabled.")

    # 4. Verify/Create directories
    dirs_to_check = [
        settings.storage.data_dir,
        settings.logging.log_dir,
    ]
    for d in dirs_to_check:
        if d:
            try:
                os.makedirs(d, exist_ok=True)
                print(f"[OK] Directory validated/created: {d}")
            except Exception as e:
                print(f"[FAIL] Failed to create directory '{d}': {e}")
                return 1

    print("[OK] All health checks passed successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(run_health_check())
