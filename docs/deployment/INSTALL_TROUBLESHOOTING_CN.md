# å®‰è£…æ•…éšœæŽ’æŸ¥

æœ¬æŒ‡å—ç”¨äºŽæŽ’æŸ¥é¦–æ¬¡ Docker ä¸Ž Compose å®‰è£…é—®é¢˜ã€‚è¯·åœ¨åŒ…å«
`docker-compose.yml` çš„ä»“åº“æ ¹ç›®å½•æ‰§è¡Œå‘½ä»¤ã€‚

[English](INSTALL_TROUBLESHOOTING.md)

## å…ˆåšè¿™ç»„æ£€æŸ¥

```bash
docker compose pull
docker compose up -d
docker compose ps
docker compose logs --tail=100 env-sync postgres redis redis-jobs kafka kafka-init migration backend
```

è¯·ä¼˜å…ˆæŸ¥çœ‹ç¬¬ä¸€ä¸ªå¤±è´¥çš„ä¾èµ–æœåŠ¡ï¼Œè€Œä¸æ˜¯åªçœ‹æœ€åŽå‡ºçŽ°çš„ `backend` é”™è¯¯ã€‚æ­£å¸¸å¯åŠ¨é¡ºåºæ˜¯
`env-sync`ã€PostgreSQL/ä¸¤ç±» Redis/Kafka çŠ¶æ€æœåŠ¡ã€`migration` ä¸Ž `kafka-init`ï¼Œç„¶åŽæ‰æ˜¯
API å’Œå„ Workerã€‚

## ç¼ºå°‘ PostgreSQL å¯†ç 

å¦‚æžœ Compose æç¤º `POSTGRES_PASSWORD is required`ï¼Œä¸è¦åœ¨å·²æœ‰æ•°æ®åº“ä¸Šéšæ„å¡«å†™æ–°å¯†ç ã€‚
æºç æ£€å‡ºéƒ¨ç½²è¯·ä»Žä»“åº“æ ¹ç›®å½•æ‰§è¡Œï¼š

```bash
python3 scripts/bootstrap_env.py
```

æ‰‹åŠ¨ä¸‹è½½çš„ GHCR éƒ¨ç½²è¯·ç¡®ä¿ `scripts/bootstrap_env.py` å·²æŒ‰äº‘éƒ¨ç½²æŒ‡å—ä¸‹è½½ï¼Œç„¶åŽæ‰§è¡Œï¼š

```bash
python3 scripts/bootstrap_env.py --compose-file docker-compose.ghcr.yml
```

åˆå§‹åŒ–è„šæœ¬ä¸ä¼šæ‰“å°å¯†é’¥ã€‚å…¨æ–°å®‰è£…ä¼šç”Ÿæˆéšæœºå¯†ç ï¼›å‡çº§æ—¶ä¼šä¿ç•™ `.env` ä¸­çš„å€¼ï¼Œå¹¶å°è¯•ä»Ž
æ—§ `DATABASE_URL` æˆ–ä»å­˜åœ¨çš„ `quantloom-db` å®¹å™¨æ¢å¤åŽŸå¯†ç ã€‚å¦‚æžœå·²ç»å­˜åœ¨ `.env`ã€
æ—§çŽ¯å¢ƒæ–‡ä»¶æˆ– PostgreSQL æ•°æ®å·ä½†æ— æ³•æ¢å¤å¯†ç ï¼Œè„šæœ¬ä¼šåœæ­¢ï¼Œä¸ä¼šç”Ÿæˆæ›¿ä»£å¯†ç ã€‚æ­¤æ—¶è¯·ä»Ž
`.env` æˆ–æœåŠ¡å™¨å¤‡ä»½ä¸­æ¢å¤åŽŸ `POSTGRES_PASSWORD`ï¼Œä¹Ÿä¸è¦æ‰§è¡Œ `docker compose down -v`ã€‚

åªæœ‰åœ¨ç¡®è®¤å±žäºŽå…¨æ–°éƒ¨ç½²ã€åªæ˜¯æ‰‹åŠ¨é¢„å…ˆåˆ›å»ºäº†ç©º `.env`ï¼Œå¹¶ä¸”ä¸å­˜åœ¨ä»»ä½• PostgreSQL æ•°æ®æ—¶ï¼Œ
æ‰å¯ä»¥å¢žåŠ  `--allow-new-database` å…è®¸è„šæœ¬ç”Ÿæˆå¯†ç ã€‚å‡çº§ä¿®å¤ä¸å¾—ä½¿ç”¨è¯¥å‚æ•°ã€‚

## é•œåƒæ‹‰å–å¤±è´¥

å¸¸è§é”™è¯¯åŒ…å« `registry-1.docker.io`ã€`failed to resolve reference`ã€è¿žæŽ¥è¶…æ—¶ï¼Œ
æˆ– Docker Desktop æ²¡æœ‰ HTTPS ä»£ç†ã€‚

1. ç¡®è®¤å®¿ä¸»æœºä»£ç†ç«¯å£æ­£åœ¨ç›‘å¬ã€‚
2. åœ¨ Docker Desktop æ‰“å¼€ **Settings â†’ Resources â†’ Proxies**ã€‚
3. ä¸º HTTP ä¸Ž HTTPS å¡«å†™å®žé™…å¯ç”¨çš„ HTTP ä»£ç†åœ°å€ã€‚
4. ä¿å­˜åŽå½»åº•é€€å‡ºå¹¶é‡å¯ Docker Desktopã€‚
5. ä½¿ç”¨ `docker info` ç¡®è®¤ä»£ç†ç”Ÿæ•ˆï¼Œå†æ‰§è¡Œ `docker compose pull`ã€‚

Windows å¯ç”¨ä¸‹é¢çš„å‘½ä»¤æ£€æŸ¥ï¼š

```powershell
curl.exe -x http://127.0.0.1:10808 https://registry-1.docker.io/v2/
docker info | findstr /i proxy
```

`/v2/` è¿”å›ž `UNAUTHORIZED` è¡¨ç¤º Registry å·²ç»å¯è¾¾ï¼Œåªæ˜¯è¯¥æŽ¥å£éœ€è¦ Docker çš„è®¤è¯
æµç¨‹ï¼›è¶…æ—¶æˆ–è¿žæŽ¥å¤±è´¥æ‰è¡¨ç¤ºç½‘ç»œä»æœªæ‰“é€šã€‚

## PostgreSQL å‡çº§åŽä¸å¥åº·

å¦‚æžœæ—¥å¿—æç¤ºæ•°æ®ç›®å½•ç”±å¦ä¸€ä¸ª PostgreSQL å¤§ç‰ˆæœ¬åˆå§‹åŒ–ï¼Œä¸è¦åå¤é‡å¯å®¹å™¨ã€‚
PostgreSQL æ•°æ®ç›®å½•ä¸èƒ½è·¨å¤§ç‰ˆæœ¬ç›´æŽ¥å¤ç”¨ã€‚

ä»…å½“æœ¬åœ°æ•°æ®å¯ä»¥å…¨éƒ¨ä¸¢å¼ƒæ—¶ï¼š

```bash
docker compose down -v
docker compose up -d
```

> `down -v` ä¼šæ°¸ä¹…åˆ é™¤ Compose volumesï¼ŒåŒ…æ‹¬æœ¬åœ°æ•°æ®åº“ã€‚éœ€è¦ä¿ç•™æ•°æ®æ—¶ä¸¥ç¦ä½¿ç”¨ã€‚

éœ€è¦ä¿ç•™æ•°æ®æ—¶ï¼Œåº”å…ˆç”¨åŽŸ PostgreSQL å¤§ç‰ˆæœ¬å¯åŠ¨ï¼Œå†é€šè¿‡ `pg_dump`/`pg_restore`
æˆ– `pg_upgrade` è¿ç§»ã€‚æ›´æ¢é•œåƒæˆ–æ•°æ®å·å‰å¿…é¡»å…ˆå¤‡ä»½ã€‚

## æ•°æ®åº“è¿ç§»æ²¡æœ‰å®Œæˆ

```bash
docker compose ps migration
docker compose logs --tail=200 migration
docker compose logs --tail=100 postgres
```

ä¸è¦ä»Žå¤šä¸ª API Worker å¹¶å‘æ‰§è¡Œç»“æž„å˜æ›´ã€‚æ•°æ®åº“å‡çº§ç”± Compose ä¸­çš„ `migration`
æœåŠ¡ç»Ÿä¸€è´Ÿè´£ï¼Œå…¶ä»–æœåŠ¡ä¼šç­‰å¾…å®ƒæˆåŠŸç»“æŸã€‚

## åŽç«¯é€€å‡ºæˆ–å¥åº·æ£€æŸ¥å¤±è´¥

```bash
docker compose logs --tail=200 backend
docker compose exec backend curl -f http://localhost:5000/api/health
```

ä¼˜å…ˆæ ¸å¯¹ï¼š

- é¡¹ç›®æ ¹ç›®å½• `.env` æ˜¯å¦å­˜åœ¨å¹¶æŒ‚è½½ä¸º `/app/.env`ï¼›
- å‡çº§åŽæ˜¯å¦å·²ä»Žæœ€æ–° `.env.example` åŒæ­¥ç¼ºå¤±å­—æ®µï¼›
- `POSTGRES_PASSWORD`ã€`SECRET_KEY` ä¸Ž `CREDENTIAL_ENCRYPTION_KEY` æ˜¯å¦ä¸ºç©ºæˆ–å ä½å€¼ï¼›
- å„æœåŠ¡ä½¿ç”¨çš„ PostgreSQL ä¸Ž Redis å¯†ç æ˜¯å¦ä¸€è‡´ï¼›
- `migration` æœåŠ¡æ˜¯å¦å·²æˆåŠŸå®Œæˆã€‚

ç®¡ç†å‘˜ç™»å½•æˆ–ç³»ç»Ÿè®¾ç½®ä¿å­˜é—®é¢˜è¯·é˜…è¯»
[ç®¡ç†å‘˜å‡­æ®ä¸Žç³»ç»Ÿè®¾ç½®æŽ’é”™](ADMIN_AND_SETTINGS_TROUBLESHOOTING_CN.md)ã€‚

## å®‰å…¨çš„æ¢å¤å‘½ä»¤

```bash
# æŸ¥çœ‹çŠ¶æ€ä¸Žè¿‘æœŸæ—¥å¿—
docker compose ps
docker compose logs --tail=100 backend kafka trading-worker \
  strategy-dispatcher-worker strategy-evaluator-worker scheduler-worker

# ä¿ç•™æ•°æ®å·å¹¶é‡å»ºå®¹å™¨
docker compose up -d --force-recreate

# ä¿ç•™æ•°æ®å·å¹¶åœæ­¢å®¹å™¨
docker compose down
```

åªæœ‰ç¡®è®¤å¤‡ä»½å¯ç”¨æˆ–æ•°æ®æ˜Žç¡®å¯ä»¥ä¸¢å¼ƒæ—¶ï¼Œæ‰æ‰§è¡Œä¼šåˆ é™¤æ•°æ®å·çš„æ“ä½œã€‚
