# 烤肉遊戲 — Claude 工作指引

## 專案架構
- 單一 HTML 檔：`index.html`（7000+ 行，CRLF 換行；有好幾個 `<script>` 區塊：圖片資料、遊戲本體、大廳 Lobby）
- 遊戲引擎：Phaser 3.60.0（WebGL）；畫面座標 W=960 / H≈680，烤盤範圍 `G={x,y,w,h}`
- Scene 順序：BootScene → SelectScene → TeamScene（賽前設定）→ GameScene
- 大廳 UI：`#lobby-overlay`（HTML + CSS，z-index: 9999，蓋在 Phaser canvas 上方）
  - **等待室 v3（後院木牌，2026-11，跟首頁 v3 同一套）**：CSS 在 `/* ══ 等待室 v3` 那段（木板底 + 粗咖啡邊 `--ink` + 奶油 / 黃 / 紅大按鈕）；開房 / 加入畫面是同風格的小木牌 `.wd-form`（沒有標籤文字，靠 placeholder）。非首頁畫面背景只壓暗一半（看得到後院圖）。字型 Huninn + Bungee；角色圖用 `IMG['char_'+key]`（`Lobby._charImg`）；房號是號碼牌 `#wr-ticket`，複製時蓋「已複製」章、不改房號文字；座位卡：房主是黃色小牌「房主」（👑 留給遊戲裡的分數第一名），空位「🤖 AI 補上」；右邊奶油色角色卡（S / D 各一行，`_UD` 已縮成一句）；設定一排四格（地圖 / 模式 / 開局大絕 / 人數）+ 一行地圖機制；**不是房主 → `#wr-settings.ro`（只能看、不變灰）**，而且大絕那行寫通用的「炭火爆炸」（遠端玩家的 D 還不是角色專屬大絕；做完第二階段要拿掉 `_showCharDetail` 的 `gen`）。右上「✕」`Lobby.leaveRoom(btn)`：按兩下才離開（直接斷線 → 伺服器移出房間、換房主；`server.js` 沒動）。隊伍按鈕是「🟥 紅隊 / 🟦 藍隊」，`_updatePlayerList` 會把 `_myTeam` 對齊伺服器（進房的人伺服器預設藍隊）。高度 ≤800px 有緊湊版。背景火星 `.lobby-embers`。測試 `wr3test.js`、`wrshot.js`。
- **首頁 v3（美式後院 BBQ，2026-11）**：背景是 AI 生圖（`draw` 技能 gpt-image-2 → webp base64），存在全域 `TITLE_BG`（不放 `IMG`，不進 Phaser）。`#lobby-overlay::before` 用 `--title-bg`；首頁時 overlay 有 `ld-on`（亮一點），其他畫面變暗。CSS 在 `/* ══ 首頁 v3`（`.ld-*`）。Logo「烤肉求生」+ BBQ SURVIVAL 緞帶、大按鈕（單人 / 開房間 / 加入）、底部角色排排站（`Lobby._initTitle()` 從 CHARS 產生）、規則收進「📖 怎麼玩」彈窗（`Lobby.toggleHow`，Esc 關）。
- **選角 v3**：背景 `IMG.sel_bg`（美式燒烤小屋）；左邊 5×2 角色卡（`card.draw(0/1/2)`）+ 4 張烤盤卡 + 專屬機制一行（`mechTxt`）；右邊介紹看板（大頭像 `pBig`、數值條、S / D 說明、技能/大絕預覽：`prevG`/`ultPrevG` 用 setPosition 搬位置）。方向鍵直接聽 window（最上面的全域 keydown 會 preventDefault 方向鍵，Phaser 收不到 — 以前選角方向鍵一直沒作用）。測試 `uishot.js`、`selflow.js`、`keytest.js`。
- **賽前設定 v2（TeamScene，2026-11）**：背景同選角 `sel_bg`，標題下寫這局烤盤 + 機制；角色頭像卡（自己金框「⭐ 你」，>6 人排兩排；隊伍制是藍 / 待分配 / 紅三塊面板、小卡）；左下木板「比賽設定」（熱源 / 對手數 / 難度 / 道具，右邊一行小說明）；右下 AI 戰術、**場地組合**、⚙ 細調、震動、「▶ 開烤！」（Enter 也行，`_starting` 防連按）。按鈕共用 `this._mkBtn`。測試 `teamui.js`、`teammp.js`（假連線資料）。
- **場地效果一鍵組合**：`FX_PRESETS`（⭐推薦 / 🙂新手輕鬆 / ⚔純推擠 / 🌪大亂鬥）、`bbqFxPreset(id)`、`bbqFxWhich(fx)`（對不上 = 🛠 自訂）。賽前設定點「場地：…⟳」循環；細調面板底下「一鍵套用」。
- **鋁箔盔甲（2026-11 加強）**：`_drawFoilShield`（皺銀護罩 + 掃光 + 閃光點 + 倒數圈，最後 2.5 秒閃，剛反彈放大閃白），畫在 `_foilLayer`（depth 10），頭上「🛡 反彈盔甲 N」；撿到 `_foilBurst`（光圈 + 碎片 + 大字 + 'foil' 音效），反彈 `_foilClang`（叮！彈回去！+ 'clang'），沒了有碎片 + 提示。AI 也有。連線：快照 `fo`，客戶端 `_netFoil`。測試 `foiltest.js`。
- **背景音樂 `BBQMusic`（2026-11）**：獨立 `<script>`（在烤肉動畫 Modal 前），WebAudio 即時合成（不用音檔）。`menu`＝後院鄉村搖擺（G 大調 100 BPM，首頁 / 等待室 / 選角共用）、`game`＝E 小調 148 BPM 迪斯可搖滾；最後 20 秒 `setIntensity(1)` 加速＋琶音。`BBQMusic.play('menu'|'game'|null)`（交叉淡入淡出）；瀏覽器規定第一次點擊/按鍵才出聲（`unlock`）。接點：`Lobby._show`（overlay 沒隱藏才放）、`_initTitle`、SelectScene `_startSelBGM`、GameScene `startBGM()`（create 直接呼叫）、shutdown（`tok` 沒變才回選單曲 → 按 R 重開不會跳歌）、`endGame` 真的結束時先停 1.8 秒再回選單曲。首頁「🎵 音樂：開/關」（`.bgm-btn`，`localStorage bbq_music`）。音量 `VOL=0.22`（比音效小）。看烤肉動畫 `hold(true)`。測試 `musictest.js`（含 `_render` 離線算音量）。
- 連線伺服器：`server.js`（socket.io，部署在 Render Singapore `https://bbq-sg.onrender.com`，舊 Oregon 服務可刪，push 到 master 會自動重新部署；免費方案會休眠）
- 發布：GitHub Pages（https://kshwin.github.io/bbq-survival-game/），push 到 master 約 1 分鐘生效

## 手機版（2026-11，iPhone 為主；**電腦版畫面和操作完全不變**）
- 同一個網址自動判斷：`window.BBQ_TOUCH` = `matchMedia('(hover: none) and (pointer: coarse)')`（觸控筆電仍算電腦）；`?mobile=1` / `?mobile=0` 可以強制。手機時 `<html class="bbq-touch">`，**所有手機 CSS 都以 `html.bbq-touch` 開頭**（在 `<style id="bbq-touch-css">`）；只給手機 / 電腦看的元素用 `.tc-only` / `.pc-only`（`.tc-only` 在電腦是 `html:not(.bbq-touch) .tc-only{display:none !important}`，不能只寫 `.tc-only{display:none}`，會輸給別的 class）。
- **觸控層 `#tc`**（最後一個 `<script>`，`if(!window.BBQ_TOUCH) return;`）：左邊浮動搖桿（8 方向）、右邊 A 衝撞 / S 技能 / D 大絕（有冷卻圈、大絕滿了金色「放！」、鬼魂時 A =「按住蓄力」）、左上 ✕（按兩下 = Esc）/ ?（= H，連線時隱藏）、右上 😀 表情選單、DOM 版時間 / 分數 / 熟度（從 `timerTxt` / `scoreTxt` / `heatTxt` 抄）。**做法是對 window 發合成的 `KeyboardEvent`（補上 `keyCode`）→ `GKEYS` 和 Phaser 按鍵都吃得到，遊戲邏輯一行都沒改**。`tick()` 每 0.1 秒決定要不要顯示（大廳隱藏 + Game 在跑 + 沒 `_resultShown` + 沒 `_introOpen`）。測試鉤子 `window._bbqTouch`。
- 文字：`bbqTK(電腦字, 手機字)`（提示裡的「按 A / Enter / 任意鍵 / 滑鼠指到」都要走這個）。結算算式：手機點名字出現、放開後留 3 秒。
- **直拿 = 遊戲自己橫著畫（2026-11，「手機直接變成橫向」）**：iPhone 瀏覽器不能幫人轉螢幕 / 鎖方向，所以直拿時（`innerHeight > innerWidth`）`window.BBQ_ROT=true`、`<html class="bbq-rot">`、CSS 變數 `--rw` / `--rh`（螢幕寬高，`bbqRotUpd()` 在 head，resize / orientationchange 重算），**只把 `#game` 和 `#tc` 轉 90°**（`width:var(--rh); height:var(--rw); transform:translateX(var(--rw)) rotate(90deg)`；遊戲的上面 = 螢幕右邊 → 手機往左轉著拿）。**大廳 HTML 不轉**（打字時鍵盤只會直的出來）。真的轉橫（系統也轉）→ `BBQ_ROT=false`，走原本橫向版面。`?rot=0` 關掉 → 舊的掌機版面（畫面在上、搖桿在下，CSS 是 `html.bbq-touch:not(.bbq-rot)`）。
  - 安全區變數 `--sl/--sr/--st/--sb`（邏輯上的左右上下；`.bbq-rot` 時對應到 env top / bottom / right / left），`#tc` 裡的東西都用這四個，不要直接寫 `env(safe-area-inset-*)`。
  - Phaser 補丁（只有手機，在 `let _bbqResizeT` 前面）：`ScaleManager.getParentBounds`（轉的時候用 `parent.clientWidth/Height`，`getBoundingClientRect` 會拿到轉過的外框；`BBQ_ROT` 變了要回 true）、`updateCenter`（用 `canvas.offsetWidth/Height`）、`InputManager.transformPointer`（把螢幕座標轉回沒轉的座標）。搖桿座標走 `jLoc(e)`。
  - 兩邊黑邊太窄（`fit()`：`side<182*U`）→ `#tc.tc-narrow`：A / S / D 排成一直排、搖桿靠邊、時間分數字縮小（不蓋烤盤）。第一次進遊戲畫面有 4 秒提示 `#tc-turn`「📱 把手機轉橫著拿」。
  - 測試 `mobrot.js`（點擊位置、搖桿方向、直 ↔ 橫切換、`?rot=0`）、`rotflip.js`（反覆轉、比對 `canvasBounds`）；量點擊位置要用 `pointer.x / zoom`，不要用 `worldX`（廚師翻面時鏡頭會歪 → 測試偶爾失敗）。補丁 `mob/p4.py`。
- 橫的時候搖桿 / 按鈕放在兩邊黑邊（只有「全景」時；放大模式按鈕半透明疊在畫面上）。
- **放大模式（2026-11，試玩「手機畫面小到不行、沒有全滿」；手機預設開）**：遊戲是照 960×680（約 4:3）畫的，手機 2:1 以上 → 整張縮進去只佔螢幕 64–83%、烤盤又只佔畫面 77%。比賽中（觸控層 `on` 的時候）用 **CSS transform 把 Phaser 畫布放大**到「看得到約 780×440」塞滿手機（iPhone 13：+48% / 真橫 +54%），鏡頭跟著自己的角色（鬼魂跟 `_gp`）。**選角 / 賽前設定 / 說明卡 / 倒數 / 結算還是整張畫面**（0.35 秒過場）。遊戲邏輯沒改，全部在最後一個 `<script>` 的「放大模式」那段：
  - `Z`（狀態）、`SA`（安全區 px，從隱形的 `#tc-sa` 量）、`zFrame(s)`（掛在 Game scene 的 `postupdate`，每幀算 transform；`Z.can` = 橫的 + 短邊 <560 + 放大 ≥8%）、`zHud`（用 `cameraFilter` 藏遊戲裡的 `_hudObjs` 左上面板 / `_sbTitle` / `_sbTxt` / `_feedTxt` / 大絕提示）、`zPins`（橫幅 `_bannerObjs`、提示 `_tipCur`、`popTxt` / `tiltTxt` / `_noticeTxt` / `effectTxt` / `_netWarnTxt` 搬到看得到的地方；人在上面時橫幅放下面）、`zReset`（scene 關掉 / 換畫布時還原）、`sbUpd`（DOM 排行榜 `#tc-sb`：照抄 `_sbTxt`，超過 5 人只列前 4 + 自己，加 2 行擊殺訊息；用 `textContent`）。
  - DOM：`#tc.tc-zoom`（上面排成一列、字縮小、按鈕半透明）、右上「全景 / 放大」`#tc-z`（`localStorage bbq_zoom`，`?zoom=0|1`）。吃到能量球 → D 鍵閃一下（`.got`，遊戲裡的能量條被藏了）。
  - Phaser 補丁跟著改：`updateCenter` 在畫布有 transform 時也走 offsetWidth；`transformPointer` 一律用畫布「現在」的 `getBoundingClientRect()` 算比例再換回 `canvasBounds` 座標（轉 90° 和放大共用，不怕 `canvasBounds` 過期）。`html.bbq-touch #game{overflow:hidden}`。
  - 代價：畫面稍微糊一點（1.5 倍畫布再放大；不要為了這個把 `BBQ_Z` 調高，白畫面風險）；跟著人走時看不到烤盤另一頭的邊；放大時沒有 🎬 按鈕。
  - 測試 `mobzoom.js`（`DEV='iPhone 13 landscape'`、`ENG=webkit`、`Q=zoom=0`、`SHOT=1`：塞滿螢幕、四個角落看得到自己、點擊位置、HUD 藏 / 還原、橫幅位置、全景切換、鬼魂、結算、第二局、比賽中轉手機）。舊的 `mobrot.js` / `rotflip.js` / `mobtouch.js` 測的是全景版面 → 加 `ZOOM=0` 跑。補丁 `mob/p5.py`。
- **白畫面防護（iPhone 按「單人遊玩」變白 —— 原因沒有在真機上確認，推測是 WebGL 畫布太大被 iOS 砍掉）**：手機 `_bbqZoom()` 上限 1.5（畫布 1440×1020；以前沒有 viewport meta 時是 2400×1700 + 抗鋸齒）、`antialiasGL:false`、手機不因為 resize 重建遊戲；`BBQ_GFX` 畫質階梯（`localStorage bbq_gfx`：0 = 1.5 倍 WebGL、1 = 1 倍 WebGL、2 = Canvas；`?gfx=N` 可指定）；`bbqBootMark()` 在開遊戲時寫 `localStorage bbq_boot`，畫出 90 幀才清掉 → 下次開啟發現沒清掉就自動降一級；`webglcontextlost` 也會降級 + 提示。錯誤會用 `bbqToast()` 直接顯示在畫面上，首頁左上有一行小字（`#tc-diag`：畫質 / 螢幕大小 / WebGL 畫布大小）方便使用者截圖回報。
- iOS 注意：`touch-action` 放在 `html`（`pan-x pan-y` 擋兩指縮放，iOS 不理 `user-scalable=no`）+ `#game` / `#tc`（`none`）；不要用 `vh` / `inset`（用 `%` 和 left/top/right/bottom）；輸入框字要 ≥16px 不然會自動放大；聲音要在 `touchend` / `click` 才能 resume；靜音鍵會把 WebAudio 關掉。
- 大廳 / 等待室手機版面在 `/* ── 手機版 第二階段`（橫的高度只有約 340px：首頁縮小、表單縮小、等待室整張可捲 + 「開烤」黏在底部、按鈕放大到 38–44px）。
- 還沒做（第三階段，要真機）：效能實測、手機當房主（建議房主用電腦）、Phaser 畫面裡的字在手機上偏小（結算、賽前設定）。
- 測試（`bbqtools`）：`mobtouch.js`（觸控層全流程；`LAND=1` 橫、`ENG=webkit`）、`mobmp.js`（電腦房主 + 手機客人：邀請連結 → 搖桿 / A / 表情傳到房主 → 結算；也檢查電腦沒有手機的東西）、`mobwr.js`（等待室版面，`ROLE=guest`）、`mobshot.js`（`SCR=home|create|join|how`）。Playwright 用 `devices['iPhone 13 landscape']`；WebKit 裡點擊用 `page.evaluate(()=>el.click())`。補丁腳本留在 `bbqtools/mob/p1.py`–`p3.py`。

## 目前的遊戲規則（2026-11 定案）
- **預設模式：三條命計分賽**（場地效果 `respawn`，預設開）。一局 60 秒，或只剩一人時結束；**比分數**。
  - 出局 -1 ❤ → **落點光柱 1.4 秒 → 從上面掉下來 0.85 秒 → **落地先站穩 3 秒（不能動、碰不到）** → 出發後再 3 秒無敵（撞到人就結束）；熟度最多帶 30% 回來**（見「復活 = 掉回烤盤 + 出局動畫」）。命用完 → **鬼魂**：沿烤盤外圈走、**按住 A 蓄力**丟**炭火彈**（越久越遠，約 1.3 秒丟到對面，放開才丟；`_ghostChargeStep` / `_rimAim(gp,ch)`；別的鬼魂蓄力時大家看得到小準心；遠端用 input 的 `ah`、快照 `ga`；AI 用 `_rimWalk` 沿周長走 + `_rimNeed` 算蓄力；測試 `ghostaim.js`。**鬼魂也有少量分數**：炸中 +0.5、炸出去 +1（`_ghostPts`，明細 `gh`/`gko`）。1 秒預告、炸飛 + 熟度 +15%、冷卻 **3.5 秒**（2026-12-03，以前 6）；**炸中 3 次**或炸下一個人 → 復活一次（1 條命），見「像真人的模擬 / 鬼魂 / 香菇 / 豆腐 / 醬油」）。鬼魂不能得分。
  - 計分：**往外撞中** +0.5（`_outHit`：推的方向跟「中心→他」同向，或他離中心 <40px；往中間撞不算，跳 `_tip('inhit')`；3 秒內連撞同一人不加分也不傳熱 `e._pHitT`）、擊落 +3、擊落 🎯（熟度 ≥70%）再 +2、**⚔ 復仇 +2**（擊落「上次撞飛你的人」，`_nem` / `_koPair`，`_addScore` 第 8 參數 vic='P' 或 label；頭上「⚔ 仇人」；結算畫面一行冤家/剋星 `_rivalText()`，連線經 board 的 `rv`）、🍶 醬油助攻 +1、活到最後 +3。遠端真人也套往外撞規則，AI 不套。
  - **👑 皇冠 + ⚡ 最後 10 秒 ×2（2026-11）**：分數 ≥3 且「唯一最高」的人戴皇冠（`_crown` = 'P' 或敵人物件；`_crownTick` 每 0.2 秒看一次；要「超過」才換人，平手不換；鬼魂不戴）。**擊落戴皇冠的人再 +2**（`_addScore` 裡 `_crn`，明細 `bd.crn`；AI、遠端真人都適用）。第一次出現有橫幅，換人進動態列；頭上 👑 是一個共用文字 `_crownTxt`（`_crownDraw`），戴的人名牌往上移（y-66）。`_ptMul()`：`timeLeft<=10` 回 2 → `_addScore` / `_ghostPts` 得分全部 ×2（多出來的記 `bd.dbl`；**存活 +3 不加倍**）；計時器變金色「⚡×2　10s」（`_timerShow`，房主客戶端共用）、10 秒時橫幅。`_addScore` 回傳實際加的分數。算式恆等式：`hitPts + ko*3 + tgt*2 + rev*2 + crn*2 + ast + gh*0.5 + gko + dbl + surv = score`；結算算式超過 5 項改短版。連線：快照 `cr`（`_crownId()`：'H' / pid / 'a'+i / 0），客戶端照畫（以前客戶端房主名牌前面固定寫 👑 = 房主，已拿掉）。測試 `crowntest.js`、`mpcrown.js`、`helpshot.js`。
  - **撲空**（`_dashWhiff`）：衝刺沒撞到人 → 冷卻 +0.5 秒、0.7 秒破綻（`_openUntil`，黃圈），這時被撞 ×1.35；附近 AI 可能趁機衝。AI / 遠端衝刺結束也有破綻。模擬（fire、16 局）：亂衝 18.4 分 / 挑時機 22.6 分（以前亂衝 > 挑時機）。擊落另給：熟度 -30%、大絕 +1（大絕期間的擊落不回大絕）。**結算畫面每人一條「分數來源」堆疊橫條圖（2026-11，試玩「算式讀太慢」）**：`_showResult` 裡的 `SEG`（6 類、顏色固定：撞中藍 / 擊落橘 / 🎯⚔👑 加分綠 / ⚡ 加倍黃 / 🍶👻 桃紅 / 存活深綠；色盤用 dataviz 技能驗證過色盲可分），大家同一把尺（最高分 = 滿格），條上放得下才寫「項目 分數」；上面一排圖例順便寫每項幾分（取代以前兩行規則字）；詳細算式改成**滑鼠指到那一列**才出現（`formula(r)`）。`this._resChart` 給測試看。測試 `reschart.js`。
- **快捷表情 + 結算搞笑獎項（2026-11）**：
  - 表情：數字鍵 **1–4**（數字鍵盤也行）= `BBQ_EMOTES` 😂 😡 👍 😭，頭上冒米色泡泡 2 秒（`_emoteKey` → `_emote(id,n)` → `_emoteShow`；`_emoteTick` 用真實時間跟著角色，自己的泡泡放比較高、不蓋 A/S/D 轉盤；0.5 秒防連按；結算畫面不能按）。id：'H' 房主 / pid / 'a'+i。連線：客戶端 input 帶 `em`（自己先顯示）→ 房主 `_emote` → 快照事件 `k:'em'`。AI 偶爾也比（`_aiEmote`：擊落人 😂、復活 😡/😭、戴皇冠 👍）。判斷 AI id 一律用 `/^a\d+$/`（以前 `id[0]==='a'`，真人 pid 剛好 a 開頭會被當 AI）。
  - 獎項：`BBQ_AWARDS`（[統計, 門檻, 稱號, 是不是糗事]，照順序發、每人最多一個、同分時糗事給名次低的）：🕳 自由落體王（沒人推自己掉 ≥2）、🔥 烤焦王（烤熟 ≥2）、💨 空氣拳王（撲空 ≥4，只算真人）、⚔ 記仇王、👻 怨靈、🗡 弒君者、🧲 人肉沙包（被撞 ≥9）、💀 清場王（擊落 ≥4）、🥊 撞人狂（撞中 ≥8）；另外 🛡 金剛不壞（唯一沒出局）、🧘 佛系烤肉（完全沒撞到人，只發一個）。統計在 `_aw`（玩家 `this._aw`、其他人 `e._aw`：`self`/`cook`/`whiff`/`took`）+ `_bd`；`_awards(board)` 在 `_finalScores` 裡發，board 每列多 `aw`（連線跟 `game_over` 一起送）。結算名字旁金色貼紙（蓋章動畫）。模擬 12 局：每局 1–4 個獎。
  - 測試 `emotetest.js`、`mpemote.js`、`sim_aw.js`（獎項分布）。
- 撞人傳熱：對方 +10%、自己 -5%。站著不動 1.5 秒會焦（`stillBurn`）。熟度 ≥70% 頭上出現 🎯，AI 會圍攻。
- 道具：冰塊（-42% 熟度、5 秒加速 ×1.9）、鋁箔（10 秒反彈；**穿著時自己撞人只飛 6 成** `foilPush`；AI / 遠端真人穿著也會反彈 AI / 遠端的撞擊）、大蒜（7 秒身體 ×1.6、推力 ×2、撞得到的距離 54px（一般是 `hitR` 48）；**沒有範圍爆發**，一次只撞一個人）、**滾燙醬油**（按 A 往前丟 150px；有人丟的那一灘外緣發燙 + 冒泡 + 熱氣 + 上面一行「♨ 滾燙醬油　+8%/秒・變慢」；踩到的人變慢、每秒 +8%、**不能衝刺**；4 秒內出局算丟的人擊落，被別人推下去則丟的人拿助攻）、**胡椒粉**（15 秒內有效；身上有火紅光環；**第一次**撞到人 → 撞擊點 140px 內所有人（含被撞的、不含自己）定住 **3 秒** +8%，胡椒用掉。`_scatterPepper(cx,cy,fromAI,tgt,att)`，測試 `peptest.js`）。
- 大絕：開局 0 格（勾「⚡ 開局送一發大絕」`fx.ultStart` 則開局滿格，預設關），能量球每 7 秒一顆，集 3 格按 D。吃到能量球 → 球飛向左上能量條（`_ultFly`），旁邊跳說明（`_ultCallout`）；滿格時能量條閃、「◀ 按 D 放大絕！」、頭上 D 轉盤發光（`_ultHudTick`）。**AI 也會放大絕**：搶到球 +1，集滿 → 紫色光環；附近有人就紅圈蓄力 0.9 秒 → 半徑 170 範圍爆炸（`_aiUltTick` / `_aiUltStart` / `_aiUltBoom` / `_drawAiUlt`，快照 `uw`）。遠端真人按 D 也是放這招。
- 弱大絕加強（`_ultKnockMul`，只影響玩家衝刺撞飛距離）：豆腐 → 附近的人凍住 2.5 秒 + 凍脆 6 秒（×2.5，冰藍圈；不吸熱）；培根 → 全場煙燻 9 秒（×1.6）；香菇 → 霧裡 1 秒就定身、霧裡 ×1.6；辣椒 → 踩到辣椒素嗆到彈開 85px + 3 秒 ×1.6（紫圈）。
- 廚師翻面（傾斜）：預告 1.5 秒（整片箭頭）→ 翻的瞬間所有人急停、衝刺中斷 → 3 秒一直往下滑（130px/秒）。按反方向撐住（快的角色能慢慢爬上去），橫向只剩 35% 速度；衝刺不受影響。`_tiltF` / `_tiltVel` / `_tiltVisual` / `_drawTilt`；快照 `ti` 同步給客戶端。
- 叉子（廚師）完全不震畫面。
- 胡椒辣到眼睛（AI 拿胡椒撞你 → `pepperVision` 5 秒）：畫面是平滑暗角（`pepVig` 放射漸層圖 + 外圈整片蓋暗）。以前是 20 圈粗黑線，看起來像一堆同心圓。
- 外圈剝落後邊緣很燙：`drawShrinkRing` 在內側畫 22px 橘紅發燙帶；場地效果說明、開始剝落的橫幅都有寫「每秒 +10%」。
- 測試小技巧：Playwright 可以用 `headless: true` + `--use-gl=swiftshader` 跑（不會跳出視窗），截圖判斷不準時用 PIL 讀像素比較。
- 熱源模式（賽前設定）：🔥 火焰圈 `fire`（預設）/ 🎯 中心熱區 `ring` / **👥 人多變熱 `crowd`**：3 人（局裡少於 4 人時 2 人）擠在 130px 內超過 1 秒 → 那裡預告 1.2 秒 → 熱區燒 4.5 秒（半徑約 120，每秒 +13%，最後 20 秒 ×1.35）；9–13 秒沒冒就隨機冒一個；最多 3 個，不會冒在冷卻圈上。AI 會躲。`_updateCrowdHeat` / `_crowdHeat` / `_drawCrowdZones`（邊框在 `_drawFireRims`），快照 `cz`。被定住的 AI 不會被加熱（舊行為：定住時整段 AI 更新都跳過）。
- 烤盤破洞：半徑 32–46（圓形判定 0.8r）；預告 2.2 秒畫面是烤焦（橘紅 → 焦黑、裂痕、冒煙），破了是邊緣還在燒的焦黑洞（`_drawHole`，房主客戶端共用，快照 `ho` 帶狀態+進度）。`checkEnemyFall(e,i,natural,force)`：force=掉進洞（以前 AI 永遠不會掉進洞）。
- 加熱來源（玩家）：火焰圈 +26%/秒、中心熱區、待著會熟 +0.7%/秒、站著不動、被撞 +10%、滾燙醬油 +8%/秒、炭火彈 +15%、叉子 +20%、胡椒噴嚏 +8%、被推進火裡 +15%、火柱 +20%、AI 大絕 +10%、**外圈剝落邊緣 22px 內 +10%/秒**（以前 30px 內 +35%、10px 內再 +24%，又沒提示）、**撞人噴的小油漬聚 5 塊以上變熱區 +8%/秒**。**玩家加熱一律走 `_hAdd(來源,量,上限,quiet)`**（記在 `_heatLog`，每條命重算；復活記「復活時就有 30」）。熟度數字旁顯示前兩名（`heatSrcTxt`），被烤熟的出局原因列前三名（`_heatSummary`）；每秒升超過 3% 時腳下顯示原因（`_heatWhy`）。站著不動的判定看「實際位移 > 25px/秒 或有按方向鍵」（以前只看自己的速度，被推飛、撐住傾斜都算不動）。身上起火 = 站在火焰圈 / 中心高溫區（`_updateBurn`）。火焰預告 1.5–2 秒（`f.warnMax`）；火圈邊框畫在角色上面（`_drawFireRims`：預告 = 虛線圈 + 倒數弧，燒起來 = 實線框，房主畫在 burnLayer、客戶端畫在 _netLayer）。
- 畫面震動：所有震動都進 `_addTrauma()`（創傷值，最大 12px），撞人只在 `_hitFeel()` 算一次；跟玩家無關的事不震。賽前設定有「強/中/關」（`localStorage bbq_shake`）。
- 開場 3-2-1 倒數 `_countdown()`：倒數時遊戲暫停（tween 也停），所以用 requestAnimationFrame + 真實時間做動畫；目前只在第一局（看完說明卡後）出現。
- **隨機事件導演**（`_dirTick` / `_dirBusy`，2026-11）：各事件自己的計時器都停用（1e9），改由導演一次只放一個：場上有事件就等，結束後隔 6–9 秒（最後 20 秒 4–6 秒）再抽；第一個在 8–10 秒。權重：破洞 3、翻面 2、冰塊空投 2、叉子 2、火柱 1、竹簽/醬油/檸檬各 1（只抽有開的、不連續重複）。以前一分鐘約 20 個事件疊在一起，現在約 5 個。預設關：灑醬油、檸檬汁、竹簽、噴油（隨機油漬也歸 `oilFire`）；舊存檔沒有 `_ev2` 會遷移一次。
- 外圈剝落：全域 `_gPad`（= shrinkPad，客戶端從快照設）讓 `inGrill()` 跟著縮，掉出去的判定就是剝落後的邊；鍵盤頂牆夾在縮小的邊；AI 走到縮小的邊只擋往外的速度（傾斜、被撞照樣掉）。
- 玉米大絕（加特林）：5 秒、每 0.08 秒一顆（約 60 顆），2/3 瞄最近的人 ±20°；射中彈飛 95×`_ultKnockMul`、定住 +0.45（上限 1.6）、+3%；移動速度 ×0.75。測試命中約 11–13 次（舊版約 4 次）。
- 第 1 關烤盤是 AI 生圖 `IMG.grill_lv1`（webp，`this._grillImg`，depth -1），`drawGrill` 只在圖外加暗；程式畫的舊烤盤留作備援。**2026-11 試玩回饋「畫面太紅」→ 圖已重新調色：烤網下的紅炭改成灰黑炭灰**（只有火焰圈 / 熱區才是紅的）。
- **第 2–4 關烤盤（2026-11，免費版）**：開局用 canvas 程式畫一次（`bbqMakeGrillTex(scene,lk)`，2 倍解析度，texture `grilltex_lvN`，比 G 外擴 `GRILL_TEX_M`=40），當成 `this._grillImg`（depth -1），`drawGrill` 有圖就只壓暗外面。lv2 不鏽鋼拉絲鐵板 + 中間回火色 + 螺絲；lv3 炭灰餘燼 + 歪鐵網 + 一圈石頭；lv4 黑鑄鐵斜紋 + 淡紫粉裂縫 + 直播取景框「● LIVE」。之後人多了可以換成 AI 圖。測試 `grillshot.js`（LVS / T）。
- AI 選角：`bbqPickAi(n,takenKeys)` 隨機洗牌（以前固定 `CHARS.slice` → 永遠五花肉+牛小排）；TeamScene 單人/連線都用，改敵人數只隨機新加的。
- S 技能（`useAbility`，2026-11 平衡）：CD 豬6 牛6 香菇5 玉米6 雞翅6 蝦5 豆腐7 培根6 青椒7 秋刀魚5。擊退一律走 `_skillHit(e,i,nx,ny,F,dur)`（記成玩家打的 → 擊落算你的分、跳過鬼魂、熟度越高飛越遠），圈圈特效 `_skillRing`。牛：5 秒熟度減半 + 110px 震開 100；香菇：**往面對的方向瞬移 190px**（2026-12-03，以前隨機落點），原地孢子雲 85px 定住 1 秒 +6%；玉米：5 顆散射、命中定身 + 小擊退；雞翅：起飛往前扇形 170px 吹開 130；秋刀魚維持原本強度（使用者：不是太強，只是剛好玩得好）。測試 `skilltest.js`。
- **每張地圖的專屬機制**（2026-11，`LEVELS[i].mech` 一行說明；`shrinkMax` 每張自己的剝落上限）：
  - lv1 家庭烤肉架：外圈剝落。
  - lv2 鐵板燒：**中心燒穿**（`core:{start,first,step,gap,max}`，不剝落）：12 秒後中間破洞 60 → 每 8 秒 +22，最大 170；變大前 2.5 秒預告（下一圈閃焦黑）。全域 `_gCore` 讓 `inGrill()` 把洞算成場外；站在新範圍裡的人掉下去；洞邊 20px +10%/秒。`updateCore` / `drawCore` / `_coreR` / `_corePush`，快照 `co`。往洞的方向撞也算「往外撞」（`_outHit`）。AI 會躲洞、不會背對洞。
  - lv3 露營野火：**野風**（`wind:{str:46}`，翻面頻率降回 1.0）：一直被往箭頭方向吹（不會直接被吹下去，離邊 14px 就停），9–12 秒換風向（至少轉 90°、預告 1.6 秒大箭頭）；順風撞人最多飛遠 30%（`_windMul`）。`updateWind` / `drawWind` / `_windParts`，快照 `wd`。被風吹不算「有在動」。
  - lv4：中心燒穿（最大 100）+ 外圈剝落 72，兩頭夾擊。
  - **能量球、道具偏外圈**（防止大家一直躲中間）：`_outerSpot(margin,minN)`（矩形正規化距離 ≥ minN，避開剝落區和洞）。能量球 80% 外圈；道具 50% 外圈。
  - 連線：等待室「地圖」按鈕（房主 `Lobby.cycleMap()`，`settings.level`），`_launchGame` 用房主選的地圖（以前連線永遠是第 1 張）。
  - 測試：`coretest.js`、`windtest.js`、`mpcore.js`（連線同步洞 / 風）、`mpmap.js`（等待室選地圖）。
- **角色數值平衡（2026-11-30）**：重量只影響「把別人推多遠」（推力 = 140 × 重量；**不影響自己被推多遠**），速度 = 走路 px/秒 + 衝刺距離（115 × 速度 ÷ 155）。設計方向（使用者）：**推得遠的慢、推不遠的快**（快 = 好調角度、搶道具）。「輕但不夠快」的三隻加速：蝦子 140→155、豆腐 95→125、青椒 110→135（雞翅 165、香菇 155 不動）。模擬（技能全關、機器人會撿道具、對 4 隻一般 AI）：10 隻平均分從 22–38 縮到 30–40。舊模擬機器人不撿道具 → 會低估速度。模擬器 `sim_item.js`（`mk_simitem.py` 產生；VARS 的 `itemR` = 幾 px 內去撿、`aiItem` = 模擬器裡讓 AI 也搶、`sp` / `w` 覆蓋速度重量、`noS` / `noD`）、統計 `an_item.py` / `an_none.py` / `an_ult.py`。**大絕期間擊落不回能量（2026-11-30）**：`_addScore` 的擊落獎勵裡，`ultCinema` / `ultState` / `time.now<_ultNoRefT`（`fireUltimate`、`updateUltState` 每步設成現在 +1.5 秒）時不給 ⚡+1（熟度 -30% 照給；提示寫「（大絕中不回 ⚡）」，旗標 `_koNoRef`）；遠端真人用 `e._ultNoRefT`（`_aiUltBoom` 設）。模擬（技能全開）：玉米一局大絕 3.0 → 1.6 次（最多 5 → 2 次），分數沒什麼變（45 → 45，還是最高那群）。補丁 `bal/p4.py`。
- **豆腐 / 秋刀魚大絕修正 + AI 搶道具（2026-11-30）**：
  - 豆腐 S「硬化護盾」：**啟動時 95px 內的人先被震開**（2026-12-03）+ 4 秒推不動 + 撞你的人彈開 +10%（**不再吸附近的人的熱**）。豆腐大絕「冷卻護盾」：220px 內凍住 2.5 秒 + 凍脆 6 秒（×2.5），大絕 5 秒內 150px 內的人持續凍脆，自己不怕火、上限 200%；**不再吸熱**（以前自己變燙、對手變涼更難撞飛），結束時 `_clearUltState` 把熟度壓回 `BBQ_SK.tofuEnd` = 85（2026-12-03；以前壓回 99 → 不到一秒又烤熟）。模擬（技能全開、會撿道具）：豆腐 0% / 8 分 → 約 70–85% / 34–40 分。
  - 秋刀魚大絕（彈珠）：反彈的邊改用「現在的邊」（`shrinkPad` + 正在預告的那一圈，不超過 `shrinkMax`），中間燒穿的洞（`_coreR()+16`）、破掉的洞（0.8r+12）也會彈開；只有速度真的反向才算一次反彈（震動 / 加速）。以前固定在原本的邊反彈 → 外圈剝落後自己彈出場。模擬：17 分 → 約 36–40 分（跟不開技能差不多；強度沒動）。
  - **AI 會搶道具**（`_aiBrain` 的 ⑧）：一般 / 困難才搶（簡單只會剛好踩到）；範圍 `R=[0,160,230]`、轉向力 `S=[0,0.13,0.22]`、道具出現 `W=[0,1.5,0.6]` 秒後才理（玩家先拿）；一個道具只有一隻 AI 去（`it._ai` / `it._aiT`，400ms 沒更新就釋出）；在火裡 / 剝落區 / 洞邊的不拿。模擬（一局約 9 個道具）：玩家不理道具時 AI 撿 4.2 → 6.3 個；玩家 320px 內都去搶時 AI 還是約 3–4 個（搶不贏積極的玩家）。
  - 測試 `baltest.js`（豆腐 S / 大絕、秋刀魚四種邊、AI 三種難度撿道具、大絕中擊落不回能量）；補丁 `bal/p2.py`、`bal/p3.py`。
- 尚未決定：檸檬汁（變快）跟檸檬雨（炸飛、變慢）性格矛盾，可能統一成「速度」道具；每局都要倒數嗎；模擬中「亂衝」略強於「挑時機」。

## 重要函式位置（用 Grep 找）
- 三條命 / 鬼魂：`_respawnPlayer`、`_becomeGhostPlayer`、`_ghostPlayerTick`、`_ghostEnemyTick`、`_onEnemyOut`、`_bombCredit`、`_checkLivesEnd`、`_throwBomb` / `_bombBoom`
- 計分：`_addScore(who,n,x,y,ko,vh,raw,vic)`（who=null 是玩家；回傳實際加的分）、`_ptMul`、`_crownTick`、`_finalScores`、`_soyCredit`、`_showResult`
- 頭上標記（🎯、❤、💨、🍶黏住、胡椒光環）：`_updateLivesFx`；`endGame(win,final)`：三條命模式只有 `final=true` 才真的結束

## 工作流程
- 改完、測過就 commit + push 到 master（不用再問）；只提交相關檔案（不要提交 `assets/* - 複製.png`、`docs/superpowers/` 草稿、`.superpowers/`、`.m4a`）。
- 修改方式：用 Python 腳本把整個檔案讀成字串、`\r\n`→`\n` 後做「必須剛好出現一次」的取代，再寫回 CRLF。
- 測試工具放在 `C:\Users\User\AppData\Local\Temp\bbqtools\`（暫存資料夾，可能被清掉）：`checkall.py`（每個 script 區塊語法檢查）、`loadcheck.js`、`sim3.js` / `simdbg.js`（快轉模擬，三種打法 passive/aggro/smart）、`an3.py`（模擬統計）、`mptest.js`（雙視窗連線測試，要先開本機 `server.js`）、`livestest.js`、`soytest.js`、`bdtest.js`、`shaketest.js`、`cdtest.js`、`tilttest.js`（胡椒/大蒜/叉子/傾斜/大絕 UI）、`mptilt.js`（mptest + 傾斜 / 遠端大絕 / 破洞同步）、`aiulttest.js`（AI 大絕、外圈加熱、破洞、豆腐凍脆）、`heatlogtest.js`（加熱記帳、站著不動判定、烤熟原因）、`crowdtest.js`（人多變熱）、`firerimtest.js`（火圈預告 / 邊框）。本機伺服器要在 `C:\Users\User\AppData\Local\Temp\bbqsrv\` 跑（那裡才有 node_modules；先把 `server.js` 複製過去）。執行：`PW_PATH="C:/Users/User/AppData/Roaming/npm/node_modules/playwright" node xxx.js "D:/烤肉遊戲/index.html" <截圖資料夾>`。
- 關測試伺服器只關 port 3000 那個 process，**不要** `taskkill /IM node.exe`（會把 Claude Code 自己也關掉）。
- **port 3000 可能被別的專案佔用**（例如 Remotion studio）：先看那個 port 是誰的，不是 `server.js` 就**不要關**，改用 `PORT=3111 node server.js`，測試檔用 `sed 's#localhost:3000#localhost:3111#g'` 做一份（`mptest_3111.js`、`mpskill_3111.js`、`rejointest_3222.js`）。
- 省 token：少截圖（只截局部）、測試只印結果。

## 調數值面板 + 固定種子（2026-11-30）
- **`BBQ_T`**（全域，在 `var _gPad` 前面；預設值 `BBQ_T_DEF` = 以前寫死的數字）：最影響手感的 25 個數字都從這裡讀 —— 衝撞 `hitR` 48（撞得到的距離，以前 42）/ `aim` 20（輔助瞄準角度，0 = 關）/ `foilPush` 0.6 / `push` 140 / `aiPush` 95 / `dash` 115 / `dashV` 560 / `dashCD` 1.2 / `whiffCD` 0.5 / `openMs` 700 / `openMul` 1.35 / `hkB` 0.55 + `hkS` 2.0（越熟飛越遠）；熟度 `fire` 26 / `xfer` 10 / `passive` 0.7 / `stillT` 1.5 / `koCool` 30；節奏 `timeMul` 1 / `lives` 3 / `inv` 3 / `orbGap` 7 / `itemGap` 1 / `evGap` 1 / `x2T` 10（0 = 不加倍）。**要改正式數值就改 `BBQ_T_DEF`**。計分（+0.5 / +3 / +2…）沒有放進去（跟一堆說明文字、結算算式綁在一起）。
- **面板**：網址加 `?tune=1` 才有（最後一個 `<script>`；沒加 → 直接 return，不讀存檔、其他人玩到的還是原本數值）。右邊「🔧 調數值」標籤 → 抽屜：滑桿（拉了馬上生效；`timeMul` / `lives` 標「下一局」）+ 角色表（速度 / 重量 / 易熟 `heatMult` / S 冷卻 → 直接改 `CHARS` 和 `BBQ_SKILL_CD`，下一局生效）。改過的存 `localStorage bbq_tune`（`{t:{},c:{}}`），「📋 複製設定」產生「名稱（key）：舊 → 新」文字（貼給 Claude 就能寫成正式數值），「↺ 全部還原」。面板裡的按鍵 `stopPropagation`（不會觸發表情 / 招式）。連線時以房主的數值為準。測試鉤子 `window._bbqTune`。
- **固定種子**：`bbqSeed(n)` 把 `Math.random` 換成 mulberry32（`bbqSeed(null)` 還原；網址 `?seed=N` 也行；遊戲裡的亂數全部走 `Math.random`）。模擬器 `sim_seed.js`（`tune/mk_simseed.py` 從 `sim_item.js` 產生）：`SEED=1000` → 第 k 局用種子 1000+k（每個角色 / 打法都用同一組種子），VARS 可以帶 `"t":{...}` 覆蓋 `BBQ_T`，結果有 `seed` / `hash`。**同一個種子重跑 = 一模一樣的一局**（16 局驗過）→ 用途：重現怪事、確認「只是整理程式」的改動沒有改到行為（改前改後 hash 要一樣）。注意：只要數值有改，同種子的局很快就會走岔（蝴蝶效應），所以比數值好壞還是要看很多局的平均。
- 測試 `tunetest.js`（沒加參數時完全不動、面板操作、存檔、數值真的有作用、種子）、截圖 `tuneshot.js`；補丁 `tune/p1.py`（換常數）、`tune/p2.py`（面板）。改之前的檔案備份 `tune/index_before.html`。
- 之後做新遊戲用的範本：`D:\Claude code project\Claude-Code-Game-Studios\`（只是下載放著，沒有裝進這個專案；裡面的 hook / 腳本沒跑過）。

## 衝撞 / 無敵 / 鋁箔（2026-12-01，試玩「無敵太短、對方撞不到、鋁箔太強」）
- **以前加入的人幾乎撞不到人**：房主那邊，遠端真人的衝撞只在「按鍵到的那一幀」判定一次（推擠那段最後的 `e.pushTimer=0.5` 把整段衝刺的判定關掉）→ 只有貼著才撞得到；往上 / 下衝會變 45°（`e._ldx||1`）；每隻都衝 119px；無敵中不能衝（自己畫面卻有衝）。真的兩個視窗測（`mpdash.js`）：16 次撞到 0 次 → 16 次；衝刺時自己畫面跟房主差 63px → 21px。
- 現在的規則（房主玩家、遠端真人一樣；**AI 沒改**：距離 44、無敵中不撞人）：
  - 衝撞方向一律是單位向量（以前斜著衝快 41%、遠 41%、撞更遠）。`_aimPick(x,y,dx,dy,reach,list)` / `_aimAssist(x,y,dx,dy,reach,self)`：衝得到的範圍（衝刺距離 + `hitR`）內、偏 `aim` 度以內有人 → 直接朝最近的那個衝；不瞄無敵 / 鬼魂 / 隊友。客戶端本地預測也用同一個（`_netEnts` 的 `rec.ok`）。
  - 遠端真人的衝刺（`_remoteControl`）：`e._dashT` 現在是 **1 → 0 的進度**（不是秒數），`e._dashMax` = 115 × 速度 ÷ 155、`e._dashGone` 已衝距離，速度曲線跟玩家一樣（`dashV × (1 − 0.6 × 進度)`）；整段衝刺每一步都判定撞人；沒撞到才算撲空 + 破綻。客戶端對應 `_ldDir` / `_localDash`（也是 1 → 0）/ `_localDashMax` / `_localDashGone`。
  - 推擠那段挑目標：最近的「不是無敵」的人（以前最近的人剛好無敵就誰都撞不到）。
  - 無敵（`_ghostT`）：撞到人 → 自己的無敵馬上結束（設成 0.01）；撞無敵的人 → 「🛡 無敵中」，不算命中、**不算撲空**（`dashState.inv`）。
  - 鋁箔：穿的人推力 × `foilPush`（玩家 `doPush` 的 FORCE、敵人的 `pForce`）；新的「敵人撞敵人」反彈（撞的人彈回 `pForce×1.6`、`_lastHitBy` 記成穿鋁箔的人、`_foilClang`）。反彈力道本身沒改。
- 測試：`p5test.js`（單視窗全部規則）、`rdash.js`（把一隻 AI 標成 remote 餵按鍵，6 種位置）、`hitcov.js`（房主 / 單人命中率：不動 / 橫著走 / 橫著走 + 延遲 0.15 秒 = 100 / 100 / 75%）、`mpdash.js`（真的兩個視窗，`N` / `LAG` / `PORT`）。補丁 `fb/p5.py`。
- 還沒測：延遲 150ms 下的兩視窗命中率、平衡模擬（斜衝變短 + 輔助瞄準對各角色分數的影響）。

## 大廳 / 連線小修（2026-12）
- **貼房號**：`#join-code` 以前 `maxlength="6"` → 貼上的字（前面有空白、整條邀請連結）在 JS 看到之前就被切成錯的房號。現在不限長度，`Lobby._codeFrom(txt)` 從貼上 / 輸入的任何文字裡挑出房號（`?room=` 優先）。複製走 `Lobby._copyText`（clipboard API → `execCommand` 備援 → 都失敗就跳 prompt 讓人自己複製；**真的複製成功才蓋「已複製」章**）。大廳輸入框 keydown `stopPropagation`（以前打字會被遊戲按鍵吃掉）。測試 `pastetest.js`。
- **模擬爛網路**：網址 `?lag=N&jit=N&loss=N`（毫秒 / 毫秒 / %，`_lagSim` 包住這個視窗的 input / snap 收送；沒加參數完全不動），畫面有 🐢 標記；加入的人左下角固定有「📶 NNms」。用法：開兩個**獨立視窗**（不是同一個視窗的兩個分頁，藏起來的分頁會被瀏覽器降速），加入的那個加參數。測試 `lagsim.js`。
- **人數 / 模式只在等待室調**：賽前設定（TeamScene）連線時人數那行只顯示「N 人：真人 + AI」、模式是標籤。房主改熱源 / 難度 / 道具 / AI 角色 → `_sendSetup()`（`game_event {type:'setup'}`），客人 `_applySetup(ev)` 即時照畫、不能點；客人晚開好畫面會送 `setup_req`。等待室步進器是「總人數」（不能低於已經在房裡的人）。`enemyCnt ?? 2`（以前 0 被當成 2 → 滿房多 2 隻 AI）。測試 `mpcount.js`。
- **30 秒上手 `#ob`**：5 張自動換頁的卡（目標 / 計分 / 熟度 / 招式 / 三個訣竅，內容在 `Lobby._OB`）。`Lobby.showOb(after)` / `_obGo` / `obNext` / `obPrev` / `closeOb`；`_obFirst()`：`localStorage bbq_ob` 沒有才自動播（`navigator.webdriver` 不播；`?ob=1` 強制、`?ob=0` 不播）。第一次按單人遊玩 → 播完進遊戲；加入的人第一次進等待室播；房主只讓「📖 怎麼玩」按鈕閃（不蓋房號）；房主開局會自動關。看過的人（`window._bbqObSeen`）遊戲裡說明卡的規則段變短。測試 `obtest.js`、`obmp.js`。
- **音量 `BBQVol`**（獨立物件，在 `BBQMusic` 前面）：`all` / `bgm` / `sfx` 各 0–1，存 `localStorage bbq_vol`。**所有音效的最後一站都要接 `BBQVol.out(ac)`（不要直接接 `ac.destination`），新加音效也一樣**；音樂 = `VOL × g('bgm')`。面板 `#vp`（首頁「🔊 音量」、等待室 🔊；舊的音樂開關收在裡面），比賽中 `-` / `+` 調總音量 + `#vol-hud` 小字。測試 `voltest.js`。
- 補丁 `fb/p1.py`–`p5.py`（`fb/index_before_p5.html` = p5 之前）。

## 復活 = 掉回烤盤 + 出局動畫（2026-12-01，試玩「復活要更明顯、不要太快進入遊戲」「烤熟 / 被推出去要有動畫」）
- **復活流程（玩家 / AI / 加入的人都一樣）**：出局 → 落點先決定（`_pickSafeSpot`，`_spotOk`；那裡後來破洞會重挑）→ 高光柱 + 縮小的落點圈 `_respawnBeacon`（`BBQ_DROP.wait` 1.4 秒，大家都看得到）→ 角色從上面掉下來（`BBQ_DROP.fall` 0.85 秒，`bbqDropLift` 算離地高度，`_animChar` 的 `o.lift`）→ 落地 `_dropLand`（壓扁 + 灰塵圈 + 'thud'）→ **（2026-12-02 改）先站穩 3 秒，見下一節「復活熟度 / 站穩 3 秒 / 自己在哪裡」** → 出發才開始 3 秒無敵（淡藍光罩 + 倒數圈，`o.inv`；以前是幾乎看不到的閃爍）。以前：房主玩家馬上回場、AI / 加入的人等 3 秒。
  - 等待 / 掉落中（`_dropT>0`，玩家 `this._dropT`、其他人 `e._dropT`）：釘住不能動、不能出招、不加熱、不會出局（`endGame(false)` 直接 return）。`_dropPin` / `_dropStep`。無敵中的人不會被身體擠開。
  - 連線：快照 `g` 改成 0.1 秒單位、多 `dp`（還要多久落地）；事件 `rs`（落點，客戶端 `_netRs` 畫光柱）；客戶端 `_netDp`。
- **出局動畫（只是畫面，規則沒動）**：出局那一刻本尊藏起來，換一個複製的圖 `_outFx(sp,kind,x,y,dx,dy,self)` 演（記在 `this._outFxs`，最多留 16 筆，給測試看；演完自己 destroy）：
  - `fall` 摔下去：在邊上晃 0.2 秒（😨）→ 往外翻滾、變小、變暗、淡掉（😱 + 'fall' 咻聲）。方向 `_outDir(x,y,st)`：最近那個邊的法線；1.5 秒內剛被撞（`st.kAt` / `kdx` / `kdy`）而且方向大致朝外就照被撞的方向。在烤盤中間被炸飛 → 一路飛到外面（最遠 260px）。
  - `cook` 烤焦：原地抖、橘 → 咖啡 → 焦黑（🥵 → 💀，灰煙 + 幾顆火星 + 'char' 滋聲），垮成一堆、地上留焦痕（depth 7.9，約 2.4 秒後淡掉）。顏色以黑 / 灰為主（使用者不喜歡畫面太紅）。
  - `hole` 掉進洞：轉著縮進最近的洞 / 中間燒穿的洞（😱）。`fork` 被叉走：往上被提走（😵）。
  - 種類 `_outKind(why,heat)`：出局原因字串有「烤熟」→ cook、「叉子」→ fork、「洞」→ hole、其他 → fall。
  - 接點只有兩個：玩家 `_announcePlayerOut`、其他人 `_watchAiOuts`（都呼叫 `_outFxAt(id,sp,st,x,y,why,heat)`）。一條命模式 `endGame` 看 `_pOutFxT` 就不再另外壓扁本尊。
  - 連線：房主事件 `k:'o'`（`id` / `t` 種類 0–3 / `x,y` / `dx,dy`×100）→ 客戶端 `_netOut`。**`_hostTick` 做快照前先跑一次 `_watchAiOuts()`**：快照是在這一步的開頭做的，不先跑的話「他不在了」會比出局事件早一份快照到 → 客戶端的備援先猜一次、事件又演一次（兩次）。事件掉了（快照可丟）→ `_netOutGuess`（`rec._wasA` / `rec._oT` / `_selfOT`，1.5 秒內有收到事件就不猜）：在洞邊 = hole、很熟又在烤盤裡 = cook、其他 = fall。
  - 表情目前是 emoji（放在頭上）；每隻角色真的換表情圖要花錢生圖（約 20 張），還沒做。
  - 動畫裡的亂數用自己的小亂數 `rnd()`（**不要用 `Math.random`**：動畫跑在真實時間上、抽幾次不一定，會讓固定種子的局不再一樣；`sim_seed.js` 同種子兩次 hash 驗過一樣）。
  - 出局的紅字 `_outMarker` 改放在腳下（太靠下面放頭上），不蓋住動畫。
- 測試：`droptest.js`（復活流程）、`mpdrop.js`（兩個視窗）、`outfxtest.js`（出局動畫；`SHOT=1` 會把補間放慢拍逐格圖，`mkstrip2.py` 拼成一排）、`mpout.js`（兩個視窗：種類 / 方向一樣、每次出局只演一次、事件掉了的備援）。補丁 `fb/p6.py`、`fb/p7.py`–`p7d.py`（`fb/index_before_p6.html` / `index_before_p7.html`）。

## 加入的人的手感 / 道具一致 / 冷卻圈預設關（2026-12-02，試玩「第二個視窗手感會延遲」「道具掉的不太一樣」「冷凍區沒什麼用」）
- **延遲在哪（`feel.js` 量的）**：自己走路 / 衝刺本來就是本地先動（按下 → 動約 10ms）；慢的是 ① 撞到人要等房主說「撞到了」才有特效（來回 240ms 時等 354ms）② 畫面上的別人是舊位置（快照實際 12 次/秒 + 慢慢追：沒延遲也慢 120ms）③ 道具要等房主。這台電腦 ↔ `bbq-sg.onrender.com` 來回約 120ms → 加入的人 ↔ 房主約 240ms（**同一台電腦開兩個視窗也一樣**，都要繞新加坡）。
- **現在（只影響連線；單人同種子 hash 一樣）**：
  - 快照 30 次/秒（`_hostTick` 的 `_netT`；以前名義 15、實際 12），多 `tk`（房主步數，客戶端拿來算別人的速度）、`fl`（1 = `heatKnock`、2 = `heatPower`，客戶端預測撞飛距離用）。客戶端只留最新一份快照 → 沒畫到的那份如果帶 `z`（區域）要往下一份帶（`_seen`）。
  - 別人的位置 `_netFollow(rec,en,sn,dt)`：兩份快照估速度、往前補最多 0.11 秒（只有走路才補；衝刺 `en.d` / 掉落 `en.dp` / 定住 `mv===1` / 速度 >330 不補）、追的速度 `dt*20`、差 >120px 直接跳。
  - **撞人本地先演 `_predHitTry(me)`**：本地衝刺中碰到人（`hitR`，大蒜 54；不猜無敵 / 鬼魂 / 掉落中 / 穿鋁箔的）→ 馬上 `_hitFeel` + 震 + 回彈，對方先照預測的距離飛（`rec.pk`，`_pkShow`：房主的位置追上來就交棒，太久沒追上 = 猜錯 → 0.22 秒內收回）。同時 input 帶 `ht:對方id`（撞擊申請）。
  - 房主 `_rClaim(e,live)`（「偏向出手的人」）：申請 450ms 內有效；要在衝刺中或衝刺剛結束 320ms 內、對方不是無敵 / 鬼魂 / 掉落中、距離 ≤ `hitR+70` 才算（**防亂報的上限，要改寬先想作弊**）；通過 → 推擠那段直接用這個目標（已經算撲空的會收回 `_whiffed`）。一次衝刺只會成立一次（`e._dashHit`）。
  - 事件 `h` 多 `a`（出手的人）→ 客戶端 `_netHit` 發現是自己預測過的那一下（`_predHit`，1.5 秒內）就不再演第二次。
  - 量到的（GPU headless，來回 240ms）：碰到之後等 354 → 0ms、別人慢 237 → 131ms、快照間隔 83 → 33ms；沒延遲時別人慢 120 → 15ms。6 次撞擊 = 6 次特效、沒有重複、房主 0 次撲空。
  - 剩下的延遲（看到別人、被撞）= 經過新加坡伺服器的單程約 120ms，程式補不掉；要再降只能 WebRTC 直連（**會讓玩家互相看到 IP、要用第三方 STUN，先問使用者，還沒做**）。
  - 還沒測：延遲下撞「正在走的人」的預測準度、猜錯收回的畫面、申請的目標是房主本人、客戶端很卡（低 fps）時。
- **道具兩邊一樣**：以前加入的人看到的道具是簡化版（沒光圈、沒提示字、沒效果預測）。現在：
  - 快照 `it`（道具：x, y, 種類, 好壞, 快消失在閃）、`ic`（冰塊空投）、每個人 `bf`（`_bfOf`：1 大蒜 / 2 冰塊加速 / 4 手上有醬油）；區域 `z[5]` = 主人（醬油灘：自己丟的不黏、別人丟的 ×0.3，本地才不會走太快被拉回）。
  - 事件 `pk`（誰撿到什麼）、`ib`（冰塊爆炸）、`sp`（丟醬油）、`pp`（胡椒噴嚏）。
  - 客戶端 `_netItems(sn)` 畫道具（跟房主同一個樣子）+ **撿道具本地先演**（自己走到 20px 內、70px 內沒別人 → `_itemGot(type,x,y,true)`：光圈 / 提示字 / 音效 / 效果馬上有；房主沒在 700ms + ping 內說是我 → 收回）。效果本地記在 `_bfLoc`，查詢一律走 `_myBuff(bit,en)`（本地預測優先、過期看快照 `bf`）。手上有醬油時按 A = 丟（不衝），跟房主一樣。
  - `showPop` 有序號 `_popK`（舊的提示到期不會把新的關掉）。
  - 測試 `mpitem.js`（兩個視窗，`LAG` / `PORT` / `GL`；注意：放道具 → 等位置穩定 → 再生，不然會量到上一個）。
- **冷卻圈預設關**（`coolZone`）：新玩家關、舊存檔遷移一次（`_ev3`；自己再打開記得住）；組合只有 🌪 大亂鬥有；「怎麼玩」/ 上手卡 / 遊戲內圖例改成「撿冰塊 / 撞人 / 擊落」降溫。測試 `cooltest.js`。
- 工具：`feel.js`（`GL="--use-angle=d3d11 --enable-gpu --ignore-gpu-blocklist" PORT=3111 LAG=240 node feel.js <index.html>`；**量時間一定要用 GPU headless**，swiftshader 太慢、數字不能看）；`sim_seed.js` 的 VARS 角色欄位是 `ck`（不是 `char`）。補丁 `fb/p9.py`–`p9c.py`（道具）、`fb/p10.py`（手感），備份 `fb/index_before_p9.html` / `index_before_p10.html`。

## 復活熟度 / 站穩 3 秒 / 自己在哪裡（2026-12-02，試玩「每次掉下來都有奇怪的熱量上升」「看不太清楚我在哪」「復活時待個三秒、不會動也無敵」）
- **「奇怪的熱量上升」有兩個原因（都修了）**：① 復活一律把熟度設成 30% → 10% 掉下去、回來變 30%。現在是 `min(30, 出局時的熟度)`（`this._outHeat` / `e._outHeat`，玩家 / 鬼魂復活 / AI / 遠端真人都一樣）。② 掉落期間 `_heatWhy` 沒在跑，落地那一下被當成暴衝 → 腳下跳「🔥 +約 80%/秒 <上一個原因>」、熟度旁的來源字也是舊的。現在復活走 `_rsHeat()`（設熟度 + 重設 `_heatLog` / `_hwPrev` / `_hwRate` / `_lastHeatSrc` / `heatSrcTxt`），出局 / 掉落中 `_hwTxt` 藏起來。
- **站穩（`BBQ_DROP.hold` = 3 秒）**：`_dropT` 現在是「等 1.4 + 掉 0.85 + 站穩 3」一路數到 0（鬼魂復活 / AI 的 `_respawnAt` 之後 = 掉 + 站穩 3.85）。判斷一律用小工具：`bbqDropAir(t)`（還在空中幾秒）、`bbqDropHid(t)`（還沒出現）、`bbqDropHold(t)`（站穩進度 1 → 0）、`bbqDropLift(t,y)`。**不要再用 `_dropT>BBQ_DROP.fall` 這種寫法**。
  - `_dropT>0` 整段：釘住、不能出招、不加熱、不會出局、碰不到（`_ghostT = inv + _dropT`）。`_dropStep`：跨過 `hold` 那一刻 `_dropLand`（咚 + 灰塵），數到 0 → `_dropGo()`：`_ghostT = BBQ_T.inv`（這時才開始 3 秒會動的無敵）、清掉暈 / 慢 / 黏、`_goCue`（「GO！」+ 'go' 音效 + 提示）。落點在等待或站穩時破洞 → 重挑（`_dropMvT` / `e._rsMvT` 600ms 一次）。
  - 敵人（AI / 遠端真人）那段同一套；**AI 不追 `_dropT>0` 的人**（目標清單濾掉）、叉子跳過。客戶端 `_netDp`：`dp` 跨過 hold 落地一次（`rec._dpL`），`dp` 沒了 = 出發。
  - 站穩的樣子：青色泡泡 + 白色倒數圈（`_animChar` 的 `o.hold`，四個呼叫點都有帶）。
  - **每次出局不能控制的時間 2.25 → 5.25 秒**（使用者要的；嫌久就調 `BBQ_DROP.wait` / `hold`）。同種子跑兩次 hash 一樣（驗過），但跟改之前的 hash 不一樣（規則變了）。
- **自己在哪裡**（`_selfMark` / `_selfClr`，只在自己的 `_animChar`（`o.top`）呼叫）：腳下**一直有**萊姆綠圈（`_selfLayer` depth 8.98；深色外框 + `0xb9ff3a`）；站穩時 / `_locS>0`（開局 3.2 秒、倒數完 2.6 秒、出發後 1.3 秒）頭上有跳動的綠箭頭 + 字 `_meTxt`（站穩「你在這裡　N」、出發 `_meMsg`='GO！'）；落地 `_spotS` 1.6 秒周圍柔和變暗（`spotVig` 放射漸層圖 + 四塊**不重疊**的長方形）。3-2-1 倒數時也有「你在這裡 ▼」+ 綠圈（`_countdown`）。
  - 半透明「蓋住圈外」**不要用超粗線 `strokeCircle`**（線段自己重疊 → 半透明疊成全黑）。
  - 還沒看：手機 / 放大模式下這些標記的樣子（`mobzoom.js`）。
- 測試：`droptest11.js`（單視窗全部；`SHOT=1` 拍局部圖）、`mpdrop11.js`（兩個視窗，`PORT=3111`）。舊的 `droptest.js` / `mpdrop.js` 是改之前的數字。**測試裡 `page.evaluate` 的全域變數不要叫 `H` / `W` / `G`**（會拿到遊戲自己的常數）。補丁 `fb/p11.py`–`p11d.py`，備份 `fb/index_before_p11.html`。
- 還沒測：平衡模擬（復活變久對各角色分數的影響）、有延遲時加入的人看到的站穩、叉子跳過（只讀過程式）。

## 像真人的模擬 / 鬼魂 / 香菇 / 豆腐 / 醬油（2026-12-03，「模擬真實一點、看哪邊有問題」「鬼魂參與感太低」「醬油要看得出是熱源」）
- **像真人的模擬器 `sim_human.js`**（`python human/mk_simhuman.py sim_seed.js sim_human.js` 產生；跑法跟 `sim_seed.js` 一樣，`STRATS` 預設 `newbie,casual,skilled`）：三種人只差「人的毛病」—— 反應慢（`react` 0.42 / 0.27 / 0.20 秒）、多久重新想一次（`think`）、手滑按錯方向（`slip` 25 / 10 / 3%）、看不看得到危險（`haz`）、亂按 A（`mash`）、會不會用 S（`sUse`）、會不會往外撞（`out`）。S 什麼距離放：`SR`（每隻的距離 + 要不要瞄）。VARS 多 `ghostAt`（第幾秒強制變鬼魂）、`gh`（覆蓋 `BBQ_GHOST`）。結果的 `h`：`dash` / `hits` / `whiff` / `sUse` / `sUseHit` / `sKO` / `sPts` / `bombs` / `bombHit` / `bombKO` / `revived` / `revAt` / `dropSec` / `ghostSec` / `deaths[{t,c}]`。統計 `human/an_human.py <json>`（`--vs <關掉 S 的那份>`、`--ghost`；要 `PYTHONIOENCODING=utf-8`）、`human/an_ghost.py 標籤=檔案 …`。
  - **量到的（每格 6 局，誤差約 ±10 分；對 4 隻一般 AI）**：新手 26 分 / 贏 45%、普通 35 分 / 75%、高手 37 分 / 83% → **一般難度的 AI 可能太弱**。衝撞命中 58 / 72 / 78%。每局出局 2.0 / 1.5 / 1.5 次（自己掉下去 0.7 / 0.5 / 0.5）；60 秒裡有 9 / 7 / 7 秒不能控制（等復活）。
  - **技能（p13 之前量到的，之後都改了，見下一節）**：**培根 S 遠比別人強**（普通玩家一局用 S 擊落 5.3 個、25 分來自 S；開 S 54 分、關 S 16 分）；秋刀魚 S 只有約 10% 打得到人；蝦子 / 秋刀魚很常自己衝出去（一局 0.7–1.7 次）；玉米 S 3–6 分。
- **鬼魂（`BBQ_GHOST={cd:3.5,aiCd:4.5,aiCdR:1.5,need:3,r:80}`（半徑 2026-12-03 從 70 改 80），在 `BBQ_DROP` 旁邊，不在 `BBQ_T`）**：丟完冷卻 3.5 秒（AI 4.5–6）；炸中一個人算一次，`_ghRev(own)` 數到 `need` → `_revivePlayer` / `_reviveGhost`（跟「炸下去直接復活」一樣只能復活一次）。進度看得到：自己腳下三顆圓點（`_rvPips`，`_drawGhostAim(...,rv)`）、名牌「👻 名字 ●●○」、分數列「炸中 n/3 復活」、提示「👻 炸中 n / 3　再 k 次就復活」；連線走快照 `ga[5]`。爆炸半徑 `r` 房主 / 客戶端的預告圈、真的爆炸共用。
  - 模擬（第 10 秒強制變鬼魂、24 局）：每 6.9 → 4.6 秒丟一顆，當鬼魂 38 → 30 秒，**復活 50% → 88%**，鬼魂分 2.3 → 2.8。試過沒採用：`need:2`（復活 96%，差不多）、`r:90`（每顆命中 43% → 82%、13 秒就復活、鬼魂分 4.4 —— 太強，使用者沒要求）。
- **技能（`BBQ_SK={mushTp:190,tofuR:95,tofuF:90}`，p13 之後多了 `tofuEnd` / `baconR` / `baconF` / `baconH` / `sauryW`）**：香菇 S 往 `lastDir` 瞬移（`_blinkDest(x0,y0,dx,dy,D)`：不出烤盤 / 不進洞 / 盡量不落在火上，不行就縮短），房主事件 `sk` 帶落點；豆腐 S 啟動震波（`_skillHit`，遠端 `_rHit`）。模擬（各 12 局，新手 / 普通 / 高手）：香菇總分 14.5 / 28.6 / 34.4 → 26.5 / 34.0 / 32.6；豆腐 S 命中 0% → 79 / 83 / 88%、S 得分 0 → 3.7 / 7.8 / 10.2，總分沒有變高（35 / 31 / 34 → 28 / 29 / 36）。
- **滾燙醬油看起來是熱的**（只有「有主人」的醬油灘，場地自己灑的不變）：外緣一圈會呼吸的琥珀色邊（先畫邊再畫本體 → 整灘只有外緣亮）、冒泡、熱氣、`_soyLabel(tx,ty)` 小字約 9 秒。泡泡位置用座標算（不抽 `Math.random`）。規則沒動（+8%/秒、變慢、不能衝刺）。房主 / 加入的人同一段程式。
- 測試 `p12test.js`（香菇三個方向 + 邊上、豆腐震波、鬼魂冷卻 / 進度 / 第 3 次復活 / 只能一次 / AI 鬼魂、醬油灘 + 小字；`SHOT=1` 拍醬油）。補丁 `fb/p12a.py`（鬼魂）→ `p12b.py`（技能，**要在 p12a 之後**）→ `p12c.py`（醬油），備份 `fb/index_before_p12.html`。
- 還沒測：兩個視窗（加入的人看到的鬼魂進度點 / 醬油小字 / 香菇落點）、手機放大模式下的醬油小字、對真人（不是 AI）時的鬼魂命中率。
- **已修（p13：改成壓到 85%，`baltest.js` 的期望值也改了）**：`baltest.js` 的「豆腐大絕：結束時壓回 99%，沒有當場烤熟」在 p12 之前的檔案也失敗（單獨跑 3 次 3 次失敗；剛開局單獨測會過，`tofuprobe.js`）。原因：大絕結束壓回 99% 之後，站著不動 / 待著會熟很快又加到 100 → 約 0.3–1 秒後烤熟。也就是豆腐在大絕中熟度超過 100% 的話，大絕一結束幾乎一定出局。`baltest.js` 的「AI（一般）110px 外的道具」偶爾也失敗（看亂數）。九個測試一起平行跑時 `droptest11.js` 會因為太慢失敗 5 項，單獨跑全過。
- 上面「還沒決定」的六項（豆腐大絕 85%、培根 S、秋刀魚 S、蝦子 / 秋刀魚自己衝出去、一般 AI、炭火彈半徑）2026-12-03 都改了，見下一節。

## 平衡第二輪：培根 / 豆腐大絕 / 炭火彈 / 一般 AI / 位移技能（2026-12-03，「這五個專案都改一下」）
- **培根 S**：範圍 130 → 115、力道 150 → 130、加熱 +10 → +8（`BBQ_SK.baconR` / `baconF` / `baconH`；玩家、遠端、圈圈特效共用）。模擬（每格 8 局，新手 / 普通 / 高手）：S 得分 12 / 23 / 21 → 13 / 8 / 15，總分 36 / 41 / 42 → 24 / 30 / 40（關掉 S 是 18 / 32 / 43）。試過 105 / 115 / 6：總分 28 / 30 / 33（高手也掉太多，沒採用）。
- **豆腐大絕結束**：熟度壓到 `BBQ_SK.tofuEnd` = 85（以前 99）。測試：大絕中 150% → 結束 85 → 1.5 秒後 86%，沒出局。
- **炭火彈半徑** `BBQ_GHOST.r` 70 → 80。模擬（第 10 秒強制變鬼魂、24 局，70 / 80 / 90）：每顆命中 43 / 61 / 82%、復活 88 / 96 / 100%、復活前當鬼魂 20 / 17 / 13 秒、鬼魂分 2.8 / 4.0 / 4.4。
- **一般 AI 變強（當時是 `BBQ_AI={mid:0.6,push:1.2}`；2026-12-04 改成 5 級的表 `BBQ_AI.lv`，「一般」那一列就是這組數字，見「練習場 + AI 強度 5 級」）**：
  - `mid`：一般難度的各項數字往困難靠多少（0 = 以前的一般、1 = 跟困難一樣）。`bbqAiV([簡單,一般,困難],diff)` 取值；套用在：躲炸彈、`_aiBrain` 的躲危險 / 反應時間、躲火、躲剝落、衝撞冷卻（`chargeCd`）、衝撞距離、推擠冷卻（`pushCd`）、撐住傾斜、放大絕的機率、抓破綻。**沒套用**：搶道具、搶能量球、挑目標。
  - `push`：一般 / 困難 AI 的推力倍數（`aiPush` 95 × 1.2 = 114；簡單不變）。**困難也跟著變強一點**（不然一般會推得比困難遠）。
  - 為什麼要兩個：只把一般往困難靠幾乎沒差 —— 困難本來就只比一般強一點（玩家贏的比例：一般 68%、困難 54%，每格 30 局、誤差約 ±9%）。AI 弱在「得分」：每隻 AI 一局擊落 1.2 個、出局 2.3 次，推力 95（玩家是 140 × 重量）。
  - 模擬（5 隻角色 × 6 局 × 三種人 = 90 局；玩家分 / 最高的 AI 分 / 玩家贏的比例）：以前 32.5 / 23.2 / 68%（新手 63、普通 63、高手 77%）→ 現在 29.8 / 25.9 / 56%（新手 30、普通 57、高手 80%）。**主要是新手變難贏**（5 個人裡贏 30% 還是比平均 20% 高）；嫌太難 → 調小 `mid` / `push`，或請新手選簡單。試過 `mid:1,push:1.4`：48%（30–37 / 47 / 60%）。
- **位移技能不會自己衝出去**：`_skOk(x,y)`（在烤盤裡、不在洞裡）、`_safeDest(x0,y0,dx,dy,D,slide)`（瞬移：從最遠往回找第一個安全的落點；`slide`=滑行：從近往遠走到危險前面停）。五花肉 S、蝦子 S、秋刀魚 S（玩家）+ `_remoteSkill` 的 `dest()`（遠端）都走這個 → 會看剝落的邊（`shrinkPad`）、中間燒穿的洞、破洞。以前玩家這三招只夾在「原本的邊」。
- **秋刀魚 S 沿路都砍得到**（力道 150 沒變）：方向先正規化（以前斜著衝 1.41 倍遠）；「路徑上（離線 `BBQ_SK.sauryW` = 46px 內）」或「落點 90px 內」的人往**他自己那一邊**飛（以前只算落點 90px → 目標太近反而飛過頭砍不到）；有一道白色刀光。遠端版同一套（`_rHit`）。模擬（每格 8 局，新手 / 普通 / 高手）：S 命中 14 / 12 / 14% → 50 / 76 / 89%、S 得分 1.6 / 0 / 1.1 → 6.8 / 11.2 / 14.0、自己掉下去 2.0 / 1.75 / 1.12 → 1.12 / 0.38 / 0.25 次；蝦子自己掉下去 1.5 / 1.4 / 1.4 → 0.5 / 0.25 / 0 次（S 得分差不多）。
- 模擬器：`sim_human.js` 的 VARS 多 `sk`（覆蓋 `BBQ_SK`）、`ai`（覆蓋 `BBQ_AI`）。統計 `human/an_ai.py [--ck] 標籤=檔案 …`（每種人：分數 / 名次 / 贏 / 出局原因 / S）、`human/an_gap.py 標籤=檔案 …`（玩家分 vs 最高的 AI / AI 平均、每隻 AI 擊落 / 出局；比「贏的比例」穩定）。同種子兩次 hash 一樣（驗過）；跟 p13 之前不一樣（規則變了）。
- 測試 `p13test.js`（常數、培根範圍、炭火彈 76 / 92px、豆腐大絕 85%、秋刀魚沿路 / 兩邊 / 落點 / 斜向 / 剝落的邊 / 破洞 / 中間的洞、蝦子、五花肉）。補丁 `fb/p13.py <index.html> [mid] [ghostR] [push]`（正式值 `0.6 80 1.2`），備份 `fb/index_before_p13.html`。
- 還沒測：兩個視窗看秋刀魚新的砍法（`mpskill` 只確認遠端版打得到）、對真人的手感、手機。AI 推力變大對「被 AI 撞飛」的感覺沒有真人試過。

## 練習場 + AI 強度 5 級（2026-12-04，「一個地方可以簡單測試招式跟大絕」「電腦強度多分開來」）
- **AI 強度 5 級（`BBQ_AI.lv[0–4]`，這一局用的那列複製到 `BBQ_AI.cur`；`GameScene.init`：`this.aiLv=bbqAiLvOf(data)`）**：🐣 新手 / 🌱 簡單 / 🔥 一般 / 💀 困難 / 👹 魔王。
  - 每列：`tier`（舊的三段 0 / 1 / 2 = `this.aiDiff`：挑目標、搶道具、靠邊不亂衝這些「行為」還是看它）、`i` + `f`（`bbqAiV([簡單,一般,困難])` 取哪裡；**`bbqAiV` 現在只有一個參數**，看 `BBQ_AI.cur`）、`push`（推力倍數 0.8 / 1 / 1.2 / 1.35 / 1.6）、`cd`（出手冷卻倍數 1.5 / 1 / 1 / 0.85 / 0.65）、`cA` + 0~`cB`（衝撞冷卻秒數）、`rng`（離多近就衝）、`mv`（追人加速度 0.85 / 1 / 1 / 1 / 1.15）。
  - **「一般」跟以前一模一樣**（同種子 hash 不變，lv2 一般 / lv1 簡單都驗過）；「簡單」= 以前的簡單；「困難」比以前的困難強（推力 1.2 → 1.35、出手快 15%）。
  - `bbqAiLvOf(d)`：有 `aiLv` 用 `aiLv`；只有舊的 `aiDiff` 0 / 1 / 2 → 1 / 2 / 3；都沒有 → 2。賽前設定「AI 強度」一排 5 顆（記在 `localStorage bbq_ailv`，連線只有房主記）；連線 `_sendSetup` / `_applySetup` / `_lastSetup` / `_launchFromTeamData` 都帶 `aiLv`。
  - 模擬（`sim_human.js`，VARS 帶 `"aiLv":N`；每級 90 局 = 5 隻角色 × 6 局 × 三種人，對 4 隻 AI）：

    | 級 | 玩家分 | 最高的 AI | 玩家贏 | 新手 / 普通 / 高手 贏 | 玩家出局 | 每隻 AI 擊落 |
    |---|---|---|---|---|---|---|
    | 🐣 新手 | 42.6 | 12.5 | 97% | 97 / 93 / 100 | 1.1 | 0.6 |
    | 🌱 簡單 | 37.8 | 19.3 | 81% | 60 / 90 / 93 | 1.5 | 1.1 |
    | 🔥 一般 | 29.8 | 25.9 | 56% | 30 / 57 / 80 | 1.8 | 1.5 |
    | 💀 困難 | 26.0 | 27.7 | 43% | 17 / 53 / 60 | 2.2 | 1.8 |
    | 👹 魔王 | 22.0 | 32.7 | 23% | 3 / 27 / 40 | 2.6 | 2.3 |

    弱點：「普通」那種人一般 → 困難只差 57 → 53%（在誤差內）。要再拉開就調 `BBQ_AI.lv[3]`。
- **練習場（只有電腦；首頁「🎯 練習場」`.ld-prac.pc-only` → `Lobby.showPractice()`）**：開一局 `GameScene`，資料多 `practice:true`（連線時無效）。
  - 規則（`this.practice`）：不計時（計時器那格寫「🎯 練習場」）、命不會少（`_prTick` 每步把大家的命補滿 → 不會變鬼魂、不會結束）、**大絕放完約 1.2 秒自己補滿**、S 冷卻最多 1 秒（可改回正常）、復活變快（`bbqPrDrop(true)`：`BBQ_DROP.wait` 0.5 / `hold` 0.8，離開或開一般的局會還原）、木樁回場只有 0.4 秒無敵、沒有說明卡 / 排行榜、AI 不集大絕。場地效果全關，只留 `heatXfer` / `heatKnock` / `clash` / `respawn` / `ultOrb` / `ultStart`（所以沒有火、道具、事件；醬油 / 胡椒 / 鋁箔在這裡試不到）。
  - 設定 `BBQ_PR={ck,mode,heat,cd,lv,n}`（全域，不存檔）：`mode` 0 不動 / 1 會走不出手 / 2 會還手（敵人迴圈的 `_prD`；0 和 1 是把 `chargeTimer` / `pushTimer` 一直壓在 1.5、0 再多一個剎車，**沒有提早 return** → 被撞飛、掉下去、復活都走原本的流程）、`heat` 木樁熟度固定值（-1 = 自然）、`cd` 1 = S 冷卻 ≤1 秒、`lv` 還手時的強度（馬上生效）、`n` 木樁數量 1 / 3 / 5。
  - 面板 `#pr`（在 `#lobby-overlay` 外面，右邊 230px 木牌，z-index 9000；`.on` 顯示、`.min` 收成一顆 🎯）：10 隻角色頭像（點了馬上換，`scene.restart(Lobby._prData())`）、這隻的 S / D 說明、木樁 / 熟度 / 數量 / 冷卻、「↺ 重來 R」「✕ 離開 Esc」。`onmousedown="event.preventDefault()"` → 點面板不會搶走鍵盤。視窗太窄（面板會蓋到烤盤）第一次自動收起。`Lobby._prSet(k,v)` / `_prRender` / `_prShow(on)` / `_prMin` / `exitPractice()`（回首頁、關掉遊戲）。每次 `GameScene.create` 都會呼叫 `_prShow(this.practice)`（一般的局一定藏起來）。
  - Esc = 離開（`_step` 裡先看 `this.practice`）；R = 重來（沿用同一份資料）。
- 測試 `p14test.js`（5 級、首頁按鈕、不計時、大絕補滿、S 冷卻、命不會少、木樁三種、熟度固定、換角色 / 數量 / 強度、R、Esc、之後一般的局不受影響；`SHOT=1` 拍圖）。**敵人自己不會檢查有沒有掉出去**（`checkEnemyFall` 只在被撞飛的補間結束時呼叫）→ 測試要讓敵人掉下去得用 `_skillHit` 撞，不能直接改座標。`p13test.js` 的 BBQ_AI 那項改成看新的表。補丁 `fb/p14a.py`（5 級）→ `fb/p14b.py`（練習場，**要在 p14a 之後**），備份 `fb/index_before_p14.html`。
- 還沒做 / 還沒測：手機沒有練習場（按鈕、面板都是 `pc-only`）；加了 `?tune=1` 時調數值的標籤會跟面板疊在一起；練習場裡遠端玩家的通用大絕、道具類的招試不到；5 級對真人的手感只有模擬、沒人試過；連線時加入的人看到的 5 顆按鈕只讀過程式。

## 隊伍制看得出分隊（2026-12-04，試玩「分隊模式沒有分開來，我看不清楚」）
- **以前的問題**：① 結算是一條不分隊的名次表，大標題是「第 N 名」，看不出誰跟誰一隊、兩隊各幾分。② 「🟦 藍隊勝利！」其實是「你還活著 → 你那隊贏」，不是看總分。③ 加入的人收到的 `game_over` 沒有隊伍。④ **連線隊伍制的 AI 根本沒有隊伍**（賽前設定寫「待分配的人開始後隨機分隊」但 `_startGame` 沒做；單人是切到隊伍制時自動分，所以沒事）→ AI 是 `'none'`（沒有隊色圈、結算分不出隊）。⑤ 比賽中右上排行也不分隊。
- **現在**：
  - `_teamRes(board)`：每一列都有 `tm`（blue / red）而且兩隊都有人 → `{sum,n,wt,msg}`（`wt` = 總分高的隊，平手 null）；不然回 null → 一律走原本的個人版面。**贏的隊 = 兩隊總分比大小**（跟 `_tallyAdd` 一樣）；`endGame` 的大字也改用它。
  - 結算（`_showResult`，`TR=_teamRes(board)`）：面板 900×600（個人制還是 640×570）；大標題「🟦 藍隊獲勝！/ 🟥 紅隊獲勝！/ 🤝 兩隊平手！」，副標題「你在🟦 藍隊　🎉 你們贏了！　・　個人第 N 名（共 M 人）」；**左藍右紅兩欄**（淡色底 + 標題列：隊名、幾人、贏的那隊金色「🏆 獲勝」、「總分 X 分」），全隊都列出來（一欄人多會自己縮行距 / 字，6 對 2 試過），自己那列黃底。每一列共用 `_row(r,i,L)`（`L` = 位置 / 寬 / 字大小；個人制傳以前的數字 → 畫面跟以前一樣，`reschart.js` 輸出沒變）。`this._resTeams={wt,sum,blue:[名字],red:[名字]}`（個人制 null）、`_resChart` 每列多 `tm`，給測試看。
  - `game_over` 每列多 `tm` → 加入的人的結算也分兩欄（`server.js` 沒動，原樣轉送）。
  - 比賽中右上排行：隊伍制先藍後紅、隊內照分數，每列開頭 🟦 / 🟥（取代「1.」），標題「🟦 藍總分 ： 紅總分 🟥」。房主 / 單人在 `_drawScoreboard`；加入的人靠快照每個人的 `tm`（1 藍 / 2 紅，**只有隊伍制才帶**）。
  - `_startGame`（TeamScene）：隊伍制開始時，還沒分隊的人洗牌後一個一個丟進人少的那隊（一樣多就隨機）；`_launchFromTeamData` 把 `teamsData` 的隊伍寫回 `participants`（加入的人那邊才對得上）。
- 個人制、單人同種子 hash 都沒變（3 局驗過）。
- 測試：`p15test.js`（單視窗：3 對 3、藍贏 / 紅贏 / 平手、`_teamRes` 邊界、8 人、6 對 2、個人制不變、沒有 `tm` 的舊資料走舊版面；`SHOT=1` 拍圖）、`mpteam15.js`（兩個視窗 `SPORT=3111`：AI 有隊伍、兩邊比賽中排行一樣、兩邊結算的贏家 / 總分 / 成員一樣、副標題各寫自己的隊）。補丁 `fb/p15.py`，備份 `fb/index_before_p15.html`。
- **手機放大模式的 DOM 排行榜 `#tc-sb`（`sbUpd`）**：遊戲裡的標題是「🟦 … 🟥」（= 隊伍制）→ 第一行多一行白字的兩隊總分；超過 4 人時每隊只列前 2 名（自己不在裡面就換掉自己那隊的最後一個），個人制照舊（前 4 + 自己）。iPhone 13 橫著的結算：整張畫面縮成 0.5 倍，兩欄 8 個人名字約 8.6px（個人制本來也是約 9px，屬於「Phaser 畫面裡的字在手機上偏小」那個老問題，沒有另外放大）。測試 `p15mob.js`（`SHOT=1` 拍圖），補丁 `fb/p15b.py`，備份 `fb/index_before_p15b.html`。
- **隊伍制「再來一局」測過**（`mpteam15.js` 後半）：真人的隊伍不變、AI 還是有隊、兩邊第 2 局的排行 / 結算一樣、戰績局數 2。
- 還沒做 / 還沒測：一條命的隊伍制、比 6 對 2 更懸殊的分隊、真機上的樣子、真人實際玩的感覺。場上角色的隊色（染色 + 腳下隊色圈 + [藍] / [紅] 標籤，`teamRingLayer`）這次沒動。

## 遊戲啟動 / 關閉邏輯
- `gameInstance` 是全域變數，管理單一 Phaser 實例
- `createGame()` 在建新實例之前會先 destroy 舊的
- ESC 離開遊戲時呼叫 `gameInstance.destroy(true)` + `gameInstance = null`
- 再次「單人遊玩」時，`showSingle()` 偵測到 `gameInstance === null` 才重建
- BootScene 支援 `window._PENDING_GAME_START`，供多人模式 destroy/recreate 後直接跳 TeamScene

## 連線模式（房主當裁判）
- 房主跑完整遊戲；其他人只送按鍵（`input`），房主每秒送 15 次快照（`snap`，可丟棄）；結算走 `game_over` → `game_end`（一定送到）。
- GameScene 的 `netRole`：`'host'` / `'client'` / `null`（單人）。遠端真人在房主那邊是 `enemies` 裡 `remote:true` 的角色，由 `_remoteControl()` 操控。
- 客戶端 `_clientUpdate()` 只畫畫面，自己的角色本地先動再對齊房主位置。
- 本機測試：`node server.js` 後開 `index.html?server=http://localhost:3000`。
- **連線品質（2026-11 試玩「好卡、我角色很難動」）**：
  - GameScene 改成固定步長：`update()` 累積時間、每 1/60 秒跑一次 `_step()`（最多補 4 步）。以前邏輯是「每幀」（`e.x+=e.vx`），房主電腦慢（24fps）時遠端玩家只剩一半速度、客戶端一直被拉回去；144Hz 螢幕的 AI 也會變快。
  - 房主分頁被切走 / 最小化時 requestAnimationFrame 會停 → 整局凍住。`_netKeepAlive()` 用 Worker 計時器（33ms）代跑 `sys.step`（250ms 內有真的畫面就不代跑，避免跑兩次）。
  - 客戶端輸入帶序號 `q`；房主快照回傳 `q`（最後收到的輸入）+ `qa`（收到後過了幾秒），客戶端用歷史位置比對再平滑修正（誤差 >110 才瞬移）。以前直接往「舊的」房主位置拉 → 一直被拉回。
  - 穩定玩家 id：`window.MP.myId` 只在第一次連線設定，送 `pid` 給伺服器；伺服器轉送 input 用 pid（以前重連後 socket.id 換掉，房主就不理你的按鍵）。房主比賽中斷線等 10 秒（`room._hostLeftT`）才換房主。
  - `_netStatus()`：斷線或 1.5 秒沒收到快照就顯示警告。連線模式開場有按鍵說明橫幅（`_banner(...,true)` 第 3 參數 = 只在本機顯示，不廣播）。
  - 測試：`lagtest.js`（LAG=毫秒，`mklag.py` 產生延遲伺服器 `lagserver.js`）、`nettest2.js`（重連 + 房主分頁隱藏）、`nettest3.js`（Phaser loop 睡著）。
  - 建議 Render 服務開在 Singapore 區（台灣延遲比 Oregon 低很多；區域不能改，要新建服務再改 `SERVER_URL`）。
- **斷線重連**：socket.io 每次重連都會再觸發 `connect`。`Lobby._connectSocket` 只在第一次連上時執行動作，之後重連走 `_rejoin()` → 伺服器 `rejoin_room` 回到同一個房號（房間不見了就用同一個房號重建，房主保留設定）。房間沒人時保留 3 分鐘（`room._delT`）才刪。以前每次重連都重新「建立房間」→ 房號一直變、朋友找不到房間。測試：`rejointest.js`（會自己開關本機伺服器）。
- Render 每次 push 都會重開伺服器（記憶體裡的房間全清）：建議在 Render 設 Build Filters 只看 `server.js` / `package.json`。
- 已同步：命數、鬼魂（遠端玩家變鬼魂也能丟炸彈）、炸彈、胡椒光環、醬油黏住、復活光柱、結算算式。
- **遠端玩家的 S 技能（2026-11）**：10 隻都能放，數值照單人版。客戶端按 S → input `skill` → 房主 `e._skAt`（350ms 內有效）→ `_remoteControl` 呼叫 `_remoteSkill(e,i)`；擊退走 `_rHit(att,t,nx,ny,F,dur,ha,pw)`（打得到房主，擊落算放技能的人：`_lastHitBy` / `_pHitBy`），目標 `_rTargets`。冷卻 `e._skReady`（`this.time.now` 毫秒）、全域 `BBQ_SKILL_CD` / `BBQ_SKILL_NAME`。持續效果 `_armorUntil`（熟度累積減半）/ `_glideUntil`（不怕火）/ `_spinUntil` / `_lockUntil`（蝦滑行中不能操作）/ `_pepSlowUntil`（被辣氣嗆到慢一半）。遠端豆腐 = 4 秒鋁箔反彈；遠端豬的油漬只滑房主和 AI。
  - 事件（跟著快照的 `ev`）：`k:'sk'`（有人放技能 → 客戶端 `_netSkillEv` → `_skillFx` 特效 + 技能名；自己的瞬移直接加位移、蝦滑行期間 `_skFollow` 完全跟房主）、`k:'h'`（`_hitFeel` / `_skillHit` 每次打中 → 客戶端 `_netHit`：衝擊星、閃白、重擊音，打到自己或在 95px 內才震）。`_animId(anim)` 把 anim 對回玩家 id。伺服器轉送快照是 volatile，事件偶爾會掉（只是特效）。
  - 快照新欄位：`ab`（技能光環 1 護甲 / 2 滑翔 / 3 護盾 / 4 旋轉，`_skAura` 畫）、遠端玩家才有的 `sc`（S 冷卻秒數 → 客戶端 `abilityCD`）、`mv`（1 = 被定住 / 滑行中，客戶端本地不動；2 = 慢一半）。以前被定住時客戶端本地照走 → 一直被拉回。
  - 客戶端自己：出局有音效 + 震、分數一次跳 ≥3 有「擊落得分」提示、按 A 衝刺有音效。
  - **遠端玩家不吃 AI 的轉向力**：敵人更新裡「躲火 / 躲縮圈 / 被能量球吸」會加在 `e.vx`，以前遠端真人也被套用（能量球出現就被拉約 30px/秒、縮圈後靠邊被往中間推約 75px/秒）；現在進 `_remoteControl` 前還原成 `_v0x/_v0y`。
  - 測試 `mpskill.js`（在房主那邊換 `e.ck` 把 10 隻都試一遍）。
- **邀請連結 / 再來一局 / 累計戰績（2026-11，只改客戶端，`server.js` 沒動）**：
  - 邀請連結：等待室「🔗 複製邀請連結」（`Lobby.copyInvite` / `_inviteUrl` = 網址 + `?room=房號`）。開啟時 `Lobby._initInvite()`：有 `?room=` → 直接到加入畫面、房號填好；記得暱稱（`localStorage bbq_nick`）就自動進房。暱稱 / 房號輸入框按 Enter 送出（擋掉中文輸入法選字的 Enter：`isComposing` / keyCode 229）。那一局正在打（伺服器回「遊戲已開始」）→ 每 1.2 秒自動重試（`_joinWaitT`），打完自動進房。
  - 再來一局：連線結算畫面「▶ 再來一局（Enter）」只有房主能按（結算出來 2 秒後才亮；其他人看到灰色「⏳ 等房主開下一局」），`Lobby.rematch()` → `start_game` → 每個人 `_launchGame(rematch)`。房主的賽前設定沿用上一局（`window.MP._lastSetup`），1.3 秒後自動開打（用 `setTimeout` 真實時間；點一下畫面取消自動開始）。真機約 1.8 秒回到場上。
  - `_launchGame` **一律重建 Phaser**（先 stop 所有 scene 再 `createGame()`）：以前客戶端還停在結算畫面時房主開局 → Team 疊在舊的 Game 上。
  - `Lobby._connectSocket` 裡的 `s.onAny(...)` 是「不管在哪個畫面都要收」的事件（各場景會 `off('game_event')`，一般監聽會被清掉）：`team_confirmed` 先記在 `window.MP._teamOK`（客戶端畫面比較慢才開好 TeamScene 也進得去）、`tally`、`game_end` 帶的 `tally`。
  - 累計戰績 `window.MP.tally={n:局數,p:{pid:{w:贏,g:打}}}`：房主在 `_netSendEnd` 呼叫 `_tallyAdd(board)`（房主按 ESC 中斷的不算），跟 `game_over` 一起送。個人制 = 分數最高的真人 +1（平手都算、AI 第一就沒人拿）；隊伍制 = 總分高的那隊的真人。`_finalScores` 每列多 `hu`（真人）、`tm`（隊伍）。結算左上「第 N 局」、名字旁 🏆×N；等待室座位卡 🏆×N、人數旁「已打 N 局」；有新的人進房，房主用 `game_event {type:'tally'}` 補傳。開房 / 進房時歸零。
  - 測試：`rematchtest.js`（邀請連結、三個人連打三局、比賽中加入）、`rematch2.js`（隊伍制戰績、取消自動開始、客戶端慢、客戶端停在結算 / 回等待室）。swiftshader 很慢時 Phaser 剛開好的前 120 幀會把每幀時間壓在 16ms → `time.delayedCall` 會比真實時間慢很多（測試別用它算時間）。
- 尚未支援（第二階段）：遠端玩家的**角色專屬大絕**（按 D 還是通用的 170 範圍爆炸）、斷線由 AI 接手；「一條命」模式房主出局整局就結束。

## 語法檢查
- `index.html` 有好幾個 `<script>` 區塊，改完要**每一塊**都檢查（只查最大那塊會漏掉遊戲邏輯）。

## 美術素材
- 角色/道具/廚師圖已預先去背成透明 PNG 再嵌入 `IMG`（300px / 道具 80px）。**不要再加執行期「去白」**：它會把角色身上的白色（豆腐、眼睛反光）一起挖空。
- 新圖流程：`python tools/cutout.py assets/原圖.png 輸出.png 300` → base64 換進 `IMG`。只去「跟邊框連通的白底」，角色內部白色保留。
- 只有正面圖，所以移動不換貼圖；所有動作都是程式算的，在 `GameScene._animChar(sp,st,x,y,dt,o)`（玩家 / AI / 鬼魂 / 客戶端角色共用，**只改畫面、不改模擬**）。
  - **角色動態 v2（2026-11，試玩「動作不自然、沒立體感」）**：支點在**腳底**（壓扁、前傾時腳不滑；`L=高度×0.40`）；四種姿勢 —— 待機（呼吸）、走路（搖擺步：一步一跳 + 左右晃 `rock`）、**衝撞**（`o.dash:{prog,dx,dy}`：起跑壓扁 → 前傾約 25° 撲出去 + 前面白色弧形「推」+ 速度線，畫在 `_poseLayer` depth 10.4；撲空會踉蹌、撞到人 `_charBump` 往後彈）、**被撞飛**（`_charKnock`：離地拋物線 + 往後仰，重擊 ≥1.45 翻一圈，落地壓扁 + 灰塵 `_animPuff`；`kT` 用 dt 倒數所以頓幀時會停住）。轉身最窄 0.6（以前 0.12 像紙片翻面）。前傾是彈簧（`lean`/`vlean`）。`st.hop` 單位是像素。
  - 立體感：`_litTint`（上亮下暗的四角染色，熟度色也走這裡）、腳下兩層陰影（離地會縮小）、**依 y 排深度**（9.05–9.95，下面的蓋住上面的；自己 `o.top` 多一點點）、近大遠小 ±3.5%（`st.psp`）。
  - 每次打中（`_hitFeel` 帶 `anim`）被打的人都進被撞飛姿勢；`_bodyBump`（輕碰）不會。連線：快照 `d:[dx*10,dy*10]`（正在衝撞的人）→ 客戶端也看得到別人的衝撞姿勢；`_netHit` 幫附近正在衝的人補回彈。
  - 測試 `animtest.js`（姿勢數值 + 回到原狀）、`animstrip.js` + `mkstrip.py`（MODE=dash/knock/walk/ai，手動一步一步跑、拼成一排逐格圖）、`mpanim_3111.js`。
  - 還沒做（要花錢生圖）：每隻角色真正的「推」/「被打」關鍵姿勢圖。
- 打擊感集中在 `_hitFeel()`：頓幀（`_hitStop` + `tweens.timeScale=0`）、閃白、擠壓、衝擊星、重擊音。

---

## Phaser 除錯速查

### 症狀 → 原因 → 修法

| 症狀 | 最可能原因 | 快速確認 | 修法 |
|------|-----------|---------|------|
| 畫面全凍（動畫+音樂都停） | `update()` 裡有未被 catch 的 exception → rAF loop 停止 | F12 看有無紅字 Uncaught Error | 在 `update()` 邏輯主體包 `try{...}catch(e){console.error('[tag]',e)}` |
| 移動滑鼠就噴錯 | tween callback 對已銷毀的 Graphics 呼叫 `.clear()` 等 | F12 看 `null (reading 'xxx')` in phaser.min.js | tween onUpdate: `if(!gfx.scene) return;` |
| 第二場異常（第一場正常） | Phaser scene 狀態殘留 | 看 Console 有無 `[game update crash]` | `gameInstance.destroy(true)` 後重建（已實作） |
| `ReferenceError: xxx is not defined` | 事件 handler 裡用了 closure 外的變數 | F12 直接指向行號 | 改用 closure 內已有的變數 |

### Phaser 物件安全使用原則

```javascript
// ❌ 危險：destroy 後的物件 JS 引用仍為 truthy
if (this.layer) this.layer.clear();

// ✅ 安全：destroy 後 .scene 會變成 null
if (this.layer && this.layer.scene) this.layer.clear();

// ✅ Tween callback 必加
this.tweens.add({
  onUpdate: () => { if (!gfx.scene) return; gfx.clear(); ... },
  onComplete: () => { if (gfx.scene) gfx.destroy(); }
});
```

### Phaser 物件生命週期
1. `create()` 建立物件 → 加入 scene display list
2. scene 切換時 Phaser 自動 destroy display list 內所有物件
3. destroy 後：JS reference 仍存在（truthy），但 `obj.scene === null`
4. `if(obj)` 仍通過 → 必須用 `if(obj && obj.scene)`

### 決策樹：修補 vs. 重建

```
Bug 只在特定 scene 順序出現？
  ├─ 是 → 先加 try/catch + console.error 看真正錯誤
  │         修 1-2 輪後還沒解決？
  │           └─ 是 → 考慮 destroy(true) + recreate（終極解法）
  └─ 否 → 找純邏輯 bug，看 F12 Console 行號
```

---

## 除錯時給 Claude 看的資訊

請把 **F12 → Console** 截圖，特別注意：
1. 紅色 `✕ Uncaught Error` 訊息全文
2. 錯誤右邊的檔案名稱 + 行號（`index.html:834`）
3. 錯誤出現的時機（載入？按 ESC？點按鈕？）
4. 「A 情況正常，B 情況出問題，兩者差別是 XXX」

這樣可以省掉至少一半的來回時間。
