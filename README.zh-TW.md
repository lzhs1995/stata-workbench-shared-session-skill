<div align="center">

<img src="media/icon.png" alt="操作 skill 圖示：帶勾號的指南頁" width="96">

# Stata Workbench Shared Session — 操作 skill

**讓 agent 在你已有的 Stata Workbench Shared Session 裡執行 Stata：你和 agent 共用同一個可見的工作階段，每次執行都留下回執。**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
[![Runtime v0.2.1](https://img.shields.io/badge/runtime-v0.2.1-39744b)](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.2.1)

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文

[觀看示範](#demo) · [功能](#功能) · [架構](#架構) · [安裝與檢查](#install) · [限制](#boundaries) · [相關專案](#相關專案) · [更新紀錄](#更新紀錄) · [引用](#引用) · [Star 歷史](#star-歷史)

<img src="assets/hero.svg" alt="示意圖：runtime v0.2.1 與 skill 0.1.0-dev.10 的日常路線。使用者在普通 VS Code 視窗用 Cmd/Ctrl+Shift+D 執行 .do 檔、用 Cmd/Ctrl+Shift+C 開啟 Stata Terminal，基準迴歸留在記憶體；Claude Code、Codex、Gemini、Copilot、OpenCode 透過 tools/workbench_agent.py（sessions、status、run 或 propose-edit、reconcile 或 continue）經本機 127.0.0.1 橋接與 Bearer 驗證進入同一佇列；使用者在同一個可見的 Stata Terminal 看即時輸出，可按 Stop（STOPPED_NO_RETRY），對差異提案（只寫檔案、不執行）選擇接受或拒絕，每次執行都留下本機工作流程回執" width="900">

</div>

本版 **0.1.0-dev.10**（[預發行](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.10)）對應普通視窗
**Shared Session [v0.2.1](https://github.com/lzhs1995/stata-workbench-shared-session/releases/tag/v0.2.1)**。
[runtime-compatibility.json](runtime-compatibility.json) 鎖定發行 tag、commit 和 bundle/VSIX SHA，
並列出已審的驗收證據。dev.10 打包的 SKILL.md 仍沿用發行前的「0.2.1 candidate / pending」措辭；
兩者不一致時以相容紀錄為準。

> **雙工具相容 · 零猶豫四級 Stata 路由顧問（`scripts/stata_route_advisor.py`，零收錄任何外部閉源二進位檔）：** 啟動任何 Stata 引擎前，AI Agent 先執行純標準函式庫靜態路由顧問（`dispatch=false`）：將 `.dta`（`117–121`）二進位表頭與雜湊核驗分流至 **`TIER_0`**（Python 零引擎）；將隔離沙盒根下 `< 10` 條無副作用唯讀原生 GUI 快查（單次 `< 30,000 ms`、`< 262,144` UTF-8 位元組、零寫盤）分流至 **`TIER_1`**（本機已安裝 `mhjung0822/stata-mcp 0.15.0` 時啟用，須遵守[六條輕模式護欄](skills/stata-workbench-shared-session/references/mhjung-light-mode-guardrails.md)，未安裝自動回退 `TIER_2`）；將寫盤/導圖、`putdocx`、`log close`、`>= 262,144 B` 或 `>= 30,000 ms`、多 `frame` 合併、`estimates` 模型鏈、`Stop` 狀態還原與 `propose-edit` 唯寫 Diff 審閱分流至 **`TIER_2`**（**Stata Workbench Shared Session**）；將凍結無頭批次、`set sortseed`、`set maxvar >= 3000` 與 R/Mplus 管線分流至 **`TIER_3`**（詳見[跨調查實證分流案例](skills/stata-workbench-shared-session/references/empirical-routing-cases.md)與[三大縱向調查四級路由實證基準報告](docs/EMPIRICAL-ROUTING-BENCHMARK-2026-12.md)）。

先讀 [agent 入口](AGENTS.zh-CN.md)、[SKILL.md](skills/stata-workbench-shared-session/SKILL.md)
及 [macOS/Windows 範例](skills/stata-workbench-shared-session/references/daily-workflow.md)。
以 `code --locate-extension lzhs1995.stata-workbench-shared-session` 找到已安裝擴充套件的
`tools/workbench_agent.py`。使用者手動啟動指定普通視窗，預設不自動啟動 Stata；最多兩個
工作階段，同 profile 的兩視窗也計入，每個工作階段內循序執行。

七個命令為 sessions/status/run/stop/propose-edit/reconcile/continue。明確選定 sessionId，
保存原 workflow/回執；結果未知不得重試。dirty/version/SHA 檢查與人工 diff Accept 保護
來源檔；Accept 只寫檔，Stop/Accept 後不自動執行。continue 需要新的使用者意圖及明確
選定的已儲存階段檔。[雙語 host 規則](skills/stata-workbench-shared-session/references/host-entry.md)
是操作指引，不是 OS 寫入沙箱；五個 host 只做過唯讀檢查（見[限制](#boundaries)），也不宣稱安裝原生鉤子。


技能版本 0.1.0-dev.10 面向 0.2.1 Stop 綁定修復，驗收紀錄見[限制](#boundaries)。查詢與修改命令請參閱[操作指南](skills/stata-workbench-shared-session/SKILL.md)。

精確版本身分以 runtime-compatibility.json 為準；dev.9/0.2.0 的 Stop 雙 ID 缺陷保留為歷史，舊驗收不自動轉給本版。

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

00:50.012，Workbench 通知已停止請求，並說明若執行前有檢查點便已還原；狀態列顯示 `Stata: IDLE`。另列的 `evidence/offline-check.json` 摘錄對應**較早檢查分數的那次執行**：紀錄檔雜湊與實際執行的檔案位元組均相符，檢查結果為 `PASS`。[回執說明](archive/rc745/references/receipts-rc745.md)

## 架構

![技能安裝程式、負責將 do 檔送入既有 Stata 工作階段的配套擴充套件，以及讀取回執的離線檢查程式](assets/architecture.png)

*圖 2. 鎖定版本的安裝、執行與離線核驗。實線表示請求或操作，虛線表示讀取或傳回結果。*

圖 2 與下列說明為歷史 rc.7.45 路線。0.2.1 路線改用已安裝擴充套件的 `tools/workbench_agent.py` 取代 `tools/shared_stata.py`，rc.7.45 checker 不隨目前 skill 安裝；見 [SKILL.md](skills/stata-workbench-shared-session/SKILL.md) 與 [rc.7.45 紀錄](archive/rc745/README.md)。

- **安裝操作指南。** `scripts/install.py` 讀取 `runtime-compatibility.json`，預演 Claude、Codex 與 `.agents` 的技能入口變更。套用計畫時，安裝程式會將指南與檢查程式複製到版本目錄。配套擴充套件及具授權的 Stata 須另行安裝。
- **在既有工作階段執行。** 配套執行環境提供 `tools/shared_stata.py`。確認目標視窗與後端就緒後，用戶端最多向該視窗的本機回環端點送出一次 `POST /run-command`。事前檢查未通過時可能一次也沒送出；執行結果不明時不會自動重送。[鎖定版本的用戶端](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L160)
- **核對回執。** `scripts/rc745_receipt_check.py` 比對 `wire-request.json`、`response.json`、`result.json` 與 `run.log`。若以檔案模式執行並留下原始碼證據，還會將 `runtime-execution.do` 的雜湊值與位元組數和 `execution-source.json` 相互核對。通過代表執行紀錄與身分核對一致。統計結果仍須由分析者解讀。[檢查程式](scripts/rc745_receipt_check.py)

<a id="install"></a>

## 安裝與檢查

**交給 agent**

> 請讀 https://github.com/lzhs1995/stata-workbench-shared-session-skill 的 AGENTS.md，先以預覽模式執行安裝器，把打算更動的 skill 路徑給我看，確認前不要套用。

```sh
python3 -B scripts/install.py --prefix /absolute/skill-storage
python3 -B -m unittest discover -s tests -p 'test_daily_*.py' -v
python3 -B -m unittest discover -s tests -p 'test_install.py' -v
python3 -B scripts/runtime_contract_check.py --runtime-root /abs/candidate --guide-only
```

預設只列計畫。dev.10 的相容紀錄已鎖定，明確要求安裝時加 `--apply`；紀錄仍為 pending 時，
`--apply` 在寫入前拒絕。安裝器只驗證紀錄結構，不等於本機執行環境或平台驗收。安裝版本不可覆蓋，
原路由備份不放在技能掃描目錄；不安裝擴充套件或 licensed runtime，也不啟動研究工作階段。
guide-only 只檢查文件介面；最終檢查須提供精確 checkout 和 `--vsix` 對應檔案，見
[英文說明](README.md#checks-and-final-pinning)。

<a id="boundaries"></a>

## 限制

- skill 不包含 runtime，只能在使用者已在執行的 Stata Workbench Shared Session 裡使用。
- 0.2.1 的驗收紀錄在 `runtime-compatibility.json`。macOS 上由使用者與 agent 共用同一工作階段完成四個情境：共用記憶體、Stop 後繼續、diff 提案、關閉一個視窗而另一個視窗保留工作階段。Windows 通過部署、skill 測試和雙視窗實測。Codex、Claude Code、Gemini（Antigravity）、OpenCode、Copilot 各自只經已安裝用戶端執行了唯讀的 `sessions` 與 `status`。[rc.7.45 紀錄](archive/rc745/README.md) 的平台結果不適用於 0.2.1。
- 安裝器的合成測試在 Ubuntu 與 macOS CI 上執行；Windows 上的安裝不在 CI 範圍內。
- 此前的閱讀測試：Claude Code 子 agent 與 Codex 工作階段閱讀 SKILL.md 0.1.0-dev.7 後，在 10 題操作測驗中得 19/20 與 17/20（及格線 16，安全題不得零分）。五個 agent 產品各自發起的執行、Stop 或修改提案尚未單獨檢查。
- 第一次執行前，先讀 [agent 入口](AGENTS.zh-CN.md)。

[rc.7.45 歷史指南](archive/rc745/README.md) 與 checker 不屬於 0.2.1 路線；舊證據不能
當作 0.2.1 驗收。勿提交研究資料、日誌、私密回執、憑證或本機身分。

<img src="assets/hero-rc745.svg" alt="示意圖：VS Code 編輯器中的使用者，與透過 tools/shared_stata.py --file 提交的 Agent，逐一向同一個可見的 Stata Terminal 送出請求；成功執行留下 runtime-execution.do、run.log 與 result.json，由 scripts/rc745_receipt_check.py 離線核對" width="900">
<br><sub>示意圖為歷史 rc.7.45 路線：agent 用 shared_stata.py 送出已儲存的 do 檔，離線 checker 核對回執。0.2.1 改用已安裝擴充套件的 tools/workbench_agent.py，見 SKILL.md。</sub>

## 相關專案

![圖 3. 本技能指定配套的 Shared Session 執行環境，由執行環境呼叫 Stata 後端。下方列出同系列的 Next 與獨立專案 Stata-AI-Skill。](assets/related-projects.png)

核查於臺北時間 2026-12-08 19:14。GitHub 將本技能及下列四個專案均標為非 fork。表中 GitHub 標為 `AGPL-3.0` 的三個專案，其套件清單均註明 `AGPL-3.0-or-later`。

### Workbench 系列

| 專案與原始碼 | 與本技能的關係 | 星標 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [lzhs1995/stata-workbench-shared-session](https://github.com/lzhs1995/stata-workbench-shared-session) | 配套擴充套件。其用戶端把 do 檔送進 VS Code 已開啟的可見工作階段。skill 0.1.0-dev.10 面向 runtime 0.2.1（見[相容紀錄](runtime-compatibility.json)），舊 `v0.1.3-rc.7.45` 鎖定已封存。 | 1 | `AGPL-3.0` | [2026-12-07 22:50:17](https://github.com/lzhs1995/stata-workbench-shared-session/commit/634ae2b41f6383264c45aa1cd93444f05e4678ad) |
| [lzhs1995/stata-workbench-next](https://github.com/lzhs1995/stata-workbench-next) | 同系列的開發預覽版，使用獨立的擴充套件 ID 並單獨發行。 | 0 | `AGPL-3.0` | [2026-12-07 04:16:34](https://github.com/lzhs1995/stata-workbench-next/commit/3928dd01432f9be4289ca3bab43bf8b7e870e7df) |

[相容版本](runtime-compatibility.json) · [單次提交](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/tools/shared_stata.py#L195) · [擴充套件識別碼](https://github.com/lzhs1995/stata-workbench-next/blob/3928dd01432f9be4289ca3bab43bf8b7e870e7df/package.json#L2-L8)

### 外部專案

| 專案與原始碼 | 與本技能的關係 | 星標 | GitHub SPDX | `main` 最近提交（UTC） |
| --- | --- | ---: | --- | --- |
| [ZihaoVistonWang/Stata-AI-Skill](https://github.com/ZihaoVistonWang/Stata-AI-Skill) | 直接對照。兩個專案都讓 agent 呼叫 Stata。該專案的 Rust 服務透過本機迴路介面接收 `POST /execute`，預設連接埠為 19522。 | 4 | `MIT` | [2026-08-20 13:00:38](https://github.com/ZihaoVistonWang/Stata-AI-Skill/commit/8ed19243fbb4864b6177b5a855de14fda55771c7) |
| [tmonk/mcp-stata](https://github.com/tmonk/mcp-stata) | 透過配套擴充套件使用的間接相依套件。指定的執行環境使用 `mcp-stata==1.26.1`。上游 `main` 宣告版本為 3.3.0，並提供 MCP 服務的命令列入口。 | 92 | `AGPL-3.0` | [2026-05-11 08:17:45](https://github.com/tmonk/mcp-stata/commit/a2f9c4abc2c7662e73684f8cf954895c6806ea27) |

[執行端點](https://github.com/ZihaoVistonWang/Stata-AI-Skill/blob/8ed19243fbb4864b6177b5a855de14fda55771c7/src/main.rs#L927) · [服務入口](https://github.com/tmonk/mcp-stata/blob/a2f9c4abc2c7662e73684f8cf954895c6806ea27/pyproject.toml#L55) · [執行環境約束](https://github.com/lzhs1995/stata-workbench-shared-session/blob/fa76d6db5f43a027b45d26e8fed8495a104c60b8/examples/platform-acceptance/service-constraints.txt#L29-L30)

本次更新未複製這兩個外部專案的程式碼。

### 作者的其他專案

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench)：RStudio 智慧代理工作臺，含 ClaudeR 連線、compareGroups 表格與成對 CMAverse 中介分析。
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes)：Mplus 教學筆記與合成示例。
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner)：以證據追溯精煉論文，用 NotebookLM 審閱凍結 PDF 並在本地核驗。

## 更新紀錄

| 版本 | 改動 | 發布日期 |
| --- | --- | --- |
| [0.1.0-dev.10](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.10)（預發布） | 經覆核的 dev.10 操作技能，配套 Stata Workbench Shared Session v0.2.1（請求與終端 run ID 分離、精確服務目標校驗與單次派發 Stop 綁定）。 | 2026-12-09 |
| [0.1.0-dev.5](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases/tag/v0.1.0-dev.5)（預發布） | 複合實證結果鍵、精確宣告儲存格核驗與快取後處理邊界。 | 2026-09-27 |

完整紀錄見 [CHANGELOG.md](CHANGELOG.md)（英文）與 [Releases](https://github.com/lzhs1995/stata-workbench-shared-session-skill/releases)。

## 引用

如果 Stata Workbench Shared Session Skill 對已發表的研究有幫助，請引用：

```text
Lu, R. (2026). Stata Workbench Shared Session Skill (Version 0.1.0-dev.10) [Computer software]. https://github.com/lzhs1995/stata-workbench-shared-session-skill
```

```bibtex
@software{Lu_Stata_Workbench_Shared_2026,
author = {Lu, Ruipeng},
license = {MIT},
month = dec,
title = {{Stata Workbench Shared Session Skill}},
url = {https://github.com/lzhs1995/stata-workbench-shared-session-skill},
version = {0.1.0-dev.10},
year = {2026}
}
```

GitHub 儲存庫側欄的「Cite this repository」按鈕會根據 [CITATION.cff](CITATION.cff) 給出相同的 APA 與 BibTeX 條目。

## Star 歷史

[![Star History Chart](https://api.star-history.com/svg?repos=lzhs1995/stata-workbench-shared-session-skill&type=Date)](https://star-history.com/#lzhs1995/stata-workbench-shared-session-skill&Date)

[MIT 授權](LICENSE)
