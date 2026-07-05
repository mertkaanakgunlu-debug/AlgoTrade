import os
from typing import Any

import yaml

from algotrade.common.errors import ConfigError
from algotrade.config.settings import AppSettings


def deep_merge(dict1: dict[str, Any], dict2: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge dict2 into dict1."""
    merged = dict1.copy()
    for key, value in dict2.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(value, dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(
    config_dir: str = "configs",
    overrides: dict[str, Any] | None = None,
) -> AppSettings:
    """
    Load configuration from default, overrides, and environment variables.
    Enforces safety guards for live trading.
    """
    default_path = os.path.join(config_dir, "default.yaml")
    if not os.path.exists(default_path):
        raise ConfigError(f"Default config file not found: {default_path}")

    # 1. Load default.yaml
    with open(default_path) as f:
        config_dict = yaml.safe_load(f) or {}

    # 2. Determine system mode (env variable overrides default.yaml)
    mode = os.environ.get("ALGOTRADE_SYSTEM_MODE") or config_dict.get(
        "system_mode",
        "paper",
    )

    # 3. Load mode-specific overrides
    mode_file = f"{mode}.yaml"
    mode_path = os.path.join(config_dir, mode_file)
    if os.path.exists(mode_path):
        with open(mode_path) as f:
            mode_dict = yaml.safe_load(f) or {}
            config_dict = deep_merge(config_dict, mode_dict)

    # 4. Apply programmatic overrides
    if overrides:
        config_dict = deep_merge(config_dict, overrides)

    # 5. Initialize AppSettings (this will automatically pull from ALGOTRADE_* env)
    try:
        # Pydantic Settings allows us to pass a dictionary as initial values,
        # which will be overridden by environment variables.
        settings = AppSettings(**config_dict)
    except Exception as e:
        raise ConfigError(f"Failed to validate configuration parameters: {e}") from e

    # 6. Safety Checks
    validate_safety_guards(settings)

    return settings


def validate_safety_guards(settings: AppSettings) -> None:
    """Validate safety boundaries to prevent live trading accidents."""
    # Check live trading guards
    if settings.live_trading:
        if settings.live_unlock_required:
            raise ConfigError(
                "CRITICAL SAFETY VIOLATION: live_trading is enabled but live_unlock_required is True. "
                "You must explicitly set ALGOTRADE_LIVE_UNLOCK_REQUIRED=false to unlock live trading.",
            )
        if settings.system_mode != "live":
            raise ConfigError(
                f"Configuration mismatch: live_trading is enabled but system_mode is {settings.system_mode}. "
                "system_mode must be set to 'live' to run live trading.",
            )

    # Check credentials for testnet/live
    if settings.system_mode in ("testnet", "live"):
        if not settings.api_key or not settings.api_secret:
            raise ConfigError(
                "Missing API credentials: api_key and api_secret are required "
                f"for system_mode '{settings.system_mode}'.",
            )
        if (
            settings.api_key == "your_testnet_api_key_here" or settings.api_secret == "your_testnet_api_secret_here"  # noqa: S105
        ):
            raise ConfigError(
                f"Invalid API credentials: default placeholder values found for system_mode '{settings.system_mode}'.",
            )
