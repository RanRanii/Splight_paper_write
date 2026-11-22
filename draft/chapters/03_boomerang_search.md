# 第 3 章 Splight 飞去来器区分器的自动化搜索与结果分析

<!--
中文首版，2026-10-27（Asia/Shanghai）。
结构依据：../planning/paper_structure.md 第 3 章。
模型及算法依据：../../decisions/search_model_specification.md 第 2–5 节。
符号依据：../../decisions/terminology_and_scope.md。
写作要求：../../docs/user_requirements.md。
文中的“待补”与“图位”是初稿编辑标记；图、表、算法及公式的最终编号待排版统一确定。
-->

本章研究 Splight 在单密钥与相关密钥环境下的飞去来器区分器自动化搜索。搜索首先利用截断差分模型确定上下路径的活动分布，再对候选活动模式进行具体差分实例化与验证。通过这一流程，分别得到用于本章分析的单密钥 10 轮与相关密钥 18 轮路径结果。以下先介绍两阶段搜索模型及候选处理规则，再分析两组结果的三段结构、路径权重、共同活跃位置和验证记录。

## 3.1 自动化搜索模型

将搜索区间依次划分为前段 $E_0$、中间段 $E_m$ 和后段 $E_1$，轮数分别为 $r_0,r_m,r_1$，并定义

$$
R_0=r_0+r_m,\qquad R_1=r_m+r_1,\qquad R=r_0+r_m+r_1.
$$

全局轮编号从 $i=0$ 开始，三段分别对应 $0\le i<r_0$、$r_0\le i<R_0$ 和 $R_0\le i<R$。上差分路径的截断活动覆盖 $E_0$ 与 $E_m$，下差分路径的截断活动覆盖 $E_m$ 与 $E_1$；中间段记录两条路径在相同 S 盒位置上的共同活动。完整状态沿用 $X_i^{(a)}=Xl_i^{(a)}\parallel Xr_i^{(a)}$，半字节位置记为 $X_i^{(a)}[j]$。上差分 $\Delta$ 对应数据配对 $(a,b)$、$(c,d)$，下差分 $\nabla$ 对应 $(a,c)$、$(b,d)$。

第一阶段采用混合整数线性规划（MILP）描述截断活动传播，以加权活跃 S 盒数量为目标搜索候选模式。第二阶段固定该模式，利用差分分布表（DDT）约束实例化上、下差分路径，并使用可满足性（SAT）验证检查相应范围内是否存在符合条件的数据。截断搜索确定活动位置，具体实例化确定差分取值和路径权重，验证则检查这些差分条件能否由真实轮函数及适用的密钥编排实现。

> **图位：两阶段自动化搜索框架图，待作者提供。** 图注草稿：第一阶段搜索截断差分活动模式；第二阶段在固定活动模式下实例化上、下差分路径并执行适用范围的验证。具体候选与截断模式分别通过排除约束衔接后续搜索。
>
> 插图文件说明：预留 `../figures/ch03_two_stage_search_framework.pdf`，当前尚无对应文件。框架图应对应下文算法，区分具体候选排除与截断模式排除，并将 SAT 验证保留在第二阶段内。

令二进制变量 $au_{i,j}$、$al_{i,j}$ 分别表示上、下差分路径在第 $i$ 轮第 $j$ 个状态 S 盒位置是否活跃。每轮包含两层 S 盒，$j=0,\ldots,7$ 对应第一层，$j=8,\ldots,15$ 对应第二层。由于 $S$ 是双射，输入差分非零当且仅当输出差分非零，因而截断阶段以活动指标描述 S 盒传播，具体差分转移及其 DDT 权重留待第二阶段处理。活动沿 Splight 的线性层、轮密钥异或和分支更新关系传播；外部段 $E_0,E_1$ 的 XOR 活动传播允许抵消，中间段 $E_m$ 的状态侧 XOR 活动传播采用无抵消约定。

中间段的共同活跃指标 $s_{i,j}$ 满足

$$
s_{i,j}=au_{i,j}\land al_{i,j},\qquad r_0\le i<R_0,
$$

其线性表示为

$$
s_{i,j}\le au_{i,j},\qquad s_{i,j}\le al_{i,j},\qquad s_{i,j}\ge au_{i,j}+al_{i,j}-1.
$$

因此，只有上、下路径在同一轮的同一 S 盒位置均活跃时，该位置才计入中间段目标。共同活跃数量反映两条路径活动位置的交叠，而上、下路径各自的活动数量由 $au_{i,j}$ 和 $al_{i,j}$ 分别描述。

单密钥环境下，各执行使用相同主密钥，轮密钥差分为零。截断目标仅统计状态 S 盒活动，写为

$$
\min\quad w_0\sum_{i=0}^{r_0-1}\sum_{j=0}^{15}au_{i,j}+w_m\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}+w_1\sum_{i=R_0}^{R-1}\sum_{j=0}^{15}al_{i,j}.
$$

其中，$w_0,w_m,w_1$ 分别控制前段上路径活动、中间段共同活动和后段下路径活动在目标中的权重。三个求和项分别对应三个轮数区间，$E_m$ 通过共同活跃指标单独计数。

相关密钥环境下，轮密钥差分由主密钥差分经密钥编排传播得到，因而搜索模型还需描述密钥侧的差分活动。令 $auk_{i,t}$、$alk_{i,t}$ 分别表示上、下路径的密钥编排 S 盒活跃指标，其中 $t\in\{0,1\}$ 分别对应密钥编排中第 3 和第 7 个半字节处的 S 盒。中间段施加

$$
auk_{i,t}+alk_{i,t}\le 1,\qquad r_0\le i<R_0,\quad t\in\{0,1\}.
$$

该约束使同一密钥编排 S 盒在两条路径中至多一方活跃。相关密钥目标函数为

$$
\min\quad w_0\left(\sum_{i=0}^{r_0-1}\sum_{j=0}^{15}au_{i,j}+\sum_{i=0}^{r_0-1}\sum_{t=0}^{1}auk_{i,t}\right)+w_m\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}+w_1\left(\sum_{i=R_0}^{R-1}\sum_{j=0}^{15}al_{i,j}+\sum_{i=R_0}^{R-1}\sum_{t=0}^{1}alk_{i,t}\right).
$$

前段和后段分别增加对应路径的密钥编排 S 盒活动，中间段仍仅统计状态侧共同活跃 S 盒。上述互斥约束使密钥侧无需设置共同活跃指标或相应目标项。固定轮常数 $c_i$ 在同轮 XOR 差分中抵消，因此截断模型不显式引入轮常数变量。

取得候选截断模式后，第二阶段固定零差分与非零差分的位置关系，以 DDT 约束描述合法的 S 盒输入、输出差分转移，并分别优化上、下路径的 DDT 权重。每个合法转移的权重为其 DDT 转移概率的以 2 为底的负对数，路径权重由所计入转移的权重累加得到，记为 $Wu$ 和 $Wl$。本章结果中的 $Wu$、$Wl$ 分别对应 $E_0$ 上路径和 $E_1$ 下路径的外部段权重；相关密钥情形还计入相应外部区间内的密钥编排 S 盒转移。密钥编排传播所需的约束与目标函数计入的轮段分别处理。截断目标使用活动位置计数，具体实例化目标使用 DDT 转移权重，两者承担不同的搜索作用。

对每个具体候选，根据其固定差分条件确定适用的验证范围。$\mathrm{upper}$、$\mathrm{lower}$ 分别检查上、下差分路径是否存在符合条件的数据对；$\mathrm{full}$ 检查完整联合范围内是否存在符合约束的见证。验证模型使用真实轮函数，并在相应密钥环境下保留必要的密钥编排约束。$\mathrm{SAT}$ 表示该范围存在见证，$\mathrm{UNSAT}$ 表示该范围的约束不可满足；要求具体执行回放时，还需检查见证的回放结果。

整体搜索采用以下内外层循环。环境参数 $\mathrm{mode}=0$ 表示单密钥，$\mathrm{mode}=1$ 表示相关密钥；$\boldsymbol r=(r_0,r_m,r_1)$、$\boldsymbol w=(w_0,w_m,w_1)$ 分别给出轮数划分和目标权重，$\mathcal C$ 表示预先确定的固定差分条件及其他搜索约束。

<!-- 以下算法沿用 ../../decisions/search_model_specification.md 第 5.1 节已确认版本；变量及状态语义对应第 5.2–5.4 节。 -->

**算法：Splight 飞去来器路径搜索**

**输入：** $\mathrm{mode}\in\{0,1\}$、轮数划分 $\boldsymbol r$、权重 $\boldsymbol w$、固定条件 $\mathcal C$。

**输出：** 飞去来器路径结果集合 $\mathcal P$。

$$
\begin{aligned}
&\mathcal P\gets\varnothing;\\
&\mathcal M_T\gets
 \operatorname{MILP}_{\mathrm{trunc}}
 (\mathrm{mode},\boldsymbol r,\boldsymbol w,\mathcal C);\\[3pt]
&\mathbf{while}\ \mathcal F(\mathcal M_T)\neq\varnothing\
 \mathbf{do}\\
&\quad\tau\gets\operatorname{SolveMILP}(\mathcal M_T);\\
&\quad\mathcal M_C\gets
 \operatorname{MILP}_{\mathrm{diff}}(\mathrm{mode},\tau,\mathcal C);\\[3pt]
&\quad\mathbf{while}\ \mathcal F(\mathcal M_C)\neq\varnothing\
 \mathbf{do}\\
&\qquad c\gets\operatorname{SolveMILP}(\mathcal M_C);\\
&\qquad\mathbf{if}\ \exists s\in\mathcal V_c:
 \operatorname{SolveSAT}(\mathcal S_s(c;\mathrm{mode}))
 =\mathrm{UNSAT}\ \mathbf{then}\\
&\qquad\quad\mathcal M_C\gets
 \mathcal M_C\cup\{\operatorname{Cut}(c)\};\\
&\qquad\quad\mathbf{continue};\\
&\qquad\mathbf{else\ if}\ \forall s\in\mathcal V_c:
 \operatorname{SolveSAT}(\mathcal S_s(c;\mathrm{mode}))
 =\mathrm{SAT}\ \mathbf{then}\\
&\qquad\quad\mathcal P\gets\mathcal P\cup\{\operatorname{Path}(c)\};\\
&\qquad\mathbf{end\ if}\\
&\qquad\mathcal M_C\gets
 \mathcal M_C\cup\{\operatorname{Cut}(c)\};\\
&\quad\mathbf{end\ while}\\
&\quad\mathcal M_T\gets
 \mathcal M_T\cup\{\operatorname{Cut}(\tau)\};\\
&\mathbf{end\ while}\\
&\mathbf{return}\;\mathcal P.
\end{aligned}
$$

其中，$\mathcal M_T$ 是截断差分 MILP，$\mathcal M_C$ 是固定截断模式后的具体差分 MILP 及候选枚举的统称；$\mathcal F(\mathcal M)$ 表示模型的可行解集合。外层求解得到截断模式 $\tau$，内层据此产生具体候选 $c$。$\operatorname{SolveMILP}$ 按相应模型的既定目标求解，具体实例化仍分别优化上、下路径的 DDT 权重。验证范围集合 $\mathcal V_c\subseteq\{\mathrm{upper},\mathrm{lower},\mathrm{full}\}$ 由当前候选的要求确定，$\mathcal S_s(c;\mathrm{mode})$ 为范围 $s$ 下的 SAT 验证模型，$\operatorname{SolveSAT}$ 返回其求解状态。这里的 $s$ 是验证范围索引，与共同活跃指标 $s_{i,j}$ 含义不同。

任一适用范围返回 $\mathrm{UNSAT}$ 时，算法排除当前具体候选，继续搜索同一截断模式下的其他候选；全部适用范围返回 $\mathrm{SAT}$，且通过所要求的具体执行回放时，才将路径加入 $\mathcal P$。$\operatorname{Path}(c)$ 提取上、下差分路径、端点 $\alpha,\delta$、路径权重及适用的密钥差分信息，并保留实际验证范围。同一候选在同一范围的求解结果由两个条件分支复用。

为避免重复枚举，已处理候选通过排除约束移出待搜索集合。设完整标识当前候选的二进制变量为 $\boldsymbol z=(z_1,\ldots,z_n)$，当前赋值为 $\boldsymbol z^*=(z_1^*,\ldots,z_n^*)$，则使用

$$
\operatorname{Cut}(\boldsymbol z^*):
\qquad
\sum_{i:z_i^*=0}z_i+
\sum_{i:z_i^*=1}(1-z_i)\geq1.
$$

左侧统计新赋值与当前赋值不同的位数，要求至少一位不同。$\operatorname{Cut}(c)$ 按完整具体候选的赋值排除，$\operatorname{Cut}(\tau)$ 按标识截断模式的活动变量排除；$\mathcal M\cup\{\operatorname{Cut}(\cdot)\}$ 表示向模型追加相应约束。已接受候选保存后也加入排除约束，以继续搜索其他路径。

若验证返回 $\mathrm{UNKNOWN}$ 或 $\mathrm{TIMEOUT}$ 等未决状态，则记录候选及其实际状态，不将其加入 $\mathcal P$；将该候选移出本次待处理集合仅用于避免重复。只有内层可行集经确定求解为空、具体候选已穷尽时，才排除整个截断模式并进入下一次外层搜索。MILP 因资源限制或未决状态无法继续时，记录未完成位置并中止本次搜索。上、下单侧验证与 $\mathrm{full}$ 验证分别解释，算法输出的接受范围由实际完成的验证决定。

## 3.2 搜索结果与分析

本次实验采用

$$
(w_0,w_m,w_1)=(6,3,6),
$$

分别在单密钥与相关密钥环境下搜索，并选取 10 轮与 18 轮结果进行分析。该设置使每个外部段活跃项在截断目标中的系数为中间段共同活跃项的两倍。权重作为可调参数，用于平衡外部段活动与中间段共同活动对候选排序的影响；当前配置是在作者对不同数据与设置进行测试后保留的选择。

> **待补：权重选择依据与过程。** 此处补充已有 Boomerang 搜索框架对权重设置的启发，以及“外部段与中间段对总概率贡献至少为 $2:1$”这一解释对应的文献、公式和适用假设；随后说明实际测试对象、配置范围、比较记录及保留当前配置的依据。上述概率解释尚待核对，当前系数比仅作为实验设置报告。

两组结果使用各自指定的三段轮数和固定差分条件。原始参数记录中，单密钥案例的 MILP 时间限制为 1200 秒，相关密钥案例的单次 MILP 时间限制为 300 秒、全局时间限制为 1200 秒；两组单侧验证的求解超时参数均为 300 秒。这些参数用于描述搜索条件，各项验证是否完成仍以对应结果记录为准。

> **待补：实验运行环境。** 补充生成本章两组结果时实际使用的硬件、求解器版本和实现版本。

为比较固定总轮数下的不同三段划分，在独立性假设下，采用外部路径的 DDT 权重，并将每个共同活跃 S 盒的中间连接概率贡献统一估为 $2^{-2}$，得到完整 Boomerang 区分器的概率估计

$$
P_{\mathrm{est}}=2^{-2Wu-2Wl-2\sum_{i=r_0}^{R_0-1}\sum_{j=0}^{15}s_{i,j}}.
$$

以下仅展示已获得结果中满足 $P_{\mathrm{est}}>2^{-64}$ 的配置，各配置均采用相同的 $6:3:6$ 搜索权重。表中共同活跃 S 盒个数只统计中间段状态侧位置，验证状态报告上、下路径各自的 SAT 与具体执行回放结果。该估计用于统一比较不同划分；选定案例的中间段连接概率随后通过联合计数与实验对照进一步分析。

**单密钥环境下的搜索结果**

**表：独立性假设下的单密钥 10 轮 Boomerang 区分器概率估计。**

| 三段划分 | $Wu$ | $Wl$ | 共同活跃 S 盒个数 | 概率估计 $P_{\mathrm{est}}$ | 验证状态 |
|---|---:|---:|---:|---:|---|
| $(2,6,2)$ | 12 | 12 | 4 | $2^{-56}$ | 上、下路径各自 SAT / PASS |
| **$(3,4,3)$** | **12** | **12** | **4** | **$2^{-56}$** | 上、下路径各自 SAT / PASS |
| $(3,5,2)$ | 12 | 12 | 4 | $2^{-56}$ | 上、下路径各自 SAT / PASS |
| $(4,3,3)$ | 16 | 12 | 3 | $2^{-62}$ | 上、下路径各自 SAT / PASS |

在已核对的 10 轮配置中，上述四组满足展示条件。前三组的外部路径权重与共同活跃数量相同，因而在该独立性假设下的概率估计并列；$(4,3,3)$ 的共同活跃数量较少，但外部路径权重增大，整体估计概率较低。下文选取 $(3,4,3)$ 作为代表案例，展示其差分结构，并结合已有联合计数推导与实验记录分析中间段概率。

单密钥 10 轮结果采用 $(r_0,r_m,r_1)=(3,4,3)$。前段、中间段和后段分别覆盖 $0\le i<3$、$3\le i<7$ 和 $7\le i<10$，其中上、下外部段长度均为 3 轮，中间段为 4 轮。区分器输入差分与输出差分为

$$
\alpha=\mathtt{2000000022020200},\qquad
\delta=\mathtt{0020020000002000}.
$$

上述十六进制串均按完整状态 $Xl\parallel Xr$ 的顺序表示 64 比特差分。

该结果的两侧外部段权重相同，但权重沿轮的分布方向相反。上路径在全局第 0、1、2 轮的权重依次为 8、4、0，下路径在第 7、8、9 轮依次为 0、4、8，因而 $Wu=Wl=12$。两侧权重均集中在远离中间段的外部轮次。

中间段各轮的共同活跃 S 盒数量依次为 1、0、2、1，总计 4 个。按第 3.1 节的统一位置索引，共同活跃位置为 $(i,j)=(3,10),(5,12),(5,15),(6,12)$，均位于第二层 S 盒。第 4 轮的共同活跃数量为零，表示该轮上、下路径的 S 盒活动集合没有交叠。

> **图位：单密钥 10 轮飞去来器区分器图。** 图注草稿：Splight 单密钥 10 轮结果的差分路径与活动分布。三段按 $(3,4,3)$ 划分，标示上、下路径、中间段共同活跃位置，以及输入差分 $\alpha$ 和输出差分 $\delta$。轮号与 S 盒位置编号沿用第 3.1 节。
>
> 插图文件：[ch03_sk_10r_3_4_3.pdf](../figures/ch03_sk_10r_3_4_3.pdf)（已有图已复制并重命名，待统一图内符号）。已核对三段划分、端点差分及四个共同活跃 S 盒位置与本节描述一致。左右两栏分别展示上、下路径，中间段重复展示不表示增加轮数；同一 S 盒输入、输出处的绿色标记只计一次。
>
> 定稿前调整：将旧状态标签 $X_{r,\mathrm L},X_{r,\mathrm R}$ 对应到现用 $Xl_i,Xr_i$，明确各列表示相应路径的差分；补充 $\alpha,\delta$、半字节位置顺序及两层 S 盒索引说明。保留已有红色上路径、蓝色下路径、绿色共同活跃图例。旧图未标注路径权重，可在图注补充 $Wu=Wl=12$。详细核对见[插图清单](../figures/README.md)。

该案例的上、下外部段均保存了 $\mathrm{SAT}$ 结果，具体执行回放均为 $\mathrm{PASS}$，说明两条路径分别存在符合条件的数据对。现有记录未提供完整 10 轮的 $\mathrm{full}$ 验证结果，本例的验证结论限定于上述单侧范围。

对于该单密钥结果，在中间段边界差分固定、四轮轮密钥全零的条件下，采用逐轮零失配（四条执行状态的异或为零）及局部分组输入独立均匀重采样的 Markov 模型。记 $n_3,n_4,n_5,n_6$ 分别为第 3 至第 6 轮满足传播与连接条件的 16 比特分组输入数，各计数保留两层 S 盒之间的依赖；对跨轮共享的半字节差分求和，得到

$$
\begin{aligned}
r_{\mathrm A}
&=2^{-64}\!\sum_{x,y,d_0,d_1,w,z_2,z_3\in\mathbb F_2^4}
n_3(x,y)n_4(x,d_0,d_1,y)n_5(d_0,d_1,w,z_2,z_3)n_6(x,w,z_2,z_3)\\
&=\frac{45\,518\,455}{2^{36}}\approx2^{-10.560051746}.
\end{aligned}
$$

其中 $x,y$ 连接第 3、4 轮，$d_0,d_1$ 连接第 4、5 轮，$z_2,z_3$ 连接第 5、6 轮，$w$ 为第 6 轮向第 5 轮传递的下差分。结合 $Wu=Wl=12$，按启发式分量乘积得到 $P_{\mathrm{heur,SK}}=2^{-2\cdot12-2\cdot12}r_{\mathrm A}\approx2^{-58.560051746}$，其适用性仍需统一外部段与中间段的密钥条件并论证事件组合关系。

已有固定全零轮密钥的真实四轮测试记录为 $50150/80000000\approx2^{-10.639534584}$，模型值较观测频率高约 $5.66\%$。有限样本下的实验频率与理论概率允许存在随机偏差；对于 SK，比较时还需考虑独立重采样模型与实际连续四轮传播之间的差异。该对照为中间段模型的近似估计提供实验参考，尚不构成完整 10 轮成功概率的实验验证。

**相关密钥环境下的搜索结果**

**表：独立性假设下的相关密钥 18 轮 Boomerang 区分器概率估计。**

| 三段划分 | $Wu$ | $Wl$ | 共同活跃 S 盒个数 | 概率估计 $P_{\mathrm{est}}$ | 验证状态 |
|---|---:|---:|---:|---:|---|
| **$(8,2,8)$** | **8** | **18** | **2** | **$2^{-56}$** | 上、下路径各自 SAT / PASS |
| $(7,2,9)$ | 12 | 18 | 0 | $2^{-60}$ | 上、下路径各自 SAT / PASS |

在已核对的 18 轮配置中，上述两组满足展示条件。$(7,2,9)$ 的中间段没有共同活跃 S 盒，但其上路径权重更大；按照统一估计口径，$(8,2,8)$ 的完整区分器概率估计更高，因此选取该配置作进一步分析。

相关密钥 18 轮结果采用 $(r_0,r_m,r_1)=(8,2,8)$，三个区间分别为 $0\le i<8$、$8\le i<10$ 和 $10\le i<18$。其输入差分与输出差分为

$$
\alpha=\mathtt{0000000000000200},\qquad
\delta=\mathtt{00A0000000000000}.
$$

两侧外部段均为 8 轮，但对应路径权重分别为 $Wu=8$、$Wl=18$。上路径的 8 全部来自状态侧 S 盒转移；下路径由状态侧权重 14 和密钥编排侧权重 4 组成。计入下路径外部段的密钥编排权重出现在全局第 11、15 轮，各为 2。该结果说明，即使外部段轮数相等，两侧路径仍可具有不同的状态转移和密钥编排权重分布；相关密钥结果的路径权重需要同时考虑这两部分。

中间段第 8 轮没有共同活跃 S 盒，第 9 轮有两个，共同活跃位置为 $(i,j)=(9,7),(9,12)$，分别位于第一层和第二层。相应的上、下密钥编排 S 盒满足第 3.1 节的互斥约束，中间段目标仅计入这两个状态侧共同活跃位置。与所展示的单密钥结果相比，这一相关密钥结果采用更长的外部段和更短的中间段，且共同活跃位置分布于两层 S 盒。

> **图位：相关密钥 18 轮飞去来器区分器图。** 图注草稿：Splight 相关密钥 18 轮结果的差分路径与活动分布。三段按 $(8,2,8)$ 划分，标示状态侧和密钥编排侧的上、下路径活动、中间段状态侧共同活跃位置，以及输入差分 $\alpha$ 和输出差分 $\delta$。轮号与 S 盒位置编号沿用第 3.1 节。
>
> 插图文件：[ch03_rk_18r_8_2_8.pdf](../figures/ch03_rk_18r_8_2_8.pdf)（已有图已复制并重命名，待核对中间密钥条件）。已核对三段划分、端点差分及两个状态侧共同活跃 S 盒位置与本节描述一致。图中已有主密钥差分和逐轮轮密钥差分列，但尚未展示密钥编排 S 盒活动及其权重，不能将轮密钥列等同于密钥编排活动图。
>
> 定稿前调整：统一状态符号，补充 $\alpha,\delta$、半字节位置顺序与 S 盒索引，并注明 $Wu=8$、$Wl=14+4=18$。尤其需要核对：旧图在第 8、9 轮的上轮密钥差分列分别标出位置 $[1]$、$[0]$ 活跃，而下文理论分析采用 $\Delta RK_8=\Delta RK_9=0$；两者当前不能直接视为同一中间密钥条件。先追溯绘图数据与理论案例的对应关系，再确定图示修订，暂不改动原图或理论公式。详细核对见[插图清单](../figures/README.md)。

该案例的上、下外部段分别获得 $\mathrm{SAT}$ 结果并通过具体执行回放，说明两条路径分别存在符合条件的数据对。此外，中间 2 轮在对应固定差分条件下的四密钥验证记录为 $\mathrm{SAT}$，回放结果为 $\mathrm{PASS}$，支持该局部范围的可实现性。完整 18 轮的 $\mathrm{full}$ 验证记录为超时，求解器返回 $\mathrm{unknown}$，因此完整范围的验证仍为未决。

对于该相关密钥结果，中间段轮密钥满足 $\Delta RK_8=\Delta RK_9=\nabla RK_8=0$、$\nabla RK_9=\mathtt{00002000}$。在对应边界差分和均匀中间输入下，记 $u,v$ 为第 8 轮第一分组输出位置 $[0],[1]$ 的上差分，经移位成为第 9 轮第二分组输入位置 $[2],[3]$ 的上差分；$n_8(u,v;\theta)$ 为产生该差分的 16 比特输入数，$n_9(u,v)$ 为第 9 轮第二分组满足返回连接条件的 16 比特输入数，其中 $\theta=RK_8^{(a)}[1]$。两轮基准左分支由 Feistel 结构保证独立均匀，故对共享差分 $u,v$ 求和可得精确条件概率；进一步令 $\theta$ 均匀分布，得到

$$
\begin{aligned}
r_{\mathrm{RK}}(\theta)
&=2^{-32}\sum_{u,v\in\mathbb F_2^4}n_8(u,v;\theta)n_9(u,v),\\
\bar r_{\mathrm{RK}}
&=\frac1{16}\sum_{\theta\in\mathbb F_2^4}r_{\mathrm{RK}}(\theta)
=\frac{1145}{16384}\approx2^{-3.838868117}.
\end{aligned}
$$

结合 $Wu=8,Wl=18$，按启发式分量乘积得到 $P_{\mathrm{heur,RK}}=2^{-2\cdot8-2\cdot18}\bar r_{\mathrm{RK}}\approx2^{-55.838868117}$，其适用性仍需核对完整区分器条件下的密钥分布并论证事件组合关系。

已有以中间入口密钥状态均匀取样的两轮局部测试记录为 $268/4096\approx2^{-3.933910810}$。有限样本下的实验频率与理论概率允许存在随机偏差；按独立 Bernoulli 取样计算，其 $95\%$ Wilson 区间为 $[0.0582566,0.0734172]$，包含上述均匀平均理论值，在当前样本精度下支持所采用局部均匀密钥模型的合理性。该对照尚不构成完整 18 轮成功概率的实验验证，也不能据此认定完整区分器约束下的 $\theta$ 仍均匀分布。

上述路径权重刻画外部段所选 DDT 转移的代价，共同活跃位置则给出中间段需要分析的非线性交叠。完整区分器的概率分析还需结合中间段传播、两侧路径之间的条件关系，以及相关密钥情形下的密钥编排条件。可满足性验证回答指定范围内是否存在见证，概率分析则需要确定相应事件在给定采样条件下的发生频率。

> **待补：缩减化实验概率分析。** 此处以连续文字说明缩减对象与缩减方式、保留的轮函数和密钥条件、所测试事件、样本数量与重复方式，再报告观测结果及其对本章区分器概率分析的支持范围。作者已说明存在相关实验材料，其具体来源及与本章两组结果的对应关系待补充。此处不安排概率对照表或对应图，也不以历史分量抽样记录替代该实验。

<!-- 理论概率支撑及来源追溯：decisions/boomerang_probability_support.md，第 4—6 节。此处引用既有局部测试记录，不替代前述待补的缩减化实验。 -->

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

相关密钥结果：
- Splight-H-RK/results/8-2-8_636/.json/8-2-8.json：parameters；middle_part.s_0、s_1；middle_part.common_active_state_sboxes。
- Splight-H-RK/results/8-2-8_636/exact_summary.json：upper_summary、lower_summary；truncated.activity.middle_part。
- Splight-H-RK/results/8-2-8_636/truncated_0001/upper/accepted.json：weight；status；concrete_replay；characteristic.x_0；characteristic.rw_0 至 rw_7、kw_0 至 kw_7。
- Splight-H-RK/results/8-2-8_636/truncated_0001/lower/accepted.json：weight；status；concrete_replay；characteristic.x_8；characteristic.rw_0 至 rw_7、kw_0 至 kw_7；round_offset=10。
- Splight-H-RK/rk-bd_verify/8-2-8_636/em/summary.json：scope；status；z3_result；total_rounds；round_offset；concrete_replay。
- Splight-H-RK/rk-bd_verify/8-2-8_636/full/summary.json：scope；status；z3_result；total_rounds；concrete_replay。

位置映射：middle_part.s_0 从全局轮 r_0 开始；每个 16 位活动串从左至右对应 j=0,...,15。本章按此映射核对共同活跃位置。
权重映射：上述 characteristic.pr_*、rw_*、kw_* 保存负对数指数的负值，本章按非负 DDT 权重报告。
既有验证边界参照：../../audit/phase1_source_inventory.md；../../decisions/terminology_and_scope.md 第 12 节。
权重选择过程依据作者已确认说明：../../docs/user_requirements.md；详细比较记录仍待补充。

已定位的历史区分器图源：
- paper_write/draft/latex_preview_v2/figures/fig_4_1_sk_10r.pdf。
- paper_write/draft/latex_preview_v2/figures/fig_5_1_rk_18r.pdf。
本版保留图位和图注；历史图尚未完成与当前符号逐项核对，未嵌入正文，也未确定最终图号。框架图待作者提供。
理论概率入口：../theory/boomerang_probability_derivation.md，当前无推导正文。
-->
