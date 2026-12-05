export type StrategyTemplateId =
  | 'ema_crossover'
  | 'rsi_mean_reversion'
  | 'breakout_volatility'

export interface StrategyTemplate {
  id: StrategyTemplateId
  label: string
  filename: string
  summary: string
  code: string
}

export const STRATEGY_TEMPLATES: StrategyTemplate[] = [
  {
    id: 'ema_crossover',
    label: 'EMA Crossover',
    filename: 'strategies/ema_crossover.py',
    summary: '9/21 Exponential Moving Average momentum crossover with 90% cash sizing.',
    code: `from app.backtest.strategy import BarEvent, Strategy, StrategyContext


class EmaCrossoverStrategy(Strategy):
    def initialize(self, context: StrategyContext) -> None:
        self.fast_period = 9
        self.slow_period = 21
        self.fast_ema: float | None = None
        self.slow_ema: float | None = None
        context.log(f"Initialized EMA({self.fast_period}/{self.slow_period}) on {context.symbol}")

    def _update_ema(self, prev: float | None, price: float, period: int) -> float:
        alpha = 2.0 / (period + 1)
        return price if prev is None else (price - prev) * alpha + prev

    def on_bar(self, context: StrategyContext, bar: BarEvent) -> None:
        self.fast_ema = self._update_ema(self.fast_ema, bar.close, self.fast_period)
        self.slow_ema = self._update_ema(self.slow_ema, bar.close, self.slow_period)

        if len(context.history) < self.slow_period:
            return

        qty_held = context.positions.get(context.symbol, 0.0)
        if self.fast_ema > self.slow_ema and qty_held <= 0.0:
            order_qty = round((context.cash * 0.90) / max(bar.close, 1e-6), 4)
            if order_qty > 0:
                self.buy(context.symbol, order_qty, order_type="MARKET")
                context.log(f"BUY signal @ {bar.close:.2f} (EMA {self.fast_ema:.2f} > {self.slow_ema:.2f})")
        elif self.fast_ema < self.slow_ema and qty_held > 0.0:
            self.sell(context.symbol, qty_held, order_type="MARKET")
            context.log(f"SELL signal @ {bar.close:.2f} (EMA {self.fast_ema:.2f} < {self.slow_ema:.2f})")
`,
  },
  {
    id: 'rsi_mean_reversion',
    label: 'RSI Mean Reversion',
    filename: 'strategies/rsi_mean_reversion.py',
    summary: '14-period Wilder RSI oversold entry (< 35) and mean-reversion exit (> 62).',
    code: `from app.backtest.strategy import BarEvent, Strategy, StrategyContext


class RsiMeanReversionStrategy(Strategy):
    def initialize(self, context: StrategyContext) -> None:
        self.period = 14
        self.oversold = 35.0
        self.overbought = 62.0
        context.log(f"Initialized RSI({self.period}) Mean Reversion on {context.symbol}")

    def _compute_rsi(self, closes: list[float]) -> float:
        gains: list[float] = []
        losses: list[float] = []
        for idx in range(1, len(closes)):
            delta = closes[idx] - closes[idx - 1]
            gains.append(max(delta, 0.0))
            losses.append(max(-delta, 0.0))
        avg_gain = sum(gains[-self.period:]) / self.period
        avg_loss = sum(losses[-self.period:]) / self.period
        if avg_loss == 0.0:
            return 100.0
        rs = avg_gain / avg_loss
        return 100.0 - (100.0 / (1.0 + rs))

    def on_bar(self, context: StrategyContext, bar: BarEvent) -> None:
        if len(context.history) <= self.period:
            return

        closes = [item.close for item in context.history[-(self.period + 1):]]
        rsi = self._compute_rsi(closes)
        qty_held = context.positions.get(context.symbol, 0.0)

        if rsi < self.oversold and qty_held <= 0.0:
            order_qty = round((context.cash * 0.90) / max(bar.close, 1e-6), 4)
            if order_qty > 0:
                self.buy(context.symbol, order_qty, order_type="MARKET")
                context.log(f"RSI oversold ({rsi:.1f}) -> BUY {order_qty} @ {bar.close:.2f}")
        elif rsi > self.overbought and qty_held > 0.0:
            self.sell(context.symbol, qty_held, order_type="MARKET")
            context.log(f"RSI overbought ({rsi:.1f}) -> SELL {qty_held} @ {bar.close:.2f}")
`,
  },
  {
    id: 'breakout_volatility',
    label: 'Breakout Volatility',
    filename: 'strategies/breakout_volatility.py',
    summary: '20-bar Donchian high breakout with ATR-adjusted risk sizing and 10-bar low exit.',
    code: `from app.backtest.strategy import BarEvent, Strategy, StrategyContext


class BreakoutVolatilityStrategy(Strategy):
    def initialize(self, context: StrategyContext) -> None:
        self.entry_window = 20
        self.exit_window = 10
        self.risk_fraction = 0.02
        context.log(f"Initialized Donchian({self.entry_window}/{self.exit_window}) Breakout")

    def on_bar(self, context: StrategyContext, bar: BarEvent) -> None:
        if len(context.history) <= self.entry_window:
            return

        prior = context.history[:-1]
        breakout_high = max(item.high for item in prior[-self.entry_window:])
        trailing_low = min(item.low for item in prior[-self.exit_window:])
        true_ranges = [max(item.high - item.low, 1e-6) for item in prior[-self.entry_window:]]
        atr = sum(true_ranges) / len(true_ranges)

        qty_held = context.positions.get(context.symbol, 0.0)
        if bar.close > breakout_high and qty_held <= 0.0:
            risk_budget = context.cash * self.risk_fraction
            vol_qty = risk_budget / max(atr * 2.0, 1e-6)
            max_cash_qty = (context.cash * 0.90) / max(bar.close, 1e-6)
            order_qty = round(min(vol_qty, max_cash_qty), 4)
            if order_qty > 0:
                self.buy(context.symbol, order_qty, order_type="MARKET")
                context.log(f"Breakout above {breakout_high:.2f} -> BUY {order_qty}")
        elif bar.close < trailing_low and qty_held > 0.0:
            self.sell(context.symbol, qty_held, order_type="MARKET")
            context.log(f"Breakdown below {trailing_low:.2f} -> SELL {qty_held}")
`,
  },
]
