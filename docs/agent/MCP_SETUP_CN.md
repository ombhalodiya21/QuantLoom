# MCP æŽ¥å…¥æŒ‡å—

QuantLoom MCP Server å°† Agent Gateway å°è£…ä¸º Agent å¯è°ƒç”¨çš„å·¥å…·ï¼›REST API ä»æ˜¯æœåŠ¡ç«¯äº‹å®žæ¥æºã€‚

## å‰ç½®æ¡ä»¶

- QuantLoom å·²å¯åŠ¨ï¼Œå¹¶èƒ½é€šè¿‡ `http://localhost:8888` è®¿é—®ã€‚
- å·²åœ¨ç®¡ç†ç•Œé¢åˆ›å»º Agent Tokenï¼Œå¹¶åªæŽˆäºˆä»»åŠ¡éœ€è¦çš„ Scopeã€‚
- æœ¬æœºæœ‰ Python å’Œ `pip`ï¼ˆä½¿ç”¨ä»“åº“æºç å¼€å‘æ—¶å¯æ”¹ä¸ºå¯ç¼–è¾‘å®‰è£…ï¼‰ã€‚

## å®‰è£…ä¸ŽçŽ¯å¢ƒå˜é‡

PyPI å½“å‰æä¾›çš„ MCP åŒ…ç‰ˆæœ¬ä¸º `0.6.2`ï¼ŒåŒ…å«å®Œæ•´çš„ 58 ä¸ªå·¥å…·ï¼š

```bash
pip install "quantloom-mcp==0.6.2"
```

ä»Žä»“åº“å¼€å‘ MCP åŒ…æ—¶ï¼Œå¯æ”¹ç”¨ `pip install -e ./mcp_server`ã€‚

```text
QUANTLOOM_BASE_URL=http://localhost:8888
QUANTLOOM_AGENT_TOKEN=qd_agent_xxx
```

é»˜è®¤è¿è¡Œ `quantloom-mcp` ä½¿ç”¨ `stdio` ä¼ è¾“ã€‚å¼€å‘ä»“åº“ä¸­çš„ MCP åŒ…æ—¶ï¼Œå¯æ‰§è¡Œ `pip install -e ./mcp_server`ã€‚

## å®¢æˆ·ç«¯é…ç½®

å¤§å¤šæ•°æ”¯æŒ MCP çš„å®¢æˆ·ç«¯å¯ä½¿ç”¨ä»¥ä¸‹é…ç½®ï¼š

```json
{
  "mcpServers": {
    "quantloom": {
      "command": "quantloom-mcp",
      "env": {
        "QUANTLOOM_BASE_URL": "http://localhost:8888",
        "QUANTLOOM_AGENT_TOKEN": "qd_agent_xxx"
      }
    }
  }
}
```

ä¸è¦æŠŠçœŸå®ž Token æäº¤åˆ°ä»£ç ä»“åº“ã€‚å®¢æˆ·ç«¯æ”¯æŒå¯†é’¥å­˜å‚¨æˆ–çŽ¯å¢ƒæ³¨å…¥æ—¶ï¼Œåº”ä¼˜å…ˆä½¿ç”¨ã€‚

## è¿œç¨‹ä¼ è¾“

å¦‚éœ€ç½‘ç»œè®¿é—®ï¼Œå¯å°† `QUANTLOOM_MCP_TRANSPORT` è®¾ç½®ä¸º `sse` æˆ– `streamable-http`ï¼Œå¹¶æŒ‰éœ€é…ç½® `QUANTLOOM_MCP_HOST`ã€`QUANTLOOM_MCP_PORT`ã€‚

ç›‘å¬éžå›žçŽ¯åœ°å€æ—¶ï¼ŒæœåŠ¡ç«¯è¦æ±‚ç‹¬ç«‹çš„ `QUANTLOOM_MCP_AUTH_TOKEN`ï¼ˆè‡³å°‘ 32 ä¸ªå­—ç¬¦ï¼‰ï¼Œå¹¶å»ºè®®é…ç½®å¤–éƒ¨å¯è®¿é—®çš„ HTTPS åœ°å€ `QUANTLOOM_MCP_PUBLIC_URL`ã€‚æ³¨æ„ä¸¤ç±»å‡­æ®èŒè´£ä¸åŒï¼š

- `QUANTLOOM_MCP_AUTH_TOKEN` ä¿æŠ¤ MCP ç½‘ç»œå…¥å£ï¼›
- `QUANTLOOM_AGENT_TOKEN` æ ‡è¯†å¹¶é™åˆ¶ä¸Šæ¸¸ QuantLoom ç§Ÿæˆ·æƒé™ã€‚

## éªŒæ”¶æ¸…å•

1. å®¢æˆ·ç«¯èƒ½å‘çŽ° QuantLoom å·¥å…·ã€‚
2. ä½¿ç”¨ `whoami` æˆ–åªè¯»å·¥å…·ç¡®è®¤ Base URLã€ç§Ÿæˆ·å’Œ Scope æ­£ç¡®ã€‚
3. å…ˆä»¥åªè¯»æˆ–æ¨¡æ‹Ÿç›˜æµç¨‹éªŒè¯ï¼›å®žç›˜ Token ä¸åº”æŽˆäºˆæ— å…³ Scopeã€‚
4. å¯¹å†™å…¥ã€å›žæµ‹ã€é€šçŸ¥ã€äº¤æ˜“ç±»å·¥å…·ä½¿ç”¨å”¯ä¸€å¹‚ç­‰é”®ï¼Œå¹¶ä¿ç•™äººå·¥ç¡®è®¤ã€‚

ç²¾ç¡®å·¥å…·ç­¾åè§ [MCP åŒ… README](../../mcp_server/README.md) å’Œ [Agent OpenAPI](agent-openapi.json)ã€‚
