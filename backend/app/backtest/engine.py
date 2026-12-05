import math
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
import pandas as pd

from ..market_data.base import OHLCVBar, normalize_utc_timestamp
from .strategy import (
    BacktestMetrics,
    BacktestResult,
    BarEvent,
    CurvePoint,
    FillRecord,
    OrderRequest,
    Strategy,
    StrategyContext,
    TradeRecord,
)

_PERIODS_PER_YEAR: dict[str, float] = {
    "1m": 252.0 * 390.0,
    "5m": 252.0 * 78.0,
    "15m": 252.0 * 26.0,
    "1h": 252.0 * 6.5,
    "1d": 252.0,
}

SUPPORTED_COMMISSION_MODELS = {
    "binance_spot",
    "kotak_neo_equity",
    "kotak_neo_fno",
    "custom",
}


_ZERO = Decimal("0")
_Q4 = Decimal("0.0001")
_Q6 = Decimal("0.000001")
_Q8 = Decimal("0.00000001")


def _dec(value: float | int | str | Decimal) -> Decimal:
    return value if isinstance(value, Decimal) else Decimal(str(value))


def _qf(value: Decimal, step: Decimal) -> float:
    return float(value.quantize(step, rounding=ROUND_HALF_UP))


def _finite(value: float, default: float = 0.0) -> float:
    return float(value) if math.isfinite(value) else default


def calculate_commission_dec(
    model: str,
    side: str,
    notional: Decimal,
    custom_pct: float = 0.1,
) -> Decimal:
    """Compute brokerage + statutory taxes per execution model using exact Decimal math."""
    gross = max(_ZERO, notional)
    if model == "binance_spot":
        return gross * Decimal("0.001")
    if model == "kotak_neo_equity":
        stt = gross * Decimal("0.001")
        exchange_txn = gross * Decimal("0.0000325")
        sebi = gross * Decimal("0.000001")
        gst = (exchange_txn + sebi) * Decimal("0.18")
        stamp = gross * Decimal("0.00015") if side == "BUY" else _ZERO
        return stt + exchange_txn + sebi + gst + stamp
    if model == "kotak_neo_fno":
        stt = gross * Decimal("0.0002") if side == "SELL" else _ZERO
        exchange_txn = gross * Decimal("0.00035")
        sebi = gross * Decimal("0.000001")
        gst = (exchange_txn + sebi) * Decimal("0.18")
        stamp = gross * Decimal("0.00002") if side == "BUY" else _ZERO
        return stt + exchange_txn + sebi + gst + stamp
    pct_dec = max(_ZERO, _dec(custom_pct)) / Decimal("100")
    return gross * pct_dec


def calculate_commission(
    model: str,
    side: str,
    notional: float,
    custom_pct: float = 0.1,
) -> float:
    """Compute brokerage + statutory taxes per execution model."""
    return float(calculate_commission_dec(model, side, _dec(notional), custom_pct))


def _try_fill_order(
    order: OrderRequest,
    bar: BarEvent,
    slippage_bps: float,
) -> tuple[float, float] | None:
    """Evaluate order fill strictly on bar t (for orders submitted on bar <= t-1)."""
    slip_rate = max(0.0, float(slippage_bps)) / 10000.0
    if order.order_type == "MARKET":
        raw_px = bar.open
        if order.side == "BUY":
            fill_px = raw_px * (1.0 + slip_rate)
            return fill_px, abs(fill_px - raw_px) * order.qty
        fill_px = max(0.0001, raw_px * (1.0 - slip_rate))
        return fill_px, abs(raw_px - fill_px) * order.qty

    # LIMIT order
    limit_px = float(order.limit_price or 0.0)
    if order.side == "BUY" and bar.low <= limit_px:
        fill_px = min(bar.open, limit_px)
        return fill_px, 0.0
    if order.side == "SELL" and bar.high >= limit_px:
        fill_px = max(bar.open, limit_px)
        return fill_px, 0.0
    return None


def run_event_driven_backtest(
    strategy: Strategy,
    bars: list[OHLCVBar],
    symbol: str,
    timeframe: str = "1h",
    initial_capital: float = 100000.0,
    slippage_bps: float = 5.0,
    commission_model: str = "binance_spot",
    commission_pct: float = 0.1,
) -> BacktestResult:
    """Run deterministic chronological replay with zero look-ahead bias."""
    if not bars:
        raise ValueError("Cannot backtest an empty bar series")
    if initial_capital <= 0:
        raise ValueError("initial_capital must be positive")
    if commission_model not in SUPPORTED_COMMISSION_MODELS:
        raise ValueError(f"Unsupported commission_model '{commission_model}'")

    ordered = sorted(
        bars,
        key=lambda item: normalize_utc_timestamp(item.timestamp, default_tz="UTC"),
    )
    context = StrategyContext(symbol=symbol, timeframe=timeframe, initial_capital=initial_capital)
    strategy.bind_context(context)
    strategy.initialize(context)

    fills: list[FillRecord] = []
    trades: list[TradeRecord] = []
    equity_curve: list[CurvePoint] = []
    cash_d = _dec(initial_capital)
    total_commission_d = _ZERO
    open_lot: dict[str, Decimal | int] | None = None
    next_trade_id = 1

    for idx, raw_bar in enumerate(ordered):
        utc_ts = normalize_utc_timestamp(raw_bar.timestamp, default_tz="UTC")
        bar = BarEvent(
            timestamp=utc_ts,
            open=raw_bar.open,
            high=raw_bar.high,
            low=raw_bar.low,
            close=raw_bar.close,
            volume=raw_bar.volume,
            index=idx,
        )

        # 1. Execute orders submitted on prior bars (t-1 or earlier) at bar t open/limit
        still_pending: list[OrderRequest] = []
        for order in context._pending_orders:
            if order.submitted_bar_index >= idx:
                still_pending.append(order)
                continue

            filled = _try_fill_order(order, bar, slippage_bps)
            if filled is None:
                still_pending.append(order)
                continue

            fill_px_raw, slip_cost_raw = filled
            fill_px_d = _dec(fill_px_raw)
            slip_cost_d = _dec(slip_cost_raw)
            order_qty_d = _dec(order.qty)
            sym = order.symbol
            current_pos_d = _dec(context.positions.get(sym, 0.0))

            if order.side == "BUY":
                notional_d = order_qty_d * fill_px_d
                fee_d = calculate_commission_dec(
                    commission_model, "BUY", notional_d, commission_pct
                )
                if notional_d + fee_d > cash_d:
                    fee_buffer = Decimal("1") + max(
                        Decimal("0.001"), _dec(commission_pct) / Decimal("100")
                    )
                    affordable_d = cash_d / (fill_px_d * fee_buffer)
                    if affordable_d <= _Q8:
                        context.log(f"SKIP BUY {sym}: insufficient cash ({cash_d:.2f})")
                        continue
                    qty_d = affordable_d.quantize(_Q6, rounding=ROUND_HALF_UP)
                    notional_d = qty_d * fill_px_d
                    fee_d = calculate_commission_dec(
                        commission_model, "BUY", notional_d, commission_pct
                    )
                    slip_cost_d = slip_cost_d * (qty_d / order_qty_d)
                else:
                    qty_d = order_qty_d

                cash_d -= notional_d + fee_d
                new_pos_d = current_pos_d + qty_d
                prev_avg_d = _dec(context.avg_entry_prices.get(sym, fill_px_raw))
                avg_entry_d = (
                    ((current_pos_d * prev_avg_d) + notional_d) / new_pos_d
                    if new_pos_d > _ZERO
                    else fill_px_d
                )
                context.cash = float(cash_d.quantize(_Q8, rounding=ROUND_HALF_UP))
                context.avg_entry_prices[sym] = float(avg_entry_d)
                context.positions[sym] = float(new_pos_d)
                total_commission_d += fee_d
                fills.append(
                    FillRecord(
                        order_id=order.order_id,
                        timestamp=bar.timestamp,
                        symbol=sym,
                        side="BUY",
                        qty=_qf(qty_d, _Q6),
                        price=_qf(fill_px_d, _Q4),
                        commission=_qf(fee_d, _Q4),
                        slippage_cost=_qf(slip_cost_d, _Q4),
                        order_type=order.order_type,
                    )
                )
                if open_lot is None:
                    open_lot = {
                        "entry_time": bar.timestamp,
                        "entry_price": fill_px_d,
                        "qty": qty_d,
                        "entry_commission": fee_d,
                        "entry_slippage": slip_cost_d,
                    }
            else:
                if current_pos_d <= _Q8:
                    context.log(f"SKIP SELL {sym}: no open long position")
                    continue
                qty_d = min(order_qty_d, current_pos_d)
                notional_d = qty_d * fill_px_d
                fee_d = calculate_commission_dec(
                    commission_model, "SELL", notional_d, commission_pct
                )
                slip_cost_d = slip_cost_d * (qty_d / order_qty_d)

                cash_d += notional_d - fee_d
                remaining_d = current_pos_d - qty_d
                context.cash = float(cash_d.quantize(_Q8, rounding=ROUND_HALF_UP))
                context.positions[sym] = float(remaining_d) if remaining_d > _Q8 else 0.0
                total_commission_d += fee_d
                fills.append(
                    FillRecord(
                        order_id=order.order_id,
                        timestamp=bar.timestamp,
                        symbol=sym,
                        side="SELL",
                        qty=_qf(qty_d, _Q6),
                        price=_qf(fill_px_d, _Q4),
                        commission=_qf(fee_d, _Q4),
                        slippage_cost=_qf(slip_cost_d, _Q4),
                        order_type=order.order_type,
                    )
                )

                entry_px_d = (
                    open_lot["entry_price"]
                    if open_lot is not None and isinstance(open_lot["entry_price"], Decimal)
                    else _dec(context.avg_entry_prices.get(sym, fill_px_raw))
                )
                entry_ts = (
                    int(open_lot["entry_time"])
                    if open_lot is not None
                    else bar.timestamp
                )
                entry_fee_d = (
                    open_lot["entry_commission"]
                    if open_lot is not None and isinstance(open_lot["entry_commission"], Decimal)
                    else _ZERO
                )
                entry_slip_d = (
                    open_lot["entry_slippage"]
                    if open_lot is not None and isinstance(open_lot["entry_slippage"], Decimal)
                    else _ZERO
                )
                gross_pnl_d = (fill_px_d - entry_px_d) * qty_d
                trade_fee_d = entry_fee_d + fee_d
                trade_slip_d = entry_slip_d + slip_cost_d
                net_pnl_d = gross_pnl_d - trade_fee_d
                cost_basis_d = entry_px_d * qty_d
                ret_pct_d = (
                    (net_pnl_d / cost_basis_d * Decimal("100"))
                    if cost_basis_d > _ZERO
                    else _ZERO
                )
                trades.append(
                    TradeRecord(
                        trade_id=next_trade_id,
                        symbol=sym,
                        side="LONG",
                        qty=_qf(qty_d, _Q6),
                        entry_time=entry_ts,
                        entry_price=_qf(entry_px_d, _Q4),
                        exit_time=bar.timestamp,
                        exit_price=_qf(fill_px_d, _Q4),
                        gross_pnl=_qf(gross_pnl_d, _Q4),
                        commission=_qf(trade_fee_d, _Q4),
                        slippage_cost=_qf(trade_slip_d, _Q4),
                        net_pnl=_qf(net_pnl_d, _Q4),
                        return_pct=_qf(ret_pct_d, _Q4),
                    )
                )
                next_trade_id += 1
                if context.positions[sym] <= 1e-8:
                    open_lot = None

        total_commission = float(total_commission_d)

        context._pending_orders = still_pending

        # 2. Append completed bar t to history strictly before on_bar
        context.history.append(bar)
        strategy.on_bar(context, bar)

        # 3. Mark equity at bar t close
        mark_equity = context.equity(bar.close)
        equity_curve.append(CurvePoint(timestamp=bar.timestamp, value=round(mark_equity, 4)))

    # NumPy/Pandas Tear-Sheet Analytics
    eq_series = pd.Series([pt.value for pt in equity_curve], dtype=float)
    peak_series = eq_series.cummax()
    dd_pct_series = ((peak_series - eq_series) / peak_series.replace(0.0, np.nan) * 100.0).fillna(
        0.0
    )

    drawdown_series = [
        CurvePoint(
            timestamp=equity_curve[i].timestamp,
            value=round(-float(dd_pct_series.iloc[i]), 4),
        )
        for i in range(len(equity_curve))
    ]

    final_equity = float(eq_series.iloc[-1])
    net_profit = final_equity - initial_capital
    total_return_pct = (final_equity / initial_capital - 1.0) * 100.0

    elapsed_seconds = max(0, equity_curve[-1].timestamp - equity_curve[0].timestamp)
    elapsed_years = elapsed_seconds / (365.25 * 86400.0)
    if final_equity <= 0:
        cagr_pct = -100.0
    elif elapsed_years >= 1.0 / 365.25:
        cagr_pct = ((final_equity / initial_capital) ** (1.0 / elapsed_years) - 1.0) * 100.0
    else:
        cagr_pct = total_return_pct

    returns = eq_series.pct_change().replace([np.inf, -np.inf], np.nan).dropna()
    periods_per_year = _PERIODS_PER_YEAR.get(timeframe, 252.0)

    if len(returns) > 1:
        ret_arr = returns.to_numpy(dtype=float)
        mean_ret = float(np.mean(ret_arr))
        std_ret = float(np.std(ret_arr, ddof=1))
        sharpe_ratio = (
            (mean_ret / std_ret * math.sqrt(periods_per_year)) if std_ret > 1e-12 else 0.0
        )

        downside = np.minimum(ret_arr, 0.0)
        downside_rms = float(np.sqrt(np.mean(np.square(downside))))
        sortino_ratio = (
            (mean_ret / downside_rms * math.sqrt(periods_per_year)) if downside_rms > 1e-12 else 0.0
        )
    else:
        sharpe_ratio = 0.0
        sortino_ratio = 0.0

    max_drawdown_pct = float(dd_pct_series.max()) if not dd_pct_series.empty else 0.0
    wins = sum(1 for t in trades if t.net_pnl > 0)
    win_rate_pct = (wins / len(trades) * 100.0) if trades else 0.0
    gross_profit = sum(t.net_pnl for t in trades if t.net_pnl > 0)
    gross_loss = abs(sum(t.net_pnl for t in trades if t.net_pnl < 0))
    profit_factor = (
        (gross_profit / gross_loss)
        if gross_loss > 1e-9
        else (round(gross_profit, 4) if gross_profit > 0 else 0.0)
    )

    metrics = BacktestMetrics(
        initial_capital=round(initial_capital, 2),
        final_equity=round(_finite(final_equity, initial_capital), 2),
        net_profit=round(_finite(net_profit, 0.0), 2),
        total_return_pct=round(_finite(total_return_pct, 0.0), 4),
        cagr_pct=round(_finite(cagr_pct, 0.0), 4),
        sharpe_ratio=round(_finite(sharpe_ratio, 0.0), 4),
        sortino_ratio=round(_finite(sortino_ratio, 0.0), 4),
        max_drawdown_pct=round(_finite(max_drawdown_pct, 0.0), 4),
        win_rate_pct=round(_finite(win_rate_pct, 0.0), 2),
        profit_factor=round(_finite(profit_factor, 0.0), 4),
        total_trades=len(trades),
        total_fills=len(fills),
        total_commission=round(_finite(total_commission, 0.0), 4),
    )

    return BacktestResult(
        symbol=symbol.strip().upper(),
        timeframe=timeframe,
        commission_model=commission_model,
        slippage_bps=slippage_bps,
        metrics=metrics,
        equity_curve=equity_curve,
        drawdown_series=drawdown_series,
        trades=trades,
        fills=fills,
        logs=context.logs,
    )
