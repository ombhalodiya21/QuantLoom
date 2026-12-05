import type { OHLCVBar } from '@/lib/types'

export interface IndicatorPoint {
  time: number
  value: number
}

export function computeSMA(bars: OHLCVBar[], period: number): IndicatorPoint[] {
  if (bars.length < period || period <= 0) return []
  const points: IndicatorPoint[] = []
  let windowSum = 0

  for (let i = 0; i < bars.length; i += 1) {
    windowSum += bars[i].close
    if (i >= period) {
      windowSum -= bars[i - period].close
    }
    if (i >= period - 1) {
      points.push({
        time: bars[i].timestamp,
        value: Number((windowSum / period).toFixed(4)),
      })
    }
  }
  return points
}

export function computeEMA(bars: OHLCVBar[], period: number): IndicatorPoint[] {
  if (bars.length === 0 || period <= 0) return []
  const alpha = 2 / (period + 1)
  let ema = bars[0].close
  const points: IndicatorPoint[] = []

  for (let i = 0; i < bars.length; i += 1) {
    const close = bars[i].close
    ema = i === 0 ? close : close * alpha + ema * (1 - alpha)
    points.push({
      time: bars[i].timestamp,
      value: Number(ema.toFixed(4)),
    })
  }
  return points
}

export function computeVWAP(bars: OHLCVBar[]): IndicatorPoint[] {
  if (bars.length === 0) return []
  let cumulativePV = 0
  let cumulativeVol = 0
  const points: IndicatorPoint[] = []

  for (const bar of bars) {
    const typical = (bar.high + bar.low + bar.close) / 3
    const vol = Math.max(0, bar.volume)
    cumulativePV += typical * vol
    cumulativeVol += vol
    const value = cumulativeVol > 0 ? cumulativePV / cumulativeVol : typical
    points.push({
      time: bar.timestamp,
      value: Number(value.toFixed(4)),
    })
  }
  return points
}
