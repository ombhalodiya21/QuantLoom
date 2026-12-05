# QuantLoom Web APIï¼ˆOpenAPIï¼‰

æœ¬ç›®å½•æä¾›é¢å‘äººç±»ç”¨æˆ·ä¼šè¯çš„ REST API å¥‘çº¦ã€‚å®ƒä¸Ž `/api/agent/v1` çš„ Agent Gateway åˆ†å¼€ç»´æŠ¤ï¼Œè¯·å‹¿æ··ç”¨äººç±» JWT å’Œ Agent Tokenã€‚

| æ–‡ä»¶ | ç”¨é€” |
|---|---|
| [openapi.yaml](openapi.yaml) | å·²æäº¤çš„æƒå¨æŽ¥å£å¥‘çº¦ï¼Œç”±åŽç«¯å¯¼å‡ºè„šæœ¬æ›´æ–° |
| [index.html](index.html) | é™æ€ ReDoc æŸ¥çœ‹å™¨ï¼Œéœ€è¦é€šè¿‡ HTTP æ‰“å¼€ |

## æœ¬åœ°æŸ¥çœ‹

æµè§ˆå™¨ä»Ž `file://` æ‰“å¼€ `index.html` æ—¶ä¸èƒ½åŠ è½½åŒç›®å½• YAMLã€‚è¯·å¯åŠ¨é™æ€æœåŠ¡å™¨ï¼š

```bash
cd docs/api
python -m http.server 8080
# æ‰“å¼€ http://localhost:8080/index.html
```

QuantLoom åŽç«¯å¯ç”¨è°ƒè¯•æ¨¡å¼æˆ–è®¾ç½® `OPENAPI_ENABLED=true` åŽï¼Œä¹Ÿå¯è®¿é—®ï¼š

- Swagger UIï¼š`http://localhost:5000/api/docs/swagger`
- ReDocï¼š`http://localhost:5000/api/docs/redoc`

## æ›´æ–°å¥‘çº¦

ä¿®æ”¹æŽ¥å£å®žçŽ°åŽï¼Œåœ¨ä»“åº“ä¸­é‡æ–°å¯¼å‡ºå¹¶æäº¤å·®å¼‚ï¼š

```bash
cd backend_api_python
pip install -r requirements.txt
python scripts/export_openapi.py
```

å…¬å…±å“åº”å°è£…ã€è®¤è¯å’Œ Public/Internal åˆ†å±‚è§ [API çº¦å®š](../architecture/API_CONVENTIONS.md)ï¼ˆè‹±æ–‡ï¼‰ã€‚Agent æŽ¥å£è§ [Agent æ–‡æ¡£å…¥å£](../agent/README_CN.md) ä¸Ž [Agent OpenAPI](../agent/agent-openapi.json)ã€‚
