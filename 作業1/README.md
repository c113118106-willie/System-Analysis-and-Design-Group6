# 作業 1｜小組成員與專題介紹

**專題：SafeGuard 智慧隧道安全系統｜第 6 組｜組長：陳霈云**  
**專題時程：2026/10/1～2026/12/21（含起訖日共 82 日曆天）**

[回總導覽](../README.md) · [作業 2：分工與時程](../作業2/README.md) · [作業 3：需求與案例](../作業3/hw3.md) · [作業 4：UML 設計](../作業4/hw4.md)

**SafeGuard 是隧道安全監控主站。** 登入後可在站內操作 **Rail 軌道振動監測**，也可查看 YOLO 影像辨識與 UWB 人員定位。主站接收 YOLO 與 UWB 的異常事件，讓職安主管集中追蹤安全警報。

| 項目 | 內容 |
| --- | --- |
| 組別 | 第 6 組 |
| 組長 | 陳霈云（C113118123） |
| 專題名稱 | SafeGuard 智慧隧道安全系統 |
| 課堂規劃期間 | 2026/10/01～2026/12/21，共 82 日曆天 |
| GitHub 儲存庫 | [c113118106-willie/System-Analysis-and-Design-Group6](https://github.com/c113118106-willie/System-Analysis-and-Design-Group6) |
| 繳交方式 | 在教學網「討論區」張貼 GitHub 網址，並註明第 6 組 |

## 小組成員

| 身分 | 姓名 | 學號 | 專題負責模組 |
| --- | --- | --- | --- |
| 組員 | 莊振瑋 | C113118106 | YOLO 影像辨識 |
| 組員 | 呂皓翔 | C113118118 | 網站設計與平台整合 |
| 組員 | 張惠雯 | C113118120 | UWB 定位與基站 |
| **組長** | **陳霈云** | **C113118123** | UWB 電子圍欄與整合、專案統籌 |
| 組員 | 莊沂澄 | C113118141 | Rail 軌道振動監測（SafeGuard 站內模組） |

個別任務、交付成果與時程安排見 [作業 2](../作業2/README.md)。

## 專題內容

### 問題與目標

隧道作業中的人員位置、影像監控與設備狀態分散在不同介面，管理人員不易同時掌握危險區域、人員防護裝備、異常姿態與軌道振動變化。本專題以一個網站整合相關資訊，讓管理人員能查看狀態、辨識異常並追蹤警報紀錄。

本專題的目標為：

1. 整合 UWB 人員位置與電子圍欄，呈現位置及危險區域進出事件。
2. 以 YOLO 與姿態分析提供人員、防護裝備與異常行為的辨識資訊。
3. 讓使用者從 SafeGuard 儀表板開啟 Rail，追蹤影像位移並比較軌道振動頻率與正常基準。
4. 由 SafeGuard 提供共用的登入、管理、監控總覽及中央警報介面，集中記錄 YOLO 與 UWB 異常事件。

### 使用者與系統範圍

- **系統管理員**：管理帳戶、人員、攝影機、區域與基站，維護平台設定。
- **一般監控使用者**：登入 SafeGuard 後查看定位與 YOLO 辨識，並從儀表板進入 Rail（`/rail`）操作振動分析。
- **職安主管**：使用管理員帳戶，另可查閱與處置中央危險警報、重送 LINE 通知。
- **現場作業人員**：作為 UWB 穿戴裝置與影像監測的對象，提供定位及安全狀態資料。
- **外部設備與服務**：UWB 基站／標籤、攝影機與 LINE 通知服務，依介面與 SafeGuard 交換資料；YOLO 辨識服務屬於本次分析的系統邊界內。

課堂文件涵蓋下列四個模組及其整合流程：

| 模組 | 本次範圍 |
| --- | --- |
| SafeGuard 主站 | 登入與角色、儀表板、人員與設備管理、中央警報與通知整合，並提供 Rail 頁面與分析 API |
| YOLO | 影像輸入、人員與 PPE 辨識、姿態分析、人員追蹤及警報事件轉送 |
| UWB | 基站測距、人員定位、電子圍欄、危險區域事件與主網站串接 |
| Rail 軌道振動 | 主站內建模組，沿用 SafeGuard 登入。使用者可在站內選取影像 ROI、追蹤位移、執行 FFT、建立基準及查看判定 |

既有專案另有 3D 隧道展示。本次作業以四模組原型的需求與設計為主；台車自動減速／煞停、氣體融合與人臉門禁等延伸構想不列入本次必要功能。軌道模組的功能是**振動監測**，與台車自動煞車不同。

### 技術與資料流程

| 項目 | 專案採用技術／方式 |
| --- | --- |
| 主網站 | Python、Flask、Jinja、HTML／CSS／JavaScript |
| 事件與管理資料 | SQLite |
| 影像辨識 | YOLO、PyTorch、MediaPipe、OpenCV；辨識服務提供 HTTP API 與影像串流 |
| UWB | ESP32／UWB 基站與穿戴裝置；定位及圍欄模組透過 HTTP／MQTT 等介面交換資料 |
| 軌道振動 | 主站 Flask 內註冊 Rail Blueprint，使用 OpenCV 影像追蹤、NumPy FFT 與依帳戶保存的正常基準 CSV |
| 通知 | LINE Messaging API；主網站另有 Email 設定與寄送管理 |
| 圖表與文件 | Markdown、Mermaid、SVG |

#### SafeGuard 主站與 Rail 的整合架構

```mermaid
flowchart LR
    Y["YOLO 影像辨識"] -->|異常事件| A
    U["UWB 人員定位與電子圍欄"] -->|危險事件| A
    subgraph SG["SafeGuard Flask 主站"]
        D["登入與儀表板"] -->|開啟| R["Rail 監測頁 /rail"]
        D -->|管理員查閱| A["中央警報"]
        R -->|設定 ROI、提交影格或啟動主機攝影機| N["站內 Rail 分析 /api/rail/*"]
        N -->|回傳位移、頻率與異常提示| R
        N <-->|依帳戶讀寫| C["基準樣本與統計 CSV"]
        A --> DB["SQLite"]
    end
    A -->|依設定通知| L["LINE"]
```

使用者登入 SafeGuard 後，從儀表板開啟 `/rail`，選擇影片或攝影機並設定感興趣區域（ROI）。頁面呼叫同一 Flask 主站的 `/api/rail/*`，使用同一個登入帳戶建立分析工作階段。API 回傳影像位移、主頻率及基準比較結果，Rail 頁面顯示判定，站內後端依帳戶讀寫基準樣本及統計 CSV。

中央警報由 YOLO 與 UWB 的異常事件觸發，記錄於 SQLite，並依設定派送 LINE 通知。實體 UWB 版本與整合／模擬版本具有不同入口，各硬體情境仍需個別驗證。

站內整合可對照 [SafeGuard 主站的路由註冊](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/app.py#L3531-L3532)、[儀表板的 Rail 入口](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/templates/dashboard.html#L102-L104)及 [Rail 路由與分析 API](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/rail/web.py)。其他程式說明見 [SafeGuard README](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/README.md) 與 [YOLO README](https://github.com/c113118118-droid/24awa/blob/327679f120b0903076c8cec227995286dd2b9c08/src/24aproject/systems/yolo/README.md)。

## 後續作業

- [作業 2：個別分工、甘特圖、PERT／CPM](../作業2/README.md)
- [作業 3：系統需求、使用案例圖與使用案例](../作業3/hw3.md)
- [作業 4：UML 類別圖、循序圖與活動圖](../作業4/hw4.md)
