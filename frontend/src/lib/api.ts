import type {
  AiStrategistProgressEvent,
  AiStrategistRequest,
  AiStrategistResponse,
  BacktestRunRequest,
  BacktestRunResponse,
  BrokerCredentialSummary,
  EnvironmentMode,
  HealthResponse,
  KillSwitchResponse,
  MarketCandlesResponse,
  MarketProviderName,
  MarketTimeframe,
  PaperAccountSnapshot,
  PaperBrokerMode,
  PaperCurrency,
  PaperOrder,
  PaperOrderCreateRequest,
  PaperResetRequest,
  PaperStrategyRun,
  ProviderStatus,
  RiskKillSwitchResponse,
  SystemTelemetryResponse,
  WorkspaceSnapshot,
} from './types'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    cache: 'no-store',
  })

  if (!response.ok) {
    let detail = `API ${response.status}: ${response.statusText}`
    try {
      const payload = (await response.json()) as { detail?: string }
      if (payload?.detail) detail = payload.detail
    } catch {
      // Ignore non-JSON error body
    }
    throw new Error(detail)
  }

  return (await response.json()) as T
}

export function getQuotesWebSocketUrl(symbols: string[]): string {
  const wsBase = API_BASE_URL.replace(/^http/i, 'ws').replace(/\/+$/, '')
  const query = encodeURIComponent(symbols.join(','))
  return `${wsBase}/ws/quotes?symbols=${query}`
}

export function fetchHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>('/health')
}

export function fetchMarketProviders(): Promise<ProviderStatus[]> {
  return requestJson<ProviderStatus[]>('/api/v1/markets/providers')
}

export function fetchMarketCandles(
  symbol: string,
  timeframe: MarketTimeframe = '1h',
  provider: MarketProviderName = 'auto',
): Promise<MarketCandlesResponse> {
  const params = new URLSearchParams({
    symbol,
    timeframe,
    provider,
  })
  return requestJson<MarketCandlesResponse>(`/api/v1/markets/candles?${params.toString()}`)
}

export function fetchWorkspace(
  environment: EnvironmentMode,
  symbol: string,
): Promise<WorkspaceSnapshot> {
  return requestJson<WorkspaceSnapshot>(
    `/api/v1/workspace/${environment}?symbol=${encodeURIComponent(symbol)}`,
  )
}

export function resetKillSwitch(environment: EnvironmentMode): Promise<KillSwitchResponse> {
  return requestJson<KillSwitchResponse>(`/api/v1/kill-switch/reset/${environment}`, {
    method: 'POST',
  })
}

export function runBacktest(payload: BacktestRunRequest): Promise<BacktestRunResponse> {
  return requestJson<BacktestRunResponse>('/api/v1/backtest/run', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function fetchPaperAccount(): Promise<PaperAccountSnapshot> {
  return requestJson<PaperAccountSnapshot>('/api/v1/paper/account')
}

export function resetPaperAccount(payload: PaperResetRequest): Promise<PaperAccountSnapshot> {
  return requestJson<PaperAccountSnapshot>('/api/v1/paper/reset', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function switchPaperBrokerMode(
  brokerMode: PaperBrokerMode,
  currency?: PaperCurrency
): Promise<PaperAccountSnapshot> {
  return requestJson<PaperAccountSnapshot>('/api/v1/paper/mode', {
    method: 'POST',
    body: JSON.stringify({ broker_mode: brokerMode, currency }),
  })
}

export function submitPaperOrder(payload: PaperOrderCreateRequest): Promise<PaperOrder> {
  return requestJson<PaperOrder>('/api/v1/paper/orders', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function cancelPaperOrder(
  orderId: string,
  apiKey = '',
  apiSecret = ''
): Promise<PaperOrder> {
  const qs = new URLSearchParams()
  if (apiKey) qs.set('api_key', apiKey)
  if (apiSecret) qs.set('api_secret', apiSecret)
  const suffix = qs.toString() ? `?${qs.toString()}` : ''
  return requestJson<PaperOrder>(`/api/v1/paper/orders/${encodeURIComponent(orderId)}${suffix}`, {
    method: 'DELETE',
  })
}

export function fetchPaperStrategies(): Promise<PaperStrategyRun[]> {
  return requestJson<PaperStrategyRun[]>('/api/v1/paper/strategies')
}

export function deployPaperStrategy(payload: {
  symbol: string
  timeframe: MarketTimeframe
  broker_mode: PaperBrokerMode
  code: string
  api_key?: string
  api_secret?: string
}): Promise<PaperStrategyRun> {
  return requestJson<PaperStrategyRun>('/api/v1/paper/strategies', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function pausePaperStrategy(runId: string): Promise<PaperStrategyRun> {
  return requestJson<PaperStrategyRun>(
    `/api/v1/paper/strategies/${encodeURIComponent(runId)}/pause`,
    { method: 'POST' }
  )
}

export function resumePaperStrategy(runId: string): Promise<PaperStrategyRun> {
  return requestJson<PaperStrategyRun>(
    `/api/v1/paper/strategies/${encodeURIComponent(runId)}/resume`,
    { method: 'POST' }
  )
}

export function stopPaperStrategy(runId: string): Promise<PaperStrategyRun> {
  return requestJson<PaperStrategyRun>(
    `/api/v1/paper/strategies/${encodeURIComponent(runId)}/stop`,
    { method: 'POST' }
  )
}

export function getStrategyLogsWebSocketUrl(runId: string): string {
  const wsBase = API_BASE_URL.replace(/^http/i, 'ws').replace(/\/+$/, '')
  return `${wsBase}/ws/logs/${encodeURIComponent(runId)}`
}

export function triggerRiskKillSwitch(payload: {
  reason: string
  flatten_positions?: boolean
  confirm_flatten?: boolean
  environment?: EnvironmentMode
}): Promise<RiskKillSwitchResponse> {
  return requestJson<RiskKillSwitchResponse>('/api/v1/risk/kill-switch', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function resetRiskKillSwitch(): Promise<{ halted: boolean; message: string; timestamp: string }> {
  return requestJson<{ halted: boolean; message: string; timestamp: string }>(
    '/api/v1/risk/kill-switch/reset',
    { method: 'POST' }
  )
}

export function saveBrokerCredentials(payload: {
  broker_id: string
  environment: 'testnet' | 'live' | 'prod'
  api_key?: string
  api_secret?: string
  consumer_key?: string
  access_token?: string
  whitelisted_static_ip?: string | null
}): Promise<BrokerCredentialSummary> {
  return requestJson<BrokerCredentialSummary>('/api/v1/brokers/credentials', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function fetchSystemTelemetry(refresh = false): Promise<SystemTelemetryResponse> {
  const qs = refresh ? '?refresh=true' : ''
  return requestJson<SystemTelemetryResponse>(`/api/v1/system/telemetry${qs}`)
}

export async function streamAiStrategist(
  payload: AiStrategistRequest,
  onProgress: (evt: AiStrategistProgressEvent) => void,
  signal?: AbortSignal,
): Promise<AiStrategistResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/ai-strategist/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
    signal,
    cache: 'no-store',
  })

  if (!response.ok || !response.body) {
    throw new Error(`AI Strategist API ${response.status}: ${response.statusText}`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let finalResult: AiStrategistResponse | null = null

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })

    const chunks = buffer.split('\n\n')
    buffer = chunks.pop() ?? ''

    for (const chunk of chunks) {
      let eventName = 'message'
      const dataLines: string[] = []
      for (const line of chunk.split('\n')) {
        if (line.startsWith('event:')) {
          eventName = line.slice(6).trim()
        } else if (line.startsWith('data:')) {
          dataLines.push(line.slice(5).trim())
        }
      }
      if (dataLines.length === 0) continue
      const parsed = JSON.parse(dataLines.join('\n')) as unknown
      if (eventName === 'progress') {
        onProgress(parsed as AiStrategistProgressEvent)
      } else if (eventName === 'result') {
        finalResult = parsed as AiStrategistResponse
      } else if (eventName === 'error') {
        const errPayload = parsed as { detail?: string }
        throw new Error(errPayload.detail || 'AI Strategist validation failed.')
      }
    }
  }

  if (!finalResult) {
    throw new Error('AI Strategist stream ended without a validation scorecard.')
  }
  return finalResult
}
