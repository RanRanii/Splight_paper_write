# 第 3 章 Splight 飞去来器区分器的自动化搜索与结果分析

<!--
修订版，2026-12-27（Asia/Shanghai；两节制精简版，更新章首与 3.2 节，合并表 3 并新增表 5 实验验证汇总，统一无括号上标与第 4 章衔接）。
结构依据：../planning/paper_structure.md 第 3 章。
模型及算法依据：../../decisions/search_model_specification.md 第 2–5 节。
理论与归档依据：
- SK 10 轮 (3,4,3) 权威版本 A（3-4-3_636-1020）外部段聚类：../../draft_artifact/external_trail_clustering/sk10_343_clustering_20261223/
- RK 18 轮 (8,2,8) 权威 COPT-new 路径、模 4 轨道分解与 Em 精确概率：../../draft_artifact/em_orbit_theory_copt_20261222/
- RK 18 轮外部段聚类：../../draft_artifact/external_trail_clustering/rk18_copt_clustering_20261223/
- 通用理论文档：../theory/splight_key_schedule_orbit_properties.md、../theory/splight_em_connectivity_derivation_framework.md、../theory/boomerang_pb_composition_and_key_domain_theory.md。
符号依据：../../decisions/terminology_and_scope.md；写作要求：../../docs/user_requirements.md。
文中的“待补”与“图位”是初稿编辑标记；图、表、算法及公式的最终编号待排版统一确定。
-->

本章研究 Splight 在单密钥与相关密钥环境下的飞去来器区分器自动化搜索与概率分析。3.1 节建立面向 Splight 双层 S–P–S 轮函数与非线性密钥编排的两阶段自动化搜索模型与算法。3.2 节应用该模型构造单密钥 10 轮与相关密钥 18 轮两类代表区分器，给出精确概率估计与简明实验验证，为第 4 章矩形密钥恢复攻击提供统一输入。

## 3.1 自动化搜索模型

为高效搜索 Splight 的飞去来器区分器，本文构建了先搜索截断活跃模式、再执行具体差分实例化与一致性验证的两阶段自动化搜索流程。在整体建模架构上，本文沿用了 Hadipour 等人面向 Feistel 结构提出的三段划分、中间连接部分无异或抵消传播、共同活跃 S 盒的线性化建模以及三段加权目标等思路 [@HadipourNagelerEichlseder2022Feistel]。在相关密钥环境下，针对含非线性 S 盒的密钥编排，本文借鉴了 Shi 等人利用梯子开关约束禁止中间段密钥 S 盒共同活跃并在外部段计入密钥活跃开销的方法 [@ShiRenChen2026HALFLOOP]。鉴于上述模型分别针对常规单层 S 盒广义 Feistel 与 SPN 结构设计，无法直接刻画 Splight 的双层 S–P–S 轮函数及其非线性密钥编排引发的全局路径冲突与有效密钥域缩减问题，本文面向 Splight 结构建立了覆盖单轮两层 16 个状态 S 盒的半字节级模型，在具体实例化阶段将外部段权重细分为状态权重与密钥编排权重，并将基于真实轮函数与 128 比特密钥编排的 SAT 一致性检验与排除约束循环嵌入主流程，以保证所保留路径在真实密码结构下可实现。

将搜索区间依次划分为前段 $E_0$、中间段 $E_m$ 和后段 $E_1$，轮数分别为 $r_0,r_m,r_1$，并定义

$$
R_0=r_0+r_m,\qquad R_1=r_m+r_1,\qquad R=r_0+r_m+r_1.
$$

全局轮编号从 $i=0$ 开始，三段分别对应 $0\le i<r_0$、$r_0\le i<R_0$ 和 $R_0\le i<R$。上差分路径的截断活跃覆盖 $E_0$ 与 $E_m$，下差分路径的截断活跃覆盖 $E_m$ 与 $E_1$。中间段记录两条路径在相同 S 盒位置上的共同活跃。内部状态沿用 $X_i^a=Xl_i^a\parallel Xr_i^a$，半字节位置记为 $X_i^a[j]$。上差分 $\Delta$ 对应数据配对 $(a,b)$、$(c,d)$，下差分 $\nabla$ 对应 $(a,c)$、$(b,d)$。

第一阶段采用混合整数线性规划（MILP）描述截断活跃传播，以加权活跃 S 盒数量为目标搜索候选模式。第二阶段固定该模式，利用差分分布表（DDT）约束实例化上、下差分路径，并借助可满足性（SAT）求解判定相应范围内是否存在满足差分条件的数据。截断搜索确定活跃位置，具体实例化确定差分取值和路径权重，可满足性判定则确认这些差分条件能否由真实轮函数及相应密钥编排实现。

<!-- 2026-11-22 作者确认：两阶段自动化搜索框架已有下文算法支撑，暂不安排框架图。 -->

令二进制变量 $au_{i,j}$、$al_{i,j}$ 分别表示上、下差分路径在第 $i$ 轮第 $j$ 个状态 S 盒位置是否活跃。每轮包含两层 S 盒，$j=0,\ldots,7$ 对应第一层，$j=8,\ldots,15$ 对应第二层。由于 $S$ 是双射，输入差分非零当且仅当输出差分非零，因而截断阶段以活跃指标描述 S 盒传播，具体差分转移及其 DDT 权重留待第二阶段处理。活跃状态沿 Splight 的线性层、轮密钥异或和分支更新关系传播。外部段 $E_0,E_1$ 的 XOR 活跃传播允许抵消，中间段 $E_m$ 的状态侧 XOR 活跃传播采用无异或抵消约定。

中间段的共同活跃指标 $s_{i,j}$ 满足

$$
s_{i,j}=au_{i,j}\land al_{i,j},\qquad r_0\le i<R_0,
$$

其线性表示为

$$
s_{i,j}\le au_{i,j},\qquad s_{i,j}\le al_{i,j},\qquad s_{i,j}\ge au_{i,j}+al_{i,j}-1.
$$

因此，只有上、下路径在同一轮的同一 S 盒位置均活跃时，该位置才计入中间段目标。共同活跃数量反映两条路径活跃位置的交叠，而上、下路径各自的活跃数量由 $au_{i,j}$ 和 $al_{i,j}$ 分别描述。

单密钥环境下，各执行使用相同主密钥，轮密钥差分为零。截断目标仅统计状态 S 盒活跃，写为

$$
\min\quad w_0\sum_{i=0}^{r_0-1}\sum_{j=0}^{15}au_{i,j}+w_m\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}+w_1\sum_{i=R_0}^{R-1}\sum_{j=0}^{15}al_{i,j}.
$$

其中，$w_0,w_m,w_1$ 分别控制前段上路径活跃、中间段共同活跃和后段下路径活跃在目标中的权重。三个求和项分别对应三个轮数区间，$E_m$ 通过共同活跃指标单独计数。

相关密钥环境下，轮密钥差分由主密钥差分经密钥编排传播得到，因而搜索模型还需描述密钥侧的差分活跃。令 $auk_{i,t}$、$alk_{i,t}$ 分别表示上、下路径的密钥编排 S 盒活跃指标，其中 $t\in\{0,1\}$ 分别对应密钥编排中第 3 和第 7 个半字节处的 S 盒。中间段施加

$$
auk_{i,t}+alk_{i,t}\le 1,\qquad r_0\le i<R_0,\quad t\in\{0,1\}.
$$

该约束使同一密钥编排 S 盒在两条路径中至多一方活跃。相关密钥目标函数为

$$
\min\quad w_0\left(\sum_{i=0}^{r_0-1}\sum_{j=0}^{15}au_{i,j}+\sum_{i=0}^{r_0-1}\sum_{t=0}^{1}auk_{i,t}\right)+w_m\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}+w_1\left(\sum_{i=R_0}^{R-1}\sum_{j=0}^{15}al_{i,j}+\sum_{i=R_0}^{R-1}\sum_{t=0}^{1}alk_{i,t}\right).
$$

前段和后段分别增加对应路径的密钥编排 S 盒活跃，中间段仍仅统计状态侧共同活跃 S 盒。上述互斥约束使密钥侧无需设置共同活跃指标或相应目标项。固定轮常数 $c_i$ 在同轮 XOR 差分中抵消，因此截断模型不显式引入轮常数变量。

取得候选截断模式后，第二阶段固定零差分与非零差分的位置关系，以 DDT 约束描述合法的 S 盒输入、输出差分转移，并分别优化上、下路径的 DDT 权重。每个合法转移的权重为其 DDT 转移概率的以 2 为底的负对数，路径权重由所计入转移的权重累加得到，记为 $Wu$ 和 $Wl$。本章结果中的 $Wu$、$Wl$ 分别对应 $E_0$ 上路径和 $E_1$ 下路径的外部段权重。相关密钥情形下可进一步分解为状态权重与密钥编排权重，即 $Wu=Wu^{\mathrm{data}}+Wu^{\mathrm{key}}$、$Wl=Wl^{\mathrm{data}}+Wl^{\mathrm{key}}$，以便在概率分析中区分静态密钥编排条件与动态状态传播。密钥编排传播所需的约束与目标函数计入的轮段分别处理。截断目标使用活跃位置计数，具体实例化目标使用 DDT 转移权重，两者承担不同的搜索作用。

对每个具体差分候选，根据其固定差分条件确定适用的检验范围。$\mathrm{upper}$、$\mathrm{lower}$、$\mathrm{full}$ 分别对应上路径、下路径与四元组联合范围：$\mathrm{upper}$、$\mathrm{lower}$ 分别判定上、下差分路径是否存在符合条件的数据对，$\mathrm{full}$ 判定联合范围内是否存在可行解。可满足性模型使用真实轮函数，并在相应密钥环境下保留必要的密钥编排约束。$\mathrm{SAT}$ 表示该范围存在可行解，$\mathrm{UNSAT}$ 表示该范围的约束不可满足。对 SAT 求解得到的可行解，代入真实轮函数与密钥编排核对输入输出差分。

整体搜索采用算法 1 所示的内外层循环。环境参数 $\mathrm{mode}=0$ 表示单密钥，$\mathrm{mode}=1$ 表示相关密钥。$\boldsymbol r=(r_0,r_m,r_1)$、$\boldsymbol w=(w_0,w_m,w_1)$ 分别给出轮数划分和目标权重，$\mathcal C$ 表示预先确定的固定差分条件及其他搜索约束。

<!-- 以下算法沿用 ../../decisions/search_model_specification.md 第 5.1 节已确认版本；变量及状态语义对应第 5.2–5.4 节。 -->

**算法 1** Splight 飞去来器路径搜索

**输入：** $\mathrm{mode}\in\{0,1\}$、轮数划分 $\boldsymbol r$、权重 $\boldsymbol w$、固定条件 $\mathcal C$。

**输出：** 飞去来器路径结果集合 $\mathcal P$。

$$
\begin{aligned}
&\mathcal P\gets\varnothing;\\
&\mathcal M_T\gets
 \operatorname{MILP}_{\mathrm{trunc}}
 (\mathrm{mode},\boldsymbol r,\boldsymbol w,\mathcal C);\\[3pt]
&\mathbf{WHILE}\ \mathcal F(\mathcal M_T)\neq\varnothing\
 \mathbf{DO}\\
&\quad\tau\gets\operatorname{SolveMILP}(\mathcal M_T);\\
&\quad\mathcal M_C\gets
 \operatorname{MILP}_{\mathrm{diff}}(\mathrm{mode},\tau,\mathcal C);\\[3pt]
&\quad\mathbf{WHILE}\ \mathcal F(\mathcal M_C)\neq\varnothing\
 \mathbf{DO}\\
&\qquad c\gets\operatorname{SolveMILP}(\mathcal M_C);\\
&\qquad\mathbf{IF}\ \exists s\in\mathcal V_c:
 \operatorname{SolveSAT}(\mathcal S_s(c;\mathrm{mode}))
 =\mathrm{UNSAT}\ \mathbf{THEN}\\
&\qquad\quad\mathcal M_C\gets
 \mathcal M_C\cup\{\operatorname{Cut}(c)\};\\
&\qquad\quad\mathbf{CONTINUE};\\
&\qquad\mathbf{ELSE\ IF}\ \forall s\in\mathcal V_c:
 \operatorname{SolveSAT}(\mathcal S_s(c;\mathrm{mode}))
 =\mathrm{SAT}\ \mathbf{THEN}\\
&\qquad\quad\mathcal P\gets\mathcal P\cup\{\operatorname{Path}(c)\};\\
&\qquad\mathbf{END\ IF}\\
&\qquad\mathcal M_C\gets
 \mathcal M_C\cup\{\operatorname{Cut}(c)\};\\
&\quad\mathbf{END\ WHILE}\\
&\quad\mathcal M_T\gets
 \mathcal M_T\cup\{\operatorname{Cut}(\tau)\};\\
&\mathbf{END\ WHILE}\\
&\mathbf{RETURN}\;\mathcal P.
\end{aligned}
$$

其中，$\mathcal M_T$ 是截断差分 MILP，$\mathcal M_C$ 是固定截断模式后的具体差分 MILP 及候选枚举的统称，$\mathcal F(\mathcal M)$ 表示模型的可行解集合。外层求解得到截断模式 $\tau$，内层据此产生具体差分候选 $c$。$\operatorname{SolveMILP}$ 按相应模型的既定目标求解，具体实例化仍分别优化上、下路径的 DDT 权重。验证范围集合 $\mathcal V_c\subseteq\{\mathrm{upper},\mathrm{lower},\mathrm{full}\}$ 由当前候选的要求确定，$\mathcal S_s(c;\mathrm{mode})$ 为范围 $s$ 下的 SAT 验证模型，$\operatorname{SolveSAT}$ 返回其求解状态。其中 $s$ 表示检验范围，区别于共同活跃指标 $s_{i,j}$。

任一适用范围返回 $\mathrm{UNSAT}$ 时，算法排除当前具体差分候选，继续搜索同一截断模式下的其他候选。全部适用范围返回 $\mathrm{SAT}$，且可行解经真实轮函数核对无误时，才将路径加入 $\mathcal P$。$\operatorname{Path}(c)$ 提取上、下差分路径、端点 $\alpha,\delta$、路径权重及适用的密钥差分信息。

为避免重复枚举，已处理候选通过排除约束移出待搜索集合。设唯一标识当前候选的二进制变量为 $\boldsymbol z=(z_1,\ldots,z_n)$，当前赋值为 $\boldsymbol z^*=(z_1^*,\ldots,z_n^*)$，则使用

$$
\operatorname{Cut}(\boldsymbol z^*):
\qquad
\sum_{i:z_i^*=0}z_i+
\sum_{i:z_i^*=1}(1-z_i)\geq1.
$$

左侧统计新赋值与当前赋值不同的位数，要求至少一位不同。$\operatorname{Cut}(c)$ 按具体差分候选的全部变量赋值排除，$\operatorname{Cut}(\tau)$ 按标识截断模式的活跃变量排除，$\mathcal M\cup\{\operatorname{Cut}(\cdot)\}$ 表示向模型追加相应约束。已接受候选保存后也加入排除约束，以继续搜索其他路径。

若某具体差分候选的可满足性判定因求解资源受限返回未决状态（$\mathrm{UNKNOWN}$ 或 $\mathrm{TIMEOUT}$），则跳过该候选而不纳入结果集 $\mathcal P$，并在内层模型中将其排除以避免重复求解。仅当当前截断模式下的具体差分候选全部穷尽时，方在外层模型中追加排除约束 $\operatorname{Cut}(\tau)$；当截断模型无可行解或达到预设求解上限时算法终止。

## 3.2 Splight 的飞去来器区分器

原设计文献 [@ZhouEtAl2026Splight] 仅评估了 Splight 的单向差分与线性活跃 S 盒下界，尚未给出飞去来器安全性分析。本文基于 Python 3.12（Intel Core i7-10700 @ 2.90 GHz，16 GB 内存）实现 3.1 节模型，调用 COPT（早期单密钥基线亦经 Gurobi 复核）求解 MILP 模型，并借助 Z3 完成可满足性判定与全权重路径枚举。依据三明治概率范式 $P_B=p^2rq^2$，外部段权重以平方计入而中间段仅计一次，结合 Splight 4 比特 S 盒代价，截断搜索统一设定 $(w_0,w_m,w_1)=(6,3,6)$。为在固定轮数下横向初筛不同三段划分，在独立性假设下沿用外部段 DDT 权重并将每个共同活跃状态 S 盒的连接概率估为 $2^{-2}$，记初筛估计为

$$
P_{\mathrm{est}}=2^{-2Wu-2Wl-2\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}}.
$$

表 3 列出了单密钥 10 轮与相关密钥 18 轮中满足 $P_{\mathrm{est}}>2^{-64}$ 的全部有效划分，各配置的上下外部路径均通过 SAT 判定并代入真实轮函数与密钥编排核对无误。

**表 3** 独立性假设下的 Splight 飞去来器区分器三段划分初筛对比

**Table 3** Preliminary comparison of three-part partitions for Splight boomerang distinguishers under the independence assumption

| 环境与总轮数 | 三段划分 | $Wu$ | $Wl$ | 共同活跃 S 盒个数 | 概率估计 $P_{\mathrm{est}}$ |
|---|---|---:|---:|---:|---:|
| 单密钥 10 轮 | $(2,6,2)$ | 12 | 12 | 4 | $2^{-56}$ |
| **单密钥 10 轮** | **$(3,4,3)$** | **12** | **12** | **4** | **$2^{-56}$** |
| 单密钥 10 轮 | $(3,5,2)$ | 12 | 12 | 4 | $2^{-56}$ |
| 单密钥 10 轮 | $(4,3,3)$ | 16 | 12 | 3 | $2^{-62}$ |
| **相关密钥 18 轮** | **$(8,2,8)$** | **8** | **18** | **2** | **$2^{-56}$** |
| 相关密钥 18 轮 | $(7,2,9)$ | 12 | 18 | 0 | $2^{-60}$ |

**单密钥 10 轮区分器。** 在表 3 顶排并列最优的三组单密钥划分中，兼顾结构对称性与中间段精确分析可行性，本文选取 $(3,4,3)$ 作为代表区分器（三段分别覆盖 $0\le i<3$、$3\le i<7$ 和 $7\le i<10$）。按 $Xl\parallel Xr$ 拼接顺序，其端点差分为 $\alpha=\mathtt{2000000022020200}$ 与 $\delta=\mathtt{0020020000002000}$，中间边界为 $\Delta X_3=\mathtt{0200000000000000}$ 与 $\nabla X_7=\mathtt{0000000000000002}$。外部段权重对称分布（$Wu=Wl=12$），中间 4 轮共含 4 个共同活跃 S 盒，位于 $(3,10),(5,12),(5,15),(6,12)$，均在第二层 S 盒。该区分器上下外部段均返回 $\mathrm{SAT}$ 并通过加密回放核对，因完整 10 轮四元组联合 SAT 复杂度过高而未直接求得全局可行解。路径与活跃分布如图 2 所示（左右分栏展示上下路径，中间段重复绘制不增加轮数，图中 $\lll 2$ 等价于 $\operatorname{SHI}^2$）。

<!-- 2026-12-25 已重编为中文图例与统一轮号下标版，来源及校验见 ../figures/README.md -->
> 插图文件：[ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf)
>
> **图 2** Splight 单密钥 10 轮 $(3,4,3)$ 飞去来器区分器的差分路径与活跃分布
>
> **Figure 2** Differential trails and activity distribution of the single-key 10-round $(3,4,3)$ boomerang distinguisher on Splight

**相关密钥 18 轮区分器。** 表 3 中 $(8,2,8)$ 取得最优初筛估计（三段依次覆盖 $0\le i<8$、$8\le i<10$ 和 $10\le i<18$），选为相关密钥代表区分器。其端点差分与主密钥差分为

$$
\begin{aligned}
\alpha&=\mathtt{0000000002000000},&
\delta&=\mathtt{0020000000000002},\\
\Delta K&=\mathtt{00000020000002000000200000020000},&
\nabla K&=\mathtt{00C0004000000C004000800000020006},
\end{aligned}
$$

中间边界为 $\Delta X_8=\mathtt{0000200000000000}$ 与 $\nabla X_{10}=\mathtt{0000000000020000}$。上路径权重 $Wu=8$ 全部来自状态侧（$Wu^{\mathrm{key}}=0$），下路径权重 $Wl=18$ 由状态侧权重 $Wl^{\mathrm{data}}=14$ 与第 11、15 轮的密钥编排权重 $Wl^{\mathrm{key}}=4$ 构成。中间 2 轮仅在第 9 轮含 2 个状态侧共同活跃 S 盒 $(9,3)$ 与 $(9,8)$，密钥编排 S 盒满足互斥约束而无共同活跃开销。可满足性验证表明，上下外部段、独立中间 2 轮以及包含中间轮具体差分约束的完整 18 轮四元组模型均返回 $\mathrm{SAT}$ 并通过真实回放核对；若放开全部中间状态仅约束 $(\alpha,\delta)$，则在求解时限内返回 $\mathrm{UNKNOWN}$。路径与活跃分布如图 3 所示（第 8、9 轮以截断活跃掩码绘制，中间两轮轮密钥彩色格仅标示截断活跃位置）。

<!-- 2026-12-25 已重编为中文图例与统一轮号下标版，基于 COPT local 数据，来源及校验见 ../figures/README.md -->
> 插图文件：[ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf)
>
> **图 3** Splight 相关密钥 18 轮 $(8,2,8)$ 飞去来器区分器的差分路径与活跃分布
>
> **Figure 3** Differential trails and activity distribution of the related-key 18-round $(8,2,8)$ boomerang distinguisher on Splight

**精确概率估计。** 上述初筛估计 $P_{\mathrm{est}}$ 未区分中间段真实连接结构、外部段路径聚类与非线性密钥编排的有效密钥域，下面分别给出两类区分器的精确概率评估，完整构件与最终主值汇总于表 4。

对于单密钥 10 轮 $(3,4,3)$ 区分器，在固定中间边界 $(\Delta X_3,\nabla X_7)$ 与全零轮密钥下，基于逐轮满足四状态异或为零且局部分组输入独立重采样的马尔可夫模型，记 $n_3\text{--}n_6$ 为第 3 至第 6 轮保留两层 S 盒依赖的 16 比特分组合法输入计数，对跨轮共享半字节差分求和得中间 4 轮连接概率

$$
r_{\mathrm{SK}}
=2^{-64}\!\sum_{x,y,d_0,d_1,w,z_2,z_3\in\mathbb F_2^4}
n_3(x,y)n_4(x,d_0,d_1,y)n_5(d_0,d_1,w,z_2,z_3)n_6(x,w,z_2,z_3)
=\frac{45\,518\,455}{2^{36}}\approx 2^{-10.56}.
$$

仅计单条外部路径时组合概率为 $2^{-48}r_{\mathrm{SK}}\approx 2^{-58.56}$。进一步以 Z3 对 3 轮 $E_0$ 与 $E_1$ 执行固定端点全权重无截断枚举，两段全部合法路径均落于权重 $[12,16]$ 且各含 9 条（权重 12 至 16 依次为 1、2、0、2、4 条），得单侧聚类概率 $\hat p=\hat q=5/2^{13}\approx 2^{-10.68}$，两侧平方共计带来 $5.29$ 比特增益。全密钥空间（$\lvert\Omega_K\rvert=2^{128}$）下最终主概率为 $P_{B,\mathrm{SK}}=\hat p^2 r_{\mathrm{SK}}\hat q^2=28\,449\,034\,375/2^{88}\approx 2^{-53.27}$。

对于相关密钥 18 轮 $(8,2,8)$ 区分器，中间两轮轮密钥差分为 $\Delta RK_8=\Delta RK_9=\mathtt{00000000}$、$\nabla RK_8=\mathtt{0E000000}$ 与 $\nabla RK_9=\mathtt{80000000}$。记 $u,v\in\mathbb F_2^4$ 为第 8 轮第二分组输出进入第 9 轮第一分组的跨轮差分，$n_8(u,v;\theta)$ 与 $n_9(u,v)$ 为对应 16 比特分组合法输入计数，其中唯一影响连接概率的轮密钥半字节为 $\theta=RK_8^a[5]$，由此得条件连接概率与 16 值均匀均值

$$
r_{\mathrm{RK}}(\theta)=2^{-32}\sum_{u,v\in\mathbb F_2^4}n_8(u,v;\theta)n_9(u,v),\qquad
\bar r_{\mathrm{RK}}=\frac{1}{16}\sum_{\theta\in\mathbb F_2^4}r_{\mathrm{RK}}(\theta)=\frac{1361}{8192}\approx 2^{-2.59}.
$$

由第 2 章模 4 轨道分解性质，18 轮坐标下全部非零密钥差分集中于单一核心轨道 $\mathcal F_2$，其余三轨道贡献 $2^{96}$ 自由状态。对 $\mathcal F_2$ 执行全空间枚举得 $2^{19}$ 个合法状态，故有效主密钥域规模 $\lvert\Omega_{K,18}\rvert=2^{115}$、密度 $\rho_{K,18}=2^{-13}$；同时证实域内 $\theta$ 均匀分布于 8 个高概率取值 $\{\mathtt{4,5,6,7,C,D,E,F}\}$，将域内连接概率精化为 $r_\Omega=3347/16384\approx 2^{-2.29}$。外部段 Z3 全权重无截断枚举表明，$E_0$ 仅含唯一 1 条路径（$\hat p_{\mathrm{data}}=2^{-8}$），$E_1$ 含 3 条路径（权重 $(14,4)$ 一条、$(15,4)$ 两条，得 $\hat q_{\mathrm{data}}=2^{-13}$，平方增益 2 比特）。当基准主密钥固定于 $K^a\in\Omega_{K,18}$ 后，下段静态密钥条件 $Wl^{\mathrm{key}}=4$ 以概率 1 成立，故域内条件数据主概率为 $P_{B,\mathrm{RK}}=\hat p_{\mathrm{data}}^2 r_\Omega \hat q_{\mathrm{data}}^2=3347/2^{56}\approx 2^{-44.29}$，折算至全密钥空间的平均下界为 $P_{B,\mathrm{RK}}^{\mathrm{full}}=\rho_{K,18}P_{B,\mathrm{RK}}\approx 2^{-57.29}\gg 2^{-64}$（若将静态密钥权重重复平方计入则为保守联合对照 $2^{-52.29}$）。

**表 4** Splight 两个代表飞去来器区分器的精确概率构件与主值汇总

**Table 4** Summary of exact probability components and main probabilities for the two representative Splight boomerang distinguishers

| 区分器 | 有效密钥域 $\lvert\Omega_K\rvert$ / 密度 $\rho_K$ | 单路径 $(Wu,Wl)$ | 外部聚类 $(\hat p,\hat q)$ | 中间段 $r$ | 主概率 $P_B$ | 基准对照 |
|---|---|---:|---:|---:|---:|---|
| **SK 10 轮 $(3,4,3)$** | $2^{128}$ / $1$ | $(12,12)$ | $(2^{-10.68},2^{-10.68})$，各 9 条 | $2^{-10.56}$ | **$2^{-53.27}$** | 未聚类单路径 $2^{-58.56}$ |
| **RK 18 轮 $(8,2,8)$** | $2^{115}$ / $2^{-13}$ | $(8,\,14+4)$ | $(2^{-8},2^{-13})$，1 / 3 条 | $2^{-2.29}$（域内） | **$2^{-44.29}$**（域内） | 均值 $2^{-44.59}$，全空间下界 $2^{-57.29}$，联合对照 $2^{-52.29}$ |

**实验验证。** 为检验上述理论模型及区分器在真实轮函数与 128 比特密钥编排下的准确性，本文开展了中间段局部抽样与缩减轮端到端实测，结果如表 5 所示。

**表 5** Splight 飞去来器区分器的中间段局部与缩减轮实验验证汇总

**Table 5** Summary of middle-part and reduced-round experimental verifications for the Splight boomerang distinguishers

| 验证对象 | 密钥环境 | 轮段划分（全局轮） | 密钥样本数 | 四元组采样量 | 理论估计 | 实测频率 |
|---|---|---|---|---:|---:|---:|
| 中间段 $E_m$ | 单密钥 | 4 轮（第 3–6 轮） | 1（全零轮密钥） | $8\times 10^7$ | $2^{-10.56}$ | $2^{-10.64}$ |
| 中间段 $E_m$ | 相关密钥 | 2 轮（第 8–9 轮） | 随机合法轮密钥（$\theta$ 均匀） | $2\times 10^5$ | $2^{-2.59}$ | $2^{-2.58}$ |
| 缩减轮子段 | 单密钥 | 6 轮 `1+4+1`（第 2–7 轮） | 64（随机主密钥） | $2^{21}$ | $2^{-10.56}$ | $2^{-10.46}$ |
| 缩减轮子段 | 相关密钥 | 7 轮 `4+2+1`（第 4–10 轮） | 64（取自 $\Omega_{K,18}$） | $2^{23}$ | $2^{-14.29}$ | $2^{-14.45}$（固定中界） |

表 5 表明，单密钥与相关密钥场景下的中间段局部实测及缩减轮固定中间边界实测均与理论估计高度吻合，偏差均不超过 $0.16$ 比特（其中表 5 第 2 行检验统计量 $z=+1.31$，验证了相关密钥 $\theta$ 均匀条件下的中间段均值 $2^{-2.59}$；第 4 行在 $\Omega_{K,18}$ 内采样，验证了域内精化连接概率 $2^{-2.29}$ 与单边界三明治乘积 $2^{-14.29}$）。同时，放开中间边界的相关密钥 7 轮端到端测试（实测 $2^{-11.05}$）及跨密钥活跃盒的相关密钥 8 轮缩减子段测试均稳定观测到显著高于随机本底的返回四元组；鉴于缩减轮短外部段存在多中间边界聚集效应，本文仍以表 4 中保守单边界理论主值作为完整轮数评估依据。第 4 章将以这两类区分器及表 4 的主概率为基础，分别构造单密钥 13 轮与相关密钥 22 轮矩形密钥恢复攻击。

<!-- 缩减轮端到端实验原始数据与机理拆解归档：../../draft_artifact/reduced_round_verification_20261223/reduced_round_mechanism_analysis.md；完整理论概率支撑入口：../theory/boomerang_probability_derivation.md。 -->

<!--
2026-10-29 参数比较表来源（仅供编辑追溯）：
根目录：E:/Codex_project/Feistel-Boomerang自动化搜索/Test。
SK：Splight-H/results/{2-6-2_636,3-4-3_636,3-5-2_636,4-3-3_636}/；划分、权重配置及共同活跃数取各案例同名 JSON，Wu/Wl 取 exact_summary.json 的 accepted_weight_upper/lower，单侧状态及回放取 truncated_0001/{upper,lower}/accepted.json。
RK：Splight-H-RK/results/{8-2-8_636,7-2-9_636}/；划分及权重配置取 .json/<split>.json，Wu/Wl、共同活跃数及单侧回放取 exact_summary.json 的 upper_summary、lower_summary、truncated.activity.middle_part。
表中概率按作者确认的独立性假设及每个共同活跃 S 盒贡献 2^-2 统一计算，仅保留 P_est>2^-64 的配置；不使用旧概率区间，也不替换各案例联合计数的分析结果。
-->

<!--
首版来源核对说明（仅供编辑追溯，不进入论文正文）：
原始资料根目录：E:/Codex_project/Feistel-Boomerang自动化搜索/Test。
本次只读复核既有结果，未重跑 MILP、SAT 或概率实验。

单密钥结果：
- Splight-H/results/3-4-3_636/3-4-3_636.json：parameters；middle_part.s_0 至 s_3；middle_part.common_active_sboxes。
- Splight-H/results/3-4-3_636/truncated_0001/upper/accepted.json：weight；round_offset；smt_status；concrete_replay；characteristic.x_0；characteristic.pr_0 至 pr_2。
- Splight-H/results/3-4-3_636/truncated_0001/lower/accepted.json：weight；round_offset；smt_status；concrete_replay；characteristic.x_3；characteristic.pr_0 至 pr_2。

相关密钥结果（2026-12-22 统一至 COPT 新路径）：
- 权威来源目录：E:/Codex_project/Splight_研究辅助/Splight_BD_search/Splight_H_RK_COPT/results/8-2-8_636/（与 ../../draft_artifact/rk18_copt_new_20261220/source_frozen/ 逐文件 SHA-256 一致）。
- 8-2-8_636/.json/8-2-8.json：parameters；middle_part.s_0、s_1（s_1=0001000010000000）；middle_part.common_active_state_sboxes；diff_upper_trail；diff_lower_trail。
- 8-2-8_636/exact_summary.json、truncated_0001/{upper,lower}/accepted.md：单侧权重（Wu=8, Wl=18）、SAT/PASS、round_offset。
- 18 轮联合验证：../../draft_artifact/rk18_copt_new_20261220/results/result.json 及 witness_independent_check.json（full_original_concrete_characteristic=SAT/PASS，endpoint_only_distinguisher=unknown/timeout）。
- 旧版 Gurobi 记录（Splight-H-RK/results/8-2-8_636）已停用；2026-12-23 已完成 COPT 新路径的 Em 精确推导、模 4 轨道无损枚举及 Z3 零截断外部段聚类并同步至正文（主口径 SK-1 + RK-1）。

位置映射：middle_part.s_0 从全局轮 r_0 开始；每个 16 位活动串从左至右对应 j=0,...,15。本章按此映射核对共同活跃位置。
权重映射：上述 characteristic.pr_*、rw_*、kw_* 保存负对数指数的负值，本章按非负 DDT 权重报告。
既有验证边界参照：../../audit/phase1_source_inventory.md；../../decisions/terminology_and_scope.md 第 12 节。
权重说明已按三明治 2:1 范式精简；实验软硬件环境与耗时参数统一归档至 ../../draft_artifact/README.md。
插图管理统一见 ../figures/README.md；理论概率体系入口见 ../theory/boomerang_probability_derivation.md。
-->
