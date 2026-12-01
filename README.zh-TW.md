# Stata Workbench Shared Session — 操作 skill

[English](README.md) | [简体中文](README.zh-CN.md) | 繁體中文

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

[觀看 Agent 使用共享工作階段 skill](https://www.youtube.com/watch?v=A7YuiUoPKx4)，對 Stata 已載入的資料執行 do 檔、讀取執行回執，再停止第二項工作。

## 安裝與檢查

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

[rc.7.45 歷史指南](archive/rc745/README.md) 與 checker 不屬於此候選路線；舊證據不能
當作 0.2.1 驗收。勿提交研究資料、日誌、私密回執、憑證或本機身分。
