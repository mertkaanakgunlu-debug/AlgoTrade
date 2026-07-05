from decimal import Decimal
from typing import Literal

from pydantic import BaseModel
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource


class ExchangeConfig(BaseModel):
    name: str = "binance"
    mode: Literal["paper", "testnet", "live"] = "paper"
    symbols: list[str] = ["BTC/USDT"]
    testnet_base_url: str = "https://testnet.binance.vision"
    testnet_ws_url: str = "wss://testnet.binance.vision/ws"
    supported_testnet_streams: list[str] = ["trade", "kline", "ticker", "depth"]


class FeeConfig(BaseModel):
    maker_fee_rate: Decimal = Decimal("0.001")
    taker_fee_rate: Decimal = Decimal("0.001")
    fee_currency: str = "USDT"


class RiskConfig(BaseModel):
    max_daily_loss: Decimal = Decimal("100")
    max_position_notional: Decimal = Decimal("500")
    max_position_notional_per_symbol: Decimal = Decimal("500")
    max_position_notional_per_strategy: Decimal = Decimal("500")
    max_order_notional: Decimal = Decimal("200")
    max_open_orders: int = 5
    max_orders_per_minute: int = 10
    max_consecutive_losses: int = 5
    min_account_balance: Decimal = Decimal("50")
    max_data_staleness_ms: int = 5000
    max_exchange_errors: int = 10
    max_leverage: Decimal = Decimal("1")
    kill_switch_enabled: bool = False


class StorageConfig(BaseModel):
    data_dir: str = "data"
    format: Literal["ndjson", "parquet"] = "ndjson"
    metadata_db: str = "data/metadata.db"
    schema_version: int = 1


class LoggingConfig(BaseModel):
    level: str = "INFO"
    format: Literal["json", "text"] = "json"
    log_dir: str = "logs"
    redact_secrets: bool = True


class AppSettings(BaseSettings):
    app_name: str = "algotrade"
    live_trading: bool = False
    live_unlock_required: bool = True
    system_mode: Literal["paper", "testnet", "live", "halted", "killed"] = "paper"
    exchange: ExchangeConfig = ExchangeConfig()
    fees: FeeConfig = FeeConfig()
    risk: RiskConfig = RiskConfig()
    storage: StorageConfig = StorageConfig()
    logging: LoggingConfig = LoggingConfig()

    api_key: str = ""
    api_secret: str = ""

    model_config = {
        "env_prefix": "ALGOTRADE_",
        "env_nested_delimiter": "__",
    }

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return env_settings, init_settings, dotenv_settings, file_secret_settings
