# Exchange REST coordination

## Strategy recovery during throttling

Exchange cooldowns preserve the strategy's desired `running` state. Runtime
rate-limit failures do not count toward the repeated-failure stop threshold.
Startup throttling persists an epoch-scoped `startup_cooldown` record in the
existing runtime-state table (run ID zero); controllers and distributed evaluators
wait before starting again. A deferred start does not consume a command attempt,
and startup receives its normal readiness budget after the cooldown expires.
The REST guard remains authoritative if the exchange extends the cooldown.

Manual stops and newer runtime generations fence recovery. Authentication,
configuration and other terminal failures retain their existing stop policy.
Recovery rechecks account requirements and data readiness, retains run/order
idempotency, and does not cancel resting grid orders solely because of throttling.
No running strategy is guaranteed timely local risk execution while its required
exchange data or private REST operations are unavailable.

Deploy the same backend revision to trading and evaluator workers. Previously
stopped strategies are not automatically reactivated: an operator must explicitly
start those strategies again after deployment.

Reviewed against official documentation on 2026-11-28. The implementation supplements existing transports; it never resends an HTTP request automatically.

| Venue | Official behavior used by the guard |
| --- | --- |
| [OKX](https://www.okx.com/docs-v5/en/#overview-rate-limits) | `50011` defers the affected endpoint; `50061` shares cooldown across new/amend order endpoints for the credential, excluding cancellation. Account configuration reads use a conservative two requests/second ceiling. |
| [Bybit](https://bybit-exchange.github.io/docs/v5/rate-limit) | `10006` limits an account endpoint. HTTP 429 defers venue REST traffic. HTTP 403 containing `access too frequent` establishes at least ten minutes of IP cooldown. Other 403 responses are not classified as bans. Read remaining/reset headers. |
| [Bitget](https://www.bitget.com/docs/classic/rest-api) | Recognize HTTP/body 429. Ordinary business errors and ambiguous order timeout code `40010` are not treated as quota exhaustion. |
| [Gate](https://www.gate.com/docs/developers/apiv4/en/) | Recognize HTTP 429, `TOO_MANY_REQUESTS`, and `CONCURRENCY_LIMIT_EXCEEDED`. Read remaining/reset headers. |
| [HTX spot](https://huobiapi.github.io/docs/spot/v1/en/) / [derivatives](https://huobiapi.github.io/docs/usdt_swap/v1/en/) | Recognize documented frequency errors and `1032`; read X-HB and derivatives remaining/reset headers. Legacy derivatives separate read/trade and contract-family cooldowns; V5 uses endpoint cooldowns. Known POST queries count as reads. |

`Retry-After` and future reset timestamps take precedence. With no usable deadline, endpoint fallback cooldowns are OKX 2s, Bybit/Bitget 1s, Gate 10s, HTX 3s, plus 100ms. Repeated responses can extend but never shorten an existing cooldown. Normalized paths prevent changing an order ID from bypassing the same endpoint cooldown. Account coordination identifiers use HMAC-SHA256 with the high-entropy API key as the MAC key and a fixed, domain-separated message. This is not password storage: raw credentials never enter Redis keys, and identifiers stay consistent across workers and restarts without a process-local random salt.

Upgrade all coordinating workers together: older plain-hash account identifiers do not share endpoint cooldowns with the new identifiers. IP cooldowns and shared read budgets keep their existing keys. No durable trading records or credentials are rewritten.

Each venue has two shared read budgets: public market data and authenticated reads, defaulting to five requests/second **per lane across processes**, not per strategy. Configure `OKX_REST_READS_PER_SECOND`, `BYBIT_REST_READS_PER_SECOND`, `BITGET_REST_READS_PER_SECOND`, `GATE_REST_READS_PER_SECOND`, and `HTX_REST_READS_PER_SECOND`. Brief congestion waits up to two seconds; longer congestion returns a rate-limit error before sending HTTP. Writes do not consume the read budget. Endpoint cooldowns include the method and credential, so an unrelated query/account/cancel is not blocked; actual IP cooldowns include writes. Live and demo are separated.

All processes sharing an outbound IP should use the same `EXCHANGE_REST_REDIS_URL` and `EXCHANGE_REST_NAMESPACE`. An empty URL defaults to jobs Redis when configured; standalone deployments without Redis only coordinate locally. A configured coordinator outage defers requests. These conservative request-count budgets do not fully model every UID, endpoint weight, VIP tier, multiple API keys belonging to one UID, WS quotas, or traffic outside QuantLoom.

Coverage includes native public candles/quotes, BaseRestClient account/trading REST, public order books and contract metadata, derivative-report enrichment, Gate native candles and Bitget Reality candles. Non-crypto broker hosts are unaffected. Rate-limited K-line requests are not immediately retried or marked as invalid symbols. When a fill is known but its fee query is limited, return the known fill with missing fee evidence for subsequent reconciliation. Successful orders remain successful even if publishing quota feedback fails; mixed batch responses retain their per-order results.

Deploy the backend and restart API/market-data/trading workers to apply the code and environment settings. No database migration is needed. Already active exchange bans must expire; this does not bypass restrictions or guarantee uninterrupted execution during a ban.

## ä¸­æ–‡è¯´æ˜Ž

å·²æŒ‰ä¸Šè¡¨å®˜æ–¹æ–‡æ¡£æŽ¥å…¥ OKXã€Bybitã€Bitgetã€Gateã€HTXã€‚å„äº¤æ˜“æ‰€ç‹¬ç«‹è®¡ç®—ï¼›å…¬å…±è¡Œæƒ…ä¸Žè´¦æˆ·è¯»å–åˆ†åˆ«å…±äº«é¢„ç®—ï¼Œé»˜è®¤æ¯ç»„æ¯ç§’ 5 æ¬¡ï¼Œæ”¯æŒä¸Šè¿°çŽ¯å¢ƒå˜é‡è°ƒæ•´ã€‚å®ƒæ˜¯ä¿å®ˆçš„è¯·æ±‚æ¬¡æ•°æŽ§åˆ¶ï¼Œä¸æ˜¯äº¤æ˜“æ‰€å…¨éƒ¨æƒé‡ã€UIDã€VIP æˆ– WebSocket é™é¢çš„å®Œæ•´æ¨¡åž‹ã€‚

é™æµåŽéµå¾ª `Retry-After`ã€å‰©ä½™é¢åº¦å’Œæ¢å¤æ—¶é—´ï¼›æ²¡æœ‰æœ‰æ•ˆæ¢å¤æ—¶é—´æ—¶ä½¿ç”¨è¡¨è¿°çš„çŸ­æš‚å†·å´ã€‚æ™®é€šæŽ¥å£é™æµæŒ‰è´¦æˆ·ã€æ–¹æ³•å’ŒæŽ¥å£éš”ç¦»ï¼Œé¿å…å½±å“å…¶ä»–è´¦æˆ·æˆ–æ— å…³æ’¤å•æŽ¥å£ã€‚æ˜Žç¡®çš„ IP é™åˆ¶ä¼šæš‚åœè¯¥èŒƒå›´å†…çš„å†™è¯·æ±‚ï¼›Bybit çš„æ™®é€š 403 ä¸ç­‰äºŽ IP å°ç¦ã€‚

è¡Œæƒ…è¯·æ±‚å—é™åŽä¸è¿žç»­é‡è¯•ã€ä¸è¯¯æŠ¥æ— æ•ˆå¸ç§ã€‚å·²ç»ç¡®è®¤çš„æˆäº¤ä»ç„¶ä¿ç•™ï¼›æ‰‹ç»­è´¹æš‚æ—¶å–ä¸åˆ°æ—¶äº¤ç»™åŽç»­å¯¹è´¦è¡¥é½ï¼Œä¸å½“ä½œå·²ç¡®è®¤é›¶æ‰‹ç»­è´¹ã€‚æˆåŠŸä¸‹å•ä¸ä¼šå› ä¸ºè®°å½•é™æµåé¦ˆå¤±è´¥è€Œå˜æˆå¤±è´¥ï¼Œä¹Ÿæ²¡æœ‰æ–°å¢žä¸‹å•è‡ªåŠ¨é‡è¯•ã€‚

å¤šè¿›ç¨‹ã€å¤šéƒ¨ç½²è‹¥å…±ç”¨å‡ºå£ IPï¼Œå¿…é¡»ä½¿ç”¨ç›¸åŒçš„ Redis åè°ƒåœ°å€å’Œå‘½åç©ºé—´ï¼›æ²¡æœ‰ Redis é…ç½®æ—¶åªèƒ½è¿›ç¨‹å†…åè°ƒã€‚å·²é…ç½®çš„åè°ƒæœåŠ¡ä¸å¯ç”¨æ—¶æš‚ç¼“è¯·æ±‚ã€‚éƒ¨ç½²åŽé‡å¯ç›¸å…³åŽç«¯ã€è¡Œæƒ…å’Œäº¤æ˜“è¿›ç¨‹ï¼Œæ— éœ€æ•°æ®åº“è¿ç§»ï¼›å·²æœ‰å°ç¦ä»éœ€ç­‰å¾…äº¤æ˜“æ‰€è§£é™¤ã€‚

## USD-M WebSocket routing

Binance USD-M live mark-price feeds use `/market/stream`; desktop and mobile
K-line subscriptions use `/market/ws`, and depth subscriptions use `/public/ws`.
The live execution adapter uses `/private/ws/<listenKey>` as specified in the
[user data stream guide](https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/user-data-streams).
This raw subscription preserves the existing event payloads and listen-key
creation/keepalive lifecycle. Demo/testnet private streams use the documented
`wss://demo-fstream.binance.com/ws/<listenKey>` host. Spot subscriptions and the
separate order-placement WebSocket API are unchanged.

See the [routing migration notice](https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/websocket-market-streams/Important-WebSocket-Change-Notice)
and [testnet endpoints](https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/general-info).
A successful handshake alone does not prove market data is arriving. Verify fresh
`public_websocket` prices and candle updates after deployment; REST fallback and
execution reconciliation remain enabled for outages. Deploy backend workers and
both frontend builds together. No database migration is required. Correct routing
removes one cause of excess REST traffic; it does not clear an active IP ban.

## USD-M WebSocket è·¯ç”±

å¸å®‰æ°¸ç»­å®žç›˜ä»·æ ¼ä½¿ç”¨ `/market/stream`ï¼Œæ¡Œé¢ç«¯å’Œç§»åŠ¨ç«¯ K çº¿ä½¿ç”¨ `/market/ws`ï¼Œç›˜å£ä½¿ç”¨
`/public/ws`ã€‚å®žç›˜æˆäº¤è®¢é˜…ä½¿ç”¨ç”¨æˆ·æ•°æ®æ–‡æ¡£è§„å®šçš„ `/private/ws/<listenKey>`ï¼Œä¿ç•™åŽŸæœ‰äº‹ä»¶æ ¼å¼ã€
listenKey åˆ›å»ºä¸Žç»­æœŸé€»è¾‘ï¼›æ¨¡æ‹Ÿå’Œæµ‹è¯•çŽ¯å¢ƒä½¿ç”¨ `demo-fstream.binance.com/ws/<listenKey>`ã€‚
çŽ°è´§è®¢é˜…å’Œç‹¬ç«‹çš„ WebSocket ä¸‹å•æŽ¥å£ä¿æŒä¸å˜ã€‚

éƒ¨ç½²æ—¶ç»Ÿä¸€æ›´æ–°åŽç«¯è¿›ç¨‹åŠä¸¤ä¸ªå‰ç«¯ï¼Œæ— éœ€æ•°æ®åº“è¿ç§»ã€‚è¿žæŽ¥æ¡æ‰‹æˆåŠŸä¸ä»£è¡¨è¡Œæƒ…å·²ç»åˆ°è¾¾ï¼Œéœ€è¦ç¡®è®¤
ä»·æ ¼æ¥æºä¸º `public_websocket` ä¸”æŒç»­æ›´æ–°ï¼Œå¹¶æ£€æŸ¥ K çº¿æŽ¨é€ã€‚REST å…œåº•å’Œæˆäº¤å¯¹è´¦ç»§ç»­ä¿ç•™ï¼›
æ­£ç¡®è·¯ç”±èƒ½æ¶ˆé™¤ä¸€ç±»é¢å¤– REST è¯·æ±‚ï¼Œä½†ä¸ä¼šæå‰è§£é™¤å·²ç»ç”Ÿæ•ˆçš„ IP å°ç¦ã€‚

## Binance incident tracing

Deploy the same backend revision to every API, trading, evaluator, scheduler and
Celery process that can call Binance. Verify that they share
`BINANCE_REST_REDIS_URL` (or the configured jobs Redis fallback) and
`BINANCE_REST_NAMESPACE`. Restarting only the trading process leaves other callers
on their previous code. Fee queries stop their local retries on a rate-limit
exception; missing fees remain pending reconciliation. K-line rate limits do not
start immediate pagination retries or fallback requests. Existing bans must expire.

For a short diagnostic window, set `BINANCE_REST_TRACE_ENABLED=1` with INFO logging
and recreate the relevant containers to load the environment. It defaults to `0`
to avoid high-volume request logs; turn it off after capture. Logs distinguish:

- `event=start`: one transport invocation after guard admission; count these by
  timestamp for per-second request attempts. A transport failure does not prove
  that the request reached Binance or that an order was rejected.
- `event=response`: HTTP status, elapsed milliseconds, and the numeric
  `used_weight_1m` header if present. Weight is not a request count.
- `event=transport_error`: invocation raised before returning a response.
- `event=blocked`: local guard denied the request; no HTTP call was made.

`trace_id` correlates start and outcome; `pid`, process role and container identify
the caller. Do not sum start and response as two requests. Capture all callers;
the sample cannot account for another application sharing the outbound IP.
The trace excludes query strings, API keys, signatures, response bodies and
exception text. Tracing never retries HTTP or alters a successful order result.

## å¸å®‰æ•…éšœè¿½è¸ª

éœ€è¦ç»Ÿä¸€æ›´æ–°ä¼šè®¿é—®å¸å®‰çš„ APIã€äº¤æ˜“ã€ç­–ç•¥è¯„ä¼°ã€è°ƒåº¦å’Œ Celery è¿›ç¨‹ï¼Œå¹¶ç¡®è®¤å®ƒä»¬ä½¿ç”¨åŒä¸€ä¸ª
`BINANCE_REST_REDIS_URL`ï¼ˆæˆ–é»˜è®¤ä»»åŠ¡ Redisï¼‰åŠ `BINANCE_REST_NAMESPACE`ã€‚
åªé‡å¯äº¤æ˜“è¿›ç¨‹ä¸èƒ½æ›´æ–°å…¶ä»–è°ƒç”¨æ–¹ã€‚æ‰‹ç»­è´¹æŸ¥è¯¢é‡åˆ°é™æµç«‹å³ç»“æŸæœ¬è½®é‡è¯•ï¼Œè´¹ç”¨ç•™å¾…å¯¹è´¦ï¼›
K çº¿é™æµä¸ç«‹å³é‡è¯•åˆ†é¡µæˆ–å¤‡ç”¨è¯·æ±‚ã€‚å·²æœ‰å°ç¦ä»éœ€ç­‰å¾…åˆ°æœŸã€‚

éœ€è¦ç»Ÿè®¡æ—¶ï¼Œä¸´æ—¶è®¾ç½® `BINANCE_REST_TRACE_ENABLED=1`ï¼Œä¿æŒ INFO æ—¥å¿—å¹¶é‡å»ºç›¸å…³å®¹å™¨ä½¿çŽ¯å¢ƒå˜é‡ç”Ÿæ•ˆã€‚
é»˜è®¤å…³é—­ï¼Œé‡‡é›†ç»“æŸåŽæ¢å¤ä¸º `0`ã€‚æŒ‰ç§’ç»Ÿè®¡ `event=start`ï¼Œå®ƒè¡¨ç¤ºé€šè¿‡æ£€æŸ¥åŽå¼€å§‹ä¸€æ¬¡ HTTP è°ƒç”¨ï¼›
è¶…æ—¶ä¸ä¿è¯è¯·æ±‚æœªåˆ°è¾¾å¸å®‰ï¼Œä¹Ÿä¸è¯æ˜Žè®¢å•è¢«æ‹’ç»ã€‚`event=response` è®°å½•çŠ¶æ€ç ã€è€—æ—¶å’Œå¸å®‰è¿”å›žçš„åˆ†é’Ÿæƒé‡ï¼Œ
`event=transport_error` è¡¨ç¤ºæœªæ‹¿åˆ°å“åº”ï¼Œ`event=blocked` è¡¨ç¤ºæœ¬åœ°æ‹¦æˆªã€æ²¡æœ‰å‘å‡º HTTP è°ƒç”¨ã€‚
ä¸è¦æŠŠå¼€å§‹å’Œå“åº”å„ç®—ä¸€æ¬¡è¯·æ±‚ï¼Œä¹Ÿä¸è¦æŠŠæƒé‡å½“è¯·æ±‚æ¬¡æ•°ã€‚ç”¨ `trace_id` é…å¯¹ï¼Œç»“åˆè¿›ç¨‹è§’è‰²ã€PID å’Œå®¹å™¨å®šä½æ¥æºã€‚
ç»Ÿè®¡éœ€è¦æ¶µç›–æ‰€æœ‰è°ƒç”¨è¿›ç¨‹ï¼Œä¸åŒ…å«åŒä¸€å‡ºå£ IP ä¸Šå…¶ä»–åº”ç”¨çš„æµé‡ã€‚æ—¥å¿—ä¸è®°å½• URL æŸ¥è¯¢å‚æ•°ã€å¯†é’¥ã€ç­¾åæˆ–å“åº”æ­£æ–‡ã€‚

è´¦æˆ·åè°ƒæ ‡è¯†ä½¿ç”¨ API Key ä½œä¸ºå¯†é’¥çš„ HMAC-SHA256ï¼Œä¸å°†åŽŸå§‹å‡­æ®å†™å…¥ Redis é”®ï¼Œä¸”è·¨è¿›ç¨‹ã€é‡å¯åŽä¿æŒä¸€è‡´ã€‚å‡çº§æ—¶ç»Ÿä¸€æ›´æ–°æ‰€æœ‰å‚ä¸Žåè°ƒçš„è¿›ç¨‹ï¼šæ—§ç‰ˆæ™®é€šå“ˆå¸Œä¸Žæ–°ç‰ˆè´¦æˆ·æ ‡è¯†ä¸å…±äº«æŽ¥å£å†·å´ï¼›IP å†·å´å’Œå…±äº«è¯»å–é¢„ç®—çš„é”®ä¿æŒä¸å˜ï¼Œä¸æ”¹å†™äº¤æ˜“è®°å½•æˆ–å‡­æ®ã€‚


## Cross-venue WebSocket recovery

Public prices use the HTX USDT endpoint `wss://api.hbdm.com/linear-swap-ws`
and native contract topics such as `market.BTC-USDT.detail`. OKX and Bitget
receive text `ping`, and Bybit receives JSON `op=ping`, every 20 seconds.
Missing application pong or startup acknowledgement closes the socket and uses
bounded reconnect backoff; valid prices, not a TCP handshake, establish public
feed readiness. REST fallback remains subject to existing cache and request guards.

OKX, Bybit, Bitget and HTX private streams wait for the expected subscription
acknowledgements after authentication. Rejections and 30-second startup timeouts
report an unavailable stream, leaving REST reconciliation active. HTX waits for
both isolated and cross-margin fill channels. Bitget reuses REST account-mode
resolution: Classic V2 subscribes to `orders` and UTA V3 to `fill`. An unfilled
Classic order's requested size is not treated as a fill; cumulative fills retain
native instrument identity and use the existing reconciliation ledger.

Desktop and mobile candle streams retain same-venue REST fallback during network
failure and retry with 5/10/20/40/60-second backoff. Only valid candle data ends
recovery. Explicit invalid-subscription responses and unsupported intervals stay
on REST until the user changes context. Disconnecting cancels retries. Order-book
recovery discards queued stale snapshots and reports live again after a valid
new snapshot. Updates are frame-coalesced without interpolating fictitious trades.
Exchange candle publication cadence still limits visible price changes; Binance
spot ordinary candle streams publish approximately every two seconds, while
USD-M candle streams publish approximately every 250 ms when data exists.

These changes require backend/trading-worker and frontend deployment. They do not
submit trades, clear bans, bypass freshness safeguards or replace REST fill
reconciliation. Contract tests cover recovery and protocol handling; live private
account connectivity still requires deployment validation.

## è·¨äº¤æ˜“æ‰€ WebSocket æ¢å¤

HTX USDT åˆçº¦ä»·æ ¼è®¢é˜…æ”¹ä¸º `linear-swap-ws` å’Œ `market.BTC-USDT.detail` ç­‰åŽŸç”Ÿæ ‡çš„é¢‘é“ã€‚
OKXã€Bitget è¡¥é½æ–‡æœ¬å¿ƒè·³ï¼ŒBybit è¡¥é½ JSON å¿ƒè·³ï¼›å¿ƒè·³æˆ–å¯åŠ¨ç¡®è®¤è¶…æ—¶åŽæ–­çº¿é€€é¿é‡è¿žã€‚
å…¬å…±è¡Œæƒ…æ”¶åˆ°æœ‰æ•ˆä»·æ ¼æ‰æŠ¥å‘Šè¿žæŽ¥å°±ç»ªï¼ŒREST å…œåº•ç»§ç»­ä½¿ç”¨çŽ°æœ‰ç¼“å­˜åŠè¯·æ±‚é™åˆ¶ã€‚

OKXã€Bybitã€Bitgetã€HTX ç§æœ‰æˆäº¤æµåœ¨é‰´æƒåŽç­‰å¾…å¯¹åº”è®¢é˜…ç¡®è®¤ï¼Œæ‹’ç»æˆ–å¯åŠ¨ç¡®è®¤è¶…æ—¶ç»§ç»­èµ° REST å¯¹è´¦ã€‚
HTX ç­‰å¾…é€ä»“ã€å…¨ä»“ä¸¤ä¸ªé¢‘é“ç¡®è®¤ã€‚Bitget å¤ç”¨ä¸‹å•ç«¯è´¦æˆ·æ¨¡å¼è¯†åˆ«ï¼ŒClassic ä½¿ç”¨ V2 ordersï¼Œ
UTA ä½¿ç”¨ V3 fillï¼›æœªæˆäº¤è®¢å•çš„å§”æ‰˜æ•°é‡ä¸ä¼šè¢«å½“ä½œæˆäº¤é‡ï¼Œç´¯è®¡æˆäº¤æ²¿ç”¨åŽŸæœ‰è´¦æœ¬å¯¹è´¦ã€‚

æ¡Œé¢ç«¯å’Œç§»åŠ¨ç«¯ç½‘ç»œæ•…éšœæ—¶ä¿ç•™åŒäº¤æ˜“æ‰€ REST å…œåº•ï¼ŒæŒ‰ 5/10/20/40/60 ç§’é€€é¿æ¢å¤ WebSocketï¼Œ
æ”¶åˆ°æœ‰æ•ˆ K çº¿æ‰æ¢å¤å®žæ—¶çŠ¶æ€ã€‚æ˜Žç¡®æ‹’ç»çš„è®¢é˜…å’Œä¸æ”¯æŒçš„å‘¨æœŸä¿æŒ RESTï¼Œåˆ‡æ¢ä¸Šä¸‹æ–‡åŽå†å°è¯•ã€‚
æ–­å¼€é¡µé¢è¿žæŽ¥ä¼šå–æ¶ˆé‡è¯•ï¼›ç›˜å£é‡è¿žä¼šä¸¢å¼ƒæ—§å¿«ç…§ï¼Œå¹¶åœ¨æ–°å¿«ç…§åˆ°è¾¾åŽæ¢å¤å®žæ—¶çŠ¶æ€ã€‚
å›¾è¡¨æŒ‰å¸§åˆå¹¶æ›´æ–°ï¼Œä¸æ’å€¼åˆ¶é€ è™šæž„æˆäº¤ã€‚ä»·æ ¼å˜åŠ¨ä»å—ä¸Šæ¸¸æŽ¨é€é¢‘çŽ‡é™åˆ¶ï¼Œ
ä¾‹å¦‚å¸å®‰çŽ°è´§æ™®é€š K çº¿çº¦ä¸¤ç§’ã€USD-M åˆçº¦ K çº¿æœ‰æ•°æ®æ—¶çº¦ 250 æ¯«ç§’æŽ¨é€ã€‚

éœ€éƒ¨ç½²åŽç«¯/äº¤æ˜“è¿›ç¨‹åŠå¯¹åº”å‰ç«¯ã€‚æœ¬æ¬¡ä¸å‘èµ·äº¤æ˜“ã€ä¸è§£é™¤å°ç¦ã€ä¸ç»•è¿‡ä»·æ ¼æ–°é²œåº¦æ£€æŸ¥ï¼Œ
ä¹Ÿä¸å–ä»£ REST æˆäº¤å¯¹è´¦ã€‚åè®®åŠæ¢å¤æµç¨‹å·²é€šè¿‡è‡ªåŠ¨åŒ–æµ‹è¯•ï¼ŒçœŸå®žç§æœ‰è´¦æˆ·è¿žæŽ¥ä»éœ€ä¸Šçº¿éªŒè¯ã€‚
