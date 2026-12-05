# QuantLoom æŒ‡æ ‡å¼€å‘æŒ‡å—

> é€‚ç”¨èŒƒå›´ï¼šå½“å‰ QuantLoom å›¾è¡¨æŒ‡æ ‡å¥‘çº¦
> é¢å‘è¯»è€…ï¼šç¬¬ä¸€æ¬¡ç¼–å†™æŒ‡æ ‡çš„ç”¨æˆ·ã€ä»Ž Pine/é€šè¾¾ä¿¡å…¬å¼è¿ç§»çš„å¼€å‘è€…ï¼Œä»¥åŠéœ€è¦å®¡æŸ¥ AI ç”Ÿæˆä»£ç çš„ç»´æŠ¤è€…

QuantLoom æŒ‡æ ‡æ˜¯è¿è¡Œåœ¨æŒ‡æ ‡ç¼–è¾‘å™¨ä¸­çš„ Python å›¾è¡¨ç¨‹åºã€‚å®ƒè¯»å–å½“å‰å›¾è¡¨çš„ K çº¿æ•°æ®ï¼Œè®¡ç®—åºåˆ—ï¼Œå¹¶é€šè¿‡ <code>output</code> è¿”å›žæ›²çº¿ã€æ ‡è®°å’Œç¨€ç–å›¾å±‚ã€‚

æœ€é‡è¦çš„è¾¹ç•Œæ˜¯ï¼š**æŒ‡æ ‡åªè´Ÿè´£çœ‹å›¾ï¼Œä¸è´Ÿè´£äº¤æ˜“æ‰§è¡Œã€‚**

æŒ‡æ ‡ä¸èƒ½ä¸‹å•ã€å›žæµ‹ã€è¿è¡Œå®žç›˜ã€è¯»å–è´¦æˆ·ã€ç®¡ç†ä»“ä½ã€è®¾ç½®æ æ†æˆ–æ‰§è¡Œæ­¢ç›ˆæ­¢æŸã€‚éœ€è¦äº¤æ˜“æ—¶ï¼Œåº”å…ˆæŠŠæŒ‡æ ‡ä¸­çš„è§†è§‰ä¿¡å·è½¬æ¢æˆ Strategy API V2 ç­–ç•¥ï¼Œå†åœ¨ç­–ç•¥é¡µå®ŒæˆéªŒè¯ã€å›žæµ‹å’Œéƒ¨ç½²ã€‚

ä¸Ž TradingView/Pine çš„å…¼å®¹ç›®æ ‡æ˜¯ï¼š**è¦†ç›–å¸¸ç”¨å•æ ‡çš„æŒ‡æ ‡çš„è®¡ç®—ä¸Žè§†è§‰è¯­ä¹‰ï¼ŒåŒ…æ‹¬ç”±å®¿ä¸»æœ‰ç•Œé¢„å–çš„åŒæ ‡çš„å…¶ä»–å‘¨æœŸï¼›ä¸å…¼å®¹ Pine è¯­æ³•ã€è·¨æ ‡çš„æ•°æ®ã€å…¨éƒ¨ Pine API æˆ–é€ Tick æ‰§è¡Œæ¨¡åž‹ã€‚** ä»Ž Pine è¿ç§»æ—¶éœ€è¦æŠŠå…¬å¼æ”¹å†™ä¸º Python/pandasï¼Œå¹¶æŒ‰æœ¬æ–‡çš„ <code>output</code> å¥‘çº¦è¿”å›žç»“æžœã€‚

---

## 1. å…ˆå®Œæˆä¸€ä¸ªæœ€å°æŒ‡æ ‡

æŠŠä¸‹é¢ä»£ç ç²˜è´´åˆ°æŒ‡æ ‡ç¼–è¾‘å™¨å¹¶è¿è¡Œï¼š

~~~python
my_indicator_name = "Close Line"
my_indicator_description = "Displays the close price as a chart overlay."

df = df.copy()

close_line = [
    None if pd.isna(value) else float(value)
    for value in df["close"]
]

output = {
    "schema_version": 2,
    "name": my_indicator_name,
    "plots": [
        {
            "name": "Close",
            "data": close_line,
            "color": "#3B82F6",
            "type": "line",
            "overlay": True,
        }
    ],
    "signals": [],
    "layers": [],
    "tables": [],
}
~~~

è¿™ä¸ªä¾‹å­å±•ç¤ºäº†å®Œæ•´çš„æœ€å°å¥‘çº¦ï¼š

1. å£°æ˜Žåç§°å’Œæè¿°ã€‚
2. ç”¨ <code>df = df.copy()</code> åˆ›å»ºå·¥ä½œå‰¯æœ¬ã€‚
3. è®¡ç®—ä¸Ž K çº¿ç­‰é•¿çš„æ•°æ®ã€‚
4. è®¾ç½® <code>output</code> å­—å…¸ã€‚

å»ºè®®æ–°æŒ‡æ ‡æŒ‰â€œå…ˆç”»ä¸€æ¡çº¿ï¼Œå†åŠ å‚æ•°ï¼Œå†åŠ äº‹ä»¶æ ‡è®°ï¼Œæœ€åŽæ‰åŠ å¤æ‚å›¾å±‚â€çš„é¡ºåºå¼€å‘ã€‚

---

## 2. æŒ‡æ ‡ã€ç­–ç•¥å’Œè½¬æ¢æµç¨‹çš„è¾¹ç•Œ

| äº§ç‰© | è´Ÿè´£å†…å®¹ | ä¸è´Ÿè´£å†…å®¹ |
| --- | --- | --- |
| Chart Indicator | æ›²çº¿ã€å‰¯å›¾ã€ç¯å¸¦ã€è§†è§‰æ ‡è®°ã€åŒºåŸŸã€æ ‡ç­¾ | å›žæµ‹ã€å®žç›˜ã€è®¢å•ã€ä»“ä½ã€æ æ†ã€äº¤æ˜“é£ŽæŽ§ |
| Strategy API V2 | æ•°æ®è®¢é˜…ã€äº¤æ˜“ä¿¡å·ã€è®¢å•æ„å›¾ã€ä»“ä½ã€å›žæµ‹ã€å®žç›˜ã€ä¿æŠ¤è§„åˆ™ | æŒ‡æ ‡é¡µçš„ <code>output</code> å›¾è¡¨æ¸²æŸ“ |
| Indicator-to-Strategy | æŠŠè§†è§‰ä¿¡å·çš„çœŸå®žå«ä¹‰ç¿»è¯‘æˆå¯æ‰§è¡Œç­–ç•¥ | åœ¨åŽŸæŒ‡æ ‡ä¸­æ··å…¥ä¸‹å•é€»è¾‘ |

<code>output["signals"]</code> åªæ˜¯å›¾ä¸Šçš„äº‹ä»¶æ ‡è®°ã€‚ä¾‹å¦‚ <code>sell</code> ç±»åž‹çš„ â€œDeathâ€ æ ‡è®°å¯ä»¥è¡¨ç¤ºå¤šå¤´ç¦»åœºæé†’ï¼Œä¹Ÿå¯ä»¥è¡¨ç¤ºè¡Œæƒ…è½¬å¼±ï¼›å®ƒä¸ä¼šè‡ªåŠ¨å¼€ç©ºï¼Œæ›´ä¸ä¼šè‡ªåŠ¨åæ‰‹ã€‚

å°†åªåšå¤šæŒ‡æ ‡è½¬æ¢æˆç­–ç•¥æ—¶ï¼Œé€šå¸¸é‡‡ç”¨ï¼š

- æ˜Žç¡®çš„çœ‹å¤šå…¥åœºäº‹ä»¶ â†’ <code>open_long</code>
- æ˜Žç¡®çš„çœ‹ç©ºç¦»åœºäº‹ä»¶ â†’ <code>close_long</code>
- åªæœ‰ç”¨æˆ·æ˜Žç¡®è¦æ±‚åšç©ºï¼Œå¹¶æä¾›ç‹¬ç«‹çš„çœ‹ç©ºå…¥åœºè§„åˆ™æ—¶ï¼Œæ‰ç”Ÿæˆ <code>open_short</code>

ä¸è¦åœ¨æŒ‡æ ‡é‡Œåˆ›å»º <code>open_long</code>ã€<code>close_long</code>ã€<code>open_short</code>ã€<code>close_short</code>ã€<code>add_long</code> æˆ– <code>reduce_long</code> ç­‰æ‰§è¡Œåˆ—ï¼Œä¹Ÿä¸è¦ä½¿ç”¨æ—§å¼ <code># @strategy</code> æ³¨è§£ã€‚

---

## 3. è¿è¡ŒçŽ¯å¢ƒä¸Žè¾“å…¥æ•°æ®

è¿è¡Œæ—¶é¢„ç½®ï¼š

- <code>df</code>ï¼šå½“å‰å›¾è¡¨çš„ pandas DataFrameï¼ŒæŒ‰æ—¶é—´ä»Žæ—§åˆ°æ–°æŽ’åˆ—ï¼Œæ¯è¡Œå¯¹åº”ä¸€æ ¹ K çº¿ã€‚
- <code>params</code>ï¼šç”±å‚æ•°å£°æ˜Žå’Œå‚æ•°é¢æ¿åˆå¹¶å¾—åˆ°çš„å­—å…¸ã€‚
- <code>pd</code>ï¼šé¢„ç½®çš„ pandasã€‚
- <code>np</code>ï¼šé¢„ç½®çš„ numpyã€‚
- <code>ctx</code>ã€<code>request_series</code> å’Œ <code>request_lower_tf</code>ï¼šç¬¬ 18 èŠ‚è¯´æ˜Žçš„æœ‰ç•ŒåŒæ ‡çš„å¤šå‘¨æœŸåŠ©æ‰‹ã€‚
- <code>open</code>ã€<code>high</code>ã€<code>low</code>ã€<code>close</code>ã€<code>volume</code>ï¼šéƒ¨åˆ†è¿è¡Œå…¥å£è¿˜æä¾›åŒåä¾¿æ· Seriesï¼›ä¸ºäº†å¯è¯»æ€§å’Œå¯ç§»æ¤æ€§ï¼Œæ•™ç¨‹å»ºè®®ä¼˜å…ˆä½¿ç”¨ <code>df["close"]</code>ã€‚

æ¯æ¬¡éªŒè¯æˆ–é¢„è§ˆéƒ½ä¼šåœ¨æ–°çš„æ— å‡­è¯è¿›ç¨‹ä¸­æ‰§è¡ŒæŒ‡æ ‡ã€‚å®¿ä¸»ä¼šå…ˆè§£æžå¹¶é™åˆ¶åŒæ ‡çš„å¤šå‘¨æœŸè¯·æ±‚ï¼Œå†åªå‘é€åºåˆ—åŒ–è¡Œæƒ…ã€å‚æ•°å’ŒæŒ‡æ ‡ä¸Šä¸‹æ–‡ã€‚<code>request_series</code>ã€<code>request_lower_tf</code> ç­‰åŠ©æ‰‹è¯»å–çš„æ˜¯å®¿ä¸»é¢„å–çš„æ•°æ®ï¼Œä¸ä¼šä»ŽæŒ‡æ ‡ä»£ç å†…å‘èµ·ç½‘ç»œæˆ–æ•°æ®åº“è¯·æ±‚ã€‚è¿›ç¨‹è¿”å›žç»è¿‡æ ¡éªŒçš„è¾“å‡ºåŽç«‹å³é€€å‡ºï¼Œå› æ­¤æ¨¡å—å…¨å±€å˜é‡å’Œç¼“å­˜ä¸ä¼šè·¨è¿è¡Œä¿ç•™ã€‚

æ ‡å‡† OHLCV å­—æ®µï¼š

~~~python
open_price = df["open"]
high = df["high"]
low = df["low"]
close = df["close"]
volume = df["volume"]
~~~

æ³¨æ„ï¼š

- ä¸è¦å‡è®¾ä¸€å®šå­˜åœ¨ <code>time</code> åˆ—ï¼Œæ—¶é—´ä¹Ÿå¯èƒ½å·²ç»åœ¨ DataFrame ç´¢å¼•ä¸­ã€‚
- ä¸è¦é‡å‘½åæˆ–åˆ é™¤ OHLCV åˆ—ã€‚
- å¯é€‰å­—æ®µå¿…é¡»å…ˆæ£€æŸ¥ï¼Œä¾‹å¦‚ <code>if "turnover" in df.columns:</code>ã€‚
- ä¿®æ”¹ DataFrame å‰å…ˆæ‰§è¡Œ <code>df = df.copy()</code>ã€‚
- æ ¸å¿ƒåºåˆ—è®¡ç®—ä¼˜å…ˆä½¿ç”¨ <code>rolling</code>ã€<code>ewm</code>ã€<code>shift</code>ã€<code>where</code> ç­‰å‘é‡åŒ–æ“ä½œã€‚

---

## 4. æ–‡ä»¶ç»“æž„ä¸Žå…ƒæ•°æ®

æŽ¨èç»“æž„ï¼š

~~~python
# @param period int 20 Calculation period

my_indicator_name = "Example Indicator"
my_indicator_description = "Explains what is drawn and how events are marked."

df = df.copy()

period = int(params.get("period", 20))

# Helper functions
# Series calculation
# Marker construction

output = {
    "schema_version": 2,
    "name": my_indicator_name,
    "plots": [],
    "signals": [],
    "layers": [],
    "tables": [],
}
~~~

æ¯ä¸ªæŒ‡æ ‡éƒ½åº”å£°æ˜Žï¼š

~~~python
my_indicator_name = "Dual EMA Viewer"
my_indicator_description = "Chart-only EMA crossover indicator with visual event markers."
~~~

åç§°åº”ç®€çŸ­ç¨³å®šï¼›æè¿°åº”è¯´æ˜Žï¼š

- è®¡ç®—äº†ä»€ä¹ˆï¼›
- åœ¨ä¸»å›¾è¿˜æ˜¯å‰¯å›¾æ˜¾ç¤ºï¼›
- æ ‡è®°ä»£è¡¨ä»€ä¹ˆäº‹ä»¶ï¼›
- æœ‰å“ªäº›é‡è¦å‚æ•°ã€‚

ä¸è¦åœ¨æè¿°ä¸­æ‰¿è¯ºæ”¶ç›Šæˆ–æš—ç¤ºå·²é€šè¿‡å®žç›˜éªŒè¯ã€‚

æ ¹æ®é¡¹ç›®æºç è§„åˆ™ï¼Œä»£ç æ ‡è¯†ç¬¦ã€å…ƒæ•°æ®ã€æ³¨é‡Šã€å‚æ•°æè¿°å’Œé»˜è®¤æ˜¾ç¤ºæ ‡ç­¾ä½¿ç”¨è‹±æ–‡ã€‚ä¸­æ–‡å¯ä»¥ç”¨äºŽæœ¬æ•™ç¨‹æ­£æ–‡ï¼›åªæœ‰ç”¨æˆ·æ˜Žç¡®è¦æ±‚æœ¬åœ°åŒ–æ˜¾ç¤ºæ ‡ç­¾æ—¶ï¼ŒæŒ‡æ ‡ä¸­çš„å±•ç¤ºæ–‡æœ¬æ‰ä½¿ç”¨æŒ‡å®šè¯­è¨€ã€‚

---

## 5. å‚æ•°å£°æ˜Žä¸Žå‚æ•°é¢æ¿

è¯­æ³•ï¼š

~~~python
# @param <name> <int|float|bool|str> <default> <description>
~~~

ç¤ºä¾‹ï¼š

~~~python
# @param fast_len int 12 Fast EMA period
# @param slow_len int 26 Slow EMA period
# @param band_pct float 1.5 Channel width percent
# @param show_marks bool true Show crossover markers
# @param source str close Price source
~~~

å£°æ˜Žä¸ä¼šè‡ªåŠ¨åˆ›å»º Python å˜é‡ï¼Œå¿…é¡»æ˜¾å¼è¯»å–ï¼š

~~~python
fast_len = int(params.get("fast_len", 12))
slow_len = int(params.get("slow_len", 26))
band_pct = float(params.get("band_pct", 1.5))
show_marks = bool(params.get("show_marks", True))
source = str(params.get("source", "close"))
~~~

ç¡¬æ€§è§„åˆ™ï¼š

- æ¯è¡Œåªå£°æ˜Žä¸€ä¸ªå‚æ•°ã€‚
- å‚æ•°åä½¿ç”¨åˆæ³• Python æ ‡è¯†ç¬¦ã€‚
- ç±»åž‹åªä½¿ç”¨ <code>int</code>ã€<code>float</code>ã€<code>bool</code>ã€<code>str</code> æˆ– <code>string</code>ã€‚
- æ³¨é‡Šä¸­çš„é»˜è®¤å€¼å¿…é¡»å’Œ <code>params.get</code> çš„å›žé€€å€¼ä¸€è‡´ã€‚
- å¸ƒå°”å€¼åœ¨å£°æ˜Žä¸­å†™ <code>true</code>/<code>false</code>ï¼ŒPython ä¸­å†™ <code>True</code>/<code>False</code>ã€‚
- å­—ç¬¦ä¸²é»˜è®¤å€¼ä¸èƒ½åŒ…å«ç©ºæ ¼ï¼Œå› ä¸ºè§£æžå™¨æŠŠé»˜è®¤å€¼è¯»å–ä¸ºä¸€ä¸ª tokenã€‚

å‚æ•°æœç´¢å¯åœ¨æè¿°æœ«å°¾å£°æ˜Žå€™é€‰èŒƒå›´ï¼š

~~~python
# @param period int 20 Lookback period range=5:60:5
# @param multiplier float 2.0 Band multiplier values=1.5,2.0,2.5,3.0
~~~

<code>range=start:end:step</code> æ˜¯åŒ…å«ç»ˆç‚¹çš„ç­‰å·®å€™é€‰åºåˆ—ï¼›<code>values=a,b,c</code> æ˜¯æ˜¾å¼å€™é€‰åˆ—è¡¨ã€‚å•ä¸ªå‚æ•°æœ€å¤šå±•å¼€ 1024 ä¸ªå€™é€‰å€¼ã€‚æè¿°ä¸­çš„èŒƒå›´æ ‡è®°ä¼šä»Žç”¨æˆ·å¯è§æè¿°ä¸­ç§»é™¤ã€‚

æŒ‡æ ‡å‚æ•°åªæŽ§åˆ¶è®¡ç®—å’Œæ˜¾ç¤ºã€‚ä¸è¦å£°æ˜Žè´¦æˆ·ã€æ ‡çš„ã€ä»“ä½ã€æ æ†ã€æ­¢æŸæˆ–æ­¢ç›ˆç­‰æ‰§è¡Œå‚æ•°ã€‚ç”¨æˆ·å¯é€‰æ‹©çš„åŒæ ‡çš„å‘¨æœŸåªèƒ½ä½¿ç”¨ç¬¬ 18 èŠ‚è§„å®šçš„å­—é¢é‡ç™½åå•ä¸Žå‚æ•°ç»‘å®šï¼›ä¸èƒ½æŠŠä»»æ„å­—ç¬¦ä¸²å‚æ•°å˜æˆç½‘ç»œè¯·æ±‚æˆ–è·¨æ ‡çš„è¯·æ±‚ã€‚

---

## 6. output è¾“å‡ºå¥‘çº¦

æŒ‡æ ‡è¿è¡Œç»“æŸæ—¶å¿…é¡»è®¾ç½®å­—å…¸ç±»åž‹çš„ <code>output</code>ï¼š

~~~python
output = {
    "schema_version": 2,
    "name": my_indicator_name,
    "plots": plots,
    "signals": signals,
    "layers": layers,
    "tables": tables,
}
~~~

å¯é€‰çš„å›¾è¡¨æ ·å¼å’Œè¯Šæ–­å­—æ®µï¼š

~~~python
output["bar_colors"] = [None] * len(df)
output["background_colors"] = [None] * len(df)
output["calculatedVars"] = {}
~~~

éªŒè¯è¦æ±‚ï¼š

- <code>output</code> å¿…é¡»æ˜¯å­—å…¸ã€‚
- æ–°ä»£ç åº”å°† <code>schema_version</code> è®¾ä¸º <code>2</code>ï¼›å·²æœ‰ç‰ˆæœ¬ 1 çš„ <code>plots</code>ã€<code>signals</code> å’Œ <code>layers</code> ç»§ç»­å…¼å®¹ã€‚
- è‡³å°‘å­˜åœ¨ä¸€ä¸ªå—æ”¯æŒçš„å›¾è¡¨å­—æ®µï¼š<code>plots</code>ã€<code>signals</code>ã€<code>layers</code>ã€<code>tables</code>ã€<code>bar_colors</code> æˆ– <code>background_colors</code>ã€‚
- æ¯ä¸ª <code>plot["data"]</code> çš„é•¿åº¦å¿…é¡»ç­‰äºŽ <code>len(df)</code>ã€‚
- æ¯ä¸ª <code>signal["data"]</code> çš„é•¿åº¦å¿…é¡»ç­‰äºŽ <code>len(df)</code>ã€‚
- å¦‚æžœæä¾› <code>bar_colors</code> æˆ– <code>background_colors</code>ï¼Œé•¿åº¦ä¹Ÿå¿…é¡»ç­‰äºŽ <code>len(df)</code>ã€‚
- åºåˆ—ä¸­ä¸è¦è¾“å‡º NaNã€æ­£æ— ç©·æˆ–è´Ÿæ— ç©·ï¼›ç¼ºå¤±ç‚¹ä½¿ç”¨ <code>None</code>ã€‚
- <code>layers</code> ä¸éœ€è¦é€ bar æ•°ç»„ï¼Œä½†ç´¢å¼•ã€æ—¶é—´å’Œä»·æ ¼å¿…é¡»è½åœ¨å½“å‰æ•°æ®çš„æœ‰æ•ˆè¯­ä¹‰èŒƒå›´å†…ã€‚
- <code>calculatedVars</code> æ˜¯ä¾›ç¼–è¾‘å™¨æŸ¥çœ‹çš„ JSON-safe è¯Šæ–­æ•°æ®ï¼Œæœ¬èº«ä¸ä¼šæ¸²æŸ“å›¾å½¢ã€‚

æŽ¨èæ€»æ˜¯æ˜¾å¼æä¾›ç©ºåˆ—è¡¨ï¼Œè¿™æ ·ç»“æž„æœ€æ¸…æ™°ï¼š

~~~python
output = {
    "schema_version": 2,
    "name": my_indicator_name,
    "plots": [],
    "signals": [],
    "layers": [],
    "tables": [],
}
~~~

---

## 7. plotsï¼šä¸»å›¾æ›²çº¿ä¸Žå‰¯å›¾åºåˆ—

æ¯ä¸ª plot è‡³å°‘åŒ…å«ï¼š

| å­—æ®µ | ç±»åž‹ | å«ä¹‰ |
| --- | --- | --- |
| <code>name</code> | str | å›¾ä¾‹å’Œåºåˆ—åç§° |
| <code>data</code> | list | ä¸Ž <code>df</code> ç­‰é•¿çš„æ•°å€¼/<code>None</code> åˆ—è¡¨ |
| <code>color</code> | str | æŽ¨èä½¿ç”¨ <code>#RRGGBB</code> |
| <code>overlay</code> | bool | <code>True</code> ä¸»å›¾ï¼Œ<code>False</code> å‰¯å›¾ |
| <code>type</code> | strï¼Œå¯é€‰ | <code>line</code>ã€<code>bar</code>ã€<code>circle</code>ã€<code>cloud</code>ã€<code>candlestick</code> æˆ– <code>background</code>ï¼›åˆ«åè§ä¸‹è¡¨ |

å½“å‰å…¬å¼€ç»˜å›¾ç±»åž‹ï¼š

| å†™æ³• | è§„èŒƒåŒ–ç»“æžœ | å…¸åž‹ Pine å¯¹åº” |
| --- | --- | --- |
| <code>line</code> | æŠ˜çº¿ | <code>plot(..., style=plot.style_line)</code> |
| <code>bar</code>ã€<code>histogram</code>ã€<code>column</code> | ä»ŽåŸºå‡†å€¼ç»˜åˆ¶çš„æŸ± | histogram/columns |
| <code>circle</code>ã€<code>dot</code>ã€<code>point</code>ã€<code>scatter</code> | åœ†ç‚¹ | circles/scatter |
| <code>lamp</code> | ç¯å¸¦åœ†ç‚¹ï¼›åŒä¸€å‰¯å›¾æœ‰è‡³å°‘ 3 ä¸ªç¯å¸¦åºåˆ—æ—¶è‡ªåŠ¨æŒ‰è¡ŒæŽ’åˆ— | çŠ¶æ€é¢æ¿çš„è¿‘ä¼¼è¡¨è¾¾ |
| <code>cloud</code>ã€<code>band</code>ã€<code>fill_between</code>ã€<code>fill-between</code> | å¡«å……ä¸Šä¸‹ä¸¤æ¡åºåˆ—ä¹‹é—´çš„åŒºåŸŸ | <code>fill(plot1, plot2)</code> |
| <code>candlestick</code>ã€<code>candle</code>ã€<code>ohlc</code> | æŒ‡æ ‡ç”Ÿæˆçš„ OHLC K çº¿ | <code>plotcandle()</code>/<code>plotbar()</code> |
| <code>background</code> | é€ bar å›¾è¡¨èƒŒæ™¯ | <code>bgcolor()</code> |

æ ·å¼å­—æ®µæŒ‰å›¾å½¢ç±»åž‹ç”Ÿæ•ˆï¼š

- é€šç”¨ï¼š<code>color</code>ã€<code>opacity</code>ã€‚
- æŠ˜çº¿ï¼š<code>lineWidth</code>ï¼Œä»¥åŠ <code>lineStyle</code>/<code>style</code>ï¼ˆä¾‹å¦‚ <code>solid</code>ã€<code>dashed</code>ï¼‰ã€‚
- æŸ±å’Œåœ†ç‚¹ï¼š<code>size</code>/<code>radius</code>ã€<code>borderColor</code>ã€<code>borderSize</code>ï¼›æŸ±è¿˜å¯è®¾ç½® <code>baseValue</code>ã€‚
- äº‘å¸¦ï¼šæ¯ä¸ªç‚¹ä½¿ç”¨ <code>upper</code> å’Œ <code>lower</code>ï¼Œå¯é€ç‚¹è®¾ç½® <code>color</code>ï¼›<code>opacity</code> çš„æœ‰æ•ˆèŒƒå›´ä¸º <code>0.02</code> è‡³ <code>0.30</code>ã€‚è®¾ç½® <code>title=False</code> å¯éšè—äº‘å¸¦å›¾ä¾‹ã€‚
- K çº¿ï¼šæ¯ä¸ªç‚¹ä¸º <code>None</code>ï¼Œæˆ–åŒ…å«æœ‰é™æ•°å€¼çš„ <code>open</code>ã€<code>high</code>ã€<code>low</code>ã€<code>close</code>ï¼Œå¹¶å¯è®¾ç½® <code>color</code>ã€<code>fillColor</code>ã€<code>borderColor</code> å’Œ <code>wickColor</code>ã€‚
- èƒŒæ™¯ï¼šä½¿ç”¨é€æ˜Žåº¦å…‹åˆ¶çš„é€ bar é¢œè‰²ï¼Œç¡®ä¿å®¿ä¸» K çº¿ã€ä¿¡å·å’Œæ–‡å­—å¯è¯»ã€‚ç»™å®¿ä¸»å›¾è¡¨ç€è‰²æ—¶ï¼Œé€šå¸¸ç›´æŽ¥è®¾ç½® <code>output["background_colors"]</code> æ›´ç®€å•ã€‚
- åŒä¸€æŒ‡æ ‡å†…æ‰€æœ‰ <code>overlay=False</code> çš„åºåˆ—å…±äº«ä¸€ä¸ªå‰¯å›¾ï¼Œä¸ä¼šåƒå¤šä¸ªç‹¬ç«‹ Pine è„šæœ¬é‚£æ ·è‡ªåŠ¨åˆ›å»ºå¤šä¸ªå‰¯å›¾ã€‚

éœ€è¦ Pine çš„ series color/åŠ¨æ€ç‚¹å¤§å°æ—¶ï¼Œ<code>data</code> çš„å•ç‚¹å¯ä»¥ä»Žæ•°å€¼æ‰©å±•ä¸ºå¯¹è±¡ï¼š

~~~python
dynamic_points = [
    None,
    {"value": 102.5, "color": "#22C55E", "size": 4},
    {"value": 101.8, "color": "#EF4444", "size": 6},
]
~~~

å¯¹è±¡ä¸­çš„æ•°å€¼é”®å¯ä½¿ç”¨ <code>value</code>ã€<code>y</code> æˆ– <code>data</code>ï¼›é¢œè‰²é”®å¯ä½¿ç”¨ <code>color</code>ã€<code>fillColor</code> æˆ– <code>backgroundColor</code>ï¼›å¤§å°é”®å¯ä½¿ç”¨ <code>size</code>ã€<code>radius</code> æˆ– <code>r</code>ã€‚æŽ¨èåœ¨æ–°ä»£ç ä¸­åªä½¿ç”¨ç¬¬ä¸€ç»„è§„èŒƒå­—æ®µ <code>value/color/size</code>ã€‚

### å¡«å……äº‘å¸¦

äº‘å¸¦çš„æ¯ä¸ªç‚¹æ˜¯åŒ…å« <code>upper</code> å’Œ <code>lower</code> çš„å¯¹è±¡ï¼Œåˆ—è¡¨é•¿åº¦ä»é¡»ç­‰äºŽ <code>len(df)</code>ã€‚éœ€è¦ä¸­æ–­äº‘å¸¦çš„é¢„çƒ­åŒºæˆ–éœ‡è¡åŒºåº”è¾“å‡º <code>None</code>ï¼Œé¿å…è·¨è¶Šç©ºç™½åŒºé”™è¯¯è¿žçº¿ã€‚æ¸²æŸ“å™¨ä¼šè‡ªåŠ¨æŽ’åºä¸Šä¸‹å€¼ï¼Œå› æ­¤ä¸¤æ¡çº¿äº¤å‰æ—¶äº‘å¸¦ä»èƒ½æ­£ç¡®æ˜¾ç¤ºã€‚

~~~python
# @param cloud_opacity float 0.10 Cloud opacity range=0.03:0.24:0.01

cloud_opacity = min(0.24, max(0.03, float(params.get("cloud_opacity", 0.10))))
trend_cloud = []

for index in range(len(df)):
    fast_value = ema_fast.iloc[index]
    slow_value = ema_slow.iloc[index]

    if pd.isna(fast_value) or pd.isna(slow_value) or not bool(trending.iloc[index]):
        trend_cloud.append(None)
        continue

    trend_cloud.append(
        {
            "upper": float(max(fast_value, slow_value)),
            "lower": float(min(fast_value, slow_value)),
            "color": "#22C55E" if fast_value >= slow_value else "#F43F5E",
        }
    )

plots = [
    {
        "name": "è¶‹åŠ¿äº‘",
        "title": False,
        "data": trend_cloud,
        "color": "#22C55E",
        "type": "cloud",
        "overlay": True,
        "opacity": cloud_opacity,
    },
]
~~~

è§„èŒƒå­—æ®µä¸º <code>upper/lower/color</code>ã€‚ä¸Šæ²¿å…¼å®¹ <code>top</code>ã€<code>high</code>ã€<code>value</code>ã€<code>y</code>ã€<code>data</code>ï¼Œä¸‹æ²¿å…¼å®¹ <code>bottom</code>ã€<code>low</code>ã€‚æ–°æŒ‡æ ‡åº”ä¼˜å…ˆä½¿ç”¨è§„èŒƒå­—æ®µã€‚

ç¤ºä¾‹ï¼š

~~~python
plots = [
    {
        "name": "EMA Fast",
        "data": fast_values,
        "color": "#22C55E",
        "type": "line",
        "overlay": True,
    },
    {
        "name": "RSI",
        "data": rsi_values,
        "color": "#8B5CF6",
        "type": "line",
        "overlay": False,
    },
]
~~~

ä»·æ ¼å‡çº¿ã€å¸ƒæž—å¸¦å’Œé€šé“é€šå¸¸ä½¿ç”¨ä¸»å›¾ï¼›RSIã€MACD å’ŒçŠ¶æ€ç¯å¸¦é€šå¸¸ä½¿ç”¨å‰¯å›¾ã€‚

ç»Ÿä¸€å¤„ç†ç©ºå€¼ï¼š

~~~python
def to_plot_list(series):
    return [
        None if pd.isna(value) else float(value)
        for value in series
    ]
~~~

ä¸è¦æŠŠä»·æ ¼å åŠ çº¿çš„é¢„çƒ­ç©ºå€¼å¡«æˆ 0ï¼Œå¦åˆ™å›¾ä¸Šä¼šå‡ºçŽ°ä»Žé›¶ç‚¹æ‹‰åˆ°çœŸå®žä»·æ ¼çš„è¯¯å¯¼æ€§çº¿æ®µã€‚

---

## 8. signalsï¼šç¨€ç–è§†è§‰äº‹ä»¶

signal ç¤ºä¾‹ï¼š

~~~python
signals = [
    {
        "type": "buy",
        "text": "Long Entry",
        "color": "#22C55E",
        "data": entry_marks,
    },
    {
        "type": "sell",
        "text": "Long Exit",
        "color": "#EF4444",
        "data": exit_marks,
    },
]
~~~

è§„åˆ™ï¼š

- <code>type</code> é€šå¸¸ä¸º <code>buy</code> æˆ– <code>sell</code>ï¼ŒåªæŽ§åˆ¶æ ‡è®°æ–¹å‘ï¼Œä¸æ˜¯ä¿¡å·åç§°ã€‚
- <code>text</code> æ˜¯ç¨³å®šçš„ä¿¡å·åï¼›å¯é€‰ <code>textData</code> å¯ä¸ºæ¯æ ¹ bar æä¾›ä¸åŒæ ‡ç­¾ã€‚
- æœ€ç¨³å®šã€æœ€ä¾¿äºŽé€šçŸ¥ç³»ç»Ÿè¯†åˆ«çš„å†™æ³•ï¼Œæ˜¯ç”¨ <code>data[i]</code> ä¸­çš„æœ‰é™éžé›¶ä»·æ ¼æ¿€æ´»ç¬¬ i æ ¹ bar çš„ä¿¡å·ã€‚
- <code>text</code> æˆ– <code>textData</code> æœ¬èº«ä¸ä¼šæ¿€æ´»ä¿¡å·ã€‚
- æ— ä¿¡å·ä½ç½®å¿…é¡»ä½¿ç”¨çœŸå®žçš„ <code>None</code>ã€‚
- é»˜è®¤æ ‡è®°ä¸€æ¬¡æ€§äº‹ä»¶ï¼Œä¸è¦åœ¨æ¡ä»¶æŒç»­ä¸ºçœŸæ—¶æ¯æ ¹ bar éƒ½é‡å¤æ ‡è®°ã€‚

å…¼å®¹æ ¼å¼ä¹Ÿå…è®¸ <code>True</code>ï¼Œæˆ– <code>{"active": True, "price": ..., "text": ..., "color": ...}</code>ã€‚å¸ƒå°”å€¼æ²¡æœ‰ä»·æ ¼æ—¶ï¼Œæ¸²æŸ“å™¨ä¼šæŒ‰å½“å‰ K çº¿é«˜ä½Žç‚¹å®šä½ã€‚ä¸ºäº†è®©å›¾è¡¨é¢„è§ˆã€ä¿å­˜åŽçš„ä¿¡å·ç›‘æŽ§å’Œæœªæ¥å®¢æˆ·ç«¯ä¿æŒä¸€è‡´ï¼Œæ–°æŒ‡æ ‡ä¼˜å…ˆä½¿ç”¨â€œä»·æ ¼æˆ– <code>None</code>â€æ ¼å¼ï¼›åªæœ‰ç¡®å®žéœ€è¦é€ç‚¹æ–‡æœ¬/é¢œè‰²æ—¶æ‰ä½¿ç”¨å¯¹è±¡ã€‚

<code>renderMode</code> æŽ§åˆ¶æŒç»­æ¡ä»¶å¦‚ä½•å˜æˆæ ‡è®°ï¼š

| å€¼ | è¡Œä¸º |
| --- | --- |
| <code>events</code>ï¼ˆæ˜¾å¼äº‹ä»¶æ¨¡å¼ï¼‰ | æ¯ä¸ªéžç©ºäº‹ä»¶ç‚¹éƒ½æ˜¾ç¤ºå¹¶å¯è§¦å‘é€šçŸ¥ |
| <code>points</code> / <code>markers</code> / <code>raw</code> | æ˜Žç¡®ä¿ç•™æ¯ä¸ªæ¿€æ´»ç‚¹ |
| <code>state</code> / <code>continuous</code> / <code>condition</code> | åªåœ¨ False â†’ True çš„è¾¹æ²¿æ˜¾ç¤ºå¹¶é€šçŸ¥ |

å¦‚æžœä¸æŒ‡å®šæ¨¡å¼ï¼Œè¿è¡Œæ—¶ä¼šæŠŠé«˜å¯†åº¦æ¿€æ´»åºåˆ—è¯†åˆ«ä¸ºæŒç»­çŠ¶æ€å¹¶è‡ªåŠ¨åšè¾¹æ²¿åŒ–ã€‚å…¬å…±æŒ‡æ ‡ä¸è¦ä¾èµ–è¿™ä¸ªå¯å‘å¼è§„åˆ™ï¼›åº”ç›´æŽ¥ç”Ÿæˆç¨€ç–äº‹ä»¶ï¼Œæˆ–æ˜¾å¼è®¾ç½® <code>renderMode</code>ã€‚

æŠŠçŠ¶æ€è½¬æ¢æˆè¾¹æ²¿äº‹ä»¶ï¼š

~~~python
def edge(condition):
    current = condition.fillna(False).astype(bool)
    previous = current.shift(1, fill_value=False).astype(bool)
    return current & ~previous
~~~

ç”Ÿæˆä»·æ ¼æ ‡è®°ï¼š

~~~python
entry_event = edge(ema_fast > ema_slow)
exit_event = edge(ema_fast < ema_slow)

entry_marks = [
    float(df["low"].iloc[i] * 0.995)
    if bool(entry_event.iloc[i])
    else None
    for i in range(len(df))
]

exit_marks = [
    float(df["high"].iloc[i] * 1.005)
    if bool(exit_event.iloc[i])
    else None
    for i in range(len(df))
]
~~~

å¦‚æžœè¦æ±‚â€œç¡®è®¤åŽä¸‹ä¸€æ ¹æ˜¾ç¤ºâ€ï¼š

~~~python
confirmed_entry = edge(raw_entry).shift(
    1,
    fill_value=False,
).astype(bool)
~~~

è¿™åªæ˜¯æŠŠå·²ç¡®è®¤äº‹ä»¶å‘åŽç§»åŠ¨ä¸€æ ¹ï¼Œå¹¶æ²¡æœ‰è¯»å–æœªæ¥æ•°æ®ã€‚

---

## 9. layersï¼šåŒºåŸŸã€çº¿æ®µã€æ ‡ç­¾å’ŒæŠ˜çº¿å¯¹è±¡

æ™®é€šæŒ‡æ ‡ä¼˜å…ˆä½¿ç”¨ plots å’Œ signalsã€‚åªæœ‰åœ¨ä¾›éœ€åŒºã€æ”¯æ’‘é˜»åŠ›ã€é€šé“ã€å¤±æ•ˆä½æˆ–ç»“æž„æ ‡ç­¾ç¡®å®žèƒ½æé«˜å¯è¯»æ€§æ—¶æ‰ä½¿ç”¨ layersã€‚

åŒºåŸŸï¼š

~~~python
{
    "type": "zone",
    "startIndex": 120,
    "endIndex": 180,
    "top": 105.2,
    "bottom": 101.8,
    "text": "Demand",
    "fillColor": "#22C55E",
    "borderColor": "#22C55E",
    "opacity": 0.12,
}
~~~

æ°´å¹³çº¿ï¼š

~~~python
{
    "type": "line",
    "startIndex": 100,
    "endIndex": len(df) - 1,
    "price": 98.5,
    "text": "Support",
    "color": "#F59E0B",
    "dashed": True,
}
~~~

æ–œçº¿æŠŠ <code>price</code> æ¢æˆ <code>startPrice</code> å’Œ <code>endPrice</code>ã€‚æ ‡ç­¾ï¼š

~~~python
{
    "type": "label",
    "index": len(df) - 1,
    "price": float(df["close"].iloc[-1]),
    "text": "Trend Weakens",
    "color": "#EF4444",
    "textColor": "#FFFFFF",
}
~~~

æŠ˜çº¿å¯¹è±¡ï¼š

~~~python
{
    "type": "polyline",
    "points": [
        {"index": 100, "price": 98.5},
        {"index": 120, "price": 101.2},
        {"index": 145, "price": 99.8},
    ],
    "color": "#38BDF8",
    "lineWidth": 2,
}
~~~

ç´¢å¼•å†™æ³•å¯¹å½“å‰ <code>df</code> æœ€ç¨³å®šã€‚ä¹Ÿæ”¯æŒä¸Ž K çº¿æ—¶é—´æˆ³åŒ¹é…çš„ <code>startTime</code>ã€<code>endTime</code> å’Œ <code>time</code>ã€‚

å›¾å±‚ä»ç„¶åªæ˜¯è§†è§‰å¯¹è±¡ï¼Œä¸èƒ½è¡¨ç¤ºçœŸå®žè®¢å•ã€ä»“ä½æˆ–å·²æ‰˜ç®¡æ­¢æŸã€‚

---

## 10. ä¸Ž TradingView/Pine çš„èƒ½åŠ›å¯¹åº”

QuantLoom ä¸æ‰§è¡Œ Pine æºç ã€‚è¿ç§»ç›®æ ‡æ˜¯ä¿æŒæŒ‡æ ‡å«ä¹‰ã€æ•°å€¼æ—¶åºå’Œè§†è§‰è¡¨è¾¾ä¸€è‡´ï¼Œå†ç”¨ Python/pandas å®žçŽ°ã€‚ä»¥ä¸‹æ˜¯å½“å‰å¥‘çº¦çš„çœŸå®žè¾¹ç•Œï¼š

| TradingView/Pine èƒ½åŠ›åŸŸ | å½“å‰çŠ¶æ€ | QuantLoom å†™æ³•æˆ–é™åˆ¶ |
| --- | --- | --- |
| OHLCVã€åŽ†å²å¼•ç”¨ã€æ»šåŠ¨çª—å£ | æ”¯æŒ | <code>df</code>ã€<code>shift</code>ã€<code>rolling</code>ã€<code>ewm</code> |
| <code>input.int/float/bool/string</code> | æ”¯æŒä¸»è¦è¯­ä¹‰ | <code># @param</code>ï¼›æš‚ä¸æ”¯æŒ Pine çš„ groupã€inlineã€confirm å’Œä¸“ç”¨ color/source/timeframe/symbol è¾“å…¥æŽ§ä»¶ |
| <code>ta.*</code> å¸¸ç”¨æŠ€æœ¯æŒ‡æ ‡ | è®¡ç®—è¯­ä¹‰å¯å®žçŽ° | ä½¿ç”¨ pandas/numpyï¼›æŒ‡æ ‡è¿è¡Œæ—¶æš‚ä¸æä¾›ä¸Ž Pine åŒåçš„ <code>ta</code> å‘½åç©ºé—´ï¼Œè¿ç§»æ—¶å¿…é¡»æ ¸å¯¹å¹³æ»‘ç®—æ³•ã€é¢„çƒ­å€¼å’Œ NaN è§„åˆ™ |
| <code>plot()</code>ã€histogramã€circles | æ”¯æŒå¸¸ç”¨å­é›† | <code>plots</code> çš„ line/bar/circleï¼Œæ”¯æŒä¸»å›¾/å‰¯å›¾å’Œé€ç‚¹é¢œè‰²/å¤§å° |
| ä¸¤æ¡ plot ä¹‹é—´çš„ <code>fill()</code> | æ”¯æŒ | ä½¿ç”¨ <code>cloud</code> plotï¼Œé€ç‚¹æä¾› <code>upper</code>/<code>lower</code>ï¼Œå¹¶å¯è®¾ç½®é€ç‚¹é¢œè‰² |
| <code>plotshape()</code>ã€<code>plotchar()</code> | æ”¯æŒä¸»è¦äº‹ä»¶è¯­ä¹‰ | ä½¿ç”¨ <code>signals</code>ï¼›åŠ¨æ€æ–‡å­—ç”¨ <code>textData</code> æˆ–ç‚¹å¯¹è±¡ |
| <code>hline()</code>ã€lineã€boxã€label | æ”¯æŒå¸¸ç”¨é™æ€ç»“æžœ | ä½¿ç”¨ line/zone/label layersï¼›æ¯æ¬¡è¿è¡Œè¿”å›žæœ€ç»ˆå¯¹è±¡åˆ—è¡¨ï¼Œæ²¡æœ‰ Pine å¯¹è±¡ IDã€ä¿®æ”¹æ–¹æ³•æˆ–åžƒåœ¾å›žæ”¶è¯­ä¹‰ |
| <code>alert()</code>ã€<code>alertcondition()</code> | éƒ¨åˆ†æ”¯æŒ | æŒ‡æ ‡è¾“å‡º <code>signals</code>ï¼Œä¿å­˜åŽç”±ç”¨æˆ·é…ç½®ç›‘æŽ§é€šçŸ¥ï¼›æŒ‡æ ‡ä»£ç æœ¬èº«ä¸ç›´æŽ¥å‘é€é€šçŸ¥æˆ–ä¸‹å• |
| arraysã€mapsã€ç”¨æˆ·å‡½æ•°ä¸ŽçŠ¶æ€è®¡ç®— | Python ç­‰ä»·èƒ½åŠ› | ä½¿ç”¨ list/dictã€å‡½æ•°ã€pandas Seriesï¼›è¿™æ˜¯æ•´æ®µ DataFrame æ‰¹é‡è®¡ç®—ï¼Œä¸æ˜¯ Pine çš„é€ bar <code>var</code>/<code>varip</code> æ‰§è¡Œæ¨¡åž‹ |
| linefillã€<code>bgcolor()</code>ã€<code>barcolor()</code> | æ”¯æŒå¸¸ç”¨å­é›† | ä½¿ç”¨ cloudã€<code>background_colors</code> å’Œ <code>bar_colors</code>ï¼›Pine æ¸å˜å’Œå…¨éƒ¨æ˜¾ç¤ºæ ‡å¿—ä¸ä¼šè‡ªåŠ¨å¤åˆ» |
| area/step/cross/arrowã€<code>plotcandle()</code>/<code>plotbar()</code> | éƒ¨åˆ†æ”¯æŒ | å·²æ”¯æŒ candlestick/OHLCï¼›areaã€stepã€crossã€arrow ä»éœ€æ˜Žç¡®è½¬æ¢ä¸ºåŽŸç”Ÿè¿‘ä¼¼å½¢å¼ |
| tableã€polylineã€åŠ¨æ€ drawing å¯¹è±¡ç”Ÿå‘½å‘¨æœŸ | éƒ¨åˆ†æ”¯æŒ | å·²æ”¯æŒå›ºå®š table å’Œ polylineï¼›Pine çŠ¶æ€å¯¹è±¡è¦æŒ‰æ—¶é—´é¡ºåºé‡æ”¾å¹¶è¾“å‡ºæœ‰ç•Œçš„æœ€ç»ˆå¯¹è±¡åˆ—è¡¨ |
| <code>request.security()</code>ã€<code>request.*()</code>ã€è·¨æ ‡çš„/å¤šå‘¨æœŸ | æ”¯æŒåŒæ ‡çš„å­é›† | ä½¿ç”¨æœ‰ç•Œé¢„å–çš„ <code>request_series</code>/<code>request_lower_tf</code>ï¼›è·¨æ ‡çš„ã€å®è§‚æ•°æ®ã€ç½‘ç»œè®¿é—®å’Œä»»æ„ Pine request API ä»ä¸æ”¯æŒ |
| <code>barstate.*</code>ã€é€ tick æ›´æ–°å’Œ rollback | ä¸åŒæ‰§è¡Œæ¨¡åž‹ | å½“å‰æŒ‰æ”¶åˆ°çš„å®Œæ•´ DataFrame æ‰¹é‡é‡ç®—ï¼›åº”ä»¥å·²å®Œæˆ K çº¿äº‹ä»¶ä½œä¸ºå¯å¤çŽ°åŸºå‡† |
| strategy.*ã€è®¢å•ã€ä»“ä½å’Œå›žæµ‹ | ä¸å±žäºŽæŒ‡æ ‡ | è½¬æ¢åˆ° Strategy API V2 |

å› æ­¤ï¼Œâ€œå¤§éƒ¨åˆ†åŠŸèƒ½ä¸€è‡´â€çš„æŽ¨èéªŒæ”¶å£å¾„æ˜¯ï¼šå¸¸è§å•æ ‡çš„æŒ‡æ ‡åœ¨ç›¸åŒ OHLCVã€å‚æ•°ã€å·²å®Œæˆ K çº¿å’Œæ˜Žç¡®è¯·æ±‚çš„åŒæ ‡çš„å‘¨æœŸè¾“å…¥ä¸Šå¾—åˆ°ç­‰ä»·æ•°å€¼å’Œäº‹ä»¶ã€‚ä¸è¦æ±‚ Pine æºç ç›´æŽ¥è¿è¡Œï¼›è·¨æ ‡çš„æˆ–å®è§‚è¯·æ±‚ã€Tick å›žæ»šã€å¤–éƒ¨ Pine åº“å’Œæœªæ”¯æŒçš„ç»˜å›¾æ ·å¼ä»ä¸åœ¨å…¼å®¹èŒƒå›´å†…ã€‚

è¿ç§» Pine æŒ‡æ ‡æ—¶é€é¡¹æ ¸å¯¹ï¼š

1. æ˜Žç¡® Pine ç‰ˆæœ¬ã€è¾“å…¥å‚æ•°ã€æºåºåˆ—å’ŒæŒ‡æ ‡æ‰€åœ¨å‘¨æœŸã€‚
2. å¯¹é½ SMA/EMA/RMA/WMAã€æ ‡å‡†å·®ã€ATR å’Œäº¤å‰ç­‰å‡½æ•°çš„ç²¾ç¡®å®šä¹‰ï¼›ä¸è¦åªæ¯”è¾ƒå‡½æ•°åç§°ã€‚
3. å¯¹é½é¢„çƒ­æœŸã€<code>na</code> ä¼ æ’­ã€é™¤é›¶å¤„ç†å’Œé¦–æ¬¡æœ‰æ•ˆ barã€‚
4. æŠŠæŒç»­æ¡ä»¶ä¸Žä¸€æ¬¡æ€§äº‹ä»¶åˆ†å¼€ï¼›Pine çš„æ¡ä»¶åºåˆ—ä¸èƒ½ç›´æŽ¥å½“æˆæ¯æ ¹ bar çš„é‡å¤é€šçŸ¥ã€‚
5. ç”¨å›ºå®š OHLCV æ ·æœ¬æ¯”è¾ƒåºåˆ—å®¹å·®ã€äº‹ä»¶ bar ç´¢å¼•å’Œå›¾å±‚é”šç‚¹ã€‚
6. Pine è„šæœ¬åŒ…å«æœªæ”¯æŒèƒ½åŠ›æ—¶ï¼Œå¿…é¡»åˆ å‡ã€è¿‘ä¼¼è¡¨è¾¾ï¼Œæˆ–å…ˆæ‰©å±•å¹³å°å¥‘çº¦ï¼Œä¸èƒ½åœ¨æŒ‡å—æˆ–ä»£ç æ³¨é‡Šä¸­å£°ç§°å®Œå…¨ä¸€è‡´ã€‚

Pine èƒ½åŠ›åˆ†ç±»å¯å‚è€ƒ TradingView å®˜æ–¹æ–‡æ¡£ï¼š[Visuals overview](https://www.tradingview.com/pine-script-docs/visuals/overview/)ã€[Inputs](https://www.tradingview.com/pine-script-docs/concepts/inputs/)ã€[Other timeframes and data](https://www.tradingview.com/pine-script-docs/concepts/other-timeframes-and-data/)ã€[Bar states](https://www.tradingview.com/pine-script-docs/concepts/bar-states/)ã€‚

---

## 11. pandas ä¸Ž numpy ç±»åž‹é™·é˜±

æœ€å¸¸è§çš„é”™è¯¯æ˜¯æŠŠ numpy ndarray å½“æˆ pandas Seriesã€‚

é”™è¯¯ï¼š

~~~python
values = np.where(close > close.shift(1), close, 0)
average = values.rolling(10).mean()
~~~

<code>np.where</code> å¯èƒ½è¿”å›ž ndarrayï¼Œè€Œ ndarray æ²¡æœ‰ <code>rolling</code>ã€<code>shift</code>ã€<code>ewm</code>ã€<code>fillna</code> æˆ– <code>iloc</code>ã€‚

ä¼˜å…ˆä½¿ç”¨ pandas åŽŸç”Ÿå†™æ³•ï¼š

~~~python
values = close.where(close > close.shift(1), 0)
average = values.rolling(10).mean()
~~~

å¿…é¡»åŒ…è£… ndarray æ—¶ï¼š

~~~python
array = np.where(close > close.shift(1), close, 0)
values = pd.Series(array, index=df.index)
~~~

ä¸€å®šä¼ å…¥ <code>index=df.index</code>ã€‚å¦åˆ™æ–° Series ä½¿ç”¨ RangeIndexï¼Œä¸Ž DatetimeIndex æ•°æ®åšè¿ç®—æ—¶ä¼šé™é»˜é”™ä½ã€‚

å¸¸ç”¨æ›¿æ¢ï¼š

| numpy å†™æ³• | pandas ä¼˜å…ˆå†™æ³• |
| --- | --- |
| <code>np.where(cond, a, b)</code> | <code>a.where(cond, b)</code> |
| <code>np.maximum(s, 0)</code> | <code>s.clip(lower=0)</code> |
| <code>np.minimum(s, k)</code> | <code>s.clip(upper=k)</code> |
| <code>np.abs(s)</code> | <code>s.abs()</code> |

---

## 12. é¿å…æœªæ¥æ•°æ®å’Œé‡ç»˜

æŒ‡æ ‡åªèƒ½ä½¿ç”¨å½“å‰åŠåŽ†å² barã€‚ç¦æ­¢ï¼š

- <code>shift(-1)</code>ã€<code>shift(-N)</code>ï¼›
- å¾ªçŽ¯ä¸­çš„ <code>iloc[i + 1]</code>ï¼›
- <code>bars_ago(-N)</code>ï¼›
- <code>rolling(..., center=True)</code>ï¼›
- ç”¨å®Œæ•´æ•°æ®é›†æœ€åŽä¸€è¡Œåå‘ä¿®æ”¹åŽ†å²ä¿¡å·ï¼›
- ä»»ä½•åˆ©ç”¨æœªæ¥æœ€é«˜ä»·ã€æœ€ä½Žä»·æˆ–æœªæ¥ç¡®è®¤ç»“æžœæ ‡è®°è¿‡åŽ» bar çš„å†™æ³•ã€‚

åˆæ³•ç¡®è®¤é€šå¸¸ä½¿ç”¨å½“å‰æ¡ä»¶ä¸Žä¸Šä¸€æ ¹çŠ¶æ€ï¼š

~~~python
cross_up = (
    (ema_fast > ema_slow)
    & (ema_fast.shift(1) <= ema_slow.shift(1))
)
~~~

å¦‚æžœä¿¡å·å¿…é¡»ç­‰å½“å‰ bar æ”¶ç›˜æ‰èƒ½ç¡®å®šï¼Œè½¬æ¢æˆç­–ç•¥åŽåº”åœ¨ä¸‹ä¸€æ ¹ bar æ‰§è¡Œï¼Œä¸è¦ä¸ºäº†è®©å›¾å½¢æ›´æ¼‚äº®è€ŒæŠŠä¿¡å·æå‰ã€‚

---

## 13. æ²™ç®±ä¸Žå®‰å…¨é™åˆ¶

å…è®¸çš„è®¡ç®—æ¨¡å—åŒ…æ‹¬ numpyã€pandasã€mathã€jsonã€datetimeã€timeã€collectionsã€functoolsã€itertoolsã€statisticsã€decimalã€fractions å’Œ copyã€‚<code>pd</code> ä¸Ž <code>np</code> å·²é¢„ç½®ï¼Œé€šå¸¸æ— éœ€ importã€‚

é™æ€æ ¡éªŒåªæ˜¯ç¬¬ä¸€å±‚ã€‚æŒ‡æ ‡æ‰§è¡Œä½¿ç”¨ <code>python -I</code>ã€å¹²å‡€çŽ¯å¢ƒã€å…³é—­ç»§æ‰¿æ–‡ä»¶æè¿°ç¬¦ã€ä¸´æ—¶å·¥ä½œç›®å½•ã€ä»… JSON è¾“å…¥è¾“å‡ºï¼Œä»¥åŠç¡¬æ€§çš„è¶…æ—¶ã€å†…å­˜ã€æ–‡ä»¶å¤§å°å’Œè¾“å‡ºå¤§å°é™åˆ¶ã€‚åœ¨å—æ”¯æŒçš„ Linux éƒ¨ç½²ä¸­ï¼Œå·¥ä½œè¿›ç¨‹ä¼šåœ¨è¿è¡ŒæŒ‡æ ‡æºç å‰å¯ç”¨ seccomp å’Œ Landlockã€‚å®ƒä¸èƒ½è¯»å–åº”ç”¨ç›®å½•æˆ–ä»»æ„å®¿ä¸»æœºæ–‡ä»¶ï¼Œä¸èƒ½åˆ›å»ºç½‘ç»œè¿žæŽ¥æˆ–å­è¿›ç¨‹ï¼Œä¹Ÿä¸ä¼šç»§æ‰¿æ•°æ®åº“ã€äº¤æ˜“æ‰€ã€æ¨¡åž‹æä¾›å•†ã€JWT æˆ–å‡­è¯åŠ å¯†å¯†é’¥ã€‚å†…æ ¸é™åˆ¶æ— æ³•å¯ç”¨æ—¶ï¼Œæ‰§è¡Œä¼šå¤±è´¥å…³é—­ã€‚

ç¦æ­¢ï¼š

- ç½‘ç»œã€æ–‡ä»¶ã€æ•°æ®åº“å’Œå­è¿›ç¨‹è®¿é—®ï¼›
- <code>eval</code>ã€<code>exec</code>ã€<code>compile</code>ã€<code>open</code>ï¼›
- åå°„ã€åŠ¨æ€å¯¼å…¥ã€dunder é€ƒé€¸å’Œæ²™ç®±ç»•è¿‡ï¼›
- pandas/numpy çš„æ–‡ä»¶è¯»å–ã€å†™å…¥å’Œåºåˆ—åŒ–æ–¹æ³•ï¼›
- <code>os</code>ã€<code>sys</code>ã€<code>requests</code>ã€<code>socket</code>ã€<code>subprocess</code>ã€<code>threading</code>ã€<code>sqlite3</code>ã€<code>pathlib</code>ã€<code>pickle</code>ã€<code>ctypes</code>ã€<code>operator</code> ç­‰æ¨¡å—ã€‚

ä»¥ä¸‹å®Œæ•´æ ‡è¯†ç¬¦å±žäºŽä¿ç•™èƒ½åŠ›ï¼Œå³ä½¿åªæ˜¯ä½œä¸ºå€¼å¼•ç”¨ã€ä½œä¸ºå›žè°ƒä¼ é€’æˆ–å¤ç”¨ä¸ºå±€éƒ¨åç§°ä¹Ÿä¼šè¢«æ‹’ç»ï¼š<code>eval</code>ã€<code>exec</code>ã€<code>compile</code>ã€<code>__import__</code>ã€<code>getattr</code>ã€<code>setattr</code>ã€<code>delattr</code>ã€<code>globals</code>ã€<code>vars</code>ã€<code>dir</code>ã€<code>breakpoint</code>ã€<code>open</code>ã€<code>input</code>ã€<code>exit</code>ã€<code>quit</code>ã€<code>chr</code> å’Œ <code>format</code>ã€‚æ ¡éªŒæŒ‰å®Œæ•´æ ‡è¯†ç¬¦åŒ¹é…ï¼Œå› æ­¤ <code>open_long</code>ã€<code>format_signal</code>ã€<code>dir_value</code> ç­‰æè¿°æ€§åç§°ä»ç„¶åˆæ³•ã€‚ä¸è¦é€šè¿‡å˜é‡ã€å­—ç¬¦ä¸²æ‹¼æŽ¥ã€å­—ç¬¦ä¸²ä¹˜æ³•æˆ– f-string é—´æŽ¥æž„é€  dunder åç§°ã€‚

æŒ‡æ ‡éªŒè¯æœ‰è¶…æ—¶é™åˆ¶ã€‚é¿å…æ— ç•Œå¾ªçŽ¯ã€é€’å½’çˆ†ç‚¸å’Œé€è¡Œæ‰§è¡Œçš„é«˜å¤æ‚åº¦ç®—æ³•ã€‚

æ ‡å‡†éªŒè¯æµç¨‹é‡‡ç”¨ 20 ç§’è¶…æ—¶ã€1 GiB åœ°å€ç©ºé—´å’Œ 32 MiB ç¼–ç è¾“å‡ºä¸Šé™ï¼›å…¶ä»–æŒ‡æ ‡æµç¨‹å¯ä»¥å®šä¹‰ä¸åŒä½†ä»æœ‰ç•Œçš„è¶…æ—¶ã€‚è¶…æ—¶æˆ–èµ„æºè¶…é™ä¼šç»ˆæ­¢ä¸€æ¬¡æ€§è¿›ç¨‹ã€‚ä¸è¦ä¾èµ–æ–‡ä»¶ã€è¿›ç¨‹çŽ¯å¢ƒã€æ¨¡å—å…¨å±€ç¼“å­˜ã€åŽå°çº¿ç¨‹æˆ–ä¸Šä¸€æ¬¡é¢„è§ˆç•™ä¸‹çš„çŠ¶æ€ã€‚éž Linux åŽŸç”Ÿæ‰§è¡Œä¸èƒ½æ›¿ä»£å®˜æ–¹ Linux æ²™ç®±ï¼Œä¹Ÿä¸å¾—é…ç½®ä¸ºé™çº§åˆ°è¿›ç¨‹å†…æ‰§è¡Œã€‚

---

## 14. å®Œæ•´æ•™ç¨‹ï¼šåŒ EMA äº¤å‰æŒ‡æ ‡

~~~python
# @param fast_len int 12 Fast EMA period range=5:30:1
# @param slow_len int 26 Slow EMA period range=10:80:2
# @param confirm_next_bar bool false Show markers one bar after confirmation
# @param show_marks bool true Show crossover markers

my_indicator_name = "Dual EMA Viewer"
my_indicator_description = "Displays two EMAs and marks confirmed crossover events."

df = df.copy()

fast_len = int(params.get("fast_len", 12))
slow_len = int(params.get("slow_len", 26))
confirm_next_bar = bool(params.get("confirm_next_bar", False))
show_marks = bool(params.get("show_marks", True))

close = df["close"]
high = df["high"]
low = df["low"]


def edge(condition):
    current = condition.fillna(False).astype(bool)
    previous = current.shift(1, fill_value=False).astype(bool)
    return current & ~previous


def to_plot_list(series):
    return [
        None if pd.isna(value) else float(value)
        for value in series
    ]


ema_fast = close.ewm(span=fast_len, adjust=False).mean()
ema_slow = close.ewm(span=slow_len, adjust=False).mean()

golden = edge(ema_fast > ema_slow)
death = edge(ema_fast < ema_slow)

if confirm_next_bar:
    golden = golden.shift(1, fill_value=False).astype(bool)
    death = death.shift(1, fill_value=False).astype(bool)

golden_marks = [
    float(low.iloc[i] * 0.995)
    if show_marks and bool(golden.iloc[i])
    else None
    for i in range(len(df))
]

death_marks = [
    float(high.iloc[i] * 1.005)
    if show_marks and bool(death.iloc[i])
    else None
    for i in range(len(df))
]

output = {
    "schema_version": 2,
    "name": my_indicator_name,
    "plots": [
        {
            "name": "EMA Fast",
            "data": to_plot_list(ema_fast),
            "color": "#22C55E",
            "type": "line",
            "overlay": True,
        },
        {
            "name": "EMA Slow",
            "data": to_plot_list(ema_slow),
            "color": "#3B82F6",
            "type": "line",
            "overlay": True,
        },
    ],
    "signals": [
        {
            "type": "buy",
            "text": "Long Entry",
            "color": "#22C55E",
            "data": golden_marks,
            "renderMode": "events",
        },
        {
            "type": "sell",
            "text": "Long Exit",
            "color": "#EF4444",
            "data": death_marks,
            "renderMode": "events",
        },
    ],
    "layers": [],
    "tables": [],
}
~~~

é€æ­¥ç†è§£ï¼š

1. å‚æ•°å£°æ˜Žå†³å®šå‚æ•°é¢æ¿å’Œæœç´¢èŒƒå›´ã€‚
2. <code>params.get</code> è¯»å–ä¸Žå£°æ˜Žå®Œå…¨ä¸€è‡´çš„é»˜è®¤å€¼ã€‚
3. ä¸¤æ¡ EMA æ˜¯æŒç»­çŠ¶æ€ï¼Œå› æ­¤æ”¾è¿› plotsã€‚
4. é‡‘å‰å’Œæ­»å‰æ˜¯ä¸€æ¬¡æ€§äº‹ä»¶ï¼Œå› æ­¤ç»è¿‡ <code>edge</code> åŽæ”¾è¿› signalsã€‚
5. ç©ºæ ‡è®°ä½¿ç”¨ <code>None</code>ã€‚
6. æŒ‡æ ‡æ˜Žç¡®æŠŠæ­»å‰å‘½åä¸º â€œLong Exitâ€ï¼Œé¿å…è½¬æ¢ç­–ç•¥æ—¶è¯¯è§£æˆå¼€ç©ºã€‚

---

## 15. éªŒè¯ã€è°ƒè¯•å’Œå¸¸è§é”™è¯¯

å»ºè®®æ¯æ¬¡æŒ‰ä»¥ä¸‹é¡ºåºï¼š

1. ä¿å­˜ç‰ˆæœ¬ã€‚
2. è¿è¡Œ/é¢„è§ˆæŒ‡æ ‡ã€‚
3. æ‰§è¡Œä»£ç éªŒè¯ã€‚
4. æ£€æŸ¥å›¾ä¸Šèµ·å§‹ç©ºå€¼ã€æžç«¯è¡Œæƒ…å’ŒçŸ­æ•°æ®åŒºé—´ã€‚
5. ä¿®æ”¹å‚æ•°ï¼Œç¡®è®¤å‚æ•°ç¡®å®žå½±å“ç»“æžœã€‚
6. æ£€æŸ¥ä¿¡å·æ˜¯å¦åªåœ¨äº‹ä»¶ bar å‡ºçŽ°ã€‚

| æç¤ºæˆ–é”™è¯¯ | åŽŸå›  | ä¿®å¤ |
| --- | --- | --- |
| <code>EMPTY_CODE</code> | ä»£ç ä¸ºç©º | æä¾›å®Œæ•´æŒ‡æ ‡æºç  |
| <code>MISSING_OUTPUT</code> | æ²¡æœ‰è®¾ç½® <code>output</code> | æ·»åŠ å­—å…¸è¾“å‡º |
| <code>MissingOutput</code> | æ‰§è¡ŒåŽæœªå¾—åˆ°è¾“å‡ºå˜é‡ | æ£€æŸ¥åˆ†æ”¯å’Œå˜é‡ä½œç”¨åŸŸ |
| <code>InvalidOutputType</code> | <code>output</code> ä¸æ˜¯å­—å…¸ | æ”¹ä¸º dict |
| <code>InvalidOutputStructure</code> | æ²¡æœ‰å—æ”¯æŒçš„å›¾è¡¨å­—æ®µ | è‡³å°‘æä¾› plotsã€signalsã€layersã€tablesã€bar colors æˆ– background colors ä¹‹ä¸€ |
| <code>LengthMismatch</code> | åºåˆ—é•¿åº¦ä¸Ž K çº¿ä¸ä¸€è‡´ | è®©æ¯ä¸ª data ç­‰äºŽ <code>len(df)</code> |
| <code>MISSING_DF_COPY</code> | ç¼ºå°‘å·¥ä½œå‰¯æœ¬ | åœ¨è®¡ç®—å‰æ·»åŠ  <code>df = df.copy()</code> |
| <code>PARAM_DEFAULT_MISMATCH</code> | å£°æ˜Žå’Œè¯»å–é»˜è®¤å€¼ä¸åŒ | å¯¹é½ä¸¤ä¸ªé»˜è®¤å€¼ |
| <code>DECLARED_PARAMS_NOT_READ_VIA_PARAMS_GET</code> | å£°æ˜ŽåŽæ²¡æœ‰è¯»å– | æ˜¾å¼è°ƒç”¨ <code>params.get</code> |
| <code>EXECUTION_COLUMNS_IGNORED_FOR_INDICATOR</code> | æŒ‡æ ‡ä¸­å†™äº†äº¤æ˜“æ‰§è¡Œåˆ— | åˆ é™¤å¹¶è½¬æ¢æˆ V2 ç­–ç•¥ |
| <code>STRATEGY_ANNOTATIONS_IGNORED_FOR_INDICATOR</code> | ä½¿ç”¨æ—§ç­–ç•¥æ³¨è§£ | åˆ é™¤æ—§æ³¨è§£ |
| <code>NDARRAY_PANDAS_METHOD_MISUSE</code> | ndarray è¢«å½“ä½œ Series | ç”¨ pandas å†™æ³•æˆ–åŒ…è£…å¹¶ä¿ç•™ç´¢å¼• |
| <code>FUTURE_DATA_LEAK</code> | æ£€æµ‹åˆ°æœªæ¥æ•°æ® | æ”¹ä¸ºåªä½¿ç”¨å½“å‰å’ŒåŽ†å²æ•°æ® |

---

## 16. è½¬æ¢æˆç­–ç•¥å‰çš„è¯­ä¹‰æ¸…å•

è½¬æ¢å‰æ˜Žç¡®å›žç­”ï¼š

- å“ªä¸ªæ ‡è®°æ˜¯å¤šå¤´å…¥åœºï¼Ÿ
- å“ªä¸ªæ ‡è®°æ˜¯å¤šå¤´ç¦»åœºï¼Ÿ
- æ˜¯å¦çœŸçš„éœ€è¦åšç©ºï¼Ÿçœ‹ç©ºç¦»åœºä¸èƒ½è‡ªåŠ¨ç­‰åŒäºŽåšç©ºå…¥åœºã€‚
- æ˜¯å¦éœ€è¦åæ‰‹ï¼Ÿå¦‚æžœéœ€è¦ï¼Œå¹³ä»“å’Œåå‘å¼€ä»“æ˜¯å¦ä¸ºä¸¤ä¸ªç‹¬ç«‹åŠ¨ä½œï¼Ÿ
- ä¿¡å·åœ¨å“ªä¸ªå‘¨æœŸã€å“ªæ ¹å·²æ”¶ç›˜ bar ç¡®è®¤ï¼Ÿ
- æ˜¯å¦å…è®¸é‡å¤å…¥åœºã€åŠ ä»“æˆ–å‡ä»“ï¼Ÿ
- ä»“ä½å¤§å°ã€æ­¢æŸã€æ­¢ç›ˆå’Œè¿½è¸ªæ­¢æŸå¦‚ä½•å®šä¹‰ï¼Ÿ
- äº¤æ˜“æ ‡çš„å’Œå¸‚åœºç±»åž‹æ˜¯ä»€ä¹ˆï¼Ÿ
- å¦‚æžœæ˜¯äº¤æ˜“æ‰€è‚¡ç¥¨ï¼Œæ‰§è¡Œä½¿ç”¨å“ªä¸ªå‡†ç¡®çš„ç›®å½•äº§å“ã€äº¤æ˜“æ‰€ã€å¸ç§ã€äº§å“ç±»åž‹å’Œ API familyï¼Ÿå¿…é¡»ä¿ç•™ <code>Crypto:00700/HKD@gate:spot</code> æˆ–ç›®å½•ç¡®è®¤çš„ <code>Crypto:HK0700/USDT@binance:swap</code> ç­‰å®Œæ•´æ ‡è¯†ï¼Œä¸èƒ½æ›¿æ¢æˆåº•å±‚è‚¡ç¥¨ã€‚
- å®ƒæ˜¯åªåšå¤šçš„è‚¡ç¥¨çŽ°è´§ï¼Œè¿˜æ˜¯å¿…é¡»å£°æ˜Žæ–¹å‘ metadata å’Œ <code>position_side</code> çš„ Crypto swap è¡ç”Ÿå“ï¼Ÿ

è½¬æ¢åŽåº”åˆ é™¤å›¾è¡¨ä¸“ç”¨çš„é¢œè‰²ã€æ ‡ç­¾åç§»ã€plotsã€layers å’Œ marker æ•°ç»„ï¼Œä¿ç•™ä¿¡å·ä»£æ•°ï¼Œå¹¶ç”¨ Strategy API V2 æ˜Žç¡®å£°æ˜Žæ ‡çš„ã€å‘¨æœŸã€ä»“ä½å’Œé£Žé™©ã€‚

åªæœ‰å½“å‰äº§å“ç›®å½•æä¾›æœ‰æ•ˆ <code>USStock</code> æˆ– <code>HKStock</code> æ˜ å°„æ—¶ï¼Œåº•å±‚è‚¡ç¥¨æ•°æ®æ‰èƒ½ç”¨äºŽå›¾è¡¨åŽ†å²è¡Œæƒ…å’Œæ—¶ç‚¹åŸºæœ¬é¢ã€‚æ•°æ®æ˜ å°„ä¸ä¼šæ”¹å˜æ‰§è¡Œæ ‡çš„ï¼Œè½¬æ¢å™¨ä¹Ÿä¸èƒ½æ ¹æ®æ˜¾ç¤ºåç§°çŒœæµ‹åœ°åŒºã€‚

ç”Ÿæˆçš„ç­–ç•¥å¿…é¡»é‡æ–°éªŒè¯å’Œå›žæµ‹ã€‚å‘å¸ƒåˆ°å¸‚åœºå‰ï¼Œç³»ç»Ÿè¦æ±‚è‡³å°‘æœ‰ä¸€æ¡æˆåŠŸå›žæµ‹è®°å½•ã€‚

---

## 17. å‘å¸ƒå‰æ£€æŸ¥æ¸…å•

- [ ] åç§°å’Œæè¿°å­˜åœ¨ï¼Œä¸”ä¸åŒ…å«æ”¶ç›Šæ‰¿è¯ºã€‚
- [ ] ä»£ç æ³¨é‡Šã€æ ‡è¯†ç¬¦ã€å…ƒæ•°æ®å’Œé»˜è®¤æ ‡ç­¾ä¸ºè‹±æ–‡ã€‚
- [ ] <code>df = df.copy()</code> å·²æ‰§è¡Œã€‚
- [ ] æ¯ä¸ªå‚æ•°éƒ½é€šè¿‡ <code>params.get</code> è¯»å–ï¼Œé»˜è®¤å€¼ä¸€è‡´ã€‚
- [ ] ä¸åŒ…å«è®¢å•ã€ä»“ä½ã€æ æ†æˆ–äº¤æ˜“é£ŽæŽ§ä»£ç ã€‚
- [ ] <code>output</code> æ˜¯å­—å…¸ã€‚
- [ ] æ–°æŒ‡æ ‡ä½¿ç”¨ <code>schema_version: 2</code>ï¼›table å’Œå›¾è¡¨æ ·å¼æ•°ç»„ä½¿ç”¨è§„èŒƒå­—æ®µã€‚
- [ ] æ¯ä¸ª plot/signal data é•¿åº¦éƒ½ç­‰äºŽ <code>len(df)</code>ã€‚
- [ ] å¦‚æžœå­˜åœ¨ <code>bar_colors</code> æˆ– <code>background_colors</code>ï¼Œé•¿åº¦ç­‰äºŽ <code>len(df)</code>ã€‚
- [ ] ç¼ºå¤±å€¼ä½¿ç”¨ <code>None</code>ï¼Œæ²¡æœ‰ NaN æˆ–æ— ç©·å€¼è¾“å‡ºã€‚
- [ ] signals è¡¨ç¤ºç¨€ç–äº‹ä»¶ï¼ŒæŒç»­çŠ¶æ€æ”¾åœ¨ plots æˆ–å°‘é‡ layersã€‚
- [ ] é‡å¤æ ‡ç­¾ã€åŒºåŸŸã€è®¡åˆ’å’Œç›®æ ‡é‡‡ç”¨æœ‰ç•Œçš„è¿‘æœŸæ˜¾ç¤ºé¢„ç®—ï¼Œä¸é®æŒ¡ K çº¿ã€‚
- [ ] ä»·æ ¼å åŠ åºåˆ—ä¸ä¼šç”¨è¿‡è¿œçš„é™ˆæ—§å€¼æŠŠå½“å‰è¡Œæƒ…åŽ‹ç¼©æˆçª„æ¡ã€‚
- [ ] é™¤éžåŽŸå§‹å…¬å¼æ˜Žç¡®è¦æ±‚æ¸è¿›çª—å£ï¼Œå¦åˆ™ rolling æŒ‡æ ‡åœ¨å®Œæ•´é¢„çƒ­å‰ä¿æŒä¸å¯ç”¨ã€‚
- [ ] ä¸è¯»å–æœªæ¥æ•°æ®ï¼›åŒæ ‡çš„å‘¨æœŸè¯·æ±‚ä¿æŒ <code>lookahead="off"</code>ã€‚
- [ ] å‘¨æœŸè¯·æ±‚ä½¿ç”¨å­—é¢é‡æˆ–æ–‡æ¡£è§„å®šçš„ç™½åå•ç»‘å®šï¼Œä¸è¶…è¿‡ 8 ä¸ªï¼Œå¹¶å¤„ç†è¦†ç›–ä¸è¶³ã€‚
- [ ] numpy ç»“æžœåœ¨è°ƒç”¨ pandas æ–¹æ³•å‰å·²è½¬æ¢æˆå¸¦æ­£ç¡®ç´¢å¼•çš„ Seriesã€‚
- [ ] çŸ­æ•°æ®ã€é¢„çƒ­åŒºå’Œå¼‚å¸¸å‚æ•°ä¸ä¼šå¯¼è‡´å´©æºƒã€‚
- [ ] å·²ä¿å­˜ç‰ˆæœ¬ã€é€šè¿‡è¿è¡ŒéªŒè¯ï¼Œå¹¶ä¸” 1H å’Œ 4H é¢„è§ˆä¿æŒæ¸…æ™°å¯è¯»ã€‚

---

## 18. ç»Ÿä¸€å›¾è¡¨è¾“å‡ºä¸ŽåŒæ ‡çš„å¤šå‘¨æœŸæ•°æ®

æ–°æŒ‡æ ‡åº”å°† <code>schema_version</code> è®¾ä¸º <code>2</code>ã€‚å·²æœ‰ç‰ˆæœ¬ 1 çš„
<code>plots</code>ã€<code>signals</code> å’Œ <code>layers</code> ç»§ç»­å…¼å®¹ã€‚ç‰ˆæœ¬ 2 å¢žåŠ ï¼š

- <code>candlestick</code> å›¾å±‚ï¼Œæ¯ä¸ªç‚¹åŒ…å« <code>open</code>ã€<code>high</code>ã€<code>low</code>ã€<code>close</code>ï¼Œå¹¶å¯åˆ†åˆ«è®¾ç½®å®žä½“ã€è¾¹æ¡†å’Œå½±çº¿é¢œè‰²ï¼›
- ä½¿ç”¨ <code>bar_colors</code> è®¾ç½®å®¿ä¸» K çº¿é¢œè‰²ï¼Œä½¿ç”¨ <code>background_colors</code> è®¾ç½®é€ bar å›¾è¡¨èƒŒæ™¯ï¼›
- å›ºå®šåœ¨ <code>top-left</code>ã€<code>top-right</code>ã€<code>bottom-left</code> æˆ– <code>bottom-right</code> çš„ <code>tables</code>ï¼›
- ç”±ç´¢å¼•å’Œä»·æ ¼ç‚¹ç»„æˆçš„ <code>polyline</code> å›¾å±‚ã€‚

ç´§å‡‘ table ç¤ºä¾‹ï¼š

~~~python
tables = [{
    "id": "status",
    "position": "top-right",
    "title": "Trend Status",
    "columns": ["Metric", "Value"],
    "rows": [
        ["Trend", {"text": "Bullish", "color": "#22C55E"}],
        ["Strength", "Moderate"],
    ],
    "compact": True,
}]
~~~

åŒä¸€äº¤æ˜“æ ‡çš„çš„å…¶ä»–å‘¨æœŸç”±å®¿ä¸»é¢„å–ï¼ŒæŒ‡æ ‡ä»£ç ä»åœ¨éš”ç¦»æ²™ç®±ä¸­è¿è¡Œï¼š

~~~python
daily_close = request_series("1D", field="close")
daily_ohlcv = request_series("1D")
minute_records = request_lower_tf("1m")
minute_volume = request_lower_tf("1m", fields="volume")
minute_fields = request_lower_tf("1m", fields=["open", "close", "volume"])
~~~

æä¾› <code>field</code> æ—¶ï¼Œ<code>request_series</code> è¿”å›žä¸Ž <code>df</code> å¯¹é½çš„ pandas Seriesï¼›çœç•¥ <code>field</code> æ—¶è¿”å›žå¯¹é½çš„ OHLCV DataFrameã€‚é»˜è®¤ <code>lookahead="off"</code> æ—¶ï¼Œé«˜å‘¨æœŸå€¼åªæœ‰åœ¨å¯¹åº”é«˜å‘¨æœŸ K çº¿æ”¶ç›˜åŽæ‰å¯ç”¨ã€‚è®¡ç®—ã€ä¿¡å·ã€é€šçŸ¥å’Œæ™®é€šè§†è§‰æ˜¾ç¤ºéƒ½å¿…é¡»ä¿æŒ lookahead å…³é—­ã€‚

<code>request_lower_tf</code> æœ‰ä¸‰ç§è¿”å›žç»“æž„ï¼š

- ä¸æä¾› <code>fields</code>ï¼šåˆ—è¡¨ä¸­çš„æ¯ä¸€é¡¹æ˜¯å½“å‰å›¾è¡¨ K çº¿å¯¹åº”çš„ä½Žå‘¨æœŸ OHLCV å­—å…¸åˆ—è¡¨ï¼›
- æä¾›ä¸€ä¸ªå­—ç¬¦ä¸²å­—æ®µï¼šåˆ—è¡¨ä¸­çš„æ¯ä¸€é¡¹æ˜¯å½“å‰å›¾è¡¨ K çº¿å¯¹åº”çš„å­—æ®µå€¼åˆ—è¡¨ï¼›
- æä¾›å­—æ®µåˆ—è¡¨ï¼šè¿”å›žå­—å…¸ï¼Œæ¯ä¸ªå­—æ®µæ˜ å°„åˆ°ä¸Šè¿°é€å›¾è¡¨ K çº¿çš„å€¼åˆ—è¡¨ã€‚

æ”¯æŒçš„å‘¨æœŸä¸º <code>1m</code>ã€<code>3m</code>ã€<code>5m</code>ã€<code>15m</code>ã€
<code>30m</code>ã€<code>1H</code>ã€<code>2H</code>ã€<code>4H</code>ã€<code>6H</code>ã€
<code>8H</code>ã€<code>12H</code>ã€<code>1D</code> å’Œ <code>1W</code>ã€‚ä¸€ä¸ªæŒ‡æ ‡æœ€å¤šè¯·æ±‚ 8 ä¸ªä¸åŒçš„å‘¨æœŸ/æ¨¡å¼ç»„åˆã€‚

ç›´æŽ¥è°ƒç”¨å¿…é¡»ä½¿ç”¨å­—é¢é‡å‘¨æœŸï¼Œå®¿ä¸»æ‰èƒ½åœ¨æ‰§è¡Œå‰å‘çŽ°è¯·æ±‚ã€‚ç”¨æˆ·å¯é€‰æ‹©å‘¨æœŸæ—¶ï¼Œè¦å£°æ˜Žå®Œæ•´å­—é¢é‡ç™½åå•å¹¶ç»‘å®šå­—ç¬¦ä¸²å‚æ•°ï¼š

~~~python
# @param confirmation_tf str 4H Confirmation timeframe values=1H,4H,1D

indicator_timeframes = ["1H", "4H", "1D"]
indicator_timeframe_param = "confirmation_tf"
confirmation_tf = str(params.get("confirmation_tf", "4H"))

confirmation_close = request_series(confirmation_tf, field="close")
~~~

ä½Žå‘¨æœŸé€‰æ‹©å™¨ä½¿ç”¨ <code>indicator_lower_timeframes</code> å’Œ <code>indicator_lower_timeframe_param</code>ã€‚å®žé™…é€‰æ‹©å€¼å¿…é¡»å±žäºŽå£°æ˜Žçš„ç™½åå•ã€‚

å®¿ä¸»é¢„å–åŽ†å²ä¼šä¿æŒâ€œæœ€è¿‘ä¸”æœ‰ç•Œâ€ï¼šæ™®é€šå‘¨æœŸåºåˆ—æœ€å¤šå– 1,000 æ ¹ï¼Œä½Žå‘¨æœŸæ•°æ®æœ€å¤šå– 5,000 æ ¹ï¼›ä¸€æ¬¡é¢„è§ˆä¸­æ¯ä¸ªè¯·æ±‚å‘¨æœŸæœ€å¤šè§¦å‘ä¸€æ¬¡å®¿ä¸»æ‹‰å–ã€‚æ•°æ®æºé™æµã€å¯ç”¨èŒƒå›´å’Œæ•°é‡ä¸Šé™éƒ½å¯èƒ½è®©è¾ƒæ—©çš„å›¾è¡¨ K çº¿å¾—åˆ° <code>NaN</code> æˆ–ç©ºæ•°ç»„ã€‚åº”å°†å…¶è§†ä¸ºæ•°æ®ä¸å¯ç”¨ï¼Œä¸èƒ½å¾ªçŽ¯åˆ†é¡µã€åå¤è¯·æ±‚æˆ–ç”¨ 0 ä»£æ›¿ã€‚

ä¸ºä¿è¯è§†è§‰æ­£ç¡®ï¼Œé•¿å‘¨æœŸæ°´å¹³æˆ–ç»Ÿè®¡å€¼ä¸èƒ½åªç”¨ä¸€ä¸¤æ ¹æ ·æœ¬å°±åˆ¤å®šæœ‰æ•ˆã€‚é™¤éžåŽŸå§‹å…¬å¼æ˜Žç¡®è¦æ±‚æ¸è¿›çª—å£ï¼Œå¦åˆ™ <code>min_periods</code> åº”ç­‰äºŽå£°æ˜Žçš„ lookbackã€‚é‡å¤äº‹ä»¶æ ‡ç­¾å’ŒåŽ†å² drawing å¯¹è±¡è¦ä¿æŒè¿‘æœŸã€ç¨€ç–å¹¶æŒ‰ bar é—´éš”ï¼›è¾…åŠ©åºåˆ—ä½¿ç”¨ <code>title=False</code> éšè—å›¾ä¾‹ï¼›ä¼šæ‹‰ä¼¸ä»·æ ¼è½´çš„è¿œç«¯é™ˆæ—§æ°´å¹³ä¸åº”ç»§ç»­ç»˜åˆ¶ã€‚éœ€è¦ä¿ç•™çš„å®Œæ•´éžè§†è§‰è¯Šæ–­å¯æ”¾å…¥ <code>calculatedVars</code>ã€‚

è¯¥æœåŠ¡ä¸æä¾›å…¶ä»–æ ‡çš„ã€å®è§‚æ•°æ®ã€å¤–éƒ¨ Pine åº“ã€æœªæ”¶ç›˜ bar å›žæ»šæˆ– Tick æ•°æ®ã€‚ä½Žå‘¨æœŸæ•°ç»„æ˜¯åŽ†å² OHLCVï¼Œä¸èƒ½è¿˜åŽŸä¸€æ ¹ K çº¿å†…éƒ¨çœŸå®žé€ç¬”æˆäº¤é¡ºåºã€‚
