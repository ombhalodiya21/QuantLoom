'use client'

import { useEffect, useRef, useState } from 'react'
import {
  AreaSeries,
  ColorType,
  createChart,
  type UTCTimestamp,
} from 'lightweight-charts'
import { BarChart3, TrendingDown, TrendingUp } from 'lucide-react'
import type { BacktestRunResponse, CurvePoint } from '@/lib/types'
import { useTheme } from '../ThemeProvider'

interface TearSheetViewProps {
  result: BacktestRunResponse | null
  loading: boolean
  error: string | null
  compact?: boolean
}

function formatEpochUtc(ts: number): string {
  return new Date(ts * 1000).toISOString().replace('T', ' ').slice(0, 16)
}

function CurvePanel({
  title,
  points,
  lineColor,
  topFillColor,
  bottomFillColor,
  suffix = '',
  heightClass,
}: {
  title: string
  points: CurvePoint[]
  lineColor: string
  topFillColor: string
  bottomFillColor: string
  suffix?: string
  heightClass: string
}) {
  const containerRef = useRef<HTMLDivElement | null>(null)
  const { theme } = useTheme()

  useEffect(() => {
    const el = containerRef.current
    if (!el || points.length === 0) return

    const isDark = theme === 'dark'
    const chart = createChart(el, {
      layout: {
        background: { type: ColorType.Solid, color: isDark ? '#0D1117' : '#F8FAFC' },
        textColor: isDark ? '#94A3B8' : '#475569',
        fontFamily: 'JetBrains Mono, ui-monospace, monospace',
        attributionLogo: true,
      },
      grid: {
        vertLines: { color: isDark ? '#1E293B' : '#E2E8F0' },
        horzLines: { color: isDark ? '#1E293B' : '#E2E8F0' },
      },
      rightPriceScale: {
        borderColor: isDark ? '#30363D' : '#CBD5E1',
      },
      timeScale: {
        borderColor: isDark ? '#30363D' : '#CBD5E1',
        timeVisible: true,
      },
      autoSize: true,
    })

    const series = chart.addSeries(AreaSeries, {
      lineColor,
      topColor: topFillColor,
      bottomColor: bottomFillColor,
      lineWidth: 2,
      priceFormat:
        suffix === '%'
          ? {
              type: 'custom',
              formatter: (price: number) => `${price.toFixed(2)}%`,
            }
          : {
              type: 'price',
              precision: 2,
              minMove: 0.01,
            },
    })

    series.setData(
      points.map((pt) => ({
        time: pt.timestamp as UTCTimestamp,
        value: pt.value,
      }))
    )
    chart.timeScale().fitContent()

    const observer = new ResizeObserver(() => {
      if (el.clientWidth > 0 && el.clientHeight > 0) {
        chart.applyOptions({ width: el.clientWidth, height: el.clientHeight })
      }
    })
    observer.observe(el)

    return () => {
      observer.disconnect()
      chart.remove()
    }
  }, [bottomFillColor, lineColor, points, suffix, theme, topFillColor])

  return (
    <div className="flex flex-col rounded-md border border-[var(--ql-border)] bg-[var(--ql-bg)] p-2">
      <div className="mb-1 flex items-center justify-between text-[11px] font-mono">
        <span className="font-semibold text-[var(--ql-text)]">{title}</span>
        {points.length > 0 && (
          <span style={{ color: lineColor }}>
            {points[points.length - 1].value.toLocaleString(undefined, {
              maximumFractionDigits: 2,
            })}
            {suffix}
          </span>
        )}
      </div>
      <div ref={containerRef} className={`${heightClass} w-full`} />
    </div>
  )
}

export function TearSheetView({
  result,
  loading,
  error,
  compact = false,
}: TearSheetViewProps) {
  const [tableMode, setTableMode] = useState<'fills' | 'trades'>('fills')

  if (loading) {
    return (
      <div className="space-y-3 p-1">
        <div className="font-mono text-xs text-[var(--ql-muted)]">
          Running sandboxed event-driven replay (t -&gt; t+1 execution)...
        </div>
        <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 xl:grid-cols-8">
          {Array.from({ length: 8 }).map((_, idx) => (
            <div
              key={idx}
              className="h-12 animate-pulse rounded border border-[var(--ql-border)] bg-[var(--ql-bg)]"
            />
          ))}
        </div>
        <div className="grid gap-3 lg:grid-cols-2">
          <div className="h-40 animate-pulse rounded border border-[var(--ql-border)] bg-[var(--ql-bg)]" />
          <div className="h-40 animate-pulse rounded border border-[var(--ql-border)] bg-[var(--ql-bg)]" />
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="rounded-md border border-[#D97706]/50 bg-[#D97706]/10 p-3 font-mono text-xs text-[#D97706]">
        <div className="font-semibold uppercase">Backtest Rejected</div>
        <pre className="mt-1.5 overflow-x-auto whitespace-pre-wrap font-mono text-[11px] leading-relaxed text-[var(--ql-text)]">
          {error}
        </pre>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="flex h-full flex-col items-center justify-center gap-1.5 text-center font-mono text-xs text-[var(--ql-muted)]">
        <BarChart3 className="h-5 w-5 text-[#06B6D4]" />
        <p>Configure symbol/parameters above and click Run Backtest to generate an institutional Tear Sheet.</p>
      </div>
    )
  }

  const { metrics } = result
  const returnPositive = metrics.total_return_pct >= 0

  const kpiCards = [
    {
      label: 'Total Return',
      value: `${metrics.total_return_pct >= 0 ? '+' : ''}${metrics.total_return_pct.toFixed(2)}%`,
      accent: returnPositive ? 'text-[#06B6D4]' : 'text-[#D97706]',
    },
    {
      label: 'CAGR',
      value: `${metrics.cagr_pct >= 0 ? '+' : ''}${metrics.cagr_pct.toFixed(2)}%`,
      accent: metrics.cagr_pct >= 0 ? 'text-[#06B6D4]' : 'text-[#D97706]',
    },
    {
      label: 'Sharpe (Ann.)',
      value: metrics.sharpe_ratio.toFixed(2),
      accent: metrics.sharpe_ratio >= 1 ? 'text-[#06B6D4]' : 'text-[var(--ql-text)]',
    },
    {
      label: 'Sortino',
      value: metrics.sortino_ratio.toFixed(2),
      accent: metrics.sortino_ratio >= 1 ? 'text-[#06B6D4]' : 'text-[var(--ql-text)]',
    },
    {
      label: 'Max Drawdown',
      value: `-${metrics.max_drawdown_pct.toFixed(2)}%`,
      accent: 'text-[#D97706]',
    },
    {
      label: 'Win Rate',
      value: `${metrics.win_rate_pct.toFixed(1)}%`,
      accent: metrics.win_rate_pct >= 50 ? 'text-[#06B6D4]' : 'text-[var(--ql-text)]',
    },
    {
      label: 'Profit Factor',
      value: metrics.profit_factor.toFixed(2),
      accent: metrics.profit_factor >= 1.2 ? 'text-[#06B6D4]' : 'text-[var(--ql-text)]',
    },
    {
      label: 'Trades / Fees',
      value: `${metrics.total_trades} / ${metrics.total_commission.toFixed(2)}`,
      accent: 'text-[var(--ql-text)]',
    },
  ]

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono text-[var(--ql-muted)]">
        <div className="flex items-center gap-2">
          {returnPositive ? (
            <TrendingUp className="h-3.5 w-3.5 text-[#06B6D4]" />
          ) : (
            <TrendingDown className="h-3.5 w-3.5 text-[#D97706]" />
          )}
          <span className="font-semibold text-[var(--ql-text)]">
            {result.symbol} ({result.timeframe})
          </span>
          <span>
            • Equity {metrics.initial_capital.toLocaleString()} -&gt;{' '}
            {metrics.final_equity.toLocaleString()} ({metrics.net_profit >= 0 ? '+' : ''}
            {metrics.net_profit.toFixed(2)})
          </span>
        </div>
        <span>
          Model: {result.commission_model} • Slip: {result.slippage_bps} bps • Fills: {metrics.total_fills}
        </span>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4 xl:grid-cols-8">
        {kpiCards.map((card) => (
          <div
            key={card.label}
            className="rounded border border-[var(--ql-border)] bg-[var(--ql-bg)] px-2.5 py-1.5"
          >
            <div className="text-[10px] font-medium uppercase tracking-wider text-[var(--ql-muted)]">
              {card.label}
            </div>
            <div className={`mt-0.5 font-mono text-sm font-semibold ${card.accent}`}>
              {card.value}
            </div>
          </div>
        ))}
      </div>

      {/* Equity Curve & Drawdown Charts */}
      <div className="grid gap-3 lg:grid-cols-2">
        <CurvePanel
          title="Equity Curve"
          points={result.equity_curve}
          lineColor="#06B6D4"
          topFillColor="rgba(6, 182, 212, 0.28)"
          bottomFillColor="rgba(6, 182, 212, 0.02)"
          heightClass={compact ? 'h-40' : 'h-56'}
        />
        <CurvePanel
          title="Drawdown (%)"
          points={result.drawdown_series}
          lineColor="#D97706"
          topFillColor="rgba(217, 119, 6, 0.28)"
          bottomFillColor="rgba(217, 119, 6, 0.02)"
          suffix="%"
          heightClass={compact ? 'h-40' : 'h-56'}
        />
      </div>

      {/* Trade & Fill Tables */}
      <div className="rounded-md border border-[var(--ql-border)] bg-[var(--ql-bg)]">
        <div className="flex items-center justify-between border-b border-[var(--ql-border)] px-3 py-1.5 text-xs">
          <div className="flex items-center gap-1">
            <button
              type="button"
              onClick={() => setTableMode('fills')}
              className={`rounded px-2 py-0.5 font-mono text-[11px] ${
                tableMode === 'fills'
                  ? 'bg-[#2563EB] text-white'
                  : 'text-[var(--ql-muted)] hover:text-[var(--ql-text)]'
              }`}
            >
              Fill Log ({result.fills.length})
            </button>
            <button
              type="button"
              onClick={() => setTableMode('trades')}
              className={`rounded px-2 py-0.5 font-mono text-[11px] ${
                tableMode === 'trades'
                  ? 'bg-[#2563EB] text-white'
                  : 'text-[var(--ql-muted)] hover:text-[var(--ql-text)]'
              }`}
            >
              Closed Trades ({result.trades.length})
            </button>
          </div>
          <span className="font-mono text-[10px] text-[var(--ql-muted)]">
            Zero Look-Ahead: t signals execute at t+1 open
          </span>
        </div>

        <div className="max-h-52 overflow-auto p-2 font-mono text-[11px]">
          {tableMode === 'fills' ? (
            result.fills.length === 0 ? (
              <p className="p-2 text-[var(--ql-muted)]">No fills executed in this backtest run.</p>
            ) : (
              <table className="w-full text-left">
                <thead className="border-b border-[var(--ql-border)] text-[var(--ql-muted)]">
                  <tr>
                    <th className="py-1 pr-2">Time (UTC)</th>
                    <th className="py-1 pr-2">Side</th>
                    <th className="py-1 pr-2">Type</th>
                    <th className="py-1 pr-2 text-right">Qty</th>
                    <th className="py-1 pr-2 text-right">Fill Price</th>
                    <th className="py-1 pr-2 text-right">Commission</th>
                    <th className="py-1 text-right">Slippage</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--ql-border)]">
                  {result.fills.map((fill) => (
                    <tr key={`${fill.order_id}-${fill.timestamp}`}>
                      <td className="py-1 pr-2 text-[var(--ql-muted)]">
                        {formatEpochUtc(fill.timestamp)}
                      </td>
                      <td
                        className={`py-1 pr-2 font-semibold ${
                          fill.side === 'BUY' ? 'text-[#06B6D4]' : 'text-[#D97706]'
                        }`}
                      >
                        {fill.side}
                      </td>
                      <td className="py-1 pr-2">{fill.order_type}</td>
                      <td className="py-1 pr-2 text-right">{fill.qty.toFixed(4)}</td>
                      <td className="py-1 pr-2 text-right">{fill.price.toFixed(2)}</td>
                      <td className="py-1 pr-2 text-right">{fill.commission.toFixed(4)}</td>
                      <td className="py-1 text-right">{fill.slippage_cost.toFixed(4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )
          ) : result.trades.length === 0 ? (
            <p className="p-2 text-[var(--ql-muted)]">No completed round-trip trades closed.</p>
          ) : (
            <table className="w-full text-left">
              <thead className="border-b border-[var(--ql-border)] text-[var(--ql-muted)]">
                <tr>
                  <th className="py-1 pr-2">#</th>
                  <th className="py-1 pr-2">Entry (UTC)</th>
                  <th className="py-1 pr-2">Exit (UTC)</th>
                  <th className="py-1 pr-2 text-right">Qty</th>
                  <th className="py-1 pr-2 text-right">Entry Px</th>
                  <th className="py-1 pr-2 text-right">Exit Px</th>
                  <th className="py-1 pr-2 text-right">Net P&amp;L</th>
                  <th className="py-1 text-right">Return %</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--ql-border)]">
                {result.trades.map((tr) => (
                  <tr key={tr.trade_id}>
                    <td className="py-1 pr-2 text-[var(--ql-muted)]">{tr.trade_id}</td>
                    <td className="py-1 pr-2 text-[var(--ql-muted)]">
                      {formatEpochUtc(tr.entry_time)}
                    </td>
                    <td className="py-1 pr-2 text-[var(--ql-muted)]">
                      {formatEpochUtc(tr.exit_time)}
                    </td>
                    <td className="py-1 pr-2 text-right">{tr.qty.toFixed(4)}</td>
                    <td className="py-1 pr-2 text-right">{tr.entry_price.toFixed(2)}</td>
                    <td className="py-1 pr-2 text-right">{tr.exit_price.toFixed(2)}</td>
                    <td
                      className={`py-1 pr-2 text-right font-semibold ${
                        tr.net_pnl >= 0 ? 'text-[#06B6D4]' : 'text-[#D97706]'
                      }`}
                    >
                      {tr.net_pnl >= 0 ? '+' : ''}
                      {tr.net_pnl.toFixed(2)}
                    </td>
                    <td
                      className={`py-1 text-right font-semibold ${
                        tr.return_pct >= 0 ? 'text-[#06B6D4]' : 'text-[#D97706]'
                      }`}
                    >
                      {tr.return_pct >= 0 ? '+' : ''}
                      {tr.return_pct.toFixed(2)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
