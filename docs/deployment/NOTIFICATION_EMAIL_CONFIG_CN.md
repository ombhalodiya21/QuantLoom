# é‚®ç®± SMTP é€šçŸ¥é…ç½®æŒ‡å—

> QuantLoom æ”¯æŒé€šè¿‡é‚®ä»¶æŽ¨é€ç­–ç•¥ä¿¡å·é€šçŸ¥ï¼Œé€‚åˆéœ€è¦è¯¦ç»†é€šçŸ¥è®°å½•çš„ç”¨æˆ·ã€‚

---

## ðŸ“‹ ç›®å½•

- [å‰ç½®è¦æ±‚](#å‰ç½®è¦æ±‚)
- [æ”¯æŒçš„é‚®ä»¶æœåŠ¡å•†](#æ”¯æŒçš„é‚®ä»¶æœåŠ¡å•†)
- [é…ç½®æ­¥éª¤](#é…ç½®æ­¥éª¤)
  - [ç¬¬ä¸€æ­¥ï¼šèŽ·å– SMTP æœåŠ¡ä¿¡æ¯](#ç¬¬ä¸€æ­¥èŽ·å–-smtp-æœåŠ¡ä¿¡æ¯)
  - [ç¬¬äºŒæ­¥ï¼šé…ç½®çŽ¯å¢ƒå˜é‡](#ç¬¬äºŒæ­¥é…ç½®çŽ¯å¢ƒå˜é‡)
  - [ç¬¬ä¸‰æ­¥ï¼šç­–ç•¥ä¸­å¯ç”¨é‚®ä»¶é€šçŸ¥](#ç¬¬ä¸‰æ­¥ç­–ç•¥ä¸­å¯ç”¨é‚®ä»¶é€šçŸ¥)
- [å¸¸è§é‚®ä»¶æœåŠ¡å•†é…ç½®ç¤ºä¾‹](#å¸¸è§é‚®ä»¶æœåŠ¡å•†é…ç½®ç¤ºä¾‹)
- [å¸¸è§é—®é¢˜](#å¸¸è§é—®é¢˜)

---

## å‰ç½®è¦æ±‚

- æ‹¥æœ‰ä¸€ä¸ªæ”¯æŒ SMTP å‘é€çš„é‚®ç®±è´¦å·
- é‚®ç®±å·²å¼€å¯ SMTP æœåŠ¡ï¼ˆéƒ¨åˆ†æœåŠ¡å•†éœ€æ‰‹åŠ¨å¼€å¯ï¼‰
- èŽ·å–é‚®ç®±çš„æŽˆæƒç æˆ–åº”ç”¨ä¸“ç”¨å¯†ç ï¼ˆéžç™»å½•å¯†ç ï¼‰
- QuantLoom åŽç«¯æœåŠ¡å·²éƒ¨ç½²å¹¶è¿è¡Œ

---

## æ”¯æŒçš„é‚®ä»¶æœåŠ¡å•†

QuantLoom æ”¯æŒä»»ä½•æ ‡å‡† SMTP åè®®çš„é‚®ä»¶æœåŠ¡å•†ï¼ŒåŒ…æ‹¬ä½†ä¸é™äºŽï¼š

| æœåŠ¡å•† | SMTP æœåŠ¡å™¨ | ç«¯å£ | åŠ å¯†æ–¹å¼ |
|--------|------------|------|----------|
| Gmail | smtp.gmail.com | 587 (TLS) / 465 (SSL) | TLS / SSL |
| Outlook/Hotmail | smtp.office365.com | 587 | TLS |
| QQ é‚®ç®± | smtp.qq.com | 587 (TLS) / 465 (SSL) | TLS / SSL |
| 163 é‚®ç®± | smtp.163.com | 465 (SSL) / 25 | SSL |
| é˜¿é‡Œä¼ä¸šé‚®ç®± | smtp.qiye.aliyun.com | 465 | SSL |
| è…¾è®¯ä¼ä¸šé‚®ç®± | smtp.exmail.qq.com | 465 | SSL |
| SendGrid | smtp.sendgrid.net | 587 | TLS |
| Mailgun | smtp.mailgun.org | 587 | TLS |
| Amazon SES | email-smtp.{region}.amazonaws.com | 587 | TLS |

---

## é…ç½®æ­¥éª¤

### ç¬¬ä¸€æ­¥ï¼šèŽ·å– SMTP æœåŠ¡ä¿¡æ¯

ä»¥ **QQ é‚®ç®±** ä¸ºä¾‹ï¼š

1. ç™»å½• QQ é‚®ç®±ç½‘é¡µç‰ˆ â†’ è®¾ç½® â†’ è´¦æˆ·
2. æ‰¾åˆ°ã€ŒPOP3/IMAP/SMTP/Exchange/CardDAV/CalDAVæœåŠ¡ã€
3. å¼€å¯ã€ŒSMTP æœåŠ¡ã€
4. æŒ‰æç¤ºç”Ÿæˆ**æŽˆæƒç **ï¼ˆ16ä½å­—æ¯ï¼‰

> âš ï¸ **é‡è¦**ï¼šæŽˆæƒç ä¸æ˜¯ QQ å¯†ç ï¼Œè¯·å¦¥å–„ä¿ç®¡ã€‚

ä»¥ **Gmail** ä¸ºä¾‹ï¼š

1. è®¿é—® [Google è´¦å·å®‰å…¨è®¾ç½®](https://myaccount.google.com/security)
2. å¼€å¯ä¸¤æ­¥éªŒè¯
3. ç”Ÿæˆã€Œåº”ç”¨ä¸“ç”¨å¯†ç ã€ï¼ˆApp Passwordï¼‰
4. é€‰æ‹©ã€Œé‚®ä»¶ã€å’Œè®¾å¤‡ç±»åž‹ï¼ŒèŽ·å– 16 ä½å¯†ç 

---

### ç¬¬äºŒæ­¥ï¼šé…ç½®çŽ¯å¢ƒå˜é‡

åœ¨ `.env` æ–‡ä»¶ä¸­é…ç½® SMTP å‚æ•°ï¼š

```bash
# =========================
# Email / SMTP é…ç½®
# =========================

# SMTP æœåŠ¡å™¨åœ°å€ï¼ˆå¿…å¡«ï¼‰
SMTP_HOST=smtp.qq.com

# SMTP ç«¯å£ï¼ˆå¿…å¡«ï¼‰
# å¸¸ç”¨ç«¯å£ï¼š587 (TLS) / 465 (SSL) / 25 (ä¸åŠ å¯†ï¼Œä¸æŽ¨è)
SMTP_PORT=465

# SMTP ç™»å½•ç”¨æˆ·åï¼ˆå¿…å¡«ï¼Œé€šå¸¸æ˜¯é‚®ç®±åœ°å€ï¼‰
SMTP_USER=your_email@qq.com

# SMTP å¯†ç æˆ–æŽˆæƒç ï¼ˆå¿…å¡«ï¼‰
SMTP_PASSWORD=your_authorization_code

# å‘ä»¶äººåœ°å€ï¼ˆå¯é€‰ï¼Œé»˜è®¤ä½¿ç”¨ SMTP_USERï¼‰
SMTP_FROM=your_email@qq.com

# æ˜¯å¦ä½¿ç”¨ STARTTLSï¼ˆç«¯å£ 587 é€šå¸¸è®¾ä¸º trueï¼‰
SMTP_USE_TLS=false

# æ˜¯å¦ä½¿ç”¨ SSLï¼ˆç«¯å£ 465 é€šå¸¸è®¾ä¸º trueï¼‰
SMTP_USE_SSL=true
```

é…ç½®å®ŒæˆåŽé‡å¯åŽç«¯æœåŠ¡ä½¿é…ç½®ç”Ÿæ•ˆã€‚

---

### ç¬¬ä¸‰æ­¥ï¼šç­–ç•¥ä¸­å¯ç”¨é‚®ä»¶é€šçŸ¥

åœ¨ç­–ç•¥é…ç½®é¡µé¢çš„ã€Œä¿¡å·é€šçŸ¥ã€è®¾ç½®ä¸­ï¼š

1. å‹¾é€‰å¯ç”¨ **Email** é€šçŸ¥æ¸ é“
2. åœ¨ **æ”¶ä»¶é‚®ç®±** å­—æ®µå¡«å…¥æŽ¥æ”¶é€šçŸ¥çš„é‚®ç®±åœ°å€

> ðŸ’¡ **æç¤º**ï¼šæ”¯æŒå¡«å…¥å¤šä¸ªé‚®ç®±åœ°å€ï¼ˆé€—å·åˆ†éš”ï¼‰ï¼Œå®žçŽ°å¤šäººé€šçŸ¥ã€‚

---

## å¸¸è§é‚®ä»¶æœåŠ¡å•†é…ç½®ç¤ºä¾‹

### QQ é‚®ç®±

```bash
SMTP_HOST=smtp.qq.com
SMTP_PORT=465
SMTP_USER=123456789@qq.com
SMTP_PASSWORD=abcdefghijklmnop  # 16ä½æŽˆæƒç 
SMTP_FROM=123456789@qq.com
SMTP_USE_TLS=false
SMTP_USE_SSL=true
```

### 163 é‚®ç®±

```bash
SMTP_HOST=smtp.163.com
SMTP_PORT=465
SMTP_USER=your_email@163.com
SMTP_PASSWORD=your_authorization_code  # æŽˆæƒç 
SMTP_FROM=your_email@163.com
SMTP_USE_TLS=false
SMTP_USE_SSL=true
```

### Gmail

```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password  # åº”ç”¨ä¸“ç”¨å¯†ç 
SMTP_FROM=your_email@gmail.com
SMTP_USE_TLS=true
SMTP_USE_SSL=false
```

### Outlook / Office 365

```bash
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=your_email@outlook.com
SMTP_PASSWORD=your_password
SMTP_FROM=your_email@outlook.com
SMTP_USE_TLS=true
SMTP_USE_SSL=false
```

### SendGrid

```bash
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=SG.xxxxxxxxxxxxxxxxxxxxx  # API Key
SMTP_FROM=verified_sender@yourdomain.com
SMTP_USE_TLS=true
SMTP_USE_SSL=false
```

### Amazon SES

```bash
SMTP_HOST=email-smtp.us-east-1.amazonaws.com  # æ›¿æ¢ä¸ºæ‚¨çš„åŒºåŸŸ
SMTP_PORT=587
SMTP_USER=AKIAIOSFODNN7EXAMPLE  # SMTP å‡­è¯ç”¨æˆ·å
SMTP_PASSWORD=your_smtp_password  # SMTP å‡­è¯å¯†ç 
SMTP_FROM=verified@yourdomain.com
SMTP_USE_TLS=true
SMTP_USE_SSL=false
```

---

## å¸¸è§é—®é¢˜

### Q: å‘é€å¤±è´¥ï¼Œæç¤ºè®¤è¯é”™è¯¯ï¼Ÿ

1. æ£€æŸ¥ç”¨æˆ·åå’Œå¯†ç ï¼ˆæŽˆæƒç ï¼‰æ˜¯å¦æ­£ç¡®
2. ç¡®è®¤å·²å¼€å¯é‚®ç®±çš„ SMTP æœåŠ¡
3. éƒ¨åˆ†é‚®ç®±éœ€è¦ä½¿ç”¨æŽˆæƒç è€Œéžç™»å½•å¯†ç 

### Q: è¿žæŽ¥è¶…æ—¶ï¼Ÿ

1. æ£€æŸ¥ SMTP æœåŠ¡å™¨åœ°å€å’Œç«¯å£æ˜¯å¦æ­£ç¡®
2. ç¡®è®¤æœåŠ¡å™¨é˜²ç«å¢™æ˜¯å¦æ”¾è¡Œå¯¹åº”ç«¯å£
3. å¦‚ä½¿ç”¨ä»£ç†ï¼Œç¡®è®¤ä»£ç†é…ç½®æ­£ç¡®

### Q: TLS å’Œ SSL å¦‚ä½•é€‰æ‹©ï¼Ÿ

| ç«¯å£ | åŠ å¯†æ–¹å¼ | é…ç½® |
|------|---------|------|
| 587 | STARTTLS | `SMTP_USE_TLS=true`, `SMTP_USE_SSL=false` |
| 465 | éšå¼ SSL | `SMTP_USE_TLS=false`, `SMTP_USE_SSL=true` |
| 25 | æ— åŠ å¯† | `SMTP_USE_TLS=false`, `SMTP_USE_SSL=false` ï¼ˆä¸æŽ¨èï¼‰|

### Q: é‚®ä»¶è¢«æ ‡è®°ä¸ºåžƒåœ¾é‚®ä»¶ï¼Ÿ

1. ä½¿ç”¨ä¸Ž `SMTP_USER` ä¸€è‡´çš„ `SMTP_FROM` åœ°å€
2. è€ƒè™‘ä½¿ç”¨ä¸“ä¸šé‚®ä»¶æœåŠ¡ï¼ˆå¦‚ SendGridã€Mailgunï¼‰
3. é…ç½®åŸŸå SPFã€DKIMã€DMARC è®°å½•ï¼ˆä¼ä¸šé‚®ç®±ï¼‰

### Q: å¯ä»¥å‘é€ HTML æ ¼å¼é‚®ä»¶å—ï¼Ÿ

æ˜¯çš„ï¼ŒQuantLoom è‡ªåŠ¨å‘é€åŒ…å«æ ¼å¼åŒ–ä¿¡æ¯çš„ HTML é‚®ä»¶ï¼ŒåŒæ—¶é™„å¸¦çº¯æ–‡æœ¬å¤‡é€‰å†…å®¹ä»¥ç¡®ä¿å…¼å®¹æ€§ã€‚

---

## ç›¸å…³æ–‡æ¡£

- [Telegram é€šçŸ¥é…ç½®](./NOTIFICATION_TELEGRAM_CONFIG_CN.md)
- [æ‰‹æœºçŸ­ä¿¡é€šçŸ¥é…ç½®](./NOTIFICATION_SMS_CONFIG_CN.md)
- [ç­–ç•¥å¼€å‘æŒ‡å—](../trading/STRATEGY_DEV_GUIDE_CN.md)
