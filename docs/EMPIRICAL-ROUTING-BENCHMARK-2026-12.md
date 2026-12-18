# Empirical 4-Tier Stata Routing Benchmark Across Multi-Wave Longitudinal Surveys (2026-12)
# 多波纵向微观调查四级 Stata 路由实证基准报告（2026-12）

- **Repository**: `https://github.com/lzhs1995/stata-workbench-shared-session-skill` (main branch + `0.1.0-dev.11` candidate)
- **Evaluated Router**: `scripts/stata_route_advisor.py` (`stata-dual-tool-route-advice/1.3`, SHA-256 `6229fcba64c1a8211b12417fe9c982668b3b6ca6e8bd78b572d22c40a1c23a0e`)
- **Runtime Footprint**: Pure Python 3.10+ standard library; **`0` Stata / R / Mplus engines started** during routing evaluation; **`100%` read-only** (`0` byte modifications to any source dataset or script)
- **Data Privacy Scope**: Aggregate structural telemetry only (`release`, row count `N`, column count `K`, byte size, command AST counts, log byte sizes, and wall-clock durations); **`0` individual survey microdata records disclosed**

---

## 1. Executive Summary (English)

Modern AI-assisted Stata workflows face a structural tension between **lightweight read-only data inspection** and **transactional `.do` software engineering**:

1. **Pure metadata & checksum audits** do not need a live Stata license slot at all (`0` engines).
2. **Interactive read-only exploration** (checking Stata 118/119 UTF-8 value labels, extended missing codes `.a`–`.z`, or cross-wave sentinel frequencies) benefits from a low-memory native GUI bridge (`mhjung0822/stata-mcp 0.15.0`, `157.4–157.5 MiB idle, 240.94 MiB post-stress` RAM, busy-state `getHelp`), provided strict side-effect guardrails hold.
3. **Production `.do` construction, multi-frame joins, post-estimation chains, graphics, and iterative debugging** rapidly exceed light-bridge limits (`1 MiB` bridge payload ceiling, post-`log close _all` tail loss, `llm push` clearing active `e()`, macOS GUI PNG `r(1)`, and lack of pre-run checkpoint rollback) and require **`Stata-Workbench v0.2.2`** (`110/110` transactional `Stop` rollback, `64K–2M` & post-`log close _all` lossless logs, macOS PNG/SVG/`putdocx`, and write-only `propose-edit` Diff review).
4. **Frozen full-pipeline rebuilds, ultra-wide panels (`K >= 3,000`), isolated `set sortseed` tie-breaker audits, and latent mixture / Monte Carlo models** belong in headless `stata-mp -b do` or R / `MplusAutomation` pipelines without blocking interactive shared sessions.

To verify whether `scripts/stata_route_advisor.py` enforces these boundaries deterministically without false optimism or unnecessary engine escalation, we benchmarked the sealed `v1.3` router across **three real multi-wave longitudinal family survey workflows** (`CHARLS` 6-wave, `CLASS` 5-wave, and `CFPS` 7-wave studies):

| Empirical Suite | Evaluated Artifacts | `TIER_0` (0-Engine Binary Gate) | `TIER_1` (`mhjung 0.15.0` Light Read-Only) | `TIER_2` (`Workbench v0.2.2` Transactional) | `TIER_3` (Headless Batch / Wide / R-Mplus) | Key Empirical Finding |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Case 1A · Multi-Wave Base Survey `.dta` Header Parity** | **8 `.dta` tables** (`600` to `1,552,822` rows) | **8** (`100.0%`) | **0** (`0.0%`) | **0** (`0.0%`) | **0** (`0.0%`) | `8/8` exact match on `<release>`, `K`, `N`, bytes, and SHA-256 against `harmonized_check.py`; explicitly sets `value_label_definitions_checked=false` & `observation_rows_decoded=false`. |
| **Case 1B · Cold-Start Routing & Admission Matrix** | **31 probes** (`M01–M31`) | **9** (`29.0%`) | **4** (`12.9%`) | **14** (`45.2%`) | **4** (`12.9%`) | `31/31` exact match: catches `262,144 B` (`256 KiB`) & `30,000 ms` equality boundaries, `tab ..., gen()` & `bysort` hidden mutations, `live_engines == 2` admission blocks (`rc=4`), and `mhjung`-absent clean fallback. |
| **Case 2A · Cross-Survey Bridge `.dta` Lifecycle Matrix** (Dual-Tool Host) | **24 runs** (`4` bridge `.dta` × `6` stages) | **4** (`16.7%`) | **8** (`33.3%`) | **8** (`33.3%`) | **4** (`16.7%`) | Disqualifies `Tier 0` immediately when primary-key uniqueness (`isid`), `label list`, or `.d/.m/.r` extended missing codes are requested; escalates to `Tier 2` at `256 KiB` or multi-frame/PNG/`putdocx`. |
| **Case 2B · Same 24 Runs on Clean Host Without `mhjung`** | **24 runs** | **4** (`16.7%`) | **0** (`0.0%`) | **16** (`66.7%`) | **4** (`16.7%`) | `8/8` `Tier 1` tasks degrade gracefully to `Tier 2` via `MHJUNG_BINARY_ABSENT_FALLBACK_TO_TIER2` with `0` errors. |
| **Case 2C · Paired Validation `.do` Probes** | **3 `.do` scripts** | **0** (`0.0%`) | **1** (`33.3%`) | **2** (`66.7%`) | **0** (`0.0%`) | Pure 7-command read-only probe hits `Tier 1`; a read-only script containing `set linesize 255` escalates to `Tier 2` (`HAS_LOG_OR_SESSION_RESET`) in `v1.3` to prevent mutating live shared GUI settings. |
| **Case 3A · 48-Stage Longitudinal Panel `.do` Pipeline** (Interactive Build/Audit) | **48 stages** (`244` compiled `.do` files) | **0** (`0.0%`) | **0** (`0.0%`) | **48** (`100.0%`) (`244/244` `.do`) | **0** (`0.0%`) | **`0/48` real data-construction stages fit in `Tier 1`**: `48/48` write files, `44/48` use `frame`, `37/48` run `merge`, `36/48` run `log close`, `34/48` (`70.8%`) log `>= 256 KiB`, and **`22/48` (`45.8%`) exceed `1 MiB` (`BRIDGE_LIMIT_1MIB`)** (median `965.2 KiB`, max `130.48 MiB`). |
| **Case 3B · 48-Stage Pipeline Under Frozen Full-Chain Replay** (`--frozen-batch`) | **48 stages** | **0** (`0.0%`) | **0** (`0.0%`) | **0** (`0.0%`) | **48** (`100.0%`) | Once signed off in `Tier 2`, `48/48` stages transition cleanly to `Tier 3` unattended batch replay. |
| **Case 3C · Full Census of 315 Unique Pipeline `.dta` Tables** (Read-Only Probe Mode) | **315 `.dta` tables** (`18` raw + `297` outputs) | *(Header mode: `315/315` `TIER_0`)* | **306** (`97.14%`) | **0** (`0.0%`) | **9** (`2.86%`) | From the first `4 KiB` binary header alone, the router routes `306` normal-width tables (`K <= 2,720`) to `Tier 1` and escalates **`9` ultra-wide LTA panel tables (`K = 3,514..3,522 >= 3,000`) directly to `Tier 3`** (`WIDE_DTA_NVAR_GE_3000`). |

---

## 2. 四级路由契约与量化边界总表（4-Tier Routing Contract）

`scripts/stata_route_advisor.py`（`stata-dual-tool-route-advice/1.3`）在不启动任何统计引擎的前提下，通过字符级 Stata 词法分析器（支持嵌套复合引号 `` `"..."' ``、嵌套块注释 `/* ... */`、`///` 行尾续行与 `#delimit ;`）、DTA 117–121 首尾二进制块解析及宿主机资源门禁，将任意任务确定性映射至以下四级：

| 路由层级 | 推荐工具 / 执行引擎 | 实证甜点区（Sweet Spot） | 硬性升档或阻断门禁（Fail-Closed Escalation / Block） |
| --- | --- | --- | --- |
| **`TIER_0`** | Python 标准库二进制 DTA 核验（`stata_route_advisor.py` / `harmonized_check.py`，**0 引擎**） | 毫秒级核验 DTA 117–121 `<release>`、变量数 `K`、观测数 `N`、`SHA256SUMS`、CSV 映射契约与范围卡（`0 MiB` Stata 内存）。 | 显式输出 `value_label_definitions_checked=false` 与 `observation_rows_decoded=false`；凡涉及主键唯一性（`isid`）、中文值标签真值（`label list`）、扩展缺失码（`.a–.z`）、特殊哨兵码或非空 `strL` GSO 块 -> **立即阻断 `Tier 0` 并升入 `Tier 1/2`**。 |
| **`TIER_1`** | **`mhjung0822/stata-mcp 0.15.0`**（独立沙盒目录原生 `StataMP` GUI） | 严格 `< 10` 条纯白名单只读命令、单次预计耗时 **`< 30,000 ms`** 且输出 **`< 262,144 UTF-8 B`（`256 KiB`）** 的频数/值标签/哨兵码快查 + 忙态离线 `getHelp`（实测内存 `157.4–157.5 MiB idle, 240.94 MiB post-stress`）。 | **等号一律归重**：预计字节 `>= 262,144 B`、耗时 `>= 30,000 ms`、缺省保守上界、命令数 `>= 10`、任何写盘（`save`/`export`/`postfile`）、导图/报告（`graph export`、`putdocx`）、会话/日志修改（`log close`、`set`、`clear`）、隐式内存改动（`bysort`、`tab, gen()`）、`frame`、`estimates store`/回归模型、需 `Stop` 回滚或 `.do` Diff 审阅 -> **立即升入 `Tier 2`**（未安装 `mhjung` 时自动无感回落 `Tier 2`）。 |
| **`TIER_2`** | **`Stata-Workbench`**（目标基准 `v0.2.2` 候选版；当前 `main` 契约锁定已发布 `v0.2.1`，`0.1.0-dev.11` 待签绑定 `v0.2.2`） | 交互式 `.do` 研发与排障、多帧（`frame`/`frlink`）夫妻与家庭配对、`estimates store` 模型链、`110/110` 事务级 `Stop` 状态还原、`64K–2M` 及 `log close _all` 后保尾日志、macOS PNG/SVG/`putdocx`、只写 `propose-edit` Diff 审阅。 | 脚本已全链冻结需无人值守重跑、宽表 `K >= 3,000` 或 `set maxvar >= 3000`、`set sortseed` 独立进程并列稳定性审计，或转入下游潜类别/成对 Bootstrap 混合建模 -> **分流至 `Tier 3`**。 |
| **`TIER_3`** | **无头 `stata-mp -b do`** 或 **R / Mplus 跨语言管线** | 冻结单入口批处理（`datasignature` 前置 `set linesize 255`）、超宽面板（`K >= 3,000`）、独立进程边界 `set sortseed` 多轮对照，以及 R `MplusAutomation`（LPA / LTA / MS-LTA / 成对 Monte Carlo APIMeM）。 | ① 全局并发活 Stata 引擎已达上限（`live_engines_active >= 2`）时阻断 `Tier 1–3`（`rc = 4`）；② 数据卷可用空间 `<= 20 GB`（`20,000,000,000 B`）时阻断 `Tier 2`、`Tier 3` 及任何写盘请求（`BLOCKED_NO_DISPATCH`，`rc = 4`），纯 `Tier 0` 免引擎与有轻量后端的纯只读 `Tier 1` 建议不受磁盘写门禁误拦。 |

---

## 3. 案例一：多波调查底表冷启动与跨技能契约实证（8 张真实底表 + 31 项分流矩阵）

### 3.1 八张跨波纵向调查底表二进制头零引擎对账（`8/8 EXACT PASS`）

在不启动任何 Stata 进程的情况下，使用 `stata_route_advisor.py` 与和谐化质控工具 `harmonized_check.py headers` 对覆盖三套全国纵向家庭调查（`CLASS` 5 波、`CHARLS` 6 波、`CFPS` 7 波，跨度 `36 KB` 至 `217.5 MB`、`600` 行至 `1,552,822` 行）的 **8 张真实 Stata 118 `.dta` 底表**进行交叉核验：

| 编号 | 调查底表角色 | DTA 版本 | 观测数 (`N`) | 变量数 (`K`) | 文件大小 (`Bytes` / `MiB`) | 非空 `strL` 提示 | 值标签 / 观测行已解码 | 双工具二进制头对账 |
| :---: | --- | :---: | ---: | ---: | ---: | :---: | :---: | :---: |
| `T0-1` | 两波平衡面板冷启动冒烟切片（`2W` 纵向长表） | `118` | `600` | `10` | `36,699` (`0.035 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-2` | 老年追踪调查五波和谐化个人长表（`5W Person`） | `118` | `57,469` | `99` | `9,984,060` (`9.522 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-3` | 老年追踪调查五波和谐化子女关系长表（`5W Child-Slot`） | `118` | `142,068` | `30` | `11,965,348` (`11.411 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-4` | 健康与养老追踪六波和谐化核心个人面板（`6W Core`） | `118` | `158,658` | `218` | `105,982,490` (`101.073 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-5` | 健康与养老追踪六波和谐化子女长表（`6W Child-Slot`） | `118` | `1,552,822` | `64` | `217,493,322` (`207.418 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-6` | 家庭追踪调查七波和谐化个人长表（`7W Person`） | `118` | `236,241` | `41` | `28,390,079` (`27.075 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-7` | 单波原始多子女模块只读底表（`Raw Wave-A`） | `118` | `11,418` | `211` | `35,391,159` (`33.752 MiB`) | `false` | `false / false` | **EXACT PASS** |
| `T0-8` | 单波原始辅助模块只读底表（`Raw Wave-B`） | `118` | `1,984` | `254` | `6,487,134` (`6.187 MiB`) | `false` | `false / false` | **EXACT PASS** |

### 3.2 冷启动 31 项边界与反例分流矩阵（`M01–M31` `31/31 PASS`）

针对零上下文冷启动 Agent 最易误判的隐式副作用、等号阈值、宿主机缺省回退与并发配额门禁，实跑 **31 项标准化用例**：

| 用例组 | 测试场景与边界构造 | 实测路由 | 裁决状态 (`rc`) | 命中规则与工程防呆意义 |
| --- | --- | :---: | :---: | --- |
| `M01–M08` | 上述 8 张真实调查底表纯表头、SHA-256 与范围卡核验 | **`TIER_0`** | `ALLOW` (`0`) | 零引擎秒级放行，不消耗 2 席并发活 Stata 配额 |
| `M09–M11` | 表头核验意图混入 `label list`、特殊哨兵码 `9` 或扩展缺失码 `.d .r` 频数 | **`TIER_1`**（无 `mhjung` 自动回落 **`TIER_2`**） | `ALLOW` (`0`) | 触发 `TIER0_DISQUALIFIED_NEEDS_OBSERVATION_OR_LABEL_DECODE`，严防“只读表头就谎称个案标签无误” |
| `M12–M14` | 7 条纯只读命令（有界 `<30s, <256KiB` vs 省略保守上界 vs 无 `mhjung` 宿主） | 有界 **`TIER_1`** / 缺省上界 **`TIER_2`** | `ALLOW` (`0`) | 省略耗时或字节上界立即触发 `MISSING_CONSERVATIVE_UPPER_BOUNDS_FOR_TIER1` 保守升档 |
| `M15–M17` | 精确数值边界：`29,999 ms & 262,143 B` vs `262,144 B`（`256 KiB`） vs `30,000 ms` | `M15` **`TIER_1`**；`M16/M17` **`TIER_2`** | `ALLOW` (`0`) | 验证严格小于号（`<`）：恰等于 `256 KiB` 或 `30 s` 均归重升入 `Stata-Workbench` |
| `M18–M20` | 伪只读陷阱：`tab var wave, gen(d)`、`bysort id (wave): count`、恰达 `10` 条只读命令 | **`TIER_2`** | `ALLOW` (`0`) | 精准拦截选项生成列、前缀改变内存物理行序（污染 `c(changed)` / 后续依赖行序逻辑）与命令条数越界 |
| `M21` | `frame` + `save` + `graph export .png` + `putdocx` + `log close _all` + `estimates store` + `Stop` 回滚 + Diff 门禁 | **`TIER_2`** | `ALLOW` (`0`) | 14 条重型规则联合命中，`disallowed_tiers.TIER_1` 完整列举全部 6 类阻断原因 |
| `M22–M23` | 嵌套调用 `do "helper_clean.do"` 子脚本；无 `.do` 且仅给模糊自然语言意图 | **`TIER_2`** | `REVIEW_REQUIRED` (`3`) | 子脚本未展开或意图不明时拒绝盲放 `Tier 1`，强制升 `Tier 2` 并挂人工/Agent 复核标志 |
| `M24–M27` | 两波四类 `MS-LTA` 识别检查（自由度不足自动回退标准 LTA）、`--frozen-batch`、`set sortseed 1`、`set maxvar 12000` | **`TIER_3`** | `ALLOW` (`0`) | 潜类别转移模型、独立进程排序种子重放与超宽表内存配置统一归入 `Tier 3` |
| `M28–M31` | 全局活引擎已满（`live=2`）申办 `Tier 2` vs 申办 `Tier 0`；CLI 与 JSON 配额冲突防松弛；非法负预算 `-1` | `M28/M30` **`TIER_2`** 阻断；`M29` **`TIER_0`** 放行 | `BLOCKED` (`4` / `2`)；`M29` `ALLOW` (`0`) | 双机 `<= 2` 引擎满载时硬拦新 Stata 派发（`rc=4`），但纯 `Tier 0` 二进制门禁不占席位继续畅通 |

### 3.3 跨技能解耦式软衔接契约（`data-harmonized` & `mplusautomation-guide`）

基于案例一验证，`stata-workbench-shared-session` 与上下游技能保持**零强耦合软衔接**（不破坏无 Stata 机器的 R `haven` / `pyreadstat` 回退链路）：
- **上游多波数据和谐化（`data-harmonized`）**：`S0` 表头/校验和与四道门禁保持纯标准库 `Tier 0`；有 Stata 宿主上 `S1/S2` 原题中文值标签、扩展缺失码与 `char [crosswave_note]` 快查优先走 `Tier 1`；`S3–S6` 建库写盘、多帧核对与图表验收走 `Tier 2`；冻结全量复现走 `Tier 3`。
- **下游潜变量与成对混合建模（`mplusautomation-guide`）**：交互排查上游 `.dta -> .csv/.dat` 样本筛选或键并列时走 `Tier 1/2`；正式多轮 `set sortseed` 串行对照强制走 `Tier 3` 独立无头进程（防止共享会话连续运行推进 `c(sortrngstate)`）；潜类别/潜转移（LPA/LTA/MS-LTA）与成对中介估计保持在 R `MplusAutomation` 管线。

---

## 4. 案例二：三库夫妻配对与双系代际桥接数据实证（4 张桥接 `.dta` × 6 生命周期 = 24 次实跑 + 3 份成对 `.do`）

### 4.1 四张跨调查桥接 `.dta` 二进制头画像（`Tier 0` 实测）

案例二覆盖三套全国调查的夫妻成对（Actor–Partner）与双系代际支持（夫侧/妻侧父母与老年父母镜像）4 张 Stata 118 UTF-8 桥接表：

| 桥接表代号 | 分析单位与覆盖调查范围 | DTA 版本 | 观测数 (`N`) | 变量数 (`K`) | 体积 (`MiB`) | 非空 `strL` |
| :---: | --- | :---: | ---: | ---: | ---: | :---: |
| `Bridge-1` | 家庭追踪多波夫妻成对基准表（含成对 `2N` 标准化列） | `118` | `9,121` | `84` | `5.231` | `false` |
| `Bridge-2` | 健康与养老四波夫妻双系父母健在与上行转移表 | `118` | `32,068` | `89` | `18.623` | `false` |
| `Bridge-3` | 健康与养老三波共同受访老年夫妻子女关系满意度表 | `118` | `21,127` | `34` | `5.562` | `false` |
| `Bridge-4` | 三套调查 `60+` 老年父母代际关系统一镜像总表 | `118` | `149,049` | `43` | `41.394` | `false` |

### 4.2 `4 × 6 = 24` 全生命周期分流矩阵与无 `mhjung` 宿主平滑回退验证

对全部 4 张桥接 `.dta` 逐一施测从 `S0` 出厂核验到 `S6` 下游成对建模的 6 类真实科研工序（双工具宿主机 vs 未安装 `mhjung` 的洁净宿主机对照）：

| 工序代号 | 真实科研生命周期任务 | 4 表命中率 | 双工具宿主机路由 | 无 `mhjung` 洁净回退路由 | 关键触发规则 (`triggered_rules`) |
| :---: | --- | :---: | :---: | :---: | --- |
| `C2-W1` | `S0` 二进制表头 / SHA-256 / 范围卡门禁核验 | `4 / 4` | **`TIER_0`** | **`TIER_0`** | *(纯二进制表头放行，0 引擎)* |
| `C2-W2` | `S1` 表头意图混入主键唯一性 `isid`、值标签 `label list` 与 `.d .m .r` 扩展缺失漏斗 | `4 / 4` | **`TIER_1`** | **`TIER_2`** | `TIER0_DISQUALIFIED_NEEDS_OBSERVATION_OR_LABEL_DECODE`（无 `mhjung` 时追加 `MHJUNG_BINARY_ABSENT_FALLBACK_TO_TIER2`） |
| `C2-W3` | `S1/S2` 日常只读跨波频数与特殊码快查（`<10` 命令、`5,000 ms`、`48 KiB`） | `4 / 4` | **`TIER_1`** | **`TIER_2`** | *(纯 Tier 1 白名单放行)* |
| `C2-W4` | 轻重字节等号边界：同一只读探查预计输出恰为 `262,144 B`（`256 KiB`） | `4 / 4` | **`TIER_2`** | **`TIER_2`** | `EXPECTED_OUTPUT_BYTES_GE_262144` |
| `C2-W5` | `S3–S5` 多帧夫妻配对 `merge`、`save` 写盘、`estimates store`、导出 PNG 与 `putdocx`、`Stop` 回滚与 Diff 门禁 | `4 / 4` | **`TIER_2`** | **`TIER_2`** | `INTENT_TIER2:frame `、`merge `、`save `、`estimates store`、`graph export`、`png`、`putdocx`、`NEEDS_PROPOSE_EDIT_DIFF_GATE`、`NEEDS_TRANSACTIONAL_STOP_ROLLBACK` |
| `C2-W6` | `S6` 冻结单入口无人值守重跑与下游 R/`MplusAutomation` 成对 `APIMeM` | `4 / 4` | **`TIER_3`** | **`TIER_3`** | `FROZEN_UNATTENDED_BATCH`、`INTENT_TIER3:headless batch` |

### 4.3 三份成对实测 `.do` 脚本扫描与 `v1.3` 会话污染防护发现

| 实测脚本角色 | 有效命令数 | 路由结果 | 关键命中规则与实证启示 |
| --- | ---: | :---: | --- |
| `arm_light_probe.do`（跨波哨兵码与 `char list` 纯只读探针） | `7` | **`TIER_1`** | `0` 重型触发：仅含 `use`、`char list`、`tab`、`summarize`、`describe`、`count`，精准落入 `Tier 1` 甜点区 |
| `paired_bilateral_reconcile.do`（含 `set linesize 255` 的双系健在/转移对账脚本） | `8` | **`TIER_2`** | 命中 **`HAS_LOG_OR_SESSION_RESET`**：脚本虽无写盘，但第 4 行 `set linesize 255` 会永久修改共享原生 `StataMP` GUI 的人类会话列宽；`v1.3` 将一切 `set` 语句严判升入 `Tier 2`，消除了共享 GUI 参数污染漏洞 |
| `arm_heavy_pipeline.do`（`14.9` 万行双帧联动 + 回归存模 + PNG + `putdocx` + `log close _all` 保尾） | `22` | **`TIER_2`** | 6 重重型规则同时命中（`ACTIVE_COMMANDS_GE_10`、`HAS_FRAME_OPS`、`HAS_ESTIMATES_CHAIN`、`HAS_GRAPH_EXPORT`、`HAS_PUTDOCX_OR_PUTEXCEL`、`HAS_LOG_OR_SESSION_RESET`） |

---

## 5. 案例三：48 阶段纵向面板可复现 Stata 工程管线全量跑表（48 阶段 / 244 份 `.do` / 315 张 `.dta`）

案例三是一套完整的多模块纵向家庭面板数据构建与面板计量准备工程，由 **48 个有序 Stata 执行阶段**（包含 **244 份独立编译 `.do` 脚本**）组成，累计输入 **18 张多波公开调查原始 `.dta`** 并产出 **297 张阶段 `.dta` 数据集**（全链合计 **315 张唯一现存 `.dta` 数据表**、378 件持久化产物与 16 份锁定的下游跨语言建模输入表），且全部 48 个阶段均留有完整真机运行回执（原生 Stata 控制台日志精确字节数与起止毫秒级墙钟耗时）。

### 5.1 为什么 48 个真实构建阶段 `0%` 适合 `Tier 1`：升级触发原因量化分解

将全部 **48 个阶段主业务 `.do` 脚本**（连同各阶段真实测得的控制台日志字节数与运行耗时）及全部 **244 份独立编译 `.do` 文件**输入 `stata_route_advisor.py`：
- **交互研发、排障与源码审阅态**：**`48 / 48`（`100.0%`）阶段**及 **`244 / 244`（`100.0%`）份 `.do` 文件** 100% 路由至 **`TIER_2`（`Stata-Workbench`：历史基准环境 `v0.2.2` 候选版，`main` 契约当前绑定 `v0.2.1`）**；
- **源码封板后的全链确定性重跑态（`--frozen-batch`）**：**`48 / 48`（`100.0%`）阶段** 100% 路由至 **`TIER_3`（无头 `stata-mp -b do`）**。

各升级触发维度在真实工程中的命中率与语句量统计如下：

| 升级触发维度 | 48 阶段主业务 `.do` 命中数（占比） | 48 阶段全部编译 `.do` 并集命中数（占比） | 244 份编译 `.do` 命中文件数（占比） | 主业务 `.do` 累计语句数 | 对轻重工具物理边界的硬实证解释 |
| --- | ---: | ---: | ---: | ---: | --- |
| **`save` / 磁盘导出** (`HAS_DISK_WRITE_OR_EXPORT`) | **`48 / 48` (`100.0%`)** | **`48 / 48` (`100.0%`)** | **`204 / 244` (`83.6%`)** | `1,179` | 每个构建阶段均需持久化产出中间或终版 `.dta`/`.csv`，天然超出 `Tier 1` 只读红线 |
| **有效命令数 `>= 10`** (`ACTIVE_COMMANDS_GE_10`) | **`48 / 48` (`100.0%`)** | **`48 / 48` (`100.0%`)** | **`215 / 244` (`88.1%`)** | 最小 `83` 条，最大 `8,676` 条 | 真实纵向清洗单阶段动辄数百至八千余条命令，远超 `< 10` 条轻探查交互上限 |
| **`frame` 多帧操作** (`HAS_FRAME_OPS`) | **`44 / 48` (`91.7%`)**（细粒度 `45/48`） | **`48 / 48` (`100.0%`)** | **`162 / 244` (`66.4%`)** | `207` | 多波夫妻、父母与子女跨表关联高度依赖 Stata `frames` 隔离工作区，`Tier 1` 无多帧中止回滚保护 |
| **`merge` 横纵向合并**（含 `append/reshape/collapse`） | **`37 / 48` (`77.1%`)**（广义连接 **`39/48` `81.2%`**） | **`37 / 48` (`77.1%`)**（广义 `39/48`） | **`45 / 244` (`18.4%`)**（广义 `49/244`） | `638`（广义 `928`） | 多波面板配对试错一旦键冲突或样本误筛，必须依靠 `Workbench` `110/110` `Stop` 检查点完整还原 |
| **显式 `log close` / 会话控制** (`HAS_LOG_OR_SESSION_RESET`) | **`48 / 48` (`100.0%`)**（显式 `log close` **`36/48` `75.0%`**） | **`48 / 48` (`100.0%`)**（显式 `log close` **`39/48` `81.2%`**） | **`193 / 244` (`79.1%`)**（显式 `log close` `69/244`） | `37` 条 `log close` | **四分之三的主业务脚本显式调用 `log close`**；`mhjung 0.15.0` 在 `log close _all` 后静默丢失尾部核验输出，唯 `Workbench` 完整保留 |
| **实测日志 `>= 256 KiB`** (`EXPECTED_OUTPUT_BYTES_GE_262144`) | **`34 / 48` (`70.8%`)** | **`34 / 48` (`70.8%`)** | —（按阶段实测日志计） | 最小 `31.1 KiB` · **中位数 `965.2 KiB`** · **峰值 `130.48 MiB`** | **`70.8%` 阶段超 `256 KiB` 线；更有 `22 / 48`（`45.8%`）实测日志直接突破 `mhjung` `1 MiB`（`1,048,576 B` `BRIDGE_LIMIT_1MIB`）硬截断上限！** |
| **实测耗时 `>= 30,000 ms`** (`EXPECTED_DURATION_MS_GE_30000`) | **`12 / 48` (`25.0%`)** | **`12 / 48` (`25.0%`)** | —（按阶段实测耗时计） | 最小 `5.88 s` · **中位数 `13.80 s`** · **峰值 `227.07 s`** | 四分之一阶段运行 `30 s – 227 s`，长运行窗口正是人类研究者观察实时输出并随时点 `Stop` 回滚的高频场景 |
| **嵌套 `do / include / mata`** (`HAS_DYNAMIC_OR_NESTED_EXECUTION`) | **`35 / 48` (`72.9%`)** | **`43 / 48` (`89.6%`)** | **`149 / 244` (`61.1%`)** | — | 自动标 `decision = REVIEW_REQUIRED`（`rc = 3`），引导结合 `propose-edit` Diff 门禁审阅子脚本调用范围 |
| **`est` / 统计估计链** (`HAS_ESTIMATES_CHAIN`) | **`5 / 48` (`10.4%`)** | **`5 / 48` (`10.4%`)** | **`11 / 244` (`4.5%`)** | `806` | `mhjung` 默认 `llm push` 会清空活跃 `e()`，含描述均值估计或固定效应回归校验的阶段必须走 `Workbench` |
| **`graph` 图形绘制与导出** (`HAS_GRAPH_EXPORT`) | **`3 / 48` (`6.25%`)** | **`3 / 48` (`6.25%`)** | **`9 / 244` (`3.7%`)** | `6` | `mhjung` macOS GUI 直导 PNG 报 `r(1)`，而 `Workbench` 原生兼容 PNG/SVG 导出 |
| **`putdocx` / `putexcel`** (`HAS_PUTDOCX_OR_PUTEXCEL`) | **`0 / 48` (`0.0%`)** | **`0 / 48` (`0.0%`)** | **`0 / 244` (`0.0%`)** | `0` | 本 48 阶段管线专注上游面板清洗与下游供数（文档排版在案例二报告工序触发，实测不虚报、不跨批外推） |

### 5.2 全库 315 张 `.dta` 普查与 `9/315` 超宽面板（`K > 3,500`）零引擎直升 `Tier 3` 实证

对管线涉及的全部 **315 张唯一现存 `.dta` 数据表**（`18` 张多波公开调查原始输入表 + `297` 张阶段构建产出表）分两种模式执行 `stata_route_advisor.py` 跑表：

1. **S0 纯二进制表头与校验和门禁态**：**`315 / 315`（`100.0%`）全部路由至 `TIER_0`**（0 引擎；即便面对 `K > 3,500` 的超宽表，只读校验 `<release>/<K>/<N>` 与 SHA-256 亦无需启动任何 Stata 进程）。
2. **S1/S2 只读标签与缺失哨兵快查态**（双工具宿主机，有界 `<30s, <256KiB`）：
   - **`306 / 315`（`97.14%`）常规宽度数据表（`K <= 2,720`）精准路由至 `TIER_1`（`mhjung 0.15.0`）**；
   - **`9 / 315`（`2.86%`）多波潜转移分析（LTA）宽面板数据表（位于节点 `n67`、`n68`、`n69`，变量数 `K = 3,514 .. 3,522 > 3,500`）100% 触发 `WIDE_DTA_NVAR_GE_3000` 自动直升 `TIER_3`**！原因是在默认交互式 Stata GUI 中直接打开 `> 3,000` 列宽表会触碰 `maxvar` 上限或被迫执行会话级 `set maxvar` 扩容；路由顾问仅读取文件头前 **`4 KiB`** 即完成零引擎提前分流。

下表展示横跨四大研究模块（原始多波库、父母/夫妻纵向特征、成对 `APIM` 与条件中介、双向固定效应/`FEIS`、多波 `LTA` 宽表与失访漏斗）的 **16 张代表性 `.dta` 分流对照**：

| 模块与数据角色 | 阶段节点 | DTA 版本 | 观测数 (`N`) | 变量数 (`K`) | 体积 (`MiB`) | S0 表头门禁路由 | S1/S2 只读快查路由 | 快查升档触发规则 |
| --- | :---: | :---: | ---: | ---: | ---: | :---: | :---: | --- |
| 公开调查单波个人原始库（`Wave 2022 Person`） | `n01` | `118` | `27,001` | `1,283` | `265.76` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 七波父母人口学特征纵向长表 | `n01` | `118` | `158,748` | `52` | `49.55` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 七波夫妻配对特征纵向底表 | `n04` | `118` | `79,374` | `48` | `23.88` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 A · 夫妻成对 `APIM` 四波描述分析表 | `n31` | `118` | `9,115` | `98` | `3.73` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 A · 双系夫妻代际成对长表 | `n31` | `118` | `18,230` | `35` | `3.50` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 B · 夫妻相对资源与条件中介主表 | `n53` | `118` | `9,115` | `590` | `28.69` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 B · 配偶健在家庭配对筛选表 | `n54` | `118` | `27,001` | `2` | `0.47` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 C · 平衡面板固定效应（`FE/FEIS`）供数表 | `n58` | `118` | `15,388` | `145` | `9.62` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 C · 非平衡面板固定效应供数表 | `n62` | `118` | `48,405` | `661` | `129.53` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 D · 四波非平衡大体积纵向准备表（`308.8 MiB`） | `n66` | `118` | `22,200` | `2,720` | `308.80` | **`TIER_0`** | **`TIER_1`** | *(K=2,720 < 3,000，只读快查放行)* |
| **模块 D · 两波平衡潜转移超宽面板（`2016&2020`）** | `n67` | `118` | `7,008` | **`3,522`** | `105.07` | **`TIER_0`** | **`TIER_3`** | **`WIDE_DTA_NVAR_GE_3000`** |
| **模块 D · 四波平衡潜转移超宽面板（`2016–2022`）** | `n68` | `118` | `3,586` | **`3,514`** | `54.82` | **`TIER_0`** | **`TIER_3`** | **`WIDE_DTA_NVAR_GE_3000`** |
| **模块 D · 相邻两波潜转移超宽面板（`2016&2018`）** | `n69` | `118` | `9,456` | **`3,514`** | `140.92` | **`TIER_0`** | **`TIER_3`** | **`WIDE_DTA_NVAR_GE_3000`** |
| **模块 D · 三波平衡潜转移超宽面板（`2016&2018&2020`）** | `n69` | `118` | `5,373` | **`3,514`** | `81.03` | **`TIER_0`** | **`TIER_3`** | **`WIDE_DTA_NVAR_GE_3000`** |
| 模块 D · 四波潜转移因变量描述长表 | `n70` | `118` | `88,800` | `18` | `9.08` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |
| 模块 D · 追踪失访与无应答对比检验表 | `n71` | `118` | `16,537` | `71` | `5.74` | **`TIER_0`** | **`TIER_1`** | *(纯 Tier 1 轻探查放行)* |

*(注：全库其余 5 张触发 `WIDE_DTA_NVAR_GE_3000` 直升 `TIER_3` 的宽表均出自节点 `n69` 的多波组合平衡面板，变量数均为 `K = 3,514`，观测数分别为 `6,642`、`5,950`、`5,813`、`5,699` 与 `4,314`，合计 `9/315` 张。)*

### 5.3 48 阶段典型工程负载剖面（Representative Stage Profiles Across 48 Stages）

| 执行序 / 节点 | 业务阶段类型 | 有效命令数 | 实测日志大小 (`KiB`) | 实测墙钟耗时 (`s`) | `save / merge / frame / est / graph / log close` 语句数 | 交互研发路由 | 冻结重跑路由 |
| :---: | --- | ---: | ---: | ---: | :---: | :---: | :---: |
| `#01` (`n01`) | 七波父母基础特征抽取与合并 | `302` | `126.0` | `18.74` | `13 / 9 / 4 / 0 / 0 / 0` | **`TIER_2`** | **`TIER_3`** |
| `#02` (`n02`) | 七波子女数量与排行纵向构建 | `353` | `607.2` *(>=256K)* | `62.73` *(>=30s)* | `11 / 6 / 4 / 0 / 0 / 1` | **`TIER_2`** | **`TIER_3`** |
| `#03` (`n32`) | 多波夫妻与双系代际关系配对（首波重度连接） | `382` | **`14,827.0`** *(>1MiB)* | `39.41` *(>=30s)* | `5 / 6 / 4 / 0 / 0 / 1` | **`TIER_2`** | **`TIER_3`** |
| `#11` (`n39`) | 双系代际支持跨波清洗（中位数日志代表阶段） | `703` | **`965.2`** *(>=256K)* | `16.68` | `19 / 11 / 4 / 0 / 0 / 1` | **`TIER_2`** | **`TIER_3`** |
| `#28` (`n52`) | 夫妻双侧父母特征跨波插补与百万行合并 | `1,341` | **`7,200.5`** *(>1MiB)* | `65.10` *(>=30s)* | `28 / 20 / 9 / 0 / 0 / 2` | **`TIER_2`** | **`TIER_3`** |
| `#31` (`n54`) | 条件中介与夫妻资源份额建模表合成 | `631` | `718.7` *(>=256K)* | `29.18` | `13 / 8 / 9 / 0 / 0 / 1` | **`TIER_2`** | **`TIER_3`** |
| `#34` (`n57`) | 纵向面板转变与固定效应估计建表 | `1,905` | **`13,823.6`** *(>1MiB)* | `40.65` *(>=30s)* | `25 / 24 / 5 / 10 / 0 / 1` | **`TIER_2`** | **`TIER_3`** |
| `#38` (`n61`) | 全链最大日志与最长耗时非平衡面板总装阶段 | `2,872` | **`133,613.9`** *(130.48 MiB, >1MiB)* | **`227.07`** *(>=30s)* | `58 / 56 / 5 / 10 / 0 / 1` | **`TIER_2`** | **`TIER_3`** |
| `#41` (`n64`) | 多波面板截断与状态停留期清洗 | `3,196` | **`84,355.7`** *(82.38 MiB, >1MiB)* | `168.53` *(>=30s)* | `3 / 0 / 4 / 0 / 0 / 0` | **`TIER_2`** | **`TIER_3`** |
| `#46` (`n69`) | 七套多波组合平衡 LTA 超宽面板批量生成与统计绘图 | `8,676` | **`6,093.7`** *(>1MiB)* | `67.86` *(>=30s)* | `270 / 114 / 0 / 262 / 2 / 0` | **`TIER_2`** | **`TIER_3`** |
| **48 阶段全集汇总** | **覆盖 4 大实证模块 · 244 份编译 `.do` · 378 件产物** | **83 – 8,676** | **中位数 `965.2 KiB`（`34/48 >= 256K`；`22/48 > 1MiB`）** | **中位数 `13.80 s`（`12/48 >= 30s`，峰值 `227.07 s`）** | **命中阶段：`48 / 37 / 44 / 5 / 3 / 36`** | **`48/48 TIER_2`** | **`48/48 TIER_3`** |

---

## 6. 核心工程结论与公开复现命令（Key Takeaways & Reproducibility）

1. **零引擎门禁（`Tier 0`）既省席位又防“假核验”**：三大案例合计 `327` 张 `.dta`（`8 + 4 + 315`）的 `<release>/<K>/<N>` 与校验和审计全部由 `Tier 0` 在毫秒级零引擎完成；一旦请求触及主键唯一性、中文值标签真值或 `.a–.z` 扩展缺失码，`TIER0_DISQUALIFIED_NEEDS_OBSERVATION_OR_LABEL_DECODE` 100% 强制升档，绝不把表头完整冒充为数据语义正确。
2. **轻重分水岭有坚实的真机日志与 AST 分布支撑**：`Tier 1`（`mhjung 0.15.0`）最适合 `S1/S2` 阶段 `< 10` 条纯只读命令的跨波标签与哨兵码快查（覆盖案例三 `97.14%` 常规宽度 `.dta` 的轻量查看）；而真实纵向数据构建（案例三 48 阶段）中 **`45.8%` 的阶段日志突破 `1 MiB` 硬截断上限、`75.0%` 显式调用 `log close`、`91.7%` 含多帧操作、`100%` 含写盘与内存重塑**，证实 `Stata-Workbench`（目标基准 `v0.2.2` 候选版，`Tier 2`）的 `110/110` `Stop` 探针状态还原、保尾日志与 `propose-edit` 源码门禁是严肃实证工程不可替代的主力底座。
3. **超宽表（`K >= 3,000`）与 `strL` 边界自动分流**：二进制解析读取首部 `4 KiB`（`<release>/<K>/<N>`）、尾部最多 `64 KiB`（`<strls>` 非空 GSO 提示）与流式全文件 SHA-256；纯 `Tier 0` 表头核验豁免宽度升档（但若检出非空 `strL` 则升入 `Tier 1/2`），而在 `S1/S2` 打开数据探查时自动将 `K >= 3,000` 宽面板分流至 `Tier 3`，避免交互式共享窗口发生 `maxvar` 溢出或 `c(sortrngstate)` 漂移。

```bash
# 1. Run the built-in 0-engine offline unit test suite (11/11 tests, ~0.04s)
python3 -B -m unittest -v tests/test_stata_route_advisor.py

# 2. Tier 0 binary header & checksum gate on an existing Stata 117-121 .dta file (0 engines;
#    ALLOW_RECOMMENDED_ROUTE is static routing advice with dispatch=false — verify dta_header.exists==true & 64-hex source_sha256)
python3 -B scripts/stata_route_advisor.py \
  --intent "header sha256 checksum scope-card gates" \
  --dta-file /existing/path/to/survey_panel.dta

# 3. Tier 1 vs Tier 2 automatic escalation check on an existing .dta or .do query
python3 -B scripts/stata_route_advisor.py \
  --intent "verify isid unique key, label list, duplicates, and .d .m .r extended missing frequencies" \
  --dta-file /existing/path/to/survey_panel.dta \
  --expected-duration-ms 5000 \
  --expected-output-bytes 32768

# 4. Global 2-engine concurrency admission guard verification (returns exit code 4 when full)
python3 -B scripts/stata_route_advisor.py \
  --intent "multi-frame merge and save" \
  --live-engines-active 2; echo "exit_code=$?"
```
