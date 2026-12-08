<div align="center">

<img src="media/icon.png" alt="操作 skill 圖示：帶勾號的指南頁" width="96">

# Stata Workbench Shared Session — 操作 skill

**讓 agent 在你已有的 Stata Workbench Shared Session 裡執行 Stata：你和 agent 共用同一個可見的工作階段，每次執行都留下回執。**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
[![Runtime v0.1.3-rc.7.45 pre-release](https://img.shields.io/badge/runtime-v0.1.3--rc.7.45_pre--release-555)](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.1.3-rc.7.45)

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文

[觀看示範](#demo) · [功能](#功能) · [架構](#架構) · [安裝 skill](#install) · [限制](#boundaries) · [檢查](#checks) · [相關專案](#相關專案)

<img src="assets/hero.svg" alt="示意圖：VS Code 編輯器中的使用者，與透過 tools/shared_stata.py --file 提交的 Agent，逐一向同一個可見的 Stata Terminal 送出請求；成功執行留下 runtime-execution.do、run.log 與 result.json，由 scripts/rc745_receipt_check.py 離線核對" width="900">

</div>

給 agent 用的操作 skill：agent 在使用者已有的
[Stata Workbench Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session)
裡執行 Stata，人和 agent 共用同一個可見的 Stata 工作階段。

本版對應 runtime **v0.1.3-rc.7.45**（pre-release）。版本鎖定值、平台結果和 agent 路線寫在
`runtime-compatibility.json` 裡；CI 用這個 tag 的 runtime checkout 檢查 skill。skill 本身的版本
是同一檔案裡的 `0.1.0-dev.8`；本倉庫最新的 GitHub pre-release `v0.1.0-dev.5` 比它舊。

從 [SKILL.md](skills/stata-workbench-shared-session/SKILL.md) 開始讀。它按使用順序排列：
runtime 是什麼、誰來執行程式碼、macOS 和 Windows 上的三分鐘入門、用戶端的全部選項、Stop、
回執和結束代碼、疑難排解、已知限制和平台說明。references 講分階段工作、回執、保留作者的
`.do` 檔案、儲存、匯出、重新執行和桌面恢復。SKILL.md 只有英文版，內容以它為準。

agent 先看 [AGENTS.md](AGENTS.md)：哪類任務讀哪個檔案。

## 專案導覽

| 倉庫 | 角色 |
| --- | --- |
| [Shared Session](https://github.com/lzhs1995/stata-workbench-shared-session) | 現役執行環境與版本發行 |
| [Operating skill](https://github.com/lzhs1995/stata-workbench-shared-session-skill) | 獨立版本的代理操作指南與執行環境相容檢查 |
| [Next](https://github.com/lzhs1995/stata-workbench-next) | 使用獨立設定與連接埠的開發預覽版 |

三個倉庫各自維護版本。請依相容紀錄選用執行環境與操作技能；Next 為獨立預覽版，
不會取代現有的研究工作階段。

<a id="demo"></a>

<a href="https://www.youtube.com/watch?v=A7YuiUoPKx4"><img src="https://i.ytimg.com/vi/A7YuiUoPKx4/maxresdefault.jpg" alt="觀看 Agent 使用共享工作階段 skill" width="560"></a>
<br><sub>Stata 共享會話實測：Codex 回執、退出碼與 Stop 復原（1:30）· English / 繁體中文字幕 · 合成資料</sub>

[觀看 Agent 使用共享工作階段 skill](https://www.youtube.com/watch?v=A7YuiUoPKx4)，對 Stata 已載入的資料執行 do 檔、讀取執行回執，再停止第二項工作。

## 功能

![三張 VS Code 原始錄影截圖顯示四筆分數、執行中的迴圈及停止通知；下方分別摘錄紀錄檔和離線檢查結果。](assets/features.png)

*圖 1. 三張截圖均裁自[公開示範影片](https://www.youtube.com/watch?v=A7YuiUoPKx4)使用的原始 VS Code 錄影，時間為原片時間。四筆分數皆為合成資料（synthetic data）。截圖下方的文字取自檢查分數那次執行的紀錄檔和離線核驗紀錄。*

<a id="1-將已儲存的-do-檔送入開啟中的工作階段"></a>

### 1. 在 Stata Terminal 讀取四筆分數

00:26.008，終端顯示 `setup-film.do` 的傳回碼為 0，並列出 2、4、6、8。隨後，agent 將 `inspect.do` 送入同一個工作階段。`run.log` 記錄了 `N=4 mean=5`，這行輸出收錄於 `evidence/execution-excerpts.json`。

<a id="2-從執行紀錄讀取結果"></a>

### 2. 觀察第二個任務的執行過程

00:39.082，終端顯示一筆分數已更動。第二個任務進入迴圈，印出 `DEMO_LOOP_STARTED`。操作者可根據輸出確認執行中的任務，再按 Stop。

<a id="3-離線核對實際執行的檔案"></a>

### 3. 讀取停止通知與工作階段狀態

00:50.012，Workbench 通知已停止請求，並說明若執行前有檢查點便已還原；狀態列顯示 `Stata: IDLE`。另列的 `evidence/offline-check.json` 摘錄對應**較早檢查分數的那次執行**：紀錄檔雜湊與實際執行的檔案位元組均相符，檢查結果為 `PASS`。[回執說明](skills/stata-workbench-shared-session/references/receipts-rc745.md)

## 架構

![技能安裝程式、負責將 do 檔送入既有 Stata 工作階段的配套擴充套件，以及讀取回執的離線檢查程式](assets/architecture.png)

*圖 2. 鎖定版本的安裝、執行與離線核驗。實線表示請求或操作，虛線表示讀取或傳回結果。*

- **安裝操作指南。** `scripts/install.py` 讀取 `runtime-compatibility.json`，預演 Claude、Codex 與 `.agents` 的技能入口變更。套用計畫時，安裝程式會將指南與檢查程式複製到版本目錄。配套擴充套件及具授權的 Stata 須另行安裝。
- **在既有工作階段執行。** 配套執行環境提供 `tools/shared_stata.py`。確認目標視窗與後端就緒後，用戶端最多向該視窗的本機回環端點送出一次 `POST /run-command`。事前檢查未通過時可能一次也沒送出；執行結果不明時不會自動重送。[鎖定版本的用戶端](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L160)
- **核對回執。** `scripts/rc745_receipt_check.py` 比對 `wire-request.json`、`response.json`、`result.json` 與 `run.log`。若以檔案模式執行並留下原始碼證據，還會將 `runtime-execution.do` 的雜湊值與位元組數和 `execution-source.json` 相互核對。通過代表執行紀錄與身分核對一致。統計結果仍須由分析者解讀。[檢查程式](scripts/rc745_receipt_check.py)

<a id="install"></a>

## 安裝 skill

**交給 agent**

> 請讀 https://github.com/lzhs1995/stata-workbench-shared-session-skill 的 AGENTS.md，先以預覽模式執行安裝器，把打算更動的 skill 路徑給我看，確認前不要套用。

安裝與 runtime 分開：它不會更新 Workbench、重啟 backend，也不會聯絡別的 agent。

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
# 先看它打算做的改動，再執行：
python3 -B scripts/install.py --prefix /absolute/skill-storage --apply
```

安裝器把 skill 和回執檢查腳本複製到 `<prefix>/<skillVersion>/`，再把 Claude、Codex 和
`.agents` 的 skill 路徑指向它。原有路徑保留為帶時間戳記的備份；已有的版本目錄永遠不會被覆蓋。

<a id="boundaries"></a>

## 限制

- skill 不包含 runtime，只能在使用者已在執行的 Stata Workbench Shared Session 裡使用。
- 平台結果指 `runtime-compatibility.json` 鎖定的 runtime：macOS arm64 與 Windows 11 x64 以發布的 VSIX 測過；macOS Intel 與 Windows Server 2022 只有 CI；Windows 10、Windows on ARM 與 Linux 未驗證。
- 安裝器的合成測試在 Ubuntu 與 macOS CI 上執行；Windows 上的安裝不在 CI 範圍內。
- 目前的 agent 檢查是閱讀測試：Claude Code 子 agent 與 Codex 工作階段閱讀 SKILL.md 0.1.0-dev.7 後，在 10 題操作測驗中得 19/20 與 17/20（及格線 16，安全題不得零分）。各 agent 產品透過已安裝路徑的實際執行，以及 Claude Code、Codex 以外的 agent，都還沒檢查。
- 第一次執行前，先讀 [AGENTS.md](AGENTS.md) 的「Before you run anything」一節。

<a id="checks"></a>

## 檢查

```sh
python3 -B -m unittest discover -s tests
# 有鎖定 tag 的 runtime checkout 時：
STATA_WORKBENCH_RUNTIME=/abs/runtime python3 -B -m unittest discover -s tests
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/runtime
# 再用發布的 VSIX 核對它的鎖定值：
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/runtime --vsix /abs/stata-workbench-shared-session-0.1.3-rc.7.45.vsix
```

以下情況 `runtime_contract_check.py` 判失敗：SKILL.md、references、任一 README 或 AGENTS.md
提到了鎖定 runtime 沒有的用戶端選項或 `stata-workbench.*` 命令；鎖定值與 checkout 不一致（版本、
tag、bundle、用戶端常數，runtime 目錄是 git checkout 時還有 tag 對應的提交）；什麼都沒檢查到。
`vsixSha256` 只和 `--vsix` 給出的檔案比對。沒能比對的鎖定值列在 `notChecked` 裡。

不加 `--vsix`、且 runtime 目錄是 git checkout 時，檢查通過的 JSON 包含以下欄位（節選）：

```json
{
  "verdict": "PASS",
  "pins": {
    "versionMatchesPackage": true,
    "tagMatchesVersion": true,
    "bundleSha256MatchesCheckout": true,
    "clientPinsMatch": true,
    "commitMatchesCheckout": true
  },
  "notChecked": [
    "runtime.vsixSha256"
  ]
}
```

完整輸出還會列出檢查的選項數、命令數和讀過的每個 Markdown 檔，結尾是 `"problems": []`。有 runtime checkout 時，單元測試結尾為 `Ran 38 tests` 與 `OK`。

本存放庫只有操作指南、離線檢查器和合成測試。不要加入研究資料、回執、私人備份或憑證。

## 相關專案

![圖 3. 本技能指定配套的 Shared Session 執行環境，由執行環境呼叫 Stata 後端。下方列出同系列的 Next 與獨立專案 Stata-AI-Skill。](assets/related-projects.png)

核查於臺北時間 2026-12-08 19:14。GitHub 將本技能及下列四個專案均標為非 fork。表中 GitHub 標為 `AGPL-3.0` 的三個專案，其套件清單均註明 `AGPL-3.0-or-later`。

### Workbench 系列

| 專案與原始碼 | 與本技能的關係 | 星標 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [lzhs1995/stata-workbench-shared-session](https://github.com/lzhs1995/stata-workbench-shared-session) | 配套擴充套件。其用戶端把 do 檔送進 VS Code 已開啟的可見工作階段。本技能指定 `v0.1.3-rc.7.45`。 | 1 | `AGPL-3.0` | [2026-12-07 22:50:17](https://github.com/lzhs1995/stata-workbench-shared-session/commit/634ae2b41f6383264c45aa1cd93444f05e4678ad) |
| [lzhs1995/stata-workbench-next](https://github.com/lzhs1995/stata-workbench-next) | 同系列的開發預覽版，使用獨立的擴充套件 ID 並單獨發行。 | 0 | `AGPL-3.0` | [2026-12-07 04:16:34](https://github.com/lzhs1995/stata-workbench-next/commit/3928dd01432f9be4289ca3bab43bf8b7e870e7df) |

[相容版本](runtime-compatibility.json) · [單次提交](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L195) · [擴充套件識別碼](https://github.com/lzhs1995/stata-workbench-next/blob/3928dd01432f9be4289ca3bab43bf8b7e870e7df/package.json#L2-L8)

### 外部專案

| 專案與原始碼 | 與本技能的關係 | 星標 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [ZihaoVistonWang/Stata-AI-Skill](https://github.com/ZihaoVistonWang/Stata-AI-Skill) | 直接對照。兩個專案都讓 agent 呼叫 Stata。該專案的 Rust 服務透過本機迴路介面接收 `POST /execute`，預設連接埠為 19522。 | 4 | `MIT` | [2026-08-20 13:00:38](https://github.com/ZihaoVistonWang/Stata-AI-Skill/commit/8ed19243fbb4864b6177b5a855de14fda55771c7) |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) | 透過配套擴充套件使用的間接相依套件。指定的執行環境使用 `mcp-stata==1.26.1`。上游 `main` 宣告版本為 3.3.0，並提供 MCP 服務的命令列入口。 | 92 | `AGPL-3.0` | [2026-05-11 08:17:45](https://github.com/tmonk/mcp-stata/commit/a2f9c4abc2c7662e73684f8cf954895c6806ea27) |

[執行端點](https://github.com/ZihaoVistonWang/Stata-AI-Skill/blob/8ed19243fbb4864b6177b5a855de14fda55771c7/src/main.rs#L927) · [服務入口](https://github.com/tmonk/mcp-stata/blob/a2f9c4abc2c7662e73684f8cf954895c6806ea27/pyproject.toml#L55) · [執行環境約束](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/examples/platform-acceptance/service-constraints.txt#L29-L30)

本節比較未複製這兩個外部專案的程式碼。

### 作者的其他專案

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench)：RStudio 智慧代理工作臺，含 ClaudeR 連線、compareGroups 表格與成對 CMAverse 中介分析。
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes)：Mplus 教學筆記與合成示例。
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner)：以證據追溯精煉論文，用 NotebookLM 審閱凍結 PDF 並在本地核驗。

[MIT 授權](LICENSE)
