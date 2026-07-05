from decimal import Decimal

import pytest

from algotrade.common.errors import ConfigError
from algotrade.config.loader import load_config


def test_load_default_config(tmp_path):
    # Setup mock configs directory
    config_dir = tmp_path / "configs"
    config_dir.mkdir()

    # Write a mock default.yaml
    default_yaml = """
app_name: "test-algotrade"
live_trading: false
live_unlock_required: true
system_mode: "paper"
exchange:
  name: "binance"
  mode: "paper"
risk:
  max_daily_loss: 100.0
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml)

    settings = load_config(config_dir=str(config_dir))
    assert settings.app_name == "test-algotrade"
    assert settings.live_trading is False
    assert settings.risk.max_daily_loss == Decimal("100.0")
    assert settings.system_mode == "paper"


def test_load_paper_overrides(tmp_path):
    config_dir = tmp_path / "configs"
    config_dir.mkdir()

    default_yaml = """
app_name: "test-algotrade"
system_mode: "paper"
risk:
  max_daily_loss: 100.0
  max_open_orders: 5
"""
    paper_yaml = """
risk:
  max_open_orders: 10
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml)
    with open(config_dir / "paper.yaml", "w") as f:
        f.write(paper_yaml)

    settings = load_config(config_dir=str(config_dir))
    assert settings.risk.max_open_orders == 10
    assert settings.risk.max_daily_loss == Decimal("100.0")


def test_testnet_credentials_validation(tmp_path):
    config_dir = tmp_path / "configs"
    config_dir.mkdir()

    default_yaml = """
system_mode: "testnet"
api_key: ""
api_secret: ""
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml)

    with pytest.raises(ConfigError, match="Missing API credentials"):
        load_config(config_dir=str(config_dir))


def test_live_trading_safety_guards(tmp_path):
    config_dir = tmp_path / "configs"
    config_dir.mkdir()

    # 1. Test live_trading=True but unlock is required (should fail)
    default_yaml = """
system_mode: "live"
live_trading: true
live_unlock_required: true
api_key: "valid_key"
api_secret: "valid_secret"
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml)

    with pytest.raises(ConfigError, match="CRITICAL SAFETY VIOLATION"):
        load_config(config_dir=str(config_dir))

    # 2. Test live_trading=True, unlock=False, but system_mode is not 'live' (should fail)
    default_yaml_wrong_mode = """
system_mode: "testnet"
live_trading: true
live_unlock_required: false
api_key: "valid_key"
api_secret: "valid_secret"
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml_wrong_mode)

    with pytest.raises(ConfigError, match="Configuration mismatch"):
        load_config(config_dir=str(config_dir))

    # 3. Test successful live load when guards are correct
    default_yaml_correct = """
system_mode: "live"
live_trading: true
live_unlock_required: false
api_key: "valid_key"
api_secret: "valid_secret"
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml_correct)

    settings = load_config(config_dir=str(config_dir))
    assert settings.live_trading is True
    assert settings.system_mode == "live"


def test_env_var_override(tmp_path, monkeypatch):
    config_dir = tmp_path / "configs"
    config_dir.mkdir()

    default_yaml = """
app_name: "test-algotrade"
system_mode: "paper"
risk:
  max_daily_loss: 100.0
"""
    with open(config_dir / "default.yaml", "w") as f:
        f.write(default_yaml)

    monkeypatch.setenv("ALGOTRADE_RISK__MAX_DAILY_LOSS", "250.50")
    monkeypatch.setenv("ALGOTRADE_APP_NAME", "env-algotrade")

    settings = load_config(config_dir=str(config_dir))
    assert settings.risk.max_daily_loss == Decimal("250.50")
    assert settings.app_name == "env-algotrade"
