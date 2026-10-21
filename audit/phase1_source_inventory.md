# Splight 论文重建：阶段一原始证据只读盘点

- 盘点日期：2026-10-21（Asia/Shanghai）
- 新工作区：`E:\Codex_project\Splight_研究辅助\Splight_paper_write`
- 原始资料根目录：`E:\Codex_project\Feistel-Boomerang自动化搜索\Test`
- 覆盖目录：`Splight-H`、`Splight-H-RK`、`paper_write`
- 工作边界：仅做文件、结构化记录、哈希、Git 状态和既有文档的只读核验；未运行搜索、求解或概率实验，未同步、提交或推送 Git，未修改原始资料。

## 1. 判定口径

本清单把证据分为四类：

- **已定位**：文件在盘点时存在，路径、时间或哈希已记录。
- **记录已核实**：已直接读取结构化记录并核对关键字段；不等于重新运行或独立复验。
- **缺失**：在本次限定范围内未找到支撑该事项的记录。
- **待核实**：现有材料不足，或文档之间存在口径/版本冲突；不得按文件名或历史措辞推断。

证据使用优先级为：原始结果与见证文件、对应程序文件及 Git 对象 > 同期清单和哈希冻结 > 后续已跟踪审计 > 未跟踪待审登记 > README、旧汇总和论文草稿。后几类只能帮助定位和解释，不能自动覆盖原始记录。

本阶段不展开 `SK`、`RK` 的正式全称。仓库存在“单密钥”、`single-key`、`related-key` 等措辞，但未找到统一的缩写定义文件；正式术语与数学含义均列为待核实。

## 2. 三个原始目录的版本状态

远程 `main` 均在 2026-10-21 盘点时核验。前两个仓库用 `git ls-remote`；`paper_write` 因私有仓库的非交互式凭据错误，改用 GitHub 只读接口核对分支提交。没有执行 fetch、pull、checkout 或 reset。

| 目录 | 分支 / HEAD | 工作区状态 | 本地 `origin/main` | 远程 `main` 最新提交 | 结论 |
|---|---|---|---|---|---|
| `Splight-H` | `main` / `03c1651b4760c3907dbc7a418f1aa54cffcc9e65`；2026-10-20 20:51:15 +08:00；“10r飞去来器区分器，3-4-3” | 非干净：`.pytest_tmp/` 下 15 个已跟踪临时文件显示删除；未发现目标结果或核心源码的未提交修改 | 同 HEAD | `03c1651b4760c3907dbc7a418f1aa54cffcc9e65` | 提交点一致；仅登记临时文件删除，不处理 |
| `Splight-H-RK` | `main` / `144e236599cc35a2126d001e1944ff024642913d`；2026-10-15 16:08:54 +08:00；“补充说明忽略fallback” | 干净 | 同 HEAD | `144e236599cc35a2126d001e1944ff024642913d` | 本地与远程一致 |
| `paper_write` | `main` / `76aa2443e205df6317246a9c74a608b34b989f8d`；2026-10-19 14:20:55 +08:00；“SPM-05-B-Overleaf：添加 V1 与 V2 独立打包文件” | 非干净：2 个未跟踪文件，见下 | 同 HEAD | `76aa2443e205df6317246a9c74a608b34b989f8d` | 提交点一致；未跟踪材料不属于远程版本 |

`paper_write` 的未跟踪文件：

- `draft/latex_preview_v2/README_编译与运行.md`
- `draft/planning/spm/spm05b_p5_pending_registry.md`

远程地址分别为 `https://github.com/RanRanii/Splight_H.git`、`https://github.com/RanRanii/Splight_H_RK.git` 和 `https://github.com/RanRanii/paper-splight.git`。本次没有发现三个仓库的本地 HEAD 与远程 `main` 提交不一致，但两个工作区存在上述本地状态差异。

## 3. 既有 Markdown 入口及适用边界

文件时间均为本地文件系统时间；“生成/修订时间”在文档内部有明确日期时优先采用内部日期，否则采用修改时间。SHA-256 用于识别本次盘点所见版本。

| 文件 | 生成/修订时间；SHA-256 | 用途与适用范围 | 已知局限 |
|---|---|---|---|
| `Splight-H/README.md` | 修改 2026-09-16；`AE8C…D9B9D` | 单密钥搜索、exact 与输出语义入口 | 早于当前 HEAD；操作说明不是当前结果结论 |
| `Splight-H/READ_CODE_STRUCTURE.md` | 2026-07-02；`01E27D…A1E4` | 早期代码结构索引 | 输出路径仍写作 `results/r0-rm-r1/`，未覆盖后续 exact/概率结构 |
| `Splight-H/README_EXACT.md`、`tools/TOOLS_README.md` | 2026-09 | exact 和 SAT/UNSAT/UNKNOWN 机制说明 | 同一程序链说明，不是独立验证报告；未定义上下段联合密钥要求 |
| `Splight-H-RK/README.md` | 修改 2026-10-15；`493177…93AC` | RK 参数、搜索、验证与输出的主要入口 | 正文仍声明“以 2026-08-30 实际目录和源码为准”；测试数量等陈述已被后续审计指出过时 |
| `Splight-H-RK/README_Splight-H-RK.md` | 修改 2026-09-23；`A7CEA…E97` | 较早的 RK 综合说明 | 旧快照，不能替代当前代码和原始记录 |
| `Splight-H-RK/READ_CODE_STRUCTURE.md` | 2026-08-30；`9BEE…B8B5` | RK 代码目录索引 | 较早且简化，未覆盖全部后续验证产物 |
| `paper_write/Splight_SK_RK_repository_digest.md` | 2026-10-12；`D5BE…23C6` | 三仓资料的综合索引和修订版摘要 | 是历史快照；含更宽的 SK/RK 配置集，不能作为本次代表结果选择依据 |
| `paper_write/Slight_SK_RK_repository_digest.md` | 2026-10-12；`D185…F019` | 上述 digest 的原始/旧版 | 仅保留作历史比较，文件名和内容均不作为当前权威入口 |
| `paper_write/PAPER_STATUS.md` | 修改 2026-10-15；`51066…BBEF` | 当时的统一状态导航 | 早于 10 月 17–20 日的审计与提交，状态可能过期 |
| `paper_write/profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md` | 冻结 2026-10-15；`E708…656` | 固定 S3 / start0 实现口径、源码哈希和回归入口 | 冻结时三个仓库提交均早于当前 HEAD；RK 概率评估器哈希也已变化；形式化规范版本冲突尚未消解 |
| `paper_write/evidence_freeze/manifest.md` | 冻结 2026-10-12；`C48B…83D9` | 215 个文件的路径、大小和哈希清单；当时无缺失 | Git 状态是 10 月 12 日快照；SK 当时有 414 项工作区变化，不能代表当前状态 |
| `paper_write/evidence_freeze/verified_claims.md` | 2026-10-12；`203D…B516` | 以 E0–E5 分级汇总当时可支持的主张 | 分级和结论均须回到原始文件复核；覆盖范围宽于本次主结果 |
| `paper_write/evidence_freeze/pending_items.md` | 2026-10-12；`B456…C761` | 当时的缺口和待办登记 | 后续审计已补充或改变部分事项，不应单独作为最新状态 |
| `paper_write/draft/results_data/result_source_map.md` | 修改 2026-10-14；`ECDC…BAE` | 结果路径、JSON 字段、哈希和图表来源映射 | 属于二级索引；目标文件哈希虽仍匹配，代码/Git 快照并非当前状态 |
| `paper_write/draft/results_data/sk_chapter_claim_map.md` | 修改 2026-10-14；`F563…A6A2` | SK 章节主张到证据的映射 | 服务于旧稿结构；不能替代本次对 10 轮代表结果的限定 |
| `paper_write/draft/results_data/rk_chapter_claim_map.md` | 修改 2026-10-14；`644B…25AC` | RK 章节主张到证据的映射 | 服务于旧稿结构；E4/E5 的含义需结合后续审计重新限定 |
| `paper_write/draft/planning/spm/spm04e_targeted_revision_audit.md` | 修改 2026-10-17；`A213…513A` | 已跟踪的较新定向修订审计；明确 V2 的 SK/RK 代表项 | 是审计结论而非原始证据；仍保留若干未决项 |
| `paper_write/draft/planning/spm/spm05b_p5_pending_registry.md` | 修改 2026-10-18；`B4BA…58F` | 最新待审问题登记，记录 18 轮 full 超时和过滤条件争议 | **未跟踪**，未进入远程 `main`；只作为人工复核提示，不视为已批准结论 |
| `paper_write/draft/manuscript_v2/source_map.md` | 修改 2026-10-15 | V2 图表与章节素材入口；把 SK `3-4-3_636`、RK `8-2-8_636` 指为代表图 | 属于草稿辅助映射，不是原始实验记录 |

### 3.1 冻结材料与当前状态的差异

- `evidence_freeze` 和 profile 冻结所记 SK HEAD 为 `b66…`、RK HEAD 为 `a1bc…`，均不是当前 HEAD；profile 中的 `paper_write` HEAD 也早于当前 `76aa…`。
- 两个代表案例的核心结果/验证/概率文件哈希仍与 `result_source_map.md` 和 10 月 12 日清单相符，说明这些具体文件字节在冻结后未变；这不等于生成环境和代码版本已被绑定。
- RK 概率评估器在冻结后发生变化：冻结记录为 `917A…91F`，当前文件为 `1686…96A5`。10 月 9 日概率产物早于该变化，不能直接归因于当前评估器字节。
- SK 结果在 9 月生成、10 月 20 日才纳入 Git；当前提交只能作为归档提交，不能倒推为运行当日的 checkout。

## 4. SK：当前 10 轮代表结果

### 4.1 代表项及使用边界

本次只把 `Splight-H/results/3-4-3_636` 作为 10 轮代表结果。依据是当前仓库最新提交的明确说明，以及较新的 V2 source map 与 SPM04e 审计。参数记录为 `r0=3`、`rm=4`、`r1=3`，总轮数 10；`_636` 在 README/参数记录中对应 `w0=6`、`wm=3`、`w1=6`。

可安全陈述的范围：搜索结果存在；上下两段各自有 `SAT` 且 concrete replay 为 `PASS` 的记录；存在单次离线分量概率抽样。不能据此陈述已完成独立复验、完整 10 轮联合主密钥见证或完整 quartet 成功概率验证。

### 4.2 原始结果、验证与概率证据

| 类型 | 原始路径 | 时间 / SHA-256 | 记录内容与状态 |
|---|---|---|---|
| 主结果 | `Splight-H/results/3-4-3_636/3-4-3_636.json` | 修改 2026-09-16 22:37:07；`7DFCC062FEA64FF57086594062B7D5345666833C2425B90319A775F3BCA46F51` | 参数、轮级结果和 `exact_verify=true`；已定位 |
| 人类可读结果 | `Splight-H/results/3-4-3_636/3-4-3_636_distinguisher.md` | 同批生成 | 记录上下权重 12/12、CAS=4、模型端点 56/58；只是结果呈现 |
| exact 汇总 | `Splight-H/results/3-4-3_636/exact_summary.json` | 2026-09-16；`35E9AB78EF38050301F705C63D540785F08522C264B3BE505BBFC501949B4C80` | 全局 `SAT`，接受 `truncated_0001`；记录已核实 |
| 截断候选 | `Splight-H/results/3-4-3_636/truncated_0001/summary.json` | `DFF5506604068B096255AF1D990F1DD3333924E17990B73C3C1A7D86C4B3E156` | 上下各测试一个 concrete candidate |
| 上段见证 | `.../truncated_0001/upper/accepted.json` | `0DEE5B…D2FAEF` | 3 轮、offset 0、权重 12、SMT `SAT`、replay `PASS` |
| 下段见证 | `.../truncated_0001/lower/accepted.json` | `F20519…7F78` | 3 轮、offset 7、权重 12、SMT `SAT`、replay `PASS` |
| 同批概率 | `Splight-H/results/3-4-3_636/probability_summary.json` | 2026-09-16；`9681AD…B8FE5` | 搜索时单次抽样；保留作历史对照，不作为当前首选概率入口 |
| 离线概率 | `Splight-H/probability_results/3-4-3_636/summary.json` | 2026-10-09 22:34:50；`907EFACAAFFECDE43AFBBD4721B4C8EB02D3C2BBB3E2C9590826D3F031B3AC70` | `SUCCESS`，seed 20261009，来源为 accepted exact 路径；**目录被 Git 忽略** |

离线概率记录给出：$log_2 \hat p=-10.192645$（14/16384）、$log_2 \hat q=-10.093109$（15/16384）、$log_2 \hat r=-10$（4/4096），按记录中的组合方式得到 $-50.571509$。这是单 seed、单 trial 的分量组合估计，没有置信区间或多 seed 汇总；不能称为精确概率或完整 10 轮 quartet 复验。它与模型端点 56/58 含义不同，禁止混写为同一量。

### 4.3 代码版本与可追溯性

- 当前归档提交为 `03c1651…`；目标结果文件在该提交中被纳入 Git，但文件时间早一个多月。
- `tools/exact_verify.py` 当前 SHA-256 为 `25C916…C3B3`，`probability/probability_evaluator.py` 为 `86DD417…54DD5`，最后可追到提交 `a408534…`；这只能绑定当前字节和历史提交，不能证明运行时 checkout。
- `boom.py` 当前 SHA-256 为 `8BEC6C…A5755`，最后提交变更为 `bce161…`（2026-10-15），晚于 9 月 16 日结果时间。
- 原始产物未嵌入 Git commit、源码哈希、Python/Gurobi/Z3 版本或完整命令，因此**实际生成代码版本待核实**。
- 主 LP `tmp/splight_h_3_4_3.lp` 存在且已跟踪；两个 concrete LP 位于 `tmp/boomerang/`、与终端日志名称对应，但被 Git 忽略。未找到对应 SMT2、`.sol`、独立 Z3 日志或完整环境快照。

### 4.4 缺口、限制与必要对照

- 上下段 `accepted.json` 中的 `master_key` 不同。现有记录支持“上下段分别存在见证”，是否要求并能构成一个贯穿 10 轮的共享主密钥见证，**待核实**。
- 未发现 SK 的 full/quartet 端到端验证记录；因此不存在可比照 RK E4/E5 的完整验证证据。
- 离线概率目录和 concrete LP 未纳入 Git；外部概率模块位于 `E:\Codex_project\Feistel-Boomerang自动化搜索\Splight_implement\...`，不属于本次三个仓库，其提交版本未核实。
- 环境锁文件、复现实验命令、多 seed 统计和独立实现交叉验证缺失。
- `2-6-2_636`、`3-5-2_636`、`4-3-3_636` 只登记为同轮数结构对照；较新 V2 表格曾并列展示它们，但本次不提升为主结果。磁盘上的 `4-2-4_636` 等其他配置也不整理为并列结果。
- 旧汇总中的 `results/3-4-3` 与当前 `3-4-3_636` 不是同一产物，输入/输出差分及概率值不同，禁止混用。

## 5. RK：当前 18 轮代表结果

### 5.1 代表项及使用边界

本次只把 `Splight-H-RK/results/8-2-8_636` 作为 18 轮代表结果。参数记录为 `r0=8`、`rm=2`、`r1=8`，总轮数 18，模式为 `rk-ladder`。较新的 V2 source map 和 SPM04e 审计把它选作代表项；原始队列日志也把它称为修正目标后的 18 轮锚点。

可安全陈述的范围：上下单侧具体差分各自通过 `SAT + replay PASS`；中间 2 轮四密钥验证通过；完整 18 轮四密钥验证在时限内未决；概率记录仅覆盖部分分量。不得把 full 的 `TIMEOUT/unknown` 写成 `SAT`、`UNSAT` 或完整验证成功。

### 5.2 原始结果与单侧 exact 证据

| 类型 | 原始路径 | 时间 / SHA-256 | 记录内容与状态 |
|---|---|---|---|
| 正式结果 | `Splight-H-RK/results/8-2-8_636/.json/8-2-8.json` | 2026-09-22 17:25:13；`322BB2693A4527CD4F2888BF875D281F9050D2FCAB2340C6F22D1B9EF8012510` | `rk_mode=rk-ladder`、`exact_verify=true`；已定位 |
| exact 汇总 | `Splight-H-RK/results/8-2-8_636/exact_summary.json` | 同时；`FEED858101C4DDE2A32A5D8C8906CFC5F4AC3A4A3B8BEBFE225A30EDBD0C2604` | `SUCCESS`；upper 权重 8、lower 权重 18；两侧均 `SAT + replay PASS`；CAS=2 |
| 截断候选 | `Splight-H-RK/results/8-2-8_636/truncated_0001/summary.json` | `919FBD…3970` | accepted 候选及上下侧索引 |
| 上段见证 | `.../truncated_0001/upper/accepted.json` | `08DFAB…B9DC` | 单侧具体差分见证 |
| 下段见证 | `.../truncated_0001/lower/accepted.json` | `8436DC…1849` | 单侧具体差分见证 |
| 终端记录 | `Splight-H-RK/results/8-2-8_636/terminal_print.txt` | 2026-09-22 | 记录 MILP `OPTIMAL`、两侧 SMT/replay 状态和模型端点 56/57 |
| 单案例日志 | `Splight-H-RK/run/logs/run_18_636_recommended_queue/8-2-8_636.log` | 2026-09-22 17:24–17:25 | 约 54 秒，`exact=SUCCESS` |
| 队列日志 | `Splight-H-RK/run/run_18_636_recommended_queue.log` | 2026-09-22 | 记录该案例以 `--probtest f` 运行；搜索时未执行概率实验 |

模型记录的理论端点为 $2^{-57}$ 至 $2^{-56}$。这里只登记模型输出，不把它解释为经完整实验或 full quartet 验证的成功概率。

### 5.3 四密钥验证证据

| 范围 | 原始路径 | 状态 | 可支持结论 |
|---|---|---|---|
| 中间段 `em` | `Splight-H-RK/rk-bd_verify/8-2-8_636/em/summary.json`；`F9CA9C742955A247BB3F39FFBBA9646D7AFECD1703DF65A7D08F40B13C1171CC` | 2 轮、offset 8，`SAT`、replay `PASS`，上下均无 dropped fixed differences | 仅支持中间 2 轮四密钥局部可实现性（旧分级中的 E4） |
| 中间段 witness | `Splight-H-RK/rk-bd_verify/8-2-8_636/em/witness.json`；`F8DC03…3708F` | 存在四个主密钥、明文、密文和闭合关系 | 是 `em` 范围见证，不是 18 轮 full witness |
| 完整 18 轮 | `Splight-H-RK/rk-bd_verify/8-2-8_636/full/summary.json`；`6ECDDAB29857CFB532E740BDEB3085B0226B97CA6A28BF86FC10572A332D5AA6` | 约 600.97 秒后 `TIMEOUT`，Z3 `unknown`，未 replay；upper dropped=0，lower dropped=40 | full 结果未决，不支持 E5 成功结论 |

`full` 目录没有成功 witness JSON；`witness.md`/终端材料不能替代未生成的可重放见证。lower 的 40 个 dropped fixed differences 来自范围过滤，但其数学含义及是否构成“放松”与 6 轮记录存在措辞争议，**待人工裁定**。

### 5.4 概率证据

离线概率入口为 `Splight-H-RK/probability_results/8-2-8_636/summary.json`，修改于 2026-10-09 23:11，SHA-256 为 `04D25C…6026`。该记录的 seed 为 20261009，路径来源指向 exact accepted 文件：

- upper：4/1024，$log_2 \hat p=-8$；
- middle：268/4096，$log_2 \hat r=-3.9339108$；
- lower：因记录判定所需规模 $2^{20}\ge 2^{16}$ 而跳过；
- 组合概率 `available=false`，因此没有 $hat p^2\hat r\hat q^2$ 的实验值。

结论：概率证据**部分存在**，只能支撑已执行分量的观测值；完整实验概率缺失。该目录被 Git 忽略，产物没有不可变提交绑定。

### 5.5 代码版本与必要对照

- 当前仓库 HEAD 为 `144e236…`，但 `results/`、`probability_results/` 和 `rk-bd_verify/` 均被 Git 忽略，产物自身也未嵌入 commit 或源码哈希。
- 搜索在提交 `2ceee4bd454f2cae574f3e6a3173299dee11c348` 后约一小时产生；`rkboom.py` 等搜索核心文件从该提交到当前 HEAD 无差异。因此它是**最有证据支持的候选搜索代码版本**，但仍非严格绑定。
- 当前 `rkboom.py` SHA-256 为 `BE9023…E5B`，`tools/exact_verify.py` 为 `9A8B8…DD8`。
- 四密钥验证产物早于随后提交的验证器版本；当前 quartet verifier SHA-256 为 `233588…185A`，不能假定与生成产物时的工作树字节相同。
- 概率产物生成于 10 月 9 日，当前概率评估器 SHA-256 为 `1686BDC…96A5`，且 10 月 12 日冻结尚记录旧哈希 `917AFC…91F`；生成时版本只能推测，列为待核实。
- 环境版本、完整命令和依赖锁定缺失。
- `7-2-9_636` 只登记为较新 V2 中的同轮数对照：其模型端点、CAS 和概率覆盖不同，但不作为并列主结果。其他 18 轮历史配置只保留索引用途。
- `results.zip` 和 `backups/before_outer_key_objective_20260921_230859/.../8-2-8_636` 属于旧目标结果，不得替代 2026-09-22 的当前代表产物。

## 6. 两个代表结果的证据矩阵

| 证据类别 | SK 10 轮 `3-4-3_636` | RK 18 轮 `8-2-8_636` |
|---|---|---|
| 原始机器可读结果 | 存在，哈希已记录 | 存在，哈希已记录 |
| 截断路径与正式上下路径 | 存在 | 存在 |
| 单侧 exact SAT | 上下均存在 | 上下均存在 |
| concrete replay | 上下均 `PASS` | 上下均 `PASS` |
| 局部 quartet / Em | 未找到专门记录 | 2 轮 `SAT + PASS` |
| full quartet | 未找到 | 18 轮 `TIMEOUT/unknown`，无成功见证 |
| 概率记录 | $p,q,r$ 均有单次离线抽样，但非 full quartet | upper 与 middle 有抽样；lower 跳过；无组合值 |
| Git 归档 | 结果已在当前 HEAD 归档；离线概率和 concrete LP 被忽略 | 结果、概率、quartet 目录均被忽略 |
| 生成代码绑定 | 缺失；当前提交仅能作归档版本 | 缺失；只能给出最有支持的候选版本 |
| 环境与复现命令 | 不完整 | 不完整 |
| 独立实现交叉验证 | 未发现 | 未发现 |

## 7. 缺失项与待人工核实问题

以下事项必须在后续阶段获得人工结论或新增证据后才能解除；本阶段不作猜测：

1. `SK`、`RK` 的正式展开、适用模型和论文中的统一术语是什么？
2. SK 的上下段是否必须共享同一主密钥？现有两个不同 `master_key` 的分段见证能支持到何种严格结论？
3. SK 是否需要并能够补充完整 10 轮联合/quartet 验证；若不需要，理论理由和声明边界是什么？
4. RK full 18 轮的 `TIMEOUT/unknown` 在论文中应采用何种固定措辞；不得写成不可行或已验证。
5. RK lower 的 40 个 dropped fixed differences 与短轮记录的范围过滤是否同一规则；“完整”“放松”等措辞需统一裁定。
6. 两个代表结果生成时的准确 Git commit、未提交工作树差异、Python/Gurobi/Z3 版本和完整命令能否从外部日志恢复？
7. SK 外部概率模块的仓库/提交是什么；两仓概率产物应绑定哪个评估器版本？
8. SK 离线分量估计与模型端点差异的数学解释是什么？在解释确认前只能并列报告不同口径，不能互相替代。
9. RK lower 概率未执行，故完整实验组合概率缺失；是否需要补证由人工决定，本阶段禁止启动实验。
10. 概率单 seed、单 trial 且无置信区间；可发表的统计口径和最低重复要求待定。
11. `SPLIGHT_PROFILE_FREEZE_v1.md` 所涉形式化规范版本冲突、正式 IEEE 全文可得性及 start/profile 口径仍需人工核对。
12. `spm05b_p5_pending_registry.md` 未跟踪；其中哪些事项获批准、是否纳入正式证据链尚未确定。

## 8. 后续人工审查的最短入口

建议按以下顺序审查，而不是从旧论文正文开始：

1. 本清单的第 2、6、7 节：确认版本边界、证据等级和待核实项。
2. SK 原始入口：`Splight-H/results/3-4-3_636/3-4-3_636.json`、`exact_summary.json`、上下 `accepted.json`、`probability_results/3-4-3_636/summary.json`。
3. RK 原始入口：`Splight-H-RK/results/8-2-8_636/.json/8-2-8.json`、`exact_summary.json`、`rk-bd_verify/8-2-8_636/{em,full}/summary.json`、`probability_results/8-2-8_636/summary.json`。
4. 哈希与历史索引：`paper_write/evidence_freeze/manifest.md` 和 `draft/results_data/result_source_map.md`。
5. 选择与争议记录：已跟踪的 `spm04e_targeted_revision_audit.md`，再对照未跟踪的 `spm05b_p5_pending_registry.md`。

## 9. 阶段一停止点

阶段一只读盘点到此结束。已建立两个当前代表结果的原始证据入口，区分了原始记录、历史冻结、后续审计和未跟踪待审材料，并登记所有已见缺口与版本不确定性。未开始论文正文写作；等待人工审查。
