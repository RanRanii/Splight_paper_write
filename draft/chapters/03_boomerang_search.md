# 第 3 章 Splight 飞去来器区分器的自动化搜索与结果分析

<!--
修订版，2026-12-23（Asia/Shanghai；由 2026-10-27 中文首版与 2026-12-22 COPT 路径对齐版更新）。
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

本章研究 Splight 在单密钥与相关密钥环境下的飞去来器区分器自动化搜索。搜索首先利用截断差分模型确定上下路径的活跃分布，再对候选活跃模式进行具体差分实例化与验证。通过这一流程，分别得到用于本章分析的单密钥 10 轮与相关密钥 18 轮路径结果。以下先介绍两阶段搜索模型及候选处理规则，再分析两组结果的三段结构、路径权重、共同活跃位置和验证记录。

## 3.1 自动化搜索模型

为高效搜索 Splight 的飞去来器区分器，本文构建了先搜索截断活跃模式、再执行具体差分实例化与一致性验证的两阶段自动化搜索流程。在整体建模架构上，本文沿用了 Hadipour 等人面向 Feistel 结构提出的三段划分、中间连接部分无异或抵消传播、共同活跃 S 盒的线性化建模以及三段加权目标等思路 [@HadipourNagelerEichlseder2022Feistel]。在相关密钥环境下，针对含非线性 S 盒的密钥编排，本文借鉴了 Shi 等人利用梯子开关约束禁止中间段密钥 S 盒共同活跃并在外部段计入密钥活跃开销的方法 [@ShiRenChen2026HALFLOOP]。鉴于上述模型分别针对常规单层 S 盒广义 Feistel 与 SPN 结构设计，无法直接刻画 Splight 的双层 S–P–S 轮函数及其非线性密钥编排引发的全局路径冲突与有效密钥域缩减问题，本文面向 Splight 结构建立了覆盖单轮两层 16 个状态 S 盒的半字节级模型，在具体实例化阶段将外部段权重细分为状态权重与密钥编排权重，并将基于真实轮函数与完整 128 比特密钥编排的 SAT 一致性检验与排除约束循环嵌入主流程，以保证所保留路径在真实密码结构下可实现。

将搜索区间依次划分为前段 $E_0$、中间段 $E_m$ 和后段 $E_1$，轮数分别为 $r_0,r_m,r_1$，并定义

$$
R_0=r_0+r_m,\qquad R_1=r_m+r_1,\qquad R=r_0+r_m+r_1.
$$

全局轮编号从 $i=0$ 开始，三段分别对应 $0\le i<r_0$、$r_0\le i<R_0$ 和 $R_0\le i<R$。上差分路径的截断活跃覆盖 $E_0$ 与 $E_m$，下差分路径的截断活跃覆盖 $E_m$ 与 $E_1$。中间段记录两条路径在相同 S 盒位置上的共同活跃。完整状态沿用 $X_i^{(a)}=Xl_i^{(a)}\parallel Xr_i^{(a)}$，半字节位置记为 $X_i^{(a)}[j]$。上差分 $\Delta$ 对应数据配对 $(a,b)$、$(c,d)$，下差分 $\nabla$ 对应 $(a,c)$、$(b,d)$。

第一阶段采用混合整数线性规划（MILP）描述截断活跃传播，以加权活跃 S 盒数量为目标搜索候选模式。第二阶段固定该模式，利用差分分布表（DDT）约束实例化上、下差分路径，并使用可满足性（SAT）验证检查相应范围内是否存在符合条件的数据。截断搜索确定活跃位置，具体实例化确定差分取值和路径权重，验证则检查这些差分条件能否由真实轮函数及适用的密钥编排实现。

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

对每个具体差分候选，根据其固定差分条件确定适用的验证范围。$\mathrm{upper}$、$\mathrm{lower}$、$\mathrm{full}$ 分别对应上路径、下路径与完整联合范围：$\mathrm{upper}$、$\mathrm{lower}$ 分别检查上、下差分路径是否存在符合条件的数据对，$\mathrm{full}$ 检查联合范围内是否存在可行解。验证模型使用真实轮函数，并在相应密钥环境下保留必要的密钥编排约束。$\mathrm{SAT}$ 表示该范围存在可行解，$\mathrm{UNSAT}$ 表示该范围的约束不可满足。必要时进一步通过真实轮函数加密校验确认可行解。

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

其中，$\mathcal M_T$ 是截断差分 MILP，$\mathcal M_C$ 是固定截断模式后的具体差分 MILP 及候选枚举的统称，$\mathcal F(\mathcal M)$ 表示模型的可行解集合。外层求解得到截断模式 $\tau$，内层据此产生具体差分候选 $c$。$\operatorname{SolveMILP}$ 按相应模型的既定目标求解，具体实例化仍分别优化上、下路径的 DDT 权重。验证范围集合 $\mathcal V_c\subseteq\{\mathrm{upper},\mathrm{lower},\mathrm{full}\}$ 由当前候选的要求确定，$\mathcal S_s(c;\mathrm{mode})$ 为范围 $s$ 下的 SAT 验证模型，$\operatorname{SolveSAT}$ 返回其求解状态。这里的 $s$ 是验证范围索引，与共同活跃指标 $s_{i,j}$ 含义不同。

任一适用范围返回 $\mathrm{UNSAT}$ 时，算法排除当前具体差分候选，继续搜索同一截断模式下的其他候选。全部适用范围返回 $\mathrm{SAT}$，且通过所要求的真实轮函数加密校验时，才将路径加入 $\mathcal P$。$\operatorname{Path}(c)$ 提取上、下差分路径、端点 $\alpha,\delta$、路径权重及适用的密钥差分信息，并保留实际验证范围。同一候选在同一范围的求解结果由两个条件分支复用。

为避免重复枚举，已处理候选通过排除约束移出待搜索集合。设完整标识当前候选的二进制变量为 $\boldsymbol z=(z_1,\ldots,z_n)$，当前赋值为 $\boldsymbol z^*=(z_1^*,\ldots,z_n^*)$，则使用

$$
\operatorname{Cut}(\boldsymbol z^*):
\qquad
\sum_{i:z_i^*=0}z_i+
\sum_{i:z_i^*=1}(1-z_i)\geq1.
$$

左侧统计新赋值与当前赋值不同的位数，要求至少一位不同。$\operatorname{Cut}(c)$ 按完整具体差分候选的赋值排除，$\operatorname{Cut}(\tau)$ 按标识截断模式的活跃变量排除，$\mathcal M\cup\{\operatorname{Cut}(\cdot)\}$ 表示向模型追加相应约束。已接受候选保存后也加入排除约束，以继续搜索其他路径。

若验证返回 $\mathrm{UNKNOWN}$ 或 $\mathrm{TIMEOUT}$ 等未决状态，则记录候选及其实际状态，不将其加入 $\mathcal P$。将该候选移出本次待处理集合仅用于避免重复。只有内层可行集经确定求解为空、具体差分候选已穷尽时，才排除整个截断模式并进入下一次外层搜索。MILP 因资源限制或未决状态无法继续时，记录未完成位置并中止本次搜索。上、下单侧验证与 $\mathrm{full}$ 验证分别解释，算法输出的接受范围由实际完成的验证决定。

## 3.2 搜索结果与分析

本次实验在截断搜索阶段可采用不同的权重比例配置。依据飞去来器三明治概率范式 $P_B=p^2rq^2$，外部段 $E_0,E_1$ 中活跃 S 盒的概率贡献以平方形式进入总概率，而中间段 $E_m$ 的共同活跃 S 盒仅计入一次，因此外部段与中间段的基准权重比通常按 $2:1$ 设定。综合考量 Splight 4 比特 S 盒的差分转移代价，本文统一采用

$$
(w_0,w_m,w_1)=(6,3,6),
$$

分别在单密钥与相关密钥环境下搜索，并选取 10 轮与 18 轮代表结果进行分析。

为比较固定总轮数下的不同三段划分，在独立性假设下，采用外部路径的 DDT 权重，并将每个共同活跃 S 盒的中间连接概率贡献统一估为 $2^{-2}$，得到完整飞去来器区分器的概率估计

$$
P_{\mathrm{est}}=2^{-2Wu-2Wl-2\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}}.
$$

以下仅展示已获得结果中满足 $P_{\mathrm{est}}>2^{-64}$ 的配置，各配置均采用相同的 $6:3:6$ 搜索权重。表中共同活跃 S 盒个数只统计中间段状态侧位置，验证状态报告上、下路径各自的 SAT 与真实轮函数加密校验结果。该估计用于统一比较不同划分，选定案例的中间段连接概率随后通过联合计数与实验对照进一步分析。

**单密钥环境下的搜索结果**

单密钥 10 轮符合条件的三段划分比较如表 3 所示。

**表 3** 独立性假设下的单密钥 10 轮飞去来器区分器概率估计

**Table 3** Probability estimates of single-key 10-round boomerang distinguishers under the independence assumption

| 三段划分 | $Wu$ | $Wl$ | 共同活跃 S 盒个数 | 概率估计 $P_{\mathrm{est}}$ | 验证状态 |
|---|---:|---:|---:|---:|---|
| $(2,6,2)$ | 12 | 12 | 4 | $2^{-56}$ | 上、下路径各自 SAT（加密校验通过） |
| **$(3,4,3)$** | **12** | **12** | **4** | **$2^{-56}$** | 上、下路径各自 SAT（加密校验通过） |
| $(3,5,2)$ | 12 | 12 | 4 | $2^{-56}$ | 上、下路径各自 SAT（加密校验通过） |
| $(4,3,3)$ | 16 | 12 | 3 | $2^{-62}$ | 上、下路径各自 SAT（加密校验通过） |

在已核对的 10 轮配置中，上述四组满足展示条件。前三组的外部路径权重与共同活跃数量相同，因而在该独立性假设下的概率估计并列。$(4,3,3)$ 的共同活跃数量较少，但外部路径权重增大，整体估计概率较低。下文选取 $(3,4,3)$ 作为代表案例，展示其差分结构，并结合已有联合计数推导与实验记录分析中间段概率。

单密钥 10 轮结果采用 $(r_0,r_m,r_1)=(3,4,3)$。前段、中间段和后段分别覆盖 $0\le i<3$、$3\le i<7$ 和 $7\le i<10$，其中上、下外部段长度均为 3 轮，中间段为 4 轮。区分器输入差分与输出差分为

$$
\alpha=\mathtt{2000000022020200},\qquad
\delta=\mathtt{0020020000002000}.
$$

上述十六进制串均按完整状态 $Xl\parallel Xr$ 的顺序表示 64 比特差分。

该结果的两侧外部段权重相同，但权重沿轮的分布方向相反。上路径在全局第 0、1、2 轮的权重依次为 8、4、0，下路径在第 7、8、9 轮依次为 0、4、8，因而 $Wu=Wl=12$。两侧权重均集中在远离中间段的外部轮次。

中间段各轮的共同活跃 S 盒数量依次为 1、0、2、1，总计 4 个。按第 3.1 节的统一位置索引，共同活跃位置为 $(i,j)=(3,10),(5,12),(5,15),(6,12)$，均位于第二层 S 盒。第 4 轮的共同活跃数量为零，表示该轮上、下路径的 S 盒活跃集合没有交叠。该区分器的差分路径与活跃分布如图 2 所示。

> 插图文件：[ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf)（2026-12-25 已重编为中文图例与统一轮号下标版，来源及校验见[插图清单](../figures/README.md)）
>
> **图 2** Splight 单密钥 10 轮 $(3,4,3)$ 飞去来器区分器的差分路径与活跃分布。左右两栏分别展示上、下路径（中间段重复展示不增加轮数），外部段权重 $Wu=Wl=12$，输入差分 $\alpha=\mathtt{2000000022020200}$，输出差分 $\delta=\mathtt{0020020000002000}$，图中 $\lll 2$ 等价于 $\operatorname{SHI}^2$
>
> **Figure 2** Differential trails and activity distribution of the single-key 10-round $(3,4,3)$ boomerang distinguisher on Splight. Left and right panels depict the upper and lower trails ($Wu=Wl=12$, with $\lll 2$ equivalent to $\operatorname{SHI}^2$)

该案例的上、下外部段均保存了 $\mathrm{SAT}$ 结果，且均通过真实轮函数加密校验，说明两条路径分别存在符合条件的数据对。现有记录未提供完整 10 轮的 $\mathrm{full}$ 验证结果，本例的验证结论限定于上述单侧范围。

对于该单密钥结果，在中间段边界差分固定、四轮轮密钥全零的条件下，采用逐轮满足四状态异或为零及局部分组输入独立均匀重采样的马尔可夫模型。记 $n_3,n_4,n_5,n_6$ 分别为第 3 至第 6 轮满足传播与连接条件的 16 比特分组输入数，各计数保留两层 S 盒之间的依赖。对跨轮共享的半字节差分求和，得到

$$
\begin{aligned}
r_{\mathrm A}
&=2^{-64}\!\sum_{x,y,d_0,d_1,w,z_2,z_3\in\mathbb F_2^4}
n_3(x,y)n_4(x,d_0,d_1,y)n_5(d_0,d_1,w,z_2,z_3)n_6(x,w,z_2,z_3)\\
&=\frac{45\,518\,455}{2^{36}}\approx2^{-10.56}.
\end{aligned}
$$

其中 $x,y$ 连接第 3、4 轮，$d_0,d_1$ 连接第 4、5 轮，$z_2,z_3$ 连接第 5、6 轮，$w$ 为第 6 轮向第 5 轮传递的下差分。若仅计入单条外部差分路径（$Wu=Wl=12$），启发式分量乘积为 $2^{-2\cdot12-2\cdot12}r_{\mathrm A}=45\,518\,455/2^{84}\approx2^{-58.56}$。

进一步考察外部段的固定端点差分路径聚类效应。固定上段边界 $\alpha\to\Delta X_3=\mathtt{0200000000000000}$ 与下段边界 $\nabla X_7=\mathtt{0000000000000002}\to\delta$，利用 Z3 对 3 轮 $E_0$ 与 3 轮 $E_1$ 在全权重范围内无截断地枚举全部合法差分路径：上、下两段在 $W\le11$ 与 $W\ge17$ 处均为 $\mathrm{UNSAT}$，全部合法路径均落于 $W\in[12,16]$，每段恰含 9 条互异差分路径（权重 $12,13,14,15,16$ 分别对应 $1,2,0,2,4$ 条）。单侧固定端点差分聚类概率为

$$
\hat p=\hat q=2^{-12}+2\cdot2^{-13}+2\cdot2^{-15}+4\cdot2^{-16}=\frac{5}{2^{13}}\approx2^{-10.68},
$$

单侧较单条差分路径提升 $1.32$ 比特（$\hat p^2\hat q^2=625/2^{52}\approx2^{-42.71}$，合计提升 $5.29$ 比特）。由于单密钥环境下密钥域覆盖全空间（$\Omega_K=\mathbb F_2^{128},\,\rho_K=1$），将外部段路径聚类与四轮中间连接概率组合，得单密钥 10 轮 $(3,4,3)$ 区分器主概率：

$$
P_{B,\mathrm{SK}}=\hat p^2\,r_{\mathrm A}\,\hat q^2=\frac{28\,449\,034\,375}{2^{88}}\approx2^{-53.27}.
$$

已有固定全零轮密钥的真实四轮测试记录为 $50150/80000000\approx2^{-10.64}$，模型值 $r_{\mathrm A}$ 较观测频率高约 $5.66\%$。有限样本下的实验频率与理论概率允许存在随机偏差。对于单密钥情况，比较时还需考虑独立重采样模型与实际连续四轮传播之间的差异。该对照为中间段模型的近似估计提供实验参考，尚不构成完整 10 轮成功概率的实验验证。

**相关密钥环境下的搜索结果**

相关密钥 18 轮符合条件的三段划分比较如表 4 所示。

**表 4** 独立性假设下的相关密钥 18 轮飞去来器区分器概率估计

**Table 4** Probability estimates of related-key 18-round boomerang distinguishers under the independence assumption

| 三段划分 | $Wu$ | $Wl$ | 共同活跃 S 盒个数 | 概率估计 $P_{\mathrm{est}}$ | 验证状态 |
|---|---:|---:|---:|---:|---|
| **$(8,2,8)$** | **8** | **18** | **2** | **$2^{-56}$** | 上、下路径各自 SAT（加密校验通过） |
| $(7,2,9)$ | 12 | 18 | 0 | $2^{-60}$ | 上、下路径各自 SAT（加密校验通过） |

在已核对的 18 轮配置中，上述两组满足展示条件。$(7,2,9)$ 的中间段没有共同活跃 S 盒，但其上路径权重更大。按照统一估计口径，$(8,2,8)$ 的完整区分器概率估计更高，因此选取该配置作进一步分析。

相关密钥 18 轮结果采用 $(r_0,r_m,r_1)=(8,2,8)$（权威来源为 COPT 搜索结果 `Splight_H_RK_COPT/results/8-2-8_636`），三个区间分别为 $0\le i<8$、$8\le i<10$ 和 $10\le i<18$。其输入差分与输出差分为

$$
\alpha=\mathtt{0000000002000000},\qquad
\delta=\mathtt{0020000000000002}.
$$

对应的上、下主密钥差分分别为

$$
\Delta K=\mathtt{00000020000002000000200000020000},\qquad
\nabla K=\mathtt{00C0004000000C004000800000020006}.
$$

上路径在 $E_0$ 出口处的差分为 $\Delta X_8=\mathtt{0000200000000000}$，下路径在 $E_1$ 入口处的差分为 $\nabla X_{10}=\mathtt{0000000000020000}$。

两侧外部段均为 8 轮，但对应路径权重分别为 $Wu=8$、$Wl=18$。上路径权重位于全局第 1、3、4、7 轮（各为 2），全部来自状态侧 S 盒转移。下路径由状态侧权重 14（全局第 10、11、12、14、15 轮各为 2，第 17 轮为 4）和密钥编排侧权重 4 组成。计入下路径外部段的密钥编排权重出现在全局第 11、15 轮，各为 2。该结果说明，即使外部段轮数相等，两侧路径仍可具有不同的状态转移和密钥编排权重分布。相关密钥结果的路径权重需要同时考虑这两部分。

中间段第 8 轮没有共同活跃 S 盒，第 9 轮有两个，按第 3.1 节的统一位置索引，共同活跃位置为 $(i,j)=(9,3),(9,8)$，分别位于第一层和第二层 S 盒。相应的上、下密钥编排 S 盒满足第 3.1 节的互斥约束，中间段目标仅计入这两个状态侧共同活跃位置。与所展示的单密钥结果相比，这一相关密钥结果采用更长的外部段和更短的中间段，且共同活跃位置分布于两层 S 盒。该区分器的差分路径与活跃分布如图 3 所示。

> 插图文件：[ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf)（2026-12-25 已重编为中文图例与统一轮号下标版，基于 COPT `local` 数据，来源及校验见[插图清单](../figures/README.md)）
>
> **图 3** Splight 相关密钥 18 轮 $(8,2,8)$ 飞去来器区分器的差分路径与活跃分布。状态侧外部段权重为 $Wu=8$、$Wl^{\mathrm{data}}=14$，密钥编排权重 $Wl^{\mathrm{key}}=4$（第 11、15 轮各为 2），图中 $\lll 2$ 等价于 $\operatorname{SHI}^2$。第 8、9 轮采用截断活跃掩码绘制，中间两轮轮密钥列的彩色格表示截断活跃位置，不代表真实轮密钥差分
>
> **Figure 3** Differential trails and activity distribution of the related-key 18-round $(8,2,8)$ boomerang distinguisher on Splight ($Wu=8$, $Wl^{\mathrm{data}}=14$, $Wl^{\mathrm{key}}=4$, with $\lll 2$ equivalent to $\operatorname{SHI}^2$). Rounds 8–9 are drawn with truncated activity masks, and the coloured cells in the middle-round RK columns indicate truncated support rather than actual round-key differences

该案例的上、下外部段分别获得 $\mathrm{SAT}$ 结果并通过真实轮函数加密校验，说明两条路径分别存在符合条件的数据对。进一步四元组联合核验表明，在对应固定差分条件下，独立中间 2 轮返回 $\mathrm{SAT}$ 且通过加密校验，完整 18 轮具体差分路径亦返回 $\mathrm{SAT}$ 且通过真实轮函数加密校验（其中第 7、8、9 轮的轮密钥差分在上边依次为 $\mathtt{00000020}$、$\mathtt{00000000}$、$\mathtt{00000000}$，在下边依次为 $\mathtt{00000000}$、$\mathtt{0E000000}$、$\mathtt{80000000}$）。仅约束两端点的 18 轮查询在限定求解预算内返回未决（$\mathrm{unknown}$）。

对于该相关密钥 18 轮结果，中间两轮轮密钥差分满足 $\Delta RK_8=\Delta RK_9=\mathtt{00000000}$、$\nabla RK_8=\mathtt{0E000000}$、$\nabla RK_9=\mathtt{80000000}$。在边界差分 $\Delta X_8=\mathtt{0000200000000000}$、$\nabla X_{10}=\mathtt{0000000000020000}$ 与均匀中间输入下，记 $u,v\in\mathbb F_2^4$ 为第 8 轮第二分组（半字节 $4\text{--}7$）输出前两位置的差分，经 $\operatorname{SHI}^2$ 进入第 9 轮第一分组（半字节 $0\text{--}3$）的后两位置。记 $n_8(u,v;\theta)$ 与 $n_9(u,v)$ 分别为两轮对应 16 比特分组中满足传递与连接条件的输入计数，其中唯一影响连接概率的有效轮密钥半字节为 $\theta=RK_8^{(a)}[5]$（第 9 轮因仅涉及差分常量 $\nabla RK_9[0]=\mathtt{8}$，其计数与具体轮密钥无关）。两轮基准左分支由 Feistel 结构保证独立均匀，因而固定 $\theta$ 下的两轮连接概率与 16 值均匀均值分别为

$$
\begin{aligned}
r_{\mathrm{RK}}(\theta)
&=2^{-32}\sum_{u,v\in\mathbb F_2^4}n_8(u,v;\theta)n_9(u,v),\\
\bar r_{\mathrm{RK}}
&=\frac1{16}\sum_{\theta\in\mathbb F_2^4}r_{\mathrm{RK}}(\theta)
=\frac{1361}{8192}\approx2^{-2.59}.
\end{aligned}
$$

在两轮随机轮密钥下执行 $200\,000$ 次 64 比特蒙特卡洛抽样，观测命中 $33\,446$ 次（频率 $\approx2^{-2.58}$，相对 $\bar r_{\mathrm{RK}}$ 的标准检验统计量 $z=+1.31$），与局部均匀理论值吻合。

由于 Splight 密钥编排每轮在半字节位置 $\{3,7\}$ 包含非线性 S 盒，固定 $(\Delta K,\nabla K)$ 下并非全部 $2^{128}$ 个基准主密钥都满足预设轮密钥差分，由此自然界定有效主密钥域 $\Omega_{K,18}$（密度 $\rho_{K,18}=\lvert\Omega_{K,18}\rvert/2^{128}$）。利用 Splight 密钥编排的模 4 轨道不变量 $(i+b+j)\bmod4$（其中 $i$ 为轮号、$b\in\{0,1,2,3\}$ 为 32 比特分块号、$j\in\{0,\ldots,7\}$ 为块内半字节位置），128 比特密钥状态分解为四个互不交叉的 32 比特独立轨道 $\mathcal F_0,\mathcal F_1,\mathcal F_2,\mathcal F_3$。在独立 18 轮坐标下，本实例的全部非零密钥差分集中于单一核心轨道 $\mathcal F_2$，其余三个轨道在全 18 轮中密钥差分恒为零（贡献 $2^{96}$ 个自由状态）。对 $\mathcal F_2$ 的 32 比特状态空间执行全 18 轮四元组全空间枚举，共得 $524\,288=2^{19}$ 个合法状态，因此有效密钥域规模为

$$
\lvert\Omega_{K,18}\rvert=2^{19}\cdot2^{96}=2^{115},\qquad
\rho_{K,18}=\frac{\lvert\Omega_{K,18}\rvert}{2^{128}}=2^{-13}.
$$

同一全空间枚举同时表明，在 $\Omega_{K,18}$ 内，有效半字节 $\theta=RK_8^{(a)}[5]$ 并非在 16 个取值上均匀分布，而是均匀分布于 8 个高概率取值 $\{\mathtt{4,5,6,7,C,D,E,F}\}$（其余 8 个低概率值出现次数均为 0）。按真实域分布加权得到 $\Omega_{K,18}$ 上的两轮连接概率：

$$
r_{\mathrm{RK}}^{\Omega_K}
=\frac18\sum_{\theta\in\{\mathtt{4,5,6,7,C,D,E,F}\}}r_{\mathrm{RK}}(\theta)
=\frac{3347}{16384}\approx2^{-2.29}.
$$

针对外部段的固定端点差分路径聚类，利用 Z3 对 8 轮 $E_0$（$\alpha\to\Delta X_8$）和 8 轮 $E_1$（$\nabla X_{10}\to\delta$）分别在固定轮密钥差分、两端固定密钥状态及仅固定起点 $KS_{10}$ 三种模式下执行全权重枚举。三种模式均在全局范围内无截断地收敛为同一批路径且共享唯一密钥路径与唯一 $KS_{18}$ 终点。上段 $E_0$ 存在唯一 1 条路径（$W_D=8,W_K=0$，$W_D\le7$ 与 $W_D\ge9$ 均 $\mathrm{UNSAT}$），得 $\hat p_{\mathrm{data}}=\hat p_{\mathrm{joint}}=2^{-8}$。下段 $E_1$ 共有 3 条路径（前 7 轮完全重合，仅第 17 轮单一活跃半字节处分出权重 $(14,4)\times1,(15,4)\times2$，$W_D\le13$ 与 $W_D\ge16$ 均 $\mathrm{UNSAT}$），使纯数据聚类概率与含固定 $W_K=4$ 的联合聚类概率分别为

$$
\hat q_{\mathrm{data}}=\frac{1}{2^{14}}+\frac{2}{2^{15}}=\frac{1}{2^{13}}=2^{-13},\qquad
\hat q_{\mathrm{joint}}=2^{-4}\hat q_{\mathrm{data}}=\frac{1}{2^{17}}=2^{-17},
$$

较单条差分路径提升 $1$ 比特（平方后提升 $2$ 比特）。

在非线性密钥编排下，静态密钥域事件 $K\in\Omega_{K,18}$ 与固定密钥后的动态明文返回事件处于不同概率空间。当 $K\in\Omega_{K,18}$ 固定时，下段 $Wl^{\mathrm{key}}=4$ 的密钥差分条件已以概率 1 确定成立，重复明文查询不再重抽密钥。因此，本文采用“域内条件数据概率与显式密钥域密度”为主口径，同时并列给出全密钥空间平均概率下界与沿用搜索联合权重的保守对照值：

$$
\begin{aligned}
P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}
&=\hat p_{\mathrm{data}}^2\,r_{\mathrm{RK}}^{\Omega_K}\,\hat q_{\mathrm{data}}^2
=\frac{3347}{2^{56}}\approx2^{-44.29}
\qquad\bigl(\lvert\Omega_{K,18}\rvert=2^{115},\ \rho_{K,18}=2^{-13}\bigr),\\
P_{B,\mathrm{RK}}^{\mathrm{full,lb}}
&=\rho_{K,18}\cdot P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}
=\frac{3347}{2^{69}}\approx2^{-57.29}\gg2^{-64},\\
P_{B,\mathrm{RK}}^{\mathrm{joint}}
&=\hat p_{\mathrm{joint}}^2\,r_{\mathrm{RK}}^{\Omega_K}\,\hat q_{\mathrm{joint}}^2
=\frac{3347}{2^{64}}\approx2^{-52.29}.
\end{aligned}
$$

其中，$P_{B,\mathrm{RK}}^{\mathrm{joint}}$ 比 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}$ 低 $8$ 比特，来源于在两条下边上将静态密钥权重 $Wl^{\mathrm{key}}=4$ 重复平方计入，即 $(2^{-4})^2=2^{-8}$。即使对全 128 比特随机密钥取整体平均，全密钥空间平均概率下界 $2^{-57.29}$ 仍显著高于 64 比特随机置换概率 $2^{-64}$。两个代表区分器的概率构件与最终主值汇总如表 5 所示。

**表 5** Splight 两个代表飞去来器区分器的概率构件与最终主值汇总

**Table 5** Summary of probability components and main probabilities for the two representative Splight boomerang distinguishers

| 区分器 | 有效密钥域 $\lvert\Omega_K\rvert$ / 密度 $\rho_K$ | 外部段单路径 ($W_u,W_l$) | 外部段路径聚类 ($\hat p,\hat q$) | 中间段 $r$ | 最终主值 $P_B$ | 备注 / 保守对照 |
|---|---|---:|---:|---:|---:|---|
| **SK 10 轮 $(3,4,3)$** | $2^{128}$ / $1$ | $(12,12)$ | $(2^{-10.68},2^{-10.68})$（各 9 条） | $r_{\mathrm A}\approx2^{-10.56}$ | **$2^{-53.27}$** | 未聚类单路径 $2^{-58.56}$ |
| **RK 18 轮 $(8,2,8)$** | $2^{115}$ / $2^{-13}$ | $(8,\ 14+4)$ | 数据 $(2^{-8},2^{-13})$（1 / 3 条） | $r_{\mathrm{RK}}^{\Omega_K}\approx2^{-2.29}$ | **$2^{-44.29}$**（域内） | 全空间下界 $2^{-57.29}$，搜索联合对照 $2^{-52.29}$ |

上述路径权重刻画外部段所选 DDT 转移的代价，共同活跃位置给出中间段非线性交叠，外部段全权重路径聚类与轨道全空间枚举进一步消除了截断误差与轮密钥均匀假设误差。可满足性验证回答指定范围内是否存在可行解，概率分析则给出给定密钥域与采样模型下的理论事件频率。第 4 章将直接以表中两项最终主值（$P_{B,\mathrm{SK}}\approx2^{-53.27}$ 与 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx2^{-44.29}$）作为单密钥 13 轮与相关密钥 22 轮矩形密钥恢复分析的统一概率输入。此外，为检验两类区分器在完整 Splight 轮函数与真实 128 比特密钥编排下的可实现性，本文亦对包含完整中间段 $E_m$ 的缩减轮连续子段（单密钥 6 轮与相关密钥 7–8 轮，其中相关密钥测试样本均取自有效密钥域 $\Omega_{K,18}$）完成了端到端飞去来器实测，均稳定观测到显著高于随机置换概率的正确返回四元组，确认了真实密钥编排下区分器的有效性与非零返回特性。鉴于缩减轮短外段存在未计入单边界分段模型的允许中间边界取多组不同差分带来的聚合效应与跨段相关性，本文不以缩减轮端到端实测频率直接等同于单边界理论估计，亦不将其视为完整 10 轮或 18 轮区分器的全样本概率证明。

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
