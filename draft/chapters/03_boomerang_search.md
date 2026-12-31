# 第 3 章 Splight 飞去来器区分器的自动化搜索与结果分析

<!--
修订版，2026-12-31（Asia/Shanghai；更新 3.1 节语言与结构、合并统一目标函数并新增图 4 三段截断模型示意图，原图 4、图 5 顺延为图 5、图 6）。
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

面向 Splight 的双层 S–P–S 轮函数与非线性密钥编排，本文建立同时适用于单密钥与相关密钥环境的两阶段自动化搜索模型：第一阶段以半字节为粒度，通过 MILP 搜索截断活跃模式；第二阶段以比特为粒度，针对给定截断模式完成具体差分实例化，并结合 SAT 验证其一致性。该模型沿用 Hadipour 等面向 Feistel 结构提出的三段划分、中间段无抵消传播与共同活跃线性化方法 [@HadipourNagelerEichlseder2022Feistel]，并在相关密钥环境下借鉴 Shi 等针对非线性密钥编排的梯子开关互斥约束与外部段密钥计权思想 [@ShiRenChen2026HALFLOOP]。

针对 Splight 单轮内双层非线性结构带来的扩散增强，以及非线性密钥编排易引发跨轮差分冲突的特点，本文从以下三个方面进行设计。其一，面向单轮两层共 16 个状态 S 盒建立紧凑截断模型，并复用线性层公共异或项以减少辅助变量规模。其二，在相关密钥环境下按全局轮号连续推进密钥编排，避免前置轮段重复计权，同时在第二阶段将外部段权重拆分为状态权重与密钥编排权重，以衔接后续有效密钥域分析。其三，在完整支撑约束下仅针对差分变量构造双层排除约束，并将基于真实轮函数与 128 比特密钥编排的 SAT 一致性验证嵌入主搜索流程。

如图 4 所示，将目标轮数依次划分为前段 $E_0$、中间段 $E_m$ 和后段 $E_1$，对应轮数记为 $r_0,r_m,r_1$，并定义

$$
R_0=r_0+r_m,\qquad R_1=r_m+r_1,\qquad R=r_0+r_m+r_1.
$$

轮编号从 $i=0$ 开始，三段依次对应 $0\le i<r_0$、$r_0\le i<R_0$ 和 $R_0\le i<R$。内部状态沿用 $X_i^a=Xl_i^a\parallel Xr_i^a$，半字节位置记为 $X_i^a[j]$。上差分 $\Delta$ 对应数据配对 $(a,b)$ 与 $(c,d)$，覆盖 $E_0$ 与 $E_m$；下差分 $\nabla$ 对应 $(a,c)$ 与 $(b,d)$，覆盖 $E_m$ 与 $E_1$。

> 插图文件：[ch03_truncated_model.pdf](../figures/ch03_truncated_model.pdf)
>
> **图 4** Splight 三段截断飞去来器搜索模型示意图
>
> **Figure 4** Schematic illustration of the three-part truncated boomerang search model for Splight

**状态侧截断传播与共同活跃建模。** 第一阶段以二进制变量表示半字节差分是否活跃。令 $au_{i,j}$ 与 $al_{i,j}$ 分别表示上下差分路径在第 $i$ 轮第 $j$ 个状态 S 盒位置的活跃指标，其中每轮两层共含 16 个状态 S 盒，$j=0,\ldots,7$ 对应第一层，$j=8,\ldots,15$ 对应第二层。由于 $S$ 为双射，状态与密钥编排中的 S 盒以及循环移位与分支交换均保持输入与输出的活跃性一致。线性层 $\mathcal L$ 由若干二元半字节异或构成，建模时复用公共异或项 $\ell_3=y_0\oplus y_2$，将三输入异或写为 $\ell_0=\ell_3\oplus y_3$，从而将每组 4 个半字节表示为 3 组二元异或与 1 组等式以减少辅助变量。对于任意二元半字节异或 $u\oplus v=w$，外部段 $E_0$ 与 $E_1$ 允许差分抵消，可行活跃组合为 $(u,v,w)\in\{(0,0,0),(0,1,1),(1,0,1),(1,1,0),(1,1,1)\}$；中间段 $E_m$ 中的异或操作均采用无抵消传播，剔除 $(1,1,0)$，其线性不等式刻画沿用文献 [@HadipourNagelerEichlseder2022Feistel]。中间段状态侧的共同活跃指标 $s_{i,j}=au_{i,j}\land al_{i,j}$ 由三条线性不等式约束，即

$$
s_{i,j}\le au_{i,j},\qquad s_{i,j}\le al_{i,j},\qquad s_{i,j}\ge au_{i,j}+al_{i,j}-1,\qquad r_0\le i<R_0.
$$

**相关密钥编排耦合与互斥约束。** 通过环境参数 $\mathrm{mode}\in\{0,1\}$ 区分单密钥与相关密钥环境。当 $\mathrm{mode}=0$ 时，单密钥环境下轮密钥差分为零，模型无需添加密钥编排变量与相关约束。当 $\mathrm{mode}=1$ 时，相关密钥环境下的轮密钥差分由主密钥差分经 128 比特密钥编排生成，固定轮常数 $c_i$ 在同轮差分中抵消而不显式建模。令 $auk_{i,t}$ 与 $alk_{i,t}$ 分别表示上下差分路径在第 $i$ 轮密钥编排半字节位置 3 和 7 处两个 S 盒的活跃指标，其中 $t\in\{0,1\}$。为使上下差分路径的轮密钥差分与主密钥保持一致，下差分路径不从局部起点截断密钥编排，而是从初始主密钥状态按轮号连续推进至第 $R$ 轮，前置轮段的密钥编排仅用于约束传播合法性而不计入外部段目标。同时，在中间段添加梯子开关互斥约束

$$
auk_{i,t}+alk_{i,t}\le 1,\qquad r_0\le i<R_0,\quad t\in\{0,1\},
$$

禁止上下差分路径在中间段同一密钥 S 盒位置同时活跃，以抑制密钥侧切换冲突并避免设立密钥共同活跃项。

**统一三段目标函数。** 综合状态侧与密钥编排侧的活跃计数，截断搜索模型的目标函数写为

$$
\min\quad w_0\left(\sum_{i=0}^{r_0-1}\sum_{j=0}^{15}au_{i,j}+\sum_{i=0}^{r_0-1}\sum_{t=0}^{1}auk_{i,t}\right)+w_m\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}+w_1\left(\sum_{i=R_0}^{R-1}\sum_{j=0}^{15}al_{i,j}+\sum_{i=R_0}^{R-1}\sum_{t=0}^{1}alk_{i,t}\right).
$$

其中 $w_0,w_m,w_1$ 分别表示前段、中间段和后段的目标权重。当 $\mathrm{mode}=0$ 时，单密钥模型不含密钥编排变量，上式中的两项密钥活跃求和随之省去，目标函数退化为统计状态侧三项活跃计数。此外，模型添加初始状态与相关密钥主密钥的非全零约束以排除平凡解。

**具体差分实例化与验证流程。** 获得候选截断模式 $\tau$ 后，第二阶段以比特为粒度建立具体差分 MILP 模型，将 $\tau$ 中的零与非零半字节支撑同时固定至轮边界状态、轮内两层中间状态和密钥状态，防止具体求解偏离截断结构。模型利用 S 盒 DDT 合法转移的凸包线性不等式刻画非线性传播，将转移概率以 2 为底的对数的相反数作为权重，分别最小化 $E_0$ 上差分路径与 $E_1$ 下差分路径的外部段权重 $Wu$ 与 $Wl$。相关密钥环境下，下差分路径的前置密钥编排轮仅用于约束传播合法性而不计入权重，并将外部段权重拆分为状态权重与密钥编排权重，即 $Wu=Wu^{\mathrm{data}}+Wu^{\mathrm{key}}$ 与 $Wl=Wl^{\mathrm{data}}+Wl^{\mathrm{key}}$，以便后续分析区分静态密钥条件与动态状态传播。

整体搜索流程如算法 1 所示，其中 $\boldsymbol r=(r_0,r_m,r_1)$ 与 $\boldsymbol w=(w_0,w_m,w_1)$ 分别给出轮数划分与目标权重，$\mathcal C$ 表示预先确定的固定差分条件及其他搜索约束。

<!-- 以下算法沿用 ../../decisions/search_model_specification.md 第 5.1 节已确认版本；变量及状态语义对应第 5.2–5.4 节。 -->

**算法 1** Splight 飞去来器路径搜索

**输入：** $\mathrm{mode}\in\{0,1\}$，轮数划分 $\boldsymbol r$，权重 $\boldsymbol w$，固定条件 $\mathcal C$。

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

在算法 1 中，$\mathcal M_T$ 与 $\mathcal M_C$ 分别表示截断差分 MILP 模型以及给定截断模式下的具体差分 MILP 模型，$\mathcal F(\mathcal M)$ 表示模型的可行解集合。外层求解获得截断模式 $\tau$，内层据此实例化具体差分候选 $c$，并依据当前候选的要求确定验证范围集合 $\mathcal V_c$，根据需要包括上差分路径单侧验证、下差分路径单侧验证和四元组联合验证。对每个验证范围 $s\in\mathcal V_c$，模型 $\mathcal S_s(c;\mathrm{mode})$ 基于真实轮函数与对应密钥编排执行 SAT 可满足性判定，此处的索引 $s$ 区别于共同活跃指标 $s_{i,j}$。若任一适用范围返回 $\mathrm{UNSAT}$，则排除当前具体候选并继续枚举同一截断模式下的其他候选；仅当各适用范围均返回 $\mathrm{SAT}$ 且可行解经加密回放核对无误时，才通过 $\operatorname{Path}(c)$ 提取上下差分路径、端点差分 $\alpha$ 与 $\delta$、路径权重和密钥差分信息并纳入 $\mathcal P$。若某具体候选因求解资源受限而返回未知或超时等未决状态，则跳过该候选而不纳入 $\mathcal P$，同时在内层添加排除约束以避免重复求解。

为避免重复枚举，已处理候选通过排除约束移出可行域。设唯一标识当前候选的二进制变量向量为 $\boldsymbol z=(z_1,\ldots,z_n)$，当前赋值为 $\boldsymbol z^*=(z_1^*,\ldots,z_n^*)$，则排除约束写为

$$
\operatorname{Cut}(\boldsymbol z^*):
\qquad
\sum_{i:z_i^*=0}z_i+
\sum_{i:z_i^*=1}(1-z_i)\ge 1.
$$

构造 $\operatorname{Cut}(c)$ 与 $\operatorname{Cut}(\tau)$ 时仅纳入状态与密钥的差分比特或活跃变量，剔除概率权重位与临时异或辅助变量，从而准确排除单条无效赋值而不错误排除同权重的其他合法路径。已接受候选保存后同样添加排除约束以继续搜索。仅当当前截断模式下的具体候选全部枚举完毕时，才在外层添加 $\operatorname{Cut}(\tau)$；当截断模型无可行解或达到预设求解上限时算法终止。

## 3.2 Splight 的飞去来器区分器

原设计文献 [@ZhouEtAl2026Splight] 仅评估了 Splight 的单向差分与线性活跃 S 盒下界，尚未给出飞去来器安全性分析。本文基于 Python 3.12 实现 3.1 节模型，调用 COPT 求解 MILP 模型，并借助 Z3 完成可满足性判定与全权重路径枚举。依据三明治概率范式 $P_B=p^2rq^2$，外部段权重以平方计入而中间段仅计一次，结合 Splight 4 比特 S 盒代价，截断搜索统一设定 $(w_0,w_m,w_1)=(6,3,6)$。为在固定轮数下横向初筛不同三段划分，本文在独立性假设下将每个共同活跃状态 S 盒的连接代价估为 2 比特，采用 $2Wu+2Wl+2\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}<64$ 进行初筛。表 3 列出了单密钥 10 轮与相关密钥 18 轮中满足该条件的全部有效划分，各配置的上下外部路径均通过 SAT 判定并代入真实轮函数与密钥编排核对无误。

**表 3** 独立性假设下的 Splight 飞去来器区分器三段划分初筛对比

**Table 3** Preliminary comparison of three-part partitions for Splight boomerang distinguishers under the independence assumption

| 环境与总轮数 | 三段划分 | $Wu$ | $Wl$ | 共同活跃 S 盒个数 | 初筛权重和 |
|---|---|---:|---:|---:|---:|
| 单密钥 10 轮 | $(2,6,2)$ | 12 | 12 | 4 | $56$ |
| **单密钥 10 轮** | **$(3,4,3)$** | **12** | **12** | **4** | **$56$** |
| 单密钥 10 轮 | $(3,5,2)$ | 12 | 12 | 4 | $56$ |
| 单密钥 10 轮 | $(4,3,3)$ | 16 | 12 | 3 | $62$ |
| **相关密钥 18 轮** | **$(8,2,8)$** | **8** | **18** | **2** | **$56$** |
| 相关密钥 18 轮 | $(7,2,9)$ | 12 | 18 | 0 | $60$ |

**单密钥 10 轮区分器。** 表 3 给出四组通过初筛的单密钥 10 轮划分，其中 $(3,4,3)$ 的外部轮数对称且中间 4 轮便于开展精确连接分析，因此本文以 $(3,4,3)$ 为代表展开细化分析，三段依次覆盖 $0\le i<3$，$3\le i<7$ 与 $7\le i<10$。按 $Xl\parallel Xr$ 拼接顺序，其端点差分为 $\alpha=\mathtt{2000000022020200}$ 与 $\delta=\mathtt{0020020000002000}$，中间边界为 $\Delta X_3=\mathtt{0200000000000000}$ 与 $\nabla X_7=\mathtt{0000000000000002}$。该区分器外部段权重对称且满足 $Wu=Wl=12$，中间 4 轮共含 4 个共同活跃 S 盒，位于 $(3,10),(5,12),(5,15),(6,12)$，均处于第二层 S 盒。其上下外部段均通过 SAT 判定与真实加密回放核对，完整 10 轮四元组联合判定因复杂度过高未直接求得全局可行解。路径与活跃分布如图 5 所示，左右分栏分别展示上路径与下路径，中间段重复绘制而不增加轮数，图中 $\lll 2$ 等价于 $\operatorname{SHI}^2$。

<!-- 2026-12-25 已重编为中文图例与统一轮号下标版，来源及校验见 ../figures/README.md -->
> 插图文件：[ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf)
>
> **图 5** Splight 单密钥 10 轮 $(3,4,3)$ 飞去来器区分器的差分路径与活跃分布
>
> **Figure 5** Differential trails and activity distribution of the single-key 10-round $(3,4,3)$ boomerang distinguisher on Splight

**相关密钥 18 轮区分器。** 表 3 中 $(8,2,8)$ 是模型搜索下的最优结果，本文选其作为相关密钥代表区分器，三段依次覆盖 $0\le i<8$，$8\le i<10$ 与 $10\le i<18$。其端点差分与主密钥差分为

$$
\begin{aligned}
\alpha&=\mathtt{0000000002000000},&
\delta&=\mathtt{0020000000000002},\\
\Delta K&=\mathtt{00000020000002000000200000020000},&
\nabla K&=\mathtt{00C0004000000C004000800000020006},
\end{aligned}
$$

中间边界为 $\Delta X_8=\mathtt{0000200000000000}$ 与 $\nabla X_{10}=\mathtt{0000000000020000}$。上路径权重 $Wu=8$ 全部来自状态侧且 $Wu^{\mathrm{key}}=0$，下路径权重 $Wl=18$ 由状态侧权重 $Wl^{\mathrm{data}}=14$ 与第 11 轮和第 15 轮的密钥编排权重 $Wl^{\mathrm{key}}=4$ 构成。中间 2 轮仅在第 9 轮含 2 个状态侧共同活跃 S 盒 $(9,3)$ 与 $(9,8)$，密钥编排 S 盒满足互斥约束而无共同活跃开销。可满足性验证表明，上下外部段与独立中间 2 轮以及包含中间轮具体差分约束的 18 轮四元组模型均通过 SAT 判定与真实回放核对，而放开全部中间状态仅约束 $(\alpha,\delta)$ 时在求解时限内未得出判定结果。路径与活跃分布如图 6 所示，第 8 轮与第 9 轮以截断活跃掩码绘制，中间两轮轮密钥彩色格仅标示截断活跃位置。

<!-- 2026-12-25 已重编为中文图例与统一轮号下标版，基于 COPT local 数据，来源及校验见 ../figures/README.md -->
> 插图文件：[ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf)
>
> **图 6** Splight 相关密钥 18 轮 $(8,2,8)$ 飞去来器区分器的差分路径与活跃分布
>
> **Figure 6** Differential trails and activity distribution of the related-key 18-round $(8,2,8)$ boomerang distinguisher on Splight

**精确概率估计。** 上述独立性初筛未区分中间段真实连接结构、外部段路径聚类与非线性密钥编排的有效密钥域，下面分别给出两类区分器的精确概率评估，完整构件与最终主值汇总于表 4。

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

由第 2 章模 4 轨道分解性质，18 轮坐标下全部非零密钥差分集中于单一核心轨道 $\mathcal F_2$，其余三轨道贡献 $2^{96}$ 自由状态。对 $\mathcal F_2$ 执行全空间枚举得 $2^{19}$ 个合法状态，故有效主密钥域规模 $\lvert\Omega_{K,18}\rvert=2^{115}$，占全 128 比特主密钥空间的比例为 $2^{-13}$；同时证实域内 $\theta$ 均匀分布于 8 个高概率取值 $\{\mathtt{4,5,6,7,C,D,E,F}\}$，将域内连接概率精化为 $r_\Omega=3347/16384\approx 2^{-2.29}$。外部段 Z3 全权重无截断枚举表明，$E_0$ 仅含唯一 1 条路径（$\hat p_{\mathrm{data}}=2^{-8}$），$E_1$ 含 3 条路径（权重 $(14,4)$ 一条、$(15,4)$ 两条，得 $\hat q_{\mathrm{data}}=2^{-13}$，平方增益 2 比特）。当基准主密钥固定于 $K^a\in\Omega_{K,18}$ 后，下段静态密钥条件 $Wl^{\mathrm{key}}=4$ 以概率 1 成立，故域内条件数据主概率为 $P_{B,\mathrm{RK}}=\hat p_{\mathrm{data}}^2 r_\Omega \hat q_{\mathrm{data}}^2=3347/2^{56}\approx 2^{-44.29}$，折算至全密钥空间的平均下界为 $P_{B,\mathrm{RK}}^{\mathrm{full}}=2^{-13}P_{B,\mathrm{RK}}\approx 2^{-57.29}\gg 2^{-64}$（若将静态密钥权重重复平方计入则为保守联合对照 $2^{-52.29}$）。

**表 4** Splight 两个代表飞去来器区分器的精确概率构件与主值汇总

**Table 4** Summary of exact probability components and main probabilities for the two representative Splight boomerang distinguishers

| 区分器 | $\lvert\Omega_K\rvert$ | $\hat p$ | $\hat q$ | $r$ | $P_B$ |
|---|---:|---:|---:|---:|---:|
| **单密钥-$(3,4,3)$** | $2^{128}$ | $2^{-10.68}$ | $2^{-10.68}$ | $2^{-10.56}$ | **$2^{-53.27}$** |
| **相关密钥-$(8,2,8)$** | $2^{115}$ | $2^{-8}$ | $2^{-13}$ | $2^{-2.29}$ | **$2^{-44.29}$** |

**实验验证。** 为检验上述理论模型与区分器在真实轮函数和 128 比特密钥编排下的准确性，本文开展了中间段局部抽样与缩减轮实测。其中单密钥中间段采用全零轮密钥，相关密钥中间段采用 $\theta$ 均匀分布的随机合法轮密钥，两组缩减轮实测均随机抽取 64 组真实主密钥且相关密钥样本取自 $\Omega_{K,18}$ 并统计固定中间边界命中，结果如表 5 所示。

**表 5** Splight 飞去来器区分器的中间段局部与缩减轮实验验证汇总

**Table 5** Summary of middle-part and reduced-round experimental verifications for the Splight boomerang distinguishers

| 验证对象 | 轮次范围 | 数据量 | 理论值 | 实测值 |
|---|---|---:|---:|---:|
| 单密钥中间段 | 4 轮，第 3 至 6 轮 | $8\times 10^7$ | $2^{-10.56}$ | $2^{-10.64}$ |
| 相关密钥中间段 | 2 轮，第 8 至 9 轮 | $2\times 10^5$ | $2^{-2.59}$ | $2^{-2.58}$ |
| 单密钥缩减轮 | $1+4+1$，第 2 至 7 轮 | $2^{21}$ | $2^{-10.56}$ | $2^{-10.46}$ |
| 相关密钥缩减轮 | $4+2+1$，第 4 至 10 轮 | $2^{23}$ | $2^{-14.29}$ | $2^{-14.45}$ |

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
