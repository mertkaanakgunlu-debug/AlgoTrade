import asyncio
import json
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import structlog
import websockets
from websockets.exceptions import ConnectionClosed

from algotrade.common.clock import Clock
from algotrade.common.types import ConnectionState, SystemMode
from algotrade.config.settings import AppSettings
from algotrade.events.base import BaseEvent
from algotrade.events.bus import EventBus
from algotrade.events.market import (
    CandleEvent,
    OrderBookDelta,
    OrderBookLevel,
    OrderBookSnapshot,
    TickerEvent,
    TradeEvent,
)
from algotrade.events.system import ConnectionStatusEvent, SystemStateEvent


class BinanceMarketDataClient:
    """
    Binance Live & Testnet WebSocket Market Data Client.
    Connects to configured symbols and streams, normalizes incoming payloads,
    publishes events to the EventBus, and monitors connection health & clock drift.
    """

    def __init__(
        self,
        settings: AppSettings,
        event_bus: EventBus,
        clock: Clock,
        candle_interval: str = "1m",
    ):
        self.settings = settings
        self.event_bus = event_bus
        self.clock = clock
        self.candle_interval = candle_interval

        self.logger = structlog.get_logger().bind(component="market_data_client")

        # Bidirectional symbol mapping: BTC/USDT -> BTCUSDT, BTCUSDT -> BTC/USDT
        self._symbol_map: dict[str, str] = {}
        for s in self.settings.exchange.symbols:
            clean = s.replace("/", "").upper()
            self._symbol_map[clean] = s

        self.connection_state = ConnectionState.DISCONNECTED
        self.reconnect_count = 0
        self.last_msg_ts = self.clock.utcnow()
        self.last_clock_drift_ms: float | None = None

        self._ws: Any = None
        self._main_task: asyncio.Task[None] | None = None
        self._monitor_task: asyncio.Task[None] | None = None
        self._is_running = False

    async def start(self) -> None:
        """Start the WebSocket connection and monitoring tasks."""
        if self._is_running:
            return
        self._is_running = True
        self.reconnect_count = 0
        self.last_msg_ts = self.clock.utcnow()

        self._main_task = asyncio.create_task(self._run_loop())
        self._monitor_task = asyncio.create_task(self._run_monitor())
        self.logger.info("market_data_client_started")

    async def stop(self) -> None:
        """Stop the WebSocket connection and cancel all running tasks."""
        if not self._is_running:
            return
        self._is_running = False

        if self._main_task:
            self._main_task.cancel()
            try:
                await self._main_task
            except asyncio.CancelledError:
                pass
            self._main_task = None

        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
            self._monitor_task = None

        if self._ws:
            await self._ws.close()
            self._ws = None

        await self._update_connection_state(ConnectionState.DISCONNECTED)
        self.logger.info("market_data_client_stopped")

    async def _update_connection_state(
        self, state: ConnectionState, error_message: str | None = None,
    ) -> None:
        """Update connection state and publish ConnectionStatusEvent."""
        self.connection_state = state
        event = ConnectionStatusEvent(
            exchange="binance",
            stream="combined",
            state=state,
            error_message=error_message,
            reconnect_count=self.reconnect_count,
            clock_drift_ms=self.last_clock_drift_ms if state == ConnectionState.CONNECTED else None,
        )
        await self.event_bus.publish(event)

    async def _halt_system(self, reason: str) -> None:
        """Halt the system mode to protect capital under severe errors."""
        self.logger.critical("halting_system_mode", reason=reason)
        event = SystemStateEvent(
            mode=SystemMode.HALTED,
            reason=reason,
            triggered_by="market_data_client",
        )
        await self.event_bus.publish(event)

    def _build_ws_url(self) -> str:
        """Build the combined stream WebSocket URL based on settings."""
        base_url = (
            self.settings.exchange.testnet_ws_url
            if self.settings.exchange.mode != "live"
            else "wss://stream.binance.com:9443/ws"
        )

        # Combined stream URL format uses "/stream" instead of "/ws"
        if base_url.endswith("/ws"):
            base_url = base_url[:-3] + "/stream"
        elif not base_url.endswith("/stream"):
            base_url = base_url.rstrip("/") + "/stream"

        streams = []
        for symbol in self.settings.exchange.symbols:
            binance_symbol = symbol.replace("/", "").lower()
            for stream_type in self.settings.exchange.supported_testnet_streams:
                if stream_type == "trade":
                    streams.append(f"{binance_symbol}@trade")
                elif stream_type == "ticker":
                    streams.append(f"{binance_symbol}@ticker")
                elif stream_type == "kline":
                    streams.append(f"{binance_symbol}@kline_{self.candle_interval}")
                elif stream_type == "depth":
                    # Subscribe to both delta (depth) and partial depth snapshot (depth20)
                    streams.append(f"{binance_symbol}@depth")
                    streams.append(f"{binance_symbol}@depth20")

        if not streams:
            # Fallback stream
            streams.append("btcusdt@trade")

        return f"{base_url}?streams={'/'.join(streams)}"

    def normalize_message(self, raw_data: dict[str, Any]) -> BaseEvent | None:
        """Parse raw incoming JSON feed and map to standard system events."""
        # Check if the payload is combined stream wrapped
        if "stream" in raw_data and "data" in raw_data:
            stream_name = raw_data["stream"]
            data = raw_data["data"]
        else:
            stream_name = None
            data = raw_data

        event_type = data.get("e")
        received_ts = self.clock.utcnow()

        # Parse symbol
        raw_symbol = data.get("s")
        symbol = None
        if raw_symbol:
            raw_symbol_upper = raw_symbol.upper()
            symbol = self._symbol_map.get(raw_symbol_upper)
            if not symbol:
                # Reconstruct standard symbol name if not in mapping config
                if raw_symbol_upper.endswith("USDT"):
                    symbol = f"{raw_symbol_upper[:-4]}/{raw_symbol_upper[-4:]}"
                else:
                    symbol = raw_symbol_upper

        if event_type == "trade":
            # Trade side normalization: maker is buyer -> sell (initiated by seller), maker is seller -> buy
            side = "sell" if data.get("m") else "buy"
            return TradeEvent(
                exchange="binance",
                symbol=symbol or "UNKNOWN",
                trade_id=str(data["t"]),
                price=Decimal(str(data["p"])),
                quantity=Decimal(str(data["q"])),
                side=side,
                exchange_ts=datetime.fromtimestamp(data["T"] / 1000, tz=UTC),
                received_ts=received_ts,
                sequence=data.get("t"),
            )

        elif event_type == "24hrTicker":
            return TickerEvent(
                exchange="binance",
                symbol=symbol or "UNKNOWN",
                bid=Decimal(str(data["b"])),
                ask=Decimal(str(data["a"])),
                last=Decimal(str(data["c"])),
                volume_24h=Decimal(str(data["v"])),
                exchange_ts=datetime.fromtimestamp(data["E"] / 1000, tz=UTC),
                received_ts=received_ts,
            )

        elif event_type == "kline":
            k = data["k"]
            return CandleEvent(
                exchange="binance",
                symbol=symbol or "UNKNOWN",
                interval=k["i"],
                open=Decimal(str(k["o"])),
                high=Decimal(str(k["h"])),
                low=Decimal(str(k["l"])),
                close=Decimal(str(k["c"])),
                volume=Decimal(str(k["v"])),
                open_ts=datetime.fromtimestamp(k["t"] / 1000, tz=UTC),
                close_ts=datetime.fromtimestamp(k["T"] / 1000, tz=UTC),
                is_closed=bool(k["x"]),
            )

        elif event_type == "depthUpdate":
            bids = [OrderBookLevel(price=Decimal(str(b[0])), quantity=Decimal(str(b[1]))) for b in data["b"]]
            asks = [OrderBookLevel(price=Decimal(str(a[0])), quantity=Decimal(str(a[1]))) for a in data["a"]]
            return OrderBookDelta(
                exchange="binance",
                symbol=symbol or "UNKNOWN",
                bids=bids,
                asks=asks,
                exchange_ts=datetime.fromtimestamp(data["E"] / 1000, tz=UTC),
                received_ts=received_ts,
                first_update_id=int(data["U"]),
                last_update_id=int(data["u"]),
            )

        elif "bids" in data and "asks" in data:
            # Partial book depth snapshot
            bids = [OrderBookLevel(price=Decimal(str(b[0])), quantity=Decimal(str(b[1]))) for b in data["bids"]]
            asks = [OrderBookLevel(price=Decimal(str(a[0])), quantity=Decimal(str(a[1]))) for a in data["asks"]]
            last_update_id = int(data["lastUpdateId"])

            # Extract symbol from stream name if possible
            if stream_name and not symbol:
                parts = stream_name.split("@")
                if parts:
                    raw_sym = parts[0].upper()
                    symbol = self._symbol_map.get(raw_sym)
                    if not symbol:
                        if raw_sym.endswith("USDT"):
                            symbol = f"{raw_sym[:-4]}/{raw_sym[-4:]}"
                        else:
                            symbol = raw_sym

            return OrderBookSnapshot(
                exchange="binance",
                symbol=symbol or self.settings.exchange.symbols[0],
                bids=bids,
                asks=asks,
                exchange_ts=received_ts,
                received_ts=received_ts,
                sequence=last_update_id,
                last_update_id=last_update_id,
            )

        return None

    async def _run_loop(self) -> None:
        """Main connection and message receiving loop."""
        ws_url = self._build_ws_url()
        self.logger.info("connecting_to_binance_websocket", url=ws_url)

        await self._update_connection_state(ConnectionState.CONNECTING)

        backoff = 0.5
        max_backoff = 60.0

        while self._is_running:
            try:
                async with websockets.connect(ws_url) as ws:
                    self._ws = ws
                    self.reconnect_count = 0
                    backoff = 0.5
                    await self._update_connection_state(ConnectionState.CONNECTED)
                    self.logger.info("binance_websocket_connected")

                    while self._is_running:
                        message = await ws.recv()
                        self.last_msg_ts = self.clock.utcnow()

                        try:
                            # Handle string payload
                            if isinstance(message, bytes):
                                message = message.decode("utf-8")
                            data = json.loads(message)
                            event = self.normalize_message(data)

                            if event:
                                # Check clock drift
                                exchange_ts = getattr(event, "exchange_ts", None)
                                if exchange_ts:
                                    drift_ms = (self.clock.utcnow() - exchange_ts).total_seconds() * 1000.0
                                    self.last_clock_drift_ms = drift_ms

                                    # Check high clock drift threshold
                                    if abs(drift_ms) > 2000.0:
                                        self.logger.warning("high_clock_drift_detected", drift_ms=drift_ms)
                                        # Halt system if clock drift exceeds configured data staleness threshold
                                        if abs(drift_ms) > self.settings.risk.max_data_staleness_ms:
                                            await self._halt_system(
                                                f"Clock drift of {drift_ms:.2f}ms exceeds "
                                                "max_data_staleness_ms threshold.",
                                            )

                                await self.event_bus.publish(event)
                        except json.JSONDecodeError:
                            self.logger.error("failed_to_decode_json_message")
                        except Exception as e:
                            self.logger.error("error_processing_websocket_message", error=str(e))

            except (ConnectionClosed, OSError, Exception) as e:
                self._ws = None
                if not self._is_running:
                    break

                self.reconnect_count += 1
                self.logger.error(
                    "binance_websocket_connection_error",
                    error=str(e),
                    reconnect_count=self.reconnect_count,
                )

                if self.reconnect_count > self.settings.risk.max_exchange_errors:
                    await self._halt_system(
                        f"Failed to reconnect to Binance WebSocket after {self.reconnect_count} attempts.",
                    )
                    break

                await self._update_connection_state(
                    ConnectionState.RECONNECTING,
                    error_message=str(e),
                )

                import random
                sleep_time = min(
                    backoff * (2 ** (self.reconnect_count - 1)) + random.uniform(0, 0.5),  # noqa: S311
                    max_backoff,
                )
                self.logger.info("reconnecting_backoff", sleep_time=sleep_time)
                await asyncio.sleep(sleep_time)

    async def _run_monitor(self) -> None:
        """Background task monitoring connection heartbeat."""
        while self._is_running:
            try:
                await asyncio.sleep(1.0)
                if self.connection_state == ConnectionState.CONNECTED:
                    elapsed = (self.clock.utcnow() - self.last_msg_ts).total_seconds() * 1000.0
                    if elapsed > self.settings.risk.max_data_staleness_ms:
                        self.logger.warning(
                            "websocket_heartbeat_stale",
                            elapsed_ms=elapsed,
                            max_staleness=self.settings.risk.max_data_staleness_ms,
                        )
                        if self._ws:
                            await self._ws.close()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error("error_in_connection_monitor", error=str(e))
