# å¯è§‚æµ‹æ€§

[English](OBSERVABILITY.md)

åŽç«¯é€šè¿‡ `GET /metrics` æš´éœ² Prometheus æŒ‡æ ‡ï¼Œå¹¶åœ¨ HTTP å“åº”ä¸­ä¼ é€’ç»è¿‡æ ¡éªŒçš„
`X-Request-ID`ã€‚Docker é»˜è®¤ä½¿ç”¨ JSON æ—¥å¿—ï¼ŒåŒ…å«è¿›ç¨‹è§’è‰²ä¸Žè¯·æ±‚ IDã€‚

## å¯åŠ¨ç›‘æŽ§æ ˆ

```bash
python backend_api_python/scripts/check_production_config.py --env-file .env --require-grafana
docker compose \
  -f docker-compose.yml \
  -f docker-compose.observability.yml \
  up -d --build
```

æœ¬æœºé»˜è®¤åœ°å€ï¼š

| æœåŠ¡ | åœ°å€ | ç”¨é€” |
| --- | --- | --- |
| Grafana | `http://127.0.0.1:3000` | ä»ªè¡¨ç›˜ä¸Žè¶‹åŠ¿åˆ†æž |
| Prometheus | `http://127.0.0.1:9090` | æŒ‡æ ‡é‡‡é›†ã€å­˜å‚¨ä¸ŽæŸ¥è¯¢ |
| Alertmanager | `http://127.0.0.1:9093` | å‘Šè­¦åˆ†ç»„ã€é™é»˜ä¸Žå‘é€ |

Grafana ä¼šè‡ªåŠ¨é…ç½® Prometheus æ•°æ®æºå’Œ `QuantLoom Runtime Overview` ä»ªè¡¨ç›˜ã€‚
å°† Grafana æ”¾åˆ°åå‘ä»£ç†åŽä¹‹å‰ï¼Œå¿…é¡»ä¿®æ”¹ `GRAFANA_ADMIN_PASSWORD`ã€‚

## é»˜è®¤ç›‘æŽ§èŒƒå›´

å†…ç½®è§„åˆ™è¦†ç›– API é”™è¯¯çŽ‡ä¸Žå»¶è¿Ÿã€Worker å¿ƒè·³è¿‡æœŸã€PostgreSQL/Redis å¯ç”¨æ€§ï¼Œä»¥åŠ
ä»»åŠ¡ Redis å†…å­˜åŽ‹åŠ›ã€‚ç”Ÿäº§ä½¿ç”¨å‰ï¼Œéœ€è¦åœ¨ `ops/alertmanager/alertmanager.yml` ä¸­é…ç½®
çœŸå®žçš„é€šçŸ¥æŽ¥æ”¶å™¨å¹¶æµ‹è¯•å‘Šè­¦é“¾è·¯ã€‚

ä¸è¦æŠŠ `/metrics`ã€Prometheusã€Alertmanager æˆ– Grafana ç›´æŽ¥æš´éœ²åˆ°å…¬ç½‘ã€‚ä¿ç•™é»˜è®¤
loopback ç»‘å®šï¼Œæˆ–æ”¾å…¥ç§æœ‰ç½‘ç»œå¹¶ä½¿ç”¨å¸¦è®¤è¯çš„åå‘ä»£ç†ã€‚
