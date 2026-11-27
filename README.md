# 系統分析與設計-第6組

**專題：SafeGuard 智慧隧道安全系統｜第 6 組｜組長：陳霈云**  
**專題時程：2026/10/1～2026/12/21（含起訖日共 82 日曆天）**

本專題以 SafeGuard 為隧道安全監控主站。主站接收 YOLO 工安辨識及 UWB 電子圍欄的事件，並內建 Rail 軌道振動監測。登入後可由儀表板進入 Rail 分析頁。四份作業可由下表閱讀。

| 內容 | 文件 | 重點 |
| --- | --- | --- |
| 作業 1 | [小組成員與專題介紹](作業1/README.md) | 組長、組員、專題題目、內容、技術與系統範圍 |
| 作業 2 | [個別分工與專題時程](作業2/README.md) | 五人任務、甘特圖、PERT／CPM、三點估計與關鍵路徑 |
| 作業 3 | [hw3.md：系統需求與使用案例](作業3/hw3.md) | 功能性／非功能性需求、使用案例圖、3 個使用案例 |
| 作業 4 | [hw4.md：UML 系統設計](作業4/hw4.md) | 類別圖、3 張循序圖與 3 張活動圖 |
| 課堂簡報（選用） | [SafeGuard 系統分析與設計 PowerPoint](簡報/SafeGuard_系統分析與設計_第6組.pptx) | 專題、分工時程、需求分析與 UML 設計簡報 |
| 圖表編輯 | [圖表修改說明](圖表修改說明.md) | 各作業的可編輯來源與排程檢查方式 |

## 資料夾結構

```text
README.md
圖表修改說明.md
作業1/
  README.md
作業2/
  README.md
  diagrams/                 甘特圖、PERT/CPM、原始碼與 schedule.json
  tools/verify_schedule.py  排程檢查
作業3/
  README.md
  hw3.md
  diagrams/                 使用案例圖與 PlantUML 原始碼
作業4/
  README.md
  hw4.md
  diagrams/                 類別圖、循序圖、活動圖與 Mermaid 原始碼
簡報/
  SafeGuard_系統分析與設計_第6組.pptx
```

作業 2、3、4 的圖表均放在**自己的 `diagrams/`**，方便個別閱讀與修改；跨作業的導覽連結則使用共同根目錄下的相對路徑。甘特圖及 PERT／CPM 是原始課堂規劃，總工期 82 日曆天，不是實際完成進度紀錄。

## 上傳 GitHub 的方式

1. 開啟小組儲存庫 [c113118106-willie/System-Analysis-and-Design-Group6](https://github.com/c113118106-willie/System-Analysis-and-Design-Group6)，在儲存庫根目錄使用 **Add file → Upload files**，或透過 Git 提交。
2. 課堂繳交的核心文件為根目錄 `README.md`、`圖表修改說明.md`，以及完整 `作業1/`、`作業2/`、`作業3/`、`作業4/`，都放到儲存庫根目錄。作業 2、3、4 須連同各自的圖表與原始碼一起上傳，維持文件與編輯說明的連結完整。`簡報/` 的 PowerPoint 為說明附件；若不附簡報，請同步移除首頁的簡報連結。
3. 若更新舊版文件，以這份根目錄 `README.md` 作為新的專案導覽；既有專題程式碼可與作業資料夾並存。
4. 提交後，逐一開啟四份作業文件，確認圖片與跨作業連結正常；若附上 PowerPoint，也確認可下載，再到教學網討論區張貼小組 GitHub 網址。

完成後，GitHub 根目錄會直接顯示四份作業的入口；點進各作業資料夾也會顯示該作業的 README 導覽。

本機的 `原始整合版備份/` 保存重組前的合併文件與工具，不納入 GitHub 繳交內容；本次作業請使用上方四個作業入口。

## 教學網討論區貼文範例

檢查 GitHub 上的文件與圖表可正常開啟後，可複製以下內容張貼：

```text
組別：第 6 組
組長：陳霈云
專題名稱：SafeGuard 智慧隧道安全系統
小組 GitHub 網址：https://github.com/c113118106-willie/System-Analysis-and-Design-Group6
作業內容：專案介紹、組員分工、甘特圖、PERT／CPM、需求與使用案例、UML 類別圖、循序圖及活動圖。
```
