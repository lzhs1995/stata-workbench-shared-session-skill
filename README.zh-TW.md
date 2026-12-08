<div align="center">

<img src="media/icon.png" alt="操作 skill 圖示：帶勾號的指南頁" width="96">

# Stata Workbench Shared Session — 操作 skill

**讓 agent 在你已有的 Stata Workbench Shared Session 裡執行 Stata：你和 agent 共用同一個可見的工作階段，每次執行都留下回執。**

[![Skill and receipt controls](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/lzhs1995/stata-workbench-shared-session-skill/actions/workflows/check.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-39744b)](LICENSE)
![Runtime 0.2.1 candidate pending](https://img.shields.io/badge/runtime-0.2.1_candidate_pending-555)

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文

[觀看示範](#demo) · [安裝與檢查](#install) · [限制](#boundaries)

<img src="assets/hero.svg" alt="示意圖：runtime v0.2.1 與 skill 0.1.0-dev.10 的日常路線。使用者在普通 VS Code 視窗用 Cmd/Ctrl+Shift+D 執行 .do 檔、用 Cmd/Ctrl+Shift+C 開啟 Stata Terminal，基準迴歸留在記憶體；Claude Code、Codex、Gemini、Copilot、OpenCode 透過 tools/workbench_agent.py（sessions、status、run 或 propose-edit、reconcile 或 continue）經本機 127.0.0.1 橋接與 Bearer 驗證進入同一佇列；使用者在同一個可見的 Stata Terminal 看即時輸出，可按 Stop（STOPPED_NO_RETRY），對差異提案（只寫檔案、不執行）選擇接受或拒絕，每次執行都留下本機工作流程回執" width="900">

</div>

本版 **0.1.0-dev.10** 對應普通視窗 **Shared Session 0.2.1 candidate**。
精確候選 commit 和 bundle/VSIX SHA 已記錄於
[runtime-compatibility.json](runtime-compatibility.json)；發行 tag 和 live 相容驗收仍為
**pending**。尚未發行或完成此構建的 live 驗收，不提供未確認的 0.2.1 下載連結。

先讀 [agent 入口](AGENTS.zh-CN.md)、[SKILL.md](skills/stata-workbench-shared-session/SKILL.md)
及 [macOS/Windows 範例](skills/stata-workbench-shared-session/references/daily-workflow.md)。
以 `code --locate-extension lzhs1995.stata-workbench-shared-session` 找到已安裝擴充套件的
`tools/workbench_agent.py`。使用者手動啟動指定普通視窗，預設不自動啟動 Stata；最多兩個
工作階段，同 profile 的兩視窗也計入，每個工作階段內循序執行。

七個命令為 sessions/status/run/stop/propose-edit/reconcile/continue。明確選定 sessionId，
保存原 workflow/回執；結果未知不得重試。dirty/version/SHA 檢查與人工 diff Accept 保護
來源檔；Accept 只寫檔，Stop/Accept 後不自動執行。continue 需要新的使用者意圖及明確
選定的已儲存階段檔。[雙語 host 規則](skills/stata-workbench-shared-session/references/host-entry.md)
是操作指引，不是 OS 寫入沙箱；不宣稱各 agent host 已完成實測或安裝原生鉤子。


本機候選技能版本為 0.1.0-dev.10，面向 0.2.1 Stop 綁定修復。目前實際平台與 host 驗收仍 pending。查詢與修改命令請參閱[操作指南](skills/stata-workbench-shared-session/SKILL.md)。

精確候選身分以 runtime-compatibility.json 為準；dev.9/0.2.0 的 Stop 雙 ID 缺陷保留為歷史，舊驗收不自動轉給本版。

<a id="demo"></a>

<a href="https://www.youtube.com/watch?v=A7YuiUoPKx4"><img src="https://i.ytimg.com/vi/A7YuiUoPKx4/maxresdefault.jpg" alt="觀看 Agent 使用共享工作階段 skill" width="560"></a>
<br><sub>Stata 共享會話實測：Codex 回執、退出碼與 Stop 復原（1:30）· English / 繁體中文字幕 · 合成資料</sub>

[觀看 Agent 使用共享工作階段 skill](https://www.youtube.com/watch?v=A7YuiUoPKx4)，對 Stata 已載入的資料執行 do 檔、讀取執行回執，再停止第二項工作。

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

預設只列計畫；pending 時 `--apply` 在寫入前拒絕。主管補齊發行 tag 和已審驗收紀錄後才可按明確
安裝任務執行。安裝器只驗證紀錄結構，不等於本機執行環境或平台驗收。安裝版本不可覆蓋，
原路由備份不放在技能掃描目錄；不安裝擴充套件或 licensed runtime，也不啟動研究工作階段。
guide-only 只檢查文件介面；最終檢查須提供精確 checkout 和 `--vsix` 對應檔案，見
[英文說明](README.md#checks-and-final-pinning)。

<a id="boundaries"></a>

## 限制

- skill 不包含 runtime，只能在使用者已在執行的 Stata Workbench Shared Session 裡使用。
- 0.2.1 候選的平台與 host 驗收仍為 pending，`runtime-compatibility.json` 記錄目前的鎖定值；[rc.7.45 紀錄](archive/rc745/README.md) 的平台結果不適用於 0.2.1。
- 安裝器的合成測試在 Ubuntu 與 macOS CI 上執行；Windows 上的安裝不在 CI 範圍內。
- 目前的 agent 檢查是閱讀測試：Claude Code 子 agent 與 Codex 工作階段閱讀 SKILL.md 0.1.0-dev.7 後，在 10 題操作測驗中得 19/20 與 17/20（及格線 16，安全題不得零分）。各 agent 產品透過已安裝路徑的實際執行，以及 Claude Code、Codex 以外的 agent，都還沒檢查。
- 第一次執行前，先讀 [agent 入口](AGENTS.zh-CN.md)。

[rc.7.45 歷史指南](archive/rc745/README.md) 與 checker 不屬於此候選路線；舊證據不能
當作 0.2.1 驗收。勿提交研究資料、日誌、私密回執、憑證或本機身分。

<img src="assets/hero-rc745.svg" alt="示意圖：VS Code 編輯器中的使用者，與透過 tools/shared_stata.py --file 提交的 Agent，逐一向同一個可見的 Stata Terminal 送出請求；成功執行留下 runtime-execution.do、run.log 與 result.json，由 scripts/rc745_receipt_check.py 離線核對" width="900">
<br><sub>示意圖為歷史 rc.7.45 路線：agent 用 shared_stata.py 送出已儲存的 do 檔，離線 checker 核對回執。0.2.1 候選改用已安裝擴充套件的 tools/workbench_agent.py，見 SKILL.md。</sub>

## 相關專案

- [clauder-rstudio-workbench](https://github.com/lzhs1995/clauder-rstudio-workbench)：RStudio 智慧代理工作臺，含 ClaudeR 連線、compareGroups 表格與成對 CMAverse 中介分析。
- [mplus-methods-notes](https://github.com/lzhs1995/mplus-methods-notes)：Mplus 教學筆記與合成示例。
- [thesis-refiner](https://github.com/lzhs1995/thesis-refiner)：以證據追溯精煉論文，用 NotebookLM 審閱凍結 PDF 並在本地核驗。

[MIT 授權](LICENSE)
