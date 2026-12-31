# 全稿图、表、算法映射总台账 (`figure_table_algorithm_inventory.md`)

> **文档职责**：统一管理本论文（`draft/chapters/`）全部图、表、算法的唯一编号、所属章节与行号、符合《信息安全学报》规范的中英文双语题注、源文件映射及单双栏排版建议，供后续转入 LaTeX 与 Word 时逐一对应。**本文件为工作台账，不纳入正文编号。**

- **最近更新时间**：2026-12-31（Asia/Shanghai）
- **关联稿件状态追踪**：[`MANUSCRIPT_STATUS.md`](MANUSCRIPT_STATUS.md)
- **关联插图核对说明**：[`../figures/README.md`](../figures/README.md)
- **关联中文插图迁移计划**：[`../figures/paper_figures_migration_plan.md`](../figures/paper_figures_migration_plan.md)
- **关联唯一权威术语台账**：[`../../decisions/terminology_decisions.md`](../../decisions/terminology_decisions.md)

---

## 一、已冻结的全稿唯一符号与术语口径

1. **全稿统一轮号下标版符号**：轮号统一为下标 $i$（图 4–图 7 行标同步改为 `i=0,...`）。状态分支与中间状态统一写作 $Xl_i, Y_i, L_i, RK_i, A_i, Z_i, Xr_i$，线性层算子写作 $\mathcal{L}$，第 2、3、4 章四元组执行标签统一采用无括号上标（如 $P^a, C^a, X_i^a, RK_8^a[5], RK_{10}^a[5], K^a$），彻底弃用旧 `Original` 记法（$X_L^r, Y^r, L^r, RK^r$）与旧 `Paper` 记法（$X_{r,\mathrm L}, P_r$）。
2. **主密钥差分与移位**：主密钥差分统一写作 $\Delta K,\nabla K$。正文与图 1 写 $\operatorname{SHI}^2$，图 4–图 7 窄竖线保留 $\lll 2$ 并在图注注明等价于 $\operatorname{SHI}^2$。
3. **中英文术语口径（口径 A 精简版）**：中文正文、标题、表题与中文图注统一使用 **“飞去来器”** 与 **“矩形”**（首次出现不附英文括号）。英文摘要及英文图/表题使用对应英文 `boomerang` / `rectangle`。

---

## 二、插图映射总表（图 1–图 7）

| 编号 | 章节与位置 | 中文图题 / 英文图题 | 入库 PDF（`draft/figures/`） | 绘图源目录（`paper_figures/`） | `draft_latex/figures/` 状态 | 排版建议 | 当前状态 |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **图 1** | 2.1 节末（[02_preliminaries.md](02_preliminaries.md)） | **图 1** Splight 算法结构示意图（(a) 轮函数、(b) 密钥编排）<br>**Figure 1** Structure of the Splight block cipher | [ch02_splight_round.pdf](../figures/ch02_splight_round.pdf)<br>[ch02_splight_ks.pdf](../figures/ch02_splight_ks.pdf) | `paper_figures/src/`（通用无后缀 PDF 存 `paper_figures/pdf/`） | 🟢 已同步（2026-12-25） | 单栏内左右并排（`8.32 cm` 宽，等高 `6.14 cm`） | 🟢 **已定稿（纯黑白竖向通用版）** |
| **图 2** | 2.2 节（[02_preliminaries.md](02_preliminaries.md)） | **图 2** 飞去来器攻击与三明治攻击结构示意图（(a) 飞去来器攻击、(b) 三明治攻击）<br>**Figure 2** Structures of the boomerang attack and the sandwich attack | [ch02_boomerang_attack.pdf](../figures/ch02_boomerang_attack.pdf)<br>[ch02_sandwich_attack.pdf](../figures/ch02_sandwich_attack.pdf) | `paper_figures/src/ch02_boomerang_attack.tex`<br>`paper_figures/src/ch02_sandwich_attack.tex`（通用无后缀 PDF 存 `paper_figures/pdf/`） | ⏳ 待转排同步 | 单栏内左右并排（等宽等高 `4.28 × 5.88 cm`） | 🟢 **已定稿（2026-12-30 入库，语言无关通用版）** |
| **图 3** | 2.2 节末（[02_preliminaries.md](02_preliminaries.md)） | **图 3** 相关密钥飞去来器攻击结构示意图<br>**Figure 3** Structure of the related-key boomerang attack | [ch02_rk_boomerang_attack.pdf](../figures/ch02_rk_boomerang_attack.pdf) | `paper_figures/src/ch02_rk_boomerang_attack.tex`（通用无后缀 PDF 存 `paper_figures/pdf/`） | ⏳ 待转排同步 | 单栏居中（`5.84 × 5.20 cm`） | 🟢 **已定稿（2026-12-30 入库，顶部四密钥平行四边形 + 侧方短箭头注入）** |
| **图 4** | 3.2 节 SK 案例（[03_boomerang_search.md](03_boomerang_search.md)） | **图 4** Splight 单密钥 10 轮 $(3,4,3)$ 飞去来器区分器的差分路径与活跃分布<br>**Figure 4** Differential trails and activity distribution of the single-key 10-round $(3,4,3)$ boomerang distinguisher on Splight | [ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf) | `paper_figures/src/ch03_sk_10r_3_4_3.tex`（支持 `ch`/`en`，原外部版保留） | 🟢 已同步中文新版（2026-12-25） | 跨双栏（`figure*` / 独立整页） | 🟢 **已定稿（双语自包含包）** |
| **图 5** | 3.2 节 RK 案例（[03_boomerang_search.md](03_boomerang_search.md)） | **图 5** Splight 相关密钥 18 轮 $(8,2,8)$ 飞去来器区分器的差分路径与活跃分布<br>**Figure 5** Differential trails and activity distribution of the related-key 18-round $(8,2,8)$ boomerang distinguisher on Splight | [ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf) | `paper_figures/src/ch03_rk_18r_8_2_8.tex`（支持 `ch`/`en`，原外部版保留） | 🟢 已同步中文新版（2026-12-25） | 跨双栏（`figure*` / 独立整页） | 🟢 **已定稿（双语自包含包，保留中间轮 `rk` 截断活跃位置说明）** |
| **图 6** | 4.1 节 SK 13 轮（[04_rectangle_attack.md](04_rectangle_attack.md)） | **图 6** Splight 单密钥 13 轮矩形密钥恢复扩展图<br>**Figure 6** Key-recovery extension for the single-key 13-round rectangle attack on Splight | [ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf) | `paper_figures/src/ch04_sk_13r_1_10_2.tex`（支持 `ch`/`en`，原外部版保留） | 🟢 已替换为 13 轮中文新版（2026-12-25） | 单栏或跨双栏 | 🟢 **已定稿（双语自包含包）** |
| **图 7** | 4.2 节 RK 22 轮（[04_rectangle_attack.md](04_rectangle_attack.md)） | **图 7** Splight 相关密钥 22 轮矩形密钥恢复扩展图<br>**Figure 7** Key-recovery extension for the related-key 22-round rectangle attack on Splight | [ch04_rk_22r_2_18_2.pdf](../figures/ch04_rk_22r_2_18_2.pdf) | `paper_figures/src/ch04_rk_22r_2_18_2.tex`（支持 `ch`/`en`，原外部版保留） | 🟢 已同步中文新版（2026-12-25） | 单栏或跨双栏 | 🟢 **已定稿（双语自包含包）** |

---

## 三、表格映射总表（表 1–表 6）

| 编号 | 章节与位置 | 中文表题 / 英文表题 | 规模（列 × 数据行） | 排版建议 | 当前状态 |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **表 1** | 第 1 章（[01_introduction.md](01_introduction.md)） | **表 1** Splight 分组密码已有公开分析与本文研究结果对比<br>**Table 1** Comparison of existing public cryptanalysis and our results on Splight | 8 × 8 | 跨双栏（`table*`） | 🟢 已定稿（2026-12-31 拆分为 8 列并去除表题括号，严格对齐表 4/表 6） |
| **表 2** | 2.1 节（[02_preliminaries.md](02_preliminaries.md)） | **表 2** Splight 的十六进制 4 比特 S 盒定义<br>**Table 2** 4-bit S-box of Splight in hexadecimal | 17 × 1 | 单栏 | 🟢 已定稿（2026-12-30 去除中文括号） |
| **表 3** | 3.2 节（[03_boomerang_search.md](03_boomerang_search.md)） | **表 3** 独立性假设下的 Splight 飞去来器区分器三段划分初筛对比<br>**Table 3** Preliminary comparison of three-part partitions for Splight boomerang distinguishers under the independence assumption | 6 × 6 | 跨双栏（`table*`） | 🟢 已定稿（2026-12-27 合并 SK/RK 初筛表） |
| **表 4** | 3.2 节（[03_boomerang_search.md](03_boomerang_search.md)） | **表 4** Splight 两个代表飞去来器区分器的精确概率构件与主值汇总<br>**Table 4** Summary of exact probability components and main probabilities for the two representative Splight boomerang distinguishers | 7 × 2 | 跨双栏（`table*`） | 🟢 已定稿（2026-12-27 更新编号并精简口径） |
| **表 5** | 3.2 节（[03_boomerang_search.md](03_boomerang_search.md)） | **表 5** Splight 飞去来器区分器的中间段局部与缩减轮实验验证汇总<br>**Table 5** Summary of middle-part and reduced-round experimental verifications for the Splight boomerang distinguishers | 7 × 4 | 跨双栏（`table*`） | 🟢 已定稿（2026-12-27 新增实验验证汇总表） |
| **表 6** | 第 4 章末（[04_rectangle_attack.md](04_rectangle_attack.md)） | **表 6** Splight 约化轮矩形密钥恢复攻击结果汇总<br>**Table 6** Summary of rectangle key-recovery attacks on round-reduced Splight | 8 × 2 | 跨双栏（`table*`） | 🟢 已定稿（2026-12-27 核对 SK 13/RK 22 主算例一致） |

---

## 四、算法映射总表（算法 1）

| 编号 | 章节与位置 | 算法名称 | 输入 / 输出 | 模板排版规范（`OBJ-011`） | 当前状态 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **算法 1** | 3.1 节（[03_boomerang_search.md](03_boomerang_search.md)） | Splight 飞去来器路径搜索 | 输入：$\mathrm{mode}\in\{0,1\}$、$\boldsymbol r$、$\boldsymbol w$、$\mathcal C$<br>输出：$\mathcal P$ | 标题“算法 1 Splight 飞去来器路径搜索”，10 pt 宋体，关键词大写（`WHILE`/`DO`/`IF`/`THEN`/`ELSE IF`/`CONTINUE`/`END IF`/`END WHILE`/`RETURN`） | 🟢 已定稿（2026-12-25 补齐编号与关键词大写） |

---

## 五、后续可选补充清单（待已有内容全部定稿后逐一裁定）

| 序号 | 拟增补对象 | 拟放置章节 | 内容说明与预期作用 | 当前裁定 |
| :---: | :--- | :--- | :--- | :---: |
| 1 | **飞去来器区分器示意图** | 2.2 节 | 飞去来器与三明治结构双子图（图 2）及相关密钥飞去来器结构图（图 3） | 🟢 已落地入库（2026-12-30） |
| 2 | **矩形密钥恢复通用框架图** | 第 4 章导语或 4.1 节前 | 纯黑白 $E_b / E_d / E_f$ 扩展框架图，标示 $r_b,r_f,m_b,m_f$ 与明密文侧预猜位置 | ⏳ 待后续决定 |
| 3 | **密文侧单记录两步哈希匹配示意图** | 4.2 节 | 对比显式对 128 比特匹配（$2^{125.73}$）与单记录 64 比特下边碰撞 + 结构编号匹配（$2^{94.73}$） | ⏳ 待后续决定 |
| 4 | **可选算法 2** | 4.2 节 | 将密文侧单记录两步哈希匹配提炼为紧凑伪代码 | ⏳ 待后续决定 |
