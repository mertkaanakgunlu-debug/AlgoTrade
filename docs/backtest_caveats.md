# Backtester Realism Caveats

Backtesting with clean OHLCV candle data or historical trade feeds is a valuable prototyping tool, but it suffers from severe optimism bias. Below are the key assumptions, caveats, and mitigation models built into AlgoTrade.

## 1. Major Sources of Over-Optimism

### A. Zero Spread Assumption
Historical candles don't reflect bid/ask spreads. Assuming entry and exit at the close price leads to false profitability.
*Mitigation*: The `fill_model.py` dynamically adds a spread overhead based on historical ticker stats or a user-defined spread setting.

### B. Immediate Execution (Zero Latency)
Historical tests assume orders fill instantly. In real markets, market data processing delay, decision delay, network transmission, and exchange matching queue depth cause execution delays.
*Mitigation*: Limit order simulations must use queue position modeling, and market orders must incorporate configurable slippage parameters.

### C. Unlimited Liquidity (Zero Impact)
Tests assume any quantity can be filled at the historical price. Large orders move the market or cross multiple order book layers.
*Mitigation*: Order sizing must be capped relative to historical volume, or a market impact slippage model must be applied.

### D. Lookahead Bias
Strategies must never use information from future candles (e.g. looking at high/low of current bar to make an entry decision within that bar).
*Mitigation*: Explicit unit testing of data streams to ensure time-boundaries are strictly forward-only.

## 2. Dynamic Backtest Fill Model

Our `backtest/fill_model.py` implements:
1. **Fixed + Proportional Slippage**: Slippage parameters scale with trade size and market volatility.
2. **Maker / Taker Distinction**: Fee model applies different rates depending on whether the order added liquidity (Limit) or removed it (Market).
3. **Queue Simulation**: Limit orders are filled only when the simulated market price trades through the limit price, or if volume exceeds a threshold.
