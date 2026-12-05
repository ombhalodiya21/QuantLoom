# OAuth ç¬¬ä¸‰æ–¹ç™»å½•é…ç½®æŒ‡å—

æœ¬æ–‡æ¡£ä»‹ç»å¦‚ä½•é…ç½® Google å’Œ GitHub ç¬¬ä¸‰æ–¹ç™»å½•ï¼Œä»¥åŠ Cloudflare Turnstile äººæœºéªŒè¯ã€‚

## ç›®å½•

- [Google OAuth é…ç½®](#google-oauth-é…ç½®)
- [GitHub OAuth é…ç½®](#github-oauth-é…ç½®)
- [Cloudflare Turnstile é…ç½®](#cloudflare-turnstile-é…ç½®)
- [éƒ¨ç½²é…ç½®è¯´æ˜Ž](#éƒ¨ç½²é…ç½®è¯´æ˜Ž)
- [å¸¸è§é—®é¢˜](#å¸¸è§é—®é¢˜)

---

## Google OAuth é…ç½®

### æ­¥éª¤ 1ï¼šåˆ›å»º Google Cloud é¡¹ç›®

1. è®¿é—® [Google Cloud Console](https://console.cloud.google.com/)
2. ç‚¹å‡»é¡¶éƒ¨çš„é¡¹ç›®é€‰æ‹©å™¨ï¼Œç„¶åŽç‚¹å‡»ã€Œæ–°å»ºé¡¹ç›®ã€
3. è¾“å…¥é¡¹ç›®åç§°ï¼ˆå¦‚ `QuantLoom`ï¼‰ï¼Œç‚¹å‡»ã€Œåˆ›å»ºã€

### æ­¥éª¤ 2ï¼šé…ç½® OAuth åŒæ„å±å¹•

1. åœ¨å·¦ä¾§èœå•ä¸­ï¼Œé€‰æ‹©ã€ŒAPI å’ŒæœåŠ¡ã€â†’ã€ŒOAuth åŒæ„å±å¹•ã€
2. é€‰æ‹©ç”¨æˆ·ç±»åž‹ï¼š
   - **å¤–éƒ¨**ï¼šå…è®¸ä»»ä½• Google è´¦æˆ·ç™»å½•ï¼ˆæŽ¨èï¼‰
   - **å†…éƒ¨**ï¼šä»…é™ç»„ç»‡å†…ç”¨æˆ·ï¼ˆéœ€è¦ Google Workspaceï¼‰
3. å¡«å†™åº”ç”¨ä¿¡æ¯ï¼š
   - åº”ç”¨åç§°ï¼š`QuantLoom`
   - ç”¨æˆ·æ”¯æŒç”µå­é‚®ä»¶ï¼šæ‚¨çš„é‚®ç®±
   - å¼€å‘è€…è”ç³»ä¿¡æ¯ï¼šæ‚¨çš„é‚®ç®±
4. ç‚¹å‡»ã€Œä¿å­˜å¹¶ç»§ç»­ã€ï¼Œè·³è¿‡ã€ŒèŒƒå›´ã€å’Œã€Œæµ‹è¯•ç”¨æˆ·ã€ï¼Œå®Œæˆé…ç½®

### æ­¥éª¤ 3ï¼šåˆ›å»º OAuth 2.0 å®¢æˆ·ç«¯ ID

1. åœ¨å·¦ä¾§èœå•ä¸­ï¼Œé€‰æ‹©ã€ŒAPI å’ŒæœåŠ¡ã€â†’ã€Œå‡­æ®ã€
2. ç‚¹å‡»ã€Œ+ åˆ›å»ºå‡­æ®ã€â†’ã€ŒOAuth å®¢æˆ·ç«¯ IDã€
3. é€‰æ‹©åº”ç”¨ç±»åž‹ï¼š**Web åº”ç”¨**
4. å¡«å†™åç§°ï¼š`QuantLoom Web Client`
5. æ·»åŠ ã€Œå·²æŽˆæƒçš„é‡å®šå‘ URIã€ï¼š
   ```
   http://localhost:5000/api/auth/oauth/google/callback
   ```
   > éƒ¨ç½²åˆ°æœåŠ¡å™¨åŽï¼Œéœ€è¦æ·»åŠ ç”Ÿäº§çŽ¯å¢ƒçš„ URIï¼ˆè§ä¸‹æ–‡ï¼‰
6. ç‚¹å‡»ã€Œåˆ›å»ºã€
7. å¤åˆ¶ç”Ÿæˆçš„ **å®¢æˆ·ç«¯ ID** å’Œ **å®¢æˆ·ç«¯å¯†é’¥**

### æ­¥éª¤ 4ï¼šé…ç½® .env æ–‡ä»¶

```bash
# Google OAuth
GOOGLE_CLIENT_ID=ä½ çš„å®¢æˆ·ç«¯ID.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=ä½ çš„å®¢æˆ·ç«¯å¯†é’¥
GOOGLE_REDIRECT_URI=http://localhost:5000/api/auth/oauth/google/callback
```

---

## GitHub OAuth é…ç½®

### æ­¥éª¤ 1ï¼šåˆ›å»º GitHub OAuth App

1. è®¿é—® [GitHub Developer Settings](https://github.com/settings/developers)
2. ç‚¹å‡»ã€ŒOAuth Appsã€â†’ã€ŒNew OAuth Appã€
3. å¡«å†™åº”ç”¨ä¿¡æ¯ï¼š
   - **Application name**ï¼š`QuantLoom`
   - **Homepage URL**ï¼š`http://localhost:8080`ï¼ˆæˆ–æ‚¨çš„åŸŸåï¼‰
   - **Authorization callback URL**ï¼š
     ```
     http://localhost:5000/api/auth/oauth/github/callback
     ```
4. ç‚¹å‡»ã€ŒRegister applicationã€

### æ­¥éª¤ 2ï¼šèŽ·å–å‡­æ®

1. åœ¨åº”ç”¨è¯¦æƒ…é¡µé¢ï¼Œå¤åˆ¶ **Client ID**
2. ç‚¹å‡»ã€ŒGenerate a new client secretã€ç”Ÿæˆå¯†é’¥
3. ç«‹å³å¤åˆ¶ **Client Secret**ï¼ˆåªæ˜¾ç¤ºä¸€æ¬¡ï¼‰

### æ­¥éª¤ 3ï¼šé…ç½® .env æ–‡ä»¶

```bash
# GitHub OAuth
GITHUB_CLIENT_ID=ä½ çš„Client_ID
GITHUB_CLIENT_SECRET=ä½ çš„Client_Secret
GITHUB_REDIRECT_URI=http://localhost:5000/api/auth/oauth/github/callback
```

---

## Cloudflare Turnstile é…ç½®

Turnstile æ˜¯ Cloudflare æä¾›çš„å…è´¹ã€éšç§å‹å¥½çš„äººæœºéªŒè¯æœåŠ¡ï¼Œç”¨äºŽé˜²æ­¢æœºå™¨äººæ”»å‡»ã€‚

### æ­¥éª¤ 1ï¼šåˆ›å»º Turnstile Widget

1. è®¿é—® [Cloudflare Turnstile](https://dash.cloudflare.com/?to=/:account/turnstile)
2. ç‚¹å‡»ã€ŒAdd siteã€
3. å¡«å†™ä¿¡æ¯ï¼š
   - **Site name**ï¼š`QuantLoom`
   - **Domain**ï¼šæ·»åŠ æ‚¨çš„åŸŸåï¼ˆæœ¬åœ°å¼€å‘å¯æ·»åŠ  `localhost`ï¼‰
   - **Widget Mode**ï¼šé€‰æ‹© `Managed`ï¼ˆæŽ¨èï¼‰æˆ– `Invisible`
4. ç‚¹å‡»ã€ŒCreateã€

### æ­¥éª¤ 2ï¼šèŽ·å–å¯†é’¥

åˆ›å»ºæˆåŠŸåŽï¼Œæ‚¨å°†çœ‹åˆ°ï¼š
- **Site Key**ï¼šå‰ç«¯ä½¿ç”¨ï¼Œå¯å…¬å¼€
- **Secret Key**ï¼šåŽç«¯ä½¿ç”¨ï¼Œéœ€ä¿å¯†

### æ­¥éª¤ 3ï¼šé…ç½® .env æ–‡ä»¶

```bash
# Cloudflare Turnstile
TURNSTILE_SITE_KEY=ä½ çš„Site_Key
TURNSTILE_SECRET_KEY=ä½ çš„Secret_Key
```

---

## éƒ¨ç½²é…ç½®è¯´æ˜Ž

å½“æ‚¨å°†åº”ç”¨éƒ¨ç½²åˆ°æœåŠ¡å™¨å¹¶ç»‘å®šåŸŸåæ—¶ï¼Œéœ€è¦æ›´æ–°é…ç½®ã€‚

### åœºæ™¯ 1ï¼šå‰åŽç«¯åŒåŸŸï¼ˆæŽ¨èï¼‰

å‡è®¾æ‚¨çš„åŸŸåæ˜¯ `yourdomain.com`ï¼Œå‰åŽç«¯é€šè¿‡ nginx åå‘ä»£ç†éƒ¨ç½²åœ¨åŒä¸€åŸŸåä¸‹ï¼š
- å‰ç«¯ï¼š`https://yourdomain.com`
- åŽç«¯ APIï¼š`https://yourdomain.com/api`

**.env é…ç½®ï¼š**
```bash
# å‰ç«¯åœ°å€ï¼ˆOAuth æˆåŠŸåŽè·³è½¬ï¼‰
FRONTEND_URL=https://yourdomain.com

# Google OAuth
GOOGLE_REDIRECT_URI=https://yourdomain.com/api/auth/oauth/google/callback

# GitHub OAuth
GITHUB_REDIRECT_URI=https://yourdomain.com/api/auth/oauth/github/callback
```

### åœºæ™¯ 2ï¼šå‰åŽç«¯åˆ†ç¦»åŸŸå

å‡è®¾ï¼š
- å‰ç«¯ï¼š`https://yourdomain.com`
- åŽç«¯ APIï¼š`https://api.yourdomain.com`

**.env é…ç½®ï¼š**
```bash
FRONTEND_URL=https://yourdomain.com

GOOGLE_REDIRECT_URI=https://api.yourdomain.com/api/auth/oauth/google/callback

GITHUB_REDIRECT_URI=https://api.yourdomain.com/api/auth/oauth/github/callback
```

### æ›´æ–° OAuth æä¾›å•†é…ç½®

éƒ¨ç½²åŽï¼Œæ‚¨è¿˜éœ€è¦åœ¨ OAuth æä¾›å•†åŽå°æ›´æ–°å›žè°ƒåœ°å€ï¼š

**Google Cloud Consoleï¼š**
1. è®¿é—®ã€Œå‡­æ®ã€é¡µé¢
2. ç¼–è¾‘æ‚¨çš„ OAuth å®¢æˆ·ç«¯
3. åœ¨ã€Œå·²æŽˆæƒçš„é‡å®šå‘ URIã€ä¸­æ·»åŠ ç”Ÿäº§çŽ¯å¢ƒåœ°å€ï¼š
   ```
   https://yourdomain.com/api/auth/oauth/google/callback
   ```

**GitHub Developer Settingsï¼š**
1. ç¼–è¾‘æ‚¨çš„ OAuth App
2. æ›´æ–°ã€ŒAuthorization callback URLã€ä¸ºç”Ÿäº§çŽ¯å¢ƒåœ°å€

### Turnstile åŸŸåé…ç½®

åœ¨ Cloudflare Turnstile æŽ§åˆ¶å°ä¸­ï¼Œç¡®ä¿æ·»åŠ äº†æ‚¨çš„ç”Ÿäº§åŸŸåï¼š
- `yourdomain.com`
- `www.yourdomain.com`ï¼ˆå¦‚æžœä½¿ç”¨ï¼‰

---

## å¸¸è§é—®é¢˜

### Q: OAuth ç™»å½•è·³è½¬åŽæ˜¾ç¤ºé”™è¯¯ã€Œredirect_uri_mismatchã€

**A:** å›žè°ƒåœ°å€ä¸åŒ¹é…ã€‚è¯·æ£€æŸ¥ï¼š
1. `.env` ä¸­çš„ `GOOGLE_REDIRECT_URI` æˆ– `GITHUB_REDIRECT_URI`
2. OAuth æä¾›å•†åŽå°é…ç½®çš„å›žè°ƒåœ°å€
3. ä¸¤è€…å¿…é¡»å®Œå…¨ä¸€è‡´ï¼ˆåŒ…æ‹¬ http/httpsã€ç«¯å£ã€è·¯å¾„ï¼‰

### Q: Turnstile éªŒè¯ä¸€ç›´å¤±è´¥

**A:** è¯·æ£€æŸ¥ï¼š
1. `TURNSTILE_SITE_KEY` å’Œ `TURNSTILE_SECRET_KEY` æ˜¯å¦æ­£ç¡®
2. å½“å‰åŸŸåæ˜¯å¦å·²æ·»åŠ åˆ° Turnstile çš„åŸŸååˆ—è¡¨
3. æœ¬åœ°å¼€å‘æ—¶ï¼Œç¡®ä¿æ·»åŠ äº† `localhost`

### Q: å¦‚ä½•ç¦ç”¨ç¬¬ä¸‰æ–¹ç™»å½•ï¼Ÿ

**A:** åœ¨ `.env` ä¸­ç•™ç©ºç›¸å…³é…ç½®å³å¯ï¼š
```bash
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GITHUB_CLIENT_ID=
GITHUB_CLIENT_SECRET=
```
ç³»ç»Ÿä¼šè‡ªåŠ¨éšè—ç¬¬ä¸‰æ–¹ç™»å½•æŒ‰é’®ã€‚

### Q: å¦‚ä½•ç¦ç”¨ç”¨æˆ·æ³¨å†Œï¼Ÿ

**A:** åœ¨ `.env` ä¸­è®¾ç½®ï¼š
```bash
ENABLE_REGISTRATION=false
```

### Q: OAuth ç™»å½•æˆåŠŸä½†æ— æ³•è·³è½¬å›žå‰ç«¯

**A:** è¯·æ£€æŸ¥ `FRONTEND_URL` é…ç½®æ˜¯å¦æ­£ç¡®ï¼Œç¡®ä¿æ˜¯å‰ç«¯é¡µé¢çš„å®Œæ•´åœ°å€ï¼ˆåŒ…å«åè®®ï¼‰ã€‚

---

## ç›¸å…³é“¾æŽ¥

- [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
- [GitHub Developer Settings](https://github.com/settings/developers)
- [Cloudflare Turnstile](https://dash.cloudflare.com/?to=/:account/turnstile)
