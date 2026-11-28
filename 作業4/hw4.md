# 作業四：UML 類別圖、循序圖與活動圖

**專題：SafeGuard 智慧隧道安全系統**  
**組別：第 6 組｜組長：陳霈云**  
**專題期間：2026/10/1～2026/12/21**

[回專案首頁](../README.md)｜[作業三：需求與使用案例](../作業3/hw3.md)

## 1. 建模範圍與表示方式

本文件承接 [hw3.md](../作業3/hw3.md) 的三個使用案例：UC-01「YOLO 工安辨識與異常警示」、UC-02「UWB 人員定位與電子圍欄警示」、UC-03「軌道振動監測與異常提示」。

類別圖是以現有功能整理的**分析與設計模型**，用來表達資料、職責與關係；`YoloMonitorService`、`UwbMonitorService`、`AlertService` 與 `RailMonitorService` 為設計上的服務名稱，對應既有模組或函式，不表示程式已有同名 Python 類別，也不表示需要重構現有程式。

- **角色與權限**：UC-01、UC-02 的中央警報查詢、結案與 LINE 重送由管理員執行。一般使用者登入後可查看 YOLO、UWB 與 Rail 頁面；UC-03 可由已登入的監控使用者執行。
- **YOLO／UWB**：事件經主站 API 接收後，可寫入 SQLite 中央警報；冷卻期內的同類未處理事件會合併。LINE 需要完成設定；通知失敗時，已保存的中央警報仍保留。
- **Rail** 由 SafeGuard 的 Flask 主站提供頁面與分析 API，沿用主站登入，結果在 `/rail` 顯示。位移與振幅採像素，換算物理單位需要另行校正。
- **UWB 範圍**：本文件使用 `systems/uwb` 整合版的流程。獨立的 `uwb-monitor` 硬體監控版不視為已整合到同一條流程。

類別圖與循序圖使用 Mermaid 原生 `classDiagram`、`sequenceDiagram`；活動圖以 Mermaid `flowchart` 表達 UML 活動節點與控制流程：實心圓是初始節點、靶心圓（外圈加黑點）是活動終止節點、圓角矩形是動作、菱形是判斷／合併節點。Mermaid 沒有原生 UML 活動圖語法，因此活動圖保留此對照說明。

## 2. UML 類別圖

圖中使用 `1`、`0..1`、`0..*` 標示多重性；實線表示關聯、虛線箭頭表示相依、實心菱形表示組合。方法前的 `+` 表示公開職責。`Rectangle`、`Vector3`、`ROI` 是矩形、三維座標與影像選取區的值型別簡寫。

![SafeGuard UML 類別圖](diagrams/class-diagram.png)

[放大圖表](diagrams/class-diagram.svg)｜[可修改的 Mermaid 原始碼](diagrams/class-diagram.mmd)

### 2.1 核心類別職責

| 類別 | 中文名稱與主要職責 | 對應功能 |
|---|---|---|
| `Account` | 使用者帳戶，保存角色與啟用狀態 | 登入、權限與 Rail 會話擁有者 |
| `Worker`、`UwbTag` | 人員與定位標籤，表達綁定關係及標籤狀態 | 人員管理、UWB 定位 |
| `Camera` | 攝影機來源與位置 | YOLO 影像監控 |
| `Geofence`、`PositionSample` | 矩形危險區、含時間與座標的定位資料 | 危險區判斷 |
| `YoloMonitorService` | 辨識影格並轉送異常事件 | UC-01 |
| `UwbMonitorService` | 彙整測距、計算位置、判斷圍欄、轉送資料；封裝 UWB 本地儲存 | UC-02 |
| `AlertService` | 主站接收事件、建立或合併警報、條件通知、管理員結案 | UC-01、UC-02 |
| `SafetyAlert`、`NotificationDelivery` | 中央警報及該警報的 LINE 派送狀態／嘗試次數 | 警報處理、通知失敗追蹤 |
| `RailMonitorService`、`RailSession` | 管理使用者分析會話、ROI、影格追蹤及 FFT 計算 | UC-03 |
| `FrequencyBaseline`、`VibrationResult` | 正常頻率基準，以及含頻率、振幅與分類的分析結果 | UC-03 |

### 2.2 關聯與設計限制

1. `Worker` 與 `UwbTag` 採雙向最多一個有效綁定的分析模型；實作以人員的裝置識別資料對應，仍須由管理流程維持綁定一致性。人員可以尚未綁定，標籤也可以尚未指派。
2. 一個標籤可產生多筆 `PositionSample`。此關聯表示資料來源，不承諾主站已保存所有定位歷史；主站目前主要更新人員最新狀態，UWB 整合版保有自己的本地資料。
3. 一筆 `SafetyAlert` 最多對應一個攝影機來源或一個定位標籤來源；依 `sourceSystem` 決定來源，兩種來源不會同時成立。來源設備即使未在管理表中預建，API 仍可能接收到事件，因此來源關聯標成 `0..1`。
4. 一筆中央警報可尚無 LINE 派送紀錄。`NotificationDelivery` 的 `0..1` 表示現行主站以 `alert_id` 保存一筆可更新的派送狀態，重送累計 `attempts`，不是每次重送新增一筆獨立紀錄。
5. 一個 `Account` 最多有一個目前有效的 `RailSession`；會話可產生多筆分析結果。圖中的組合表示會話與記憶體分析結果的生命週期關係。
6. Rail 可以尚無可用的 `normal` 基準；此時須顯示資料不足，不能將「缺少基準」當成正常。基準樣本與統計結果以各使用者的 CSV 檔保存。
7. 圖中沒有由 `RailMonitorService` 指向 `AlertService` 的相依關係，反映目前 Rail 僅提供當頁分析提示的邊界。

## 3. UC-01：YOLO 工安辨識與異常警示

主要參與者為管理員（情境角色：職安主管）；次要參與者為影像來源與完成設定後的 LINE。監控頁面由已登入的主站代理，事件轉送由 YOLO 背景工作處理。

### 3.1 循序圖

![UC-01 YOLO 工安辨識循序圖](diagrams/uc01-sequence.png)

[放大圖表](diagrams/uc01-sequence.svg)｜[可修改的 Mermaid 原始碼](diagrams/uc01-sequence.mmd)

循序重點：影像辨識先更新監控結果；只有符合異常規則才轉送事件。主站完成資料檢核後，先保存或合併警報，再依條件進行通知。LINE 成功與失敗都應可由派送狀態區分；「轉送失敗」與「LINE 失敗」發生在不同階段，前者可能尚未建立中央警報。

### 3.2 活動圖

![UC-01 YOLO 工安辨識活動圖](diagrams/uc01-activity.png)

[放大圖表](diagrams/uc01-activity.svg)｜[可修改的 Mermaid 原始碼](diagrams/uc01-activity.mmd)

活動重點：正常辨識回到監控迴圈；服務無法使用時可重試或結束；中央警報仍須由管理員完成現場確認後結案。圖中將查閱與處置放在同一次作業循環表示，實際上管理員可稍後處理，影像監控不需等待人工結案。

## 4. UC-02：UWB 人員定位與電子圍欄警示

主要參與者為管理員（情境角色：職安主管）；次要參與者為 UWB 基站／模擬資料源及完成設定後的 LINE。本圖以整合版「同一標籤、同一 sequence 的四基站測距」輸入路徑為主流程。

### 4.1 循序圖

![UC-02 UWB 定位與電子圍欄循序圖](diagrams/uc02-sequence.png)

[放大圖表](diagrams/uc02-sequence.svg)｜[可修改的 Mermaid 原始碼](diagrams/uc02-sequence.mmd)

循序重點：資料未齊全時回覆 `waiting`，不把不同批次測距混成同一筆位置；完成解算後先更新 UWB 本地資料，再轉送主站。主站每次接收位置可更新人員狀態，僅在危險區或明確風險成立時建立／合併警報。定位解算失敗時應回覆錯誤，不能以舊位置假裝新結果。

### 4.2 活動圖

![UC-02 UWB 定位與電子圍欄活動圖](diagrams/uc02-activity.png)

[放大圖表](diagrams/uc02-activity.svg)｜[可修改的 Mermaid 原始碼](diagrams/uc02-activity.mmd)

活動重點：錯誤測距、等待資料、主站轉送失敗與正常安全位置都有各自分支。管理員的警報查閱與現場處置可非同步進行；定位資料仍持續更新。危險區判斷採整合版的矩形範圍，不宣稱多樓層精度或現場硬體驗證結果。

## 5. UC-03：軌道振動監測與異常提示

主要參與者為已登入 SafeGuard 的監控使用者（管理員或一般使用者），影像由影片或攝影機提供。使用者從儀表板開啟 `/rail`，頁面以同一個登入工作階段呼叫主站的 `/api/rail/*`。以下循序圖以瀏覽器提交影格的路徑說明。主機攝影機由後端擷取影格，兩條路徑共用追蹤與 FFT 分析核心。

### 5.1 循序圖

![UC-03 軌道振動監測循序圖](diagrams/uc03-sequence.png)

[放大圖表](diagrams/uc03-sequence.svg)｜[可修改的 Mermaid 原始碼](diagrams/uc03-sequence.mmd)

循序重點：初始化須先驗證 ROI 與影格；有效位移與時間戳足夠後才能計算 FFT。`FrequencyBaseline` 依主頻率與 `normal` 基準回傳下列狀態，結果由當頁呈現：

| 狀態 | 意義與畫面處理 |
|---|---|
| `normal` | 有足夠正常基準樣本，主頻率落在含端點的基準區間內 |
| `abnormal` | 有足夠正常基準樣本，主頻率超出基準區間，顯示當頁異常提示 |
| `insufficient_data` | 缺少基準或基準樣本不足，無法做正常／異常判定 |
| `invalid_frequency` | 主頻率無效或不大於零，不做正常／異常判定 |

有效位移不足而無法計算 FFT 時，API 會回傳分析錯誤，這與「FFT 已得到頻率，但正常基準不足」的 `insufficient_data` 不同。正常基準的準備流程為：在確認正常的影像條件下記錄多筆樣本，再建立基準；它是 UC-03 的準備／替代流程，並非每批影格都自動重建基準。

### 5.2 活動圖

![UC-03 軌道振動監測活動圖](diagrams/uc03-activity.png)

[放大圖表](diagrams/uc03-activity.svg)｜[可修改的 Mermaid 原始碼](diagrams/uc03-activity.mmd)

活動重點：ROI 參數錯誤時返回設定；模糊、追蹤遺失或樣本不足時顯示提示並等待資料；頻率無效、缺少基準、正常與異常四種結果分開。停止後釋放該使用者的分析會話及影像資源。異常只在 Rail 頁面提示，未連接中央警報或 LINE。

## 6. 使用案例與圖表追溯

| 使用案例 | 對應作業三需求 | 核心設計類別 | 循序圖 | 活動圖 |
|---|---|---|---|---|
| UC-01 YOLO 工安辨識與異常警示 | FR-01、FR-02、FR-03、FR-04、FR-09 | `Camera`、`YoloMonitorService`、`AlertService`、`SafetyAlert`、`NotificationDelivery` | [UC-01 循序圖](diagrams/uc01-sequence.svg) | [UC-01 活動圖](diagrams/uc01-activity.svg) |
| UC-02 UWB 人員定位與電子圍欄警示 | FR-01、FR-02、FR-05、FR-06、FR-09 | `Worker`、`UwbTag`、`PositionSample`、`Geofence`、`UwbMonitorService`、`AlertService` | [UC-02 循序圖](diagrams/uc02-sequence.svg) | [UC-02 活動圖](diagrams/uc02-activity.svg) |
| UC-03 軌道振動監測與異常提示 | FR-01、FR-07、FR-08 | `Account`、`RailMonitorService`、`RailSession`、`FrequencyBaseline`、`VibrationResult` | [UC-03 循序圖](diagrams/uc03-sequence.svg) | [UC-03 活動圖](diagrams/uc03-activity.svg) |

## 7. 專案依據

圖表依本機既有專案的功能整理；以下為對應儲存庫的來源位置。設計服務名稱與函式的對照，提供後續修改圖表時核對。

| 圖表內容 | 來源 |
|---|---|
| 主站、YOLO、UWB、Rail 模組關係與已知驗證邊界 | 本機專案根目錄的 `DEVELOPMENT.md`（本機對照文件）及[主系統 README](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/README.md) |
| `AlertService`：事件接收、警報合併、管理員查詢／結案、LINE 派送與狀態保存 | [主站 app.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/app.py) 的 `record_safety_alert`、`api_safety_alerts`、`resolve_safety_alert`、`dispatch_safety_alert_to_line` |
| `YoloMonitorService`：辨識與背景轉送 | [YOLO runtime.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/yolo/backend/runtime.py)、[safeguard_forwarder.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/yolo/backend/safeguard_forwarder.py) |
| `UwbMonitorService`：四基站測距、定位、危險區判斷與轉送 | [UWB app.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/uwb/app.py) 的 `process_single_anchor_range`、`calculate_position_3d`、`evaluate_belt`，以及 [轉送模組](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/uwb/safeguard_forwarder.py) |
| `RailMonitorService`／`RailSession`：每使用者會話、ROI、影格與 FFT | [Rail web.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/rail/web.py) 的 `RailRuntimeManager`，以及 [engine.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/rail/engine.py) 的 `RailEngine` |
| `FrequencyBaseline`／`VibrationResult`：分類與分析結果 | [baseline.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/rail/baseline.py) 的 `classify_frequency`、[analyzer.py](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/rail/analyzer.py) 的 `analyze_fft` |

> 本文件是課堂分析設計成果；未宣稱新增實作、實體 UWB 精度驗證、實際相機振動校正或 LINE 對外連線驗收已完成。
