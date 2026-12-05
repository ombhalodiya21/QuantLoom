# Interactive Brokersï¼ˆIBKRï¼‰äº¤æ˜“æŒ‡å—

QuantLoom å¯é€šè¿‡ Interactive Brokers TWS æˆ– IB Gateway æ‰§è¡Œç¾Žè‚¡äº¤æ˜“ã€‚ä¸Šçº¿å‰è¯·å…ˆä½¿ç”¨æ¨¡æ‹Ÿè´¦æˆ·å®Œæˆè¿žæŽ¥ã€è¡Œæƒ…ã€ä¸‹å•å’Œæ’¤å•éªŒè¯ã€‚

## å‰ç½®æ¡ä»¶

- å·²å¼€é€š Interactive Brokers è´¦æˆ·ï¼›
- å·²å®‰è£…å¹¶ç™»å½• TWS æˆ– IB Gatewayï¼›
- å¦‚éœ€å®žæ—¶è¡Œæƒ…ï¼Œè´¦æˆ·å·²è®¢é˜…å¯¹åº”å¸‚åœºæ•°æ®ï¼›
- TWS/Gateway å·²å¯ç”¨ Socket APIã€‚

## ç«¯å£ä¸Žå®¢æˆ·ç«¯è®¾ç½®

| å®¢æˆ·ç«¯ | å®žç›˜é»˜è®¤ç«¯å£ | æ¨¡æ‹Ÿç›˜é»˜è®¤ç«¯å£ |
|---|---:|---:|
| TWS | `7496` | `7497` |
| IB Gateway | `4001` | `4002` |

åœ¨ TWS æˆ– IB Gateway ä¸­è¿›å…¥ **Configure â†’ API â†’ Settings**ï¼Œå¯ç”¨ Socket Clientï¼Œå¹¶ç¡®è®¤å®žé™…ç«¯å£ã€‚ç«¯å£å¯è¢«ç”¨æˆ·ä¿®æ”¹ï¼ŒQuantLoom é…ç½®å¿…é¡»ä¸Žå®¢æˆ·ç«¯æ˜¾ç¤ºå€¼ä¸€è‡´ã€‚

| QuantLoom å­—æ®µ | è¯´æ˜Ž | ç¤ºä¾‹ |
|---|---|---|
| Broker | é€‰æ‹© Interactive Brokers | â€” |
| Host | TWS/Gateway åœ°å€ | `127.0.0.1` |
| Port | Socket API ç«¯å£ | `7497` |
| Client ID | åŒä¸€å®¢æˆ·ç«¯å®žä¾‹å†…å”¯ä¸€ | `1` |
| Account | å¤šè´¦æˆ·æ—¶æŒ‡å®šè´¦æˆ·å· | ç•™ç©ºè‡ªåŠ¨é€‰æ‹© |

Docker Desktop ä¸­è¿žæŽ¥å®¿ä¸»æœº TWS/Gateway æ—¶ï¼ŒHost é€šå¸¸ä½¿ç”¨ `host.docker.internal`ã€‚ä¸è¦æŠŠ Socket API ç›´æŽ¥æš´éœ²åˆ°å…¬ç½‘ã€‚

## äº¤æ˜“æµç¨‹ä¸Žæ ‡çš„

ç¾Žè‚¡æ ‡çš„ä½¿ç”¨æ™®é€šä»£ç ï¼Œä¾‹å¦‚ `AAPL`ã€`TSLA`ã€`MSFT`ã€‚å½“å‰ä¿¡å·æµä¸ºï¼š

```text
ç­–ç•¥ä¿¡å· â†’ å¾…æ‰§è¡Œè®¢å•é˜Ÿåˆ— â†’ IBKR æ‰§è¡Œ â†’ æŒä»“ä¸Žæˆäº¤è®°å½•æ›´æ–°
```

æ”¯æŒ `open_long`ã€`add_long`ã€`reduce_long`ã€`close_long`ã€‚å½“å‰å®žçŽ°ä¸æ”¯æŒåšç©ºã€‚

## ä¸»è¦æŽ¥å£

```text
GET    /api/ibkr/status
POST   /api/ibkr/connect
POST   /api/ibkr/disconnect
GET    /api/ibkr/account
GET    /api/ibkr/positions
GET    /api/ibkr/orders
POST   /api/ibkr/order
DELETE /api/ibkr/order/<id>
GET    /api/ibkr/quote?symbol=AAPL&marketType=USStock
```

è¿žæŽ¥æ¨¡æ‹Ÿç›˜ç¤ºä¾‹ï¼š

```bash
curl -X POST http://localhost:5000/api/ibkr/connect \
  -H "Content-Type: application/json" \
  -d '{"host":"127.0.0.1","port":7497,"clientId":1}'
```

## ä¸Šçº¿æ£€æŸ¥

1. TWS/Gateway å·²ç™»å½•ï¼ŒAPI ç«¯å£å’Œ Client ID æ— å†²çªã€‚
2. æ¨¡æ‹Ÿç›˜èƒ½æŸ¥è¯¢è´¦æˆ·ã€æŒä»“å’Œè¡Œæƒ…ï¼Œå¹¶å®Œæˆå°é¢ä¸‹å•ä¸Žæ’¤å•ã€‚
3. ç­–ç•¥è®¾ç½®äº†ä»“ä½ä¸ŽæŸå¤±é™åˆ¶ï¼ŒæœåŠ¡ç«¯å®žç›˜å¼€å…³æŒ‰éœ€å¯ç”¨ã€‚
4. ç›‘æŽ§æ‹’å•ã€æ–­è¿žã€ä¿è¯é‡‘ä¸è¶³å’Œéžäº¤æ˜“æ—¶æ®µè®¢å•ã€‚
5. å¤šè´¦æˆ·çŽ¯å¢ƒæ˜Žç¡®æŒ‡å®š Accountï¼Œé¿å…è‡ªåŠ¨é€‰æ‹©é”™è¯¯è´¦æˆ·ã€‚

è‹±æ–‡å®Œæ•´è¯´æ˜Žè§ [IBKR Trading Guide](IBKR_TRADING_GUIDE_EN.md)ï¼Œç­–ç•¥å¼€å‘è§ [Strategy API V2 æŒ‡å—](STRATEGY_DEV_GUIDE_CN.md)ã€‚
