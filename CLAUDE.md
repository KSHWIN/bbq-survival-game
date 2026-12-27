# 烤肉遊戲 — Claude 工作指引

> **這份只放每次都要知道的事。** 每個功能為什麼這樣做、量到的數字、快照欄位、測試檔 / 補丁檔的細節都在 **`docs/dev-history.md`**（很長，**不要整份讀**：先看最下面的「詳細紀錄索引」，用 Grep 找章節標題或關鍵字，只讀那一節）。
> **改某個功能之前，先去那份檔案讀它的那一節**（裡面有踩過的坑和「還沒測」的清單）。
> 寫紀錄的規則：新的詳細紀錄加在 `docs/dev-history.md` 的「## 遊戲啟動 / 關閉邏輯」前面；這份 `CLAUDE.md` 只在「規則 / 參數 / 待辦」有變時改 1–3 行，不要再把長篇紀錄寫回來。

## 專案架構
- 單一 HTML 檔 `index.html`（很大、CRLF 換行；好幾個 `<script>` 區塊：圖片資料、遊戲本體、大廳 Lobby、`BBQVol` / `BBQMusic`、最後一塊是手機觸控層 + 調數值面板）。
- 引擎 Phaser 3.60（WebGL）；畫面 W=960 / H≈680，烤盤範圍全域 `G={x,y,w,h}`。Scene：BootScene → SelectScene → TeamScene（賽前設定）→ GameScene。
- 大廳是 HTML + CSS：`#lobby-overlay`（z-index 9999，蓋在 Phaser 畫布上），物件 `Lobby`。首頁 / 等待室 / 選角 / 賽前設定都是「美式後院 BBQ」v3 風格（木板、粗咖啡邊、Huninn + Bungee 字型）。
- 連線伺服器 `server.js`（socket.io，Render Singapore `https://bbq-sg.onrender.com`，免費方案會休眠；push 到 master 會重新部署）。**`server.js` 盡量不要動。**
- 發布：GitHub Pages `https://kshwin.github.io/bbq-survival-game/`，push 到 master 約 1 分鐘生效。
- 使用者要的感覺：三五好友、很快的一場、歡樂、有點刺激。電腦鍵盤為主，同一個網址也能用手機玩。**不喜歡畫面太紅、太雜。**

## 工作流程
- 改完、測過就 commit + push 到 master（不用再問）。只提交相關檔案；**不要提交** `assets/* - 複製.png`、`assets/generated/`、`docs/superpowers/` 草稿、`.superpowers/`、`.m4a`。
- 修改方式：Python 腳本把整個檔案讀成字串（`newline=''`）、`\r\n`→`\n`，做「必須剛好出現一次」的取代（`assert s.count(a)==1`），再寫回 CRLF。補丁腳本用 Write 工具寫到 `bbqtools/fb/`（不要用 bash heredoc 塞一堆中文）；改之前留備份 `fb/index_before_pN.html`。
- 測試工具在 `C:\Users\User\AppData\Local\Temp\bbqtools\`（暫存資料夾，可能被清掉）。執行：`PW_PATH="C:/Users/User/AppData/Roaming/npm/node_modules/playwright" node xxx.js "D:/烤肉遊戲/index.html" <輸出資料夾>`。常用：`checkall.py`（每個 script 區塊語法檢查 → `ALL_BLOCKS_OK`）、`loadcheck.js`、`pNNtest.js`（每次改動的單視窗測試）、`mp*.js`（兩個視窗）、`sim_seed.js` / `sim_human.js`（快轉模擬）。每個測試在測什麼 → 去 `docs/dev-history.md` 找檔名。
- **語法檢查**：`index.html` 有好幾個 `<script>` 區塊，改完要**每一塊**都檢查。
- 連線測試的本機伺服器要在 `C:\Users\User\AppData\Local\Temp\bbqsrv\` 跑（那裡才有 node_modules；先把 `server.js` 複製過去），網址加 `?server=http://localhost:PORT`。
  - **port 3000 常被別的專案佔用（Remotion studio）→ 不是 `server.js` 就不要關**，一律用 `PORT=3111 node server.js`（測試用 `SPORT=3111` / `PORT=3111`）。
  - 關測試伺服器：`netstat -ano | grep ":3111 " | grep LISTENING` 找 PID，只關那一個。**絕對不要 `taskkill /IM node.exe`（會把 Claude Code 自己也關掉）。**
- Playwright：`headless: true` + `--use-gl=swiftshader`；量時間的測試要用 GPU headless（`--use-angle=d3d11 --enable-gpu --ignore-gpu-blocklist`），而且一次只跑一個（平行跑會因為太慢而失敗）。模擬器可以平行跑。
- 「只是整理程式」或「只改某個模式」的改動：用固定種子驗證沒改到別的 —— `SEED=1000 STRATS=smart VARS='[{"ck":"pork"}]' node sim_seed.js <html> <out.json> <局數>`，改前改後 `results[].hash` 要一樣。
- 省 token：少截圖（只截局部）、測試只印結果。回報：先講做了什麼 / 發現什麼，再講測了什麼、沒測什麼。
- 要用付費生圖（`draw` 技能）之前，先告訴使用者幾張、多少錢；預設用免費 / 便宜的做法。
- 問使用者問題：在訊息裡列編號選項（使用者常用手機看）。

## 一定要遵守的規則（踩過的坑）
- **電腦版畫面和操作不能因為別的功能跑掉**：手機 CSS 一律以 `html.bbq-touch` 開頭；只給手機 / 電腦看的元素用 `.tc-only` / `.pc-only`；提示文字裡的「按 A / Enter / 滑鼠指到」走 `bbqTK(電腦字, 手機字)`。iOS：不要用 `vh` / `inset`，輸入框字 ≥16px。
- 新玩法開關（`BBQ_LAB`：賽前設定「🧪 新玩法」勾選存 `lab_*`，或網址 `?lab=phys,ledge,grudge,rounds,clean,combo,clash,push,mapev,bounty`；每局開始 `bbqLabSync` 同步，預設全關）、調數值面板（`?tune=1`）、固定種子（`?seed=N`）、模擬爛網路（`?lag=&jit=&loss=`）、3D 試看（`?c3d=1`）、角色大小（`?sz=0.8`）、練習場：沒加參數 / 沒進去時要完全沒作用。
- **音效最後一站一律接 `BBQVol.out(ac)`**，不要直接接 `ac.destination`。
- **只是畫面的動畫（跑在真實時間上）不要抽 `Math.random`**（會讓固定種子的局不再一樣）；用自己的小亂數或用座標算。遊戲邏輯的亂數全部走 `Math.random`（`bbqSeed` 會換掉它）。
- 半透明「蓋住圈外」不要用超粗線 `strokeCircle`（線段重疊會變全黑）；用漸層圖 + 不重疊的長方形。
- 美術：角色 / 道具圖是預先去背的透明 PNG 嵌在 `IMG`。**不要加執行期「去白」**（會把豆腐、眼睛反光挖空）。新圖：`python tools/cutout.py assets/原圖.png 輸出.png 300` → base64 換進 `IMG`。
- Phaser 物件：destroy 之後 JS 參照還是 truthy → 一律 `if(obj && obj.scene)`；tween 的 callback 開頭 `if(!gfx.scene) return;`。
- 玩家加熱一律走 `_hAdd(來源,量,上限,quiet)`；擊退走 `_skillHit` / `_rHit`；震動走 `_addTrauma()`；打擊感集中在 `_hitFeel()`。
- 復活流程的判斷只用 `bbqDropAir(t)` / `bbqDropHid(t)` / `bbqDropHold(t)` / `bbqDropLift(t,y)`，不要寫 `_dropT>BBQ_DROP.fall` 這種比較。
- 判斷 AI 的 id 用 `/^a\d+$/`（真人 pid 可能剛好 a 開頭）。
- 隊伍制的判斷：`_tmAi(e)`（有隊伍的 AI）、`_tmMate(a,b)`（是不是隊友；null / 'P' / 'player' = 房主玩家）。
- `BBQ_T` 的項目數固定 25（`tunetest.js` 會數）→ 新的可調數字放別的表（`BBQ_SK` / `BBQ_GHOST`…），不要加進 `BBQ_T`。
- 秋刀魚維持原本強度（使用者指定）。計分數字（+0.5 / +3 / +2…）跟很多說明文字、結算算式綁在一起，改之前先 Grep。
- 測試腳本：`page.evaluate` 裡的全域變數不要叫 `H` / `W` / `G`；同一個 `Game` scene 物件會重複使用（包過的函式、玩家狀態會帶到下一個情境，要自己清）；剛開局 `time.now` 很小（`_pHitT=0` 會被當成剛撞過，用 `-1e9`）；敵人只有被撞飛的補間結束時才檢查掉落（要讓敵人掉下去用 `_skillHit` 撞，不能直接改座標）；swiftshader 很慢時不要用 `time.delayedCall` 算時間。
- WebRTC 直連（會讓玩家互相看到 IP）提過但使用者還沒答應 → 不要做。

## 目前的遊戲規則（摘要）
- **預設：三條命計分賽**（`fx.respawn`）。一局 60 秒或只剩一人（隊伍制：只剩一隊）結束，**比分數**。
- 計分：往外撞中 +0.5（`_outHit`；3 秒內連撞同一人不算）、擊落 +3、擊落 🎯（對方熟度 ≥70%）+2、⚔ 復仇 +2、擊落 👑 +2、🍶 醬油助攻 +1、活到最後 +3（不加倍）、鬼魂炸中 +0.5 / 炸下去 +1。最後 10 秒全部 ×2（`_ptMul`）。擊落另給：熟度 -30%、大絕 +1（大絕期間不回）。
- 熟度 100% = 烤熟出局。主要來源：火焰圈 +26%/秒、被撞 +10%（撞的人 -5%）、站著不動 1.5 秒開始焦、待著 +0.7%/秒、滾燙醬油 +8%/秒、外圈剝落邊緣 +10%/秒。越熟被撞飛越遠。
- 出局 → 落點光柱 1.4 秒 → 掉下來 0.85 秒 → 站穩 3 秒（不能動、碰不到）→ 出發後 3 秒無敵（撞到人就結束）。回來的熟度 = `min(30, 出局時的熟度)`。命用完 → 鬼魂：沿外圈走、按住 A 蓄力丟炭火彈，炸中 3 次或炸下一個人 → 復活一次。
- 操作：方向鍵走、A 衝撞（撲空有 0.7 秒破綻）、S 技能（每隻不同）、D 大絕（能量球集 3 格）、1–4 表情、`-` / `+` 音量、R 重開、Esc 離開、H 說明。
- 推力 = 140 × 重量（重量只影響把別人推多遠）；設計方向：**推得遠的慢、推不遠的快**。
- 道具：冰塊、鋁箔（反彈；穿著時自己推力 ×0.6）、大蒜、滾燙醬油、胡椒粉。隨機事件由「導演」一次只放一個（`_dirTick`）。
- 地圖專屬機制：lv1 外圈剝落、lv2 中心燒穿、lv3 野風、lv4 兩個夾擊。熱源模式：火焰圈（預設）/ 中心熱區 / 人多變熱。
- AI 強度 5 級（🐣 新手 / 🌱 簡單 / 🔥 一般 / 💀 困難 / 👹 魔王）。練習場（只有電腦，首頁「🎯 練習場」）：不計時、命不會少、大絕自動補滿。
- 隊伍制：比兩隊總分；AI 只打對手隊；**隊友撞得到、會飛、會掉下去，但撞的人沒有分數、不傳熱、沒有擊落獎勵**（技能 / 大絕 / 醬油灘還是會影響隊友）。結算左藍右紅兩欄。
- 結算：每人一條「分數來源」堆疊橫條圖 + 搞笑獎項（`BBQ_AWARDS`）+ 冤家 / 剋星。

## 全域參數表（要改數值就改這裡）
| 表 | 內容 |
|---|---|
| `BBQ_T` / `BBQ_T_DEF` | 手感 25 項（`hitR` 48、`aim` 20、`push` 140、`aiPush` 95、`dash` 115、`dashCD` 1.2、`fire` 26、`xfer` 10、`lives` 3、`inv` 3、`x2T` 10…）。**正式數值改 `BBQ_T_DEF`** |
| `CHARS`、`BBQ_SKILL_CD` / `BBQ_SKILL_NAME` | 10 隻角色的速度 / 重量 / 易熟、S 冷卻 |
| `BBQ_SK` | 技能數字（`mushTp` 190、`tofuR` 95、`tofuF` 90、`tofuEnd` 85、`baconR` 115、`baconF` 130、`baconH` 8、`sauryW` 46） |
| `BBQ_GHOST` | 鬼魂（`cd` 3.5、`aiCd` 4.5、`need` 3、`r` 80） |
| `BBQ_UL` | 大絕數字（彈跳香菇 `mush*`、辣椒傳染 `pep*`、牛小排掀桌 `beef*`、蝦子召喚海浪 `shrimp*`、雞翅轟炸機 `wing*`、培根大翻滾 `roll*`、豆腐一圈放水 `tofuW*` / `tofuSR` / `tofuSpd`、五花肉油滴 `porkD0/1`；42 項） |
| `BBQ_DROP` | 復活（`wait` 1.4、`fall` 0.85、`hold` 3） |
| `BBQ_AI.lv[0–4]` → `BBQ_AI.cur` | AI 5 級（`tier` / `push` / `cd` / `rng` / `mv`…）；取值 `bbqAiV([簡單,一般,困難])` |
| `BBQ_PR` | 練習場設定（不存檔） |
| `FX_PRESETS`、`LEVELS[i]` | 場地效果組合、每張地圖（`mech` / `core` / `wind` / `shrinkMax`） |
| `BBQ_EMOTES`、`BBQ_AWARDS` | 表情、結算獎項 |
| `BBQVol`、`BBQMusic` | 音量（`localStorage bbq_vol`）、背景音樂（WebAudio 即時合成） |

## 重要函式（用 Grep 找）
- 三條命 / 鬼魂：`_respawnPlayer`、`_becomeGhostPlayer`、`_ghostPlayerTick`、`_ghostEnemyTick`、`_onEnemyOut`、`_checkLivesEnd`、`_throwBomb` / `_bombBoom`、`_ghRev`、`_dropStep` / `_dropLand` / `_dropGo`
- 計分：`_addScore(who,n,x,y,ko,vh,raw,vic)`（who=null 是玩家；`vic` 是隊友 → 回 0）、`_xferHeat(from,to)`、`_ptMul`、`_crownTick`、`_finalScores`、`_teamRes`、`_awards`、`_showResult`、`endGame(win,final)`（三條命模式只有 `final=true` 才真的結束）
- 衝撞：`doPush`、`_aimAssist`、`_dashWhiff`、`_hitFeel`、`checkEnemyFall(e,i,natural,force)`
- 技能 / 大絕：`useAbility`、`_skillHit`、`_safeDest`、`fireUltimate` / `updateUltState` / `_clearUltState`、`_ulOk`、`_beefSlam`、`_isWet`、`_pepAiSteer`、`_rollAiDodge`、`_baconRoll`、`_wingBomb` / `_wingAir`、`_clipRect`、`_flamePoly`、`_inWater` / `_tofuSplash`、`_ultKnockMul`、`_aiUltTick` / `_aiUltBoom`；特寫 `doUltimate`、音效 `_ultSfx`、大絕擊落慢動作 `_ultKoFx` / `_koFxTick`（連線時不放慢）
- AI：`_aiBrain`、`_packTarget`、`bbqPickAi`
- 比賽中資訊列：`_hudDraw`（熟度條 + A/S/D 圓鈕，舊的條物件只是藏起來）、`_sbBgDraw`（排行木框）、`_fireGlow`（火光）、暗角 `bbqVig`；配色只用木頭咖啡 / 奶油白 / 暖金（Grep `## 外觀升級`）
- 畫面：`_animChar(sp,st,x,y,dt,o)`（所有角色動作，只改畫面）、`_bgSync`（背景不跟著鏡頭震）、`_outFx`（出局動畫）、`_selfMark`（自己在哪）、`_updateLivesFx`（頭上標記）、`drawGrill` / `bbqMakeGrillTex`
- 連線：`_hostTick`（快照）、`_clientUpdate`、`_remoteControl`、`_remoteSkill`、`_rClaim`、`_predHitTry`、`_netFollow`、`_netItems`
- 大廳：`Lobby._show`、`_launchGame`、`rematch`、`_updatePlayerList`、`showOb`、`showPractice`

## 遊戲啟動 / 關閉邏輯
- `gameInstance` 是全域變數，管理單一 Phaser 實例；`createGame()` 建新的之前先 destroy 舊的。
- Esc 離開：`gameInstance.destroy(true)` + `gameInstance = null`；再按「單人遊玩」時 `showSingle()` 看到 null 才重建。
- BootScene 支援 `window._PENDING_GAME_START`（連線 destroy / recreate 後直接跳 TeamScene）。連線的 `_launchGame` 一律重建 Phaser。

## 連線模式（房主當裁判）
- 房主跑完整遊戲；其他人只送按鍵（`input`，帶序號 `q`），房主每秒 30 次快照（`snap`，可丟；事件放在快照的 `ev`）；結算走 `game_over` → `game_end`（一定送到）。
- GameScene 的 `netRole`：`'host'` / `'client'` / `null`（單人）。遠端真人在房主那邊是 `enemies` 裡 `remote:true` 的角色（`_remoteControl`）。客戶端只畫畫面，自己的走路 / 衝刺 / 撞人 / 撿道具本地先演再對齊房主。
- GameScene 固定步長（`update()` 累積時間、每 1/60 秒跑一次 `_step()`）；房主分頁被藏起來時用 Worker 計時器代跑（`_netKeepAlive`）。
- 穩定玩家 id `window.MP.myId`（重連不變）；斷線重連回同一個房號（`_rejoin`）。
- 有：邀請連結（`?room=房號`）、再來一局、累計戰績 `window.MP.tally`、等待室選地圖 / 模式 / 人數。
- **還沒有**：遠端玩家的角色專屬大絕（按 D 是通用的 170 範圍爆炸）、斷線由 AI 接手、手機當房主（建議房主用電腦）。

## 手機版（iPhone 為主）
- `window.BBQ_TOUCH`（`(hover: none) and (pointer: coarse)`；`?mobile=1|0` 強制）→ `<html class="bbq-touch">`。
- 觸控層 `#tc`（最後一個 `<script>`）：搖桿 + A / S / D + 表情，**做法是對 window 發合成的 `KeyboardEvent`，遊戲邏輯一行都沒改**。
- 直拿時遊戲自己轉 90° 畫（`BBQ_ROT`，只轉 `#game` 和 `#tc`，大廳不轉）；比賽中「放大模式」用 CSS transform 放大畫布跟著自己（`zFrame`）；白畫面防護（畫質階梯 `BBQ_GFX`）。Phaser 有三個手機專用補丁（`getParentBounds` / `updateCenter` / `transformPointer`）。
- 安全區用 `--sl/--sr/--st/--sb`，不要直接寫 `env(safe-area-inset-*)`。
- 沒有：練習場、真機效能實測；Phaser 畫面裡的字在手機上偏小。

## Phaser 除錯速查
| 症狀 | 最可能原因 | 修法 |
|---|---|---|
| 畫面全凍（動畫 + 音樂都停） | `update()` 裡有沒被 catch 的 exception → rAF 停掉 | 看 F12 紅字；主體包 `try/catch` + `console.error` |
| 移動滑鼠就噴錯 / `null (reading 'xxx')` | tween callback 用到已銷毀的 Graphics | callback 開頭 `if(!gfx.scene) return;` |
| 第二場才異常 | scene 狀態殘留（同一個 scene 物件重複使用，`create` 沒清乾淨） | 在 `create` 清掉；最後手段 `destroy(true)` 重建 |
| `ReferenceError` | 事件 handler 用了 closure 外的變數 | 看行號 |

請使用者回報 bug 時要的資訊：F12 → Console 的紅字全文 + 行號、出現的時機、「A 情況正常、B 情況出問題，差別是什麼」。

## 還沒做 / 等使用者決定（沒被要求就不要自己開始）
- 像素風：試過（`?px=1`），使用者覺得畫面變醜 → 已拿掉，不要再提。
- 3D：五花肉試做好了，`?c3d=1` 才看得到（`bbqC3dPick`、`assets/3d/pork3d.js`、`tools/3d/`；Grep `## 3D 試做`）。**等使用者看過再決定要不要繼續**；其他 9 隻、選角 / 結算用 Three.js、整個重做成 3D 都還沒被要求。
- 技能 / 大絕要不要也對隊友無效；「🤝 豬隊友」獎項；一條命的隊伍制沒測過。
- 遠端玩家的角色專屬大絕；WebRTC 直連；手機第三階段（真機）；手機版練習場。
- 每隻角色真正的「推」/「被打」/ 表情圖（要花錢生圖）。
- 檸檬汁 vs 檸檬雨性格矛盾；每局都要倒數嗎；復活 5.25 秒不能控制會不會太久；鬼魂「點一下小炸彈 / 按住大炸彈」；玉米加特林要不要削；計分數字要不要進調數值面板。
- 沒有真人試過的：AI 5 級的手感、隊伍制 AI 集火、撞隊友規則、AI 推力變大後被撞飛的感覺。

## 詳細紀錄索引（`docs/dev-history.md` 的章節，用標題開頭的字 Grep）
- `## 專案架構`：等待室 v3、首頁 v3、選角 v3、賽前設定 v2、場地效果組合、鋁箔盔甲、背景音樂 `BBQMusic`
- `## 手機版`：觸控層、直拿轉 90°、放大模式、白畫面防護、iOS 注意事項、手機測試
- `## 目前的遊戲規則`：計分細節、皇冠 + ×2、撲空、結算橫條圖、表情 + 獎項、道具、大絕、廚師翻面、熱源模式、破洞、加熱來源記帳、事件導演、每張地圖的機制、角色數值平衡、S 技能
- `## 調數值面板 + 固定種子`
- `## 衝撞 / 無敵 / 鋁箔`：輔助瞄準、遠端真人的衝刺判定
- `## 大廳 / 連線小修`：貼房號、模擬爛網路、人數 / 模式、30 秒上手 `#ob`、音量 `BBQVol`
- `## 復活 = 掉回烤盤 + 出局動畫`
- `## 加入的人的手感 / 道具一致 / 冷卻圈預設關`：延遲在哪、撞人本地先演、撞擊申請 `_rClaim`、道具同步
- `## 復活熟度 / 站穩 3 秒 / 自己在哪裡`
- `## 像真人的模擬 / 鬼魂 / 香菇 / 豆腐 / 醬油`：`sim_human.js` 用法和量到的數字
- `## 平衡第二輪`：培根、豆腐大絕、炭火彈、一般 AI、位移技能不會自己衝出去
- `## 練習場 + AI 強度 5 級`：5 級的模擬結果表
- `## 隊伍制看得出分隊`、`## 隊伍制的 AI 只打對手隊`、`## 隊伍制：撞隊友不得分、不傳熱`
- `## 連線模式（房主當裁判）`：連線品質、斷線重連、遠端 S 技能、快照欄位、邀請連結 / 再來一局 / 戰績
- `## 3D 試做`：五花肉 Blender 算圖、`?c3d=1`、試出來的優缺點
- `## 美術素材`：角色動態 v2（`_animChar` 四種姿勢、立體感）
- `## 大絕重做`：培根捲、彈跳香菇、辣椒噴火、大鍋鏟翻面、雞翅俯衝（第一階段）；第二階段：特寫、專屬音效、擊落慢動作、5 隻加料；`## 大絕第三輪`：雞翅轟炸機、豆腐潑水滑滑、五花肉短跳油滴、培根彈弓；`## 大絕第四輪`：辣椒火箭、掀桌、召喚海浪、背景不動、`?sz`；`## 大絕第五輪`：拿掉推一圈、豆腐潑到人身上、牛小排跳過去壓烤盤；`## 大絕第五輪之二`：辣椒傳染；`## 雞翅轟炸機的飛機重畫`；`## 大絕第五輪之三`：培根鞭子；`## 大絕第五輪之四`：豆腐一圈放水；`## 大絕第五輪之五`：培根大翻滾
