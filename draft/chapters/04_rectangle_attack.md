# 第 4 章 Splight 的矩形攻击
<!--
修订版，2026-12-23（Asia/Shanghai；由 2026-10-27 中文首版与 2026-12-22 重构版更新）。
结构与写作要求：../planning/paper_structure.md；../../docs/user_requirements.md；状态记录见 ./MANUSCRIPT_STATUS.md。
SK 主依据：4.1 节采用已裁定保留的版本 A（3-4-3_636-1020）10 轮 (3,4,3) 区分器，构造 13 轮（1+10+2）明文侧 20 比特预先猜测 Rectangle 攻击；核心聚类主概率 P_{B,SK}=28449034375/2^88≈2^{-53.27}（../../draft_artifact/external_trail_clustering/sk10_343_clustering_20261223/）；68 比特子密钥独立性与均匀 2^60 原像证明见 ../../draft_artifact/sk13_1-10-2_copt_20261222/results/sk13_68bit_independence.json；13 轮示意图已复制为 ../figures/ch04_sk_13r_1_10_2.pdf（矩阵读数待后续统一核查）。
RK 主依据：核心 18 轮 (8,2,8) 区分器依据权威 COPT-new 解（../../draft_artifact/rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json）；Ω_{K,22} 域内条件数据主概率 P_{B,RK}^{Ω_K-data}=3347/2^56≈2^{-44.29}（../../draft_artifact/em_orbit_theory_copt_20261222/ 与 ../../draft_artifact/external_trail_clustering/rk18_copt_clustering_20261223/）；核心与自由轨道精确投影及原像计数（|Ω_{K,22}|=2^110, N_G=2^58, N_{Γ_f}=3·2^36）依据 ../../draft_artifact/rk22_copt_new_20261221/results/f0_exact_count.json 与 rk22_free_orbits_exact.json；密文侧部分解密记录级两步哈希匹配与基线三算法等价验证依据 ../../draft_artifact/rk22_copt_new_20261221/results/rk22_record_level_join_verification.json；22 轮示意图为 ../figures/ch04_rk_22r_2_18_2.pdf。
统一主算例信号期望：μ=4（同时附 μ=1 及保守对照口径数值）。术语已按 Song 2022 / Yang 2024 / Selçuk 2008 规范统一，引用在首次出现处标注。条件性数值与统计近似估计不表示完整攻击实验结果。
-->

本章以第 3 章的单密钥 10 轮 $(3,4,3)$ 与相关密钥 18 轮 $(8,2,8)$ 飞去来器区分器为基础（分别采用第 3 章确定的主概率 $P_{B,\mathrm{SK}}\approx2^{-53.27}$ 与 $\Omega_K$ 域内条件数据主概率 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx2^{-44.29}$，两节主算例统一取信号期望 $\mu=4$），在选择明文（CP）模型下依据统一矩形密钥恢复框架 [@SongEtAl2022OptimizingRectangle;@YangEtAl2024OptimizingRectangleBoomerang]，分别构造 13 轮单密钥（$1+10+2$）与 22 轮相关密钥（$2+18+2$）Splight 的矩形密钥恢复流程。两节均围绕明/密文端截断差分结构化数据收集、候选四元组构造、扩展轮逐位置差分检查与主密钥恢复展开。单密钥环境在明文端扩展 1 轮、密文端扩展 2 轮，采用明文侧 20 比特子密钥预先猜测策略直接定位配对明文并压缩候选四元组规模。相关密钥环境在两端各扩展 2 轮，结合模 4 轨道不变量对核心受约束轨道与三个自由轨道完成全空间枚举计数，并采用密文侧预先猜测、基于 64 比特部分解密边界状态的密文侧单记录哈希碰撞与明文结构编号匹配，在保持计数等价的前提下显著降低四元组构造的时间与存储开销。

沿用分段记法 $E_K=E_f\circ E_d\circ E_b$，其中 $E_b,E_d,E_f$ 分别为明文端扩展、核心区分器和密文端扩展。内部状态记为 $X_i^{(u)}=Xl_i^{(u)}\parallel Xr_i^{(u)}$，$i$ 为从零开始的轮号，$u\in\{a,b,c,d\}$ 为数据标签，上方向配对为 $(a,b)$、$(c,d)$，下方向配对为 $(a,c)$、$(b,d)$。所有密文侧操作均按内部状态左右分支顺序书写。明/密文端截断差分中的星号表示任意半字节（允许取零），$r_b,r_f$ 分别表示两端未知位置的自由变化空间维数（比特），固定位置的取值另外参与差分检查。


## 4.1 单密钥环境下的矩形攻击

单密钥构造以第 3 章的 10 轮 $(3,4,3)$ 飞去来器区分器为核心，在明文端扩展 1 轮、密文端扩展 2 轮，形成总轮数为 13 的 $1+10+2$ 布局：前扩展为第 0 轮，核心为第 1–10 轮，后扩展为第 11、12 轮，最终内部状态为 $X_{13}$。四条数据由同一未知的 128 比特主密钥 $K$ 加密。核心边界为

$$
\alpha=\mathtt{2000000022020200},\qquad
\delta=\mathtt{0020020000002000}.
$$

将其拆分为左右分支，得 $\alpha_L=\mathtt{20000000}$、$\alpha_R=\mathtt{22020200}$、$\delta_L=\mathtt{00200200}$、$\delta_R=\mathtt{00002000}$。以下以第 3 章确定的外部段聚类主概率 $P_{B,\mathrm{SK}}=28\,449\,034\,375/2^{88}\approx2^{-53.27}$、统一信号期望 $\mu_{\mathrm{SK}}=4$ 为主算例展开复杂度分析，并附 $\mu_{\mathrm{SK}}=1$ 及单条差分路径未聚类基线（$2^{-58.56}$）的参考对比。

**扩展轮掩码与子密钥依赖。** 在明文侧，由第 0 轮 Feistel 更新 $Xr_1=Xl_0$ 直接固定左分支输入差分 $\Delta Xl_0=\alpha_R=\mathtt{22020200}$。经第一层 S 盒与线性层 $\mathcal L$ 传播后，活跃位置仅集中于 $\{0,1,2,3,6\}$，再结合 $\operatorname{SHI}^{-2}(\alpha_L)=\mathtt{00200000}$ 得右分支输入差分 $\Delta Xr_0=\mathtt{****00*0}$。在密文侧，由 $\delta$ 正向传播两轮得到与两轮扩展一致的密文端截断差分。两端的外部差分满足

$$
\begin{aligned}
\Delta Xl_0&=\mathtt{22020200},&
\Delta Xr_0&=\mathtt{****00*0},\\
\nabla Xl_{13}&=\mathtt{********},&
\nabla Xr_{13}&=\mathtt{**20*0*0}.
\end{aligned}
$$

明文端有 5 个未知半字节、44 比特固定条件，密文端有 12 个未知半字节、16 比特固定条件，因此 $r_b=20,r_f=48$。攻击所需猜测的全部轮密钥位置为

$$
\begin{aligned}
I_0&=\{0,1,2,3,6\},\\
I_{11}&=\{0,2,3,6\},&
I_{12}&=\{0,1,2,3,4,5,6,7\}.
\end{aligned}
$$

相应前、后侧子密钥位宽分别为 $m_b=20$ 比特与 $m_f=48$ 比特，合计 17 个半字节（68 比特）。由于明文侧仅涉及 20 比特子密钥，本方案采用**明文侧预先猜测**策略，即预先猜测集合为 $k'_b=RK_0[I_0]$（20 比特）、$k'_f=\varnothing$，从而在四元组连接之前直接定位满足核心入口差分 $\alpha$ 的明文对。该扩展结构如图 4 所示。

> 插图文件：[ch04_sk_13r_1_10_2.pdf](../figures/ch04_sk_13r_1_10_2.pdf)（2026-12-25 已重编为统一轮号下标版与中文黑盒标注，逐格掩码与第 4.1 节已核对一致，详见[插图清单](../figures/README.md)）
>
> **图 4** Splight 单密钥 13 轮（$1+10+2$）矩形密钥恢复扩展图。明/密文端未知差分比特数 $r_b=20,r_f=48$，所需猜测轮密钥位置为 $I_0=\{0,1,2,3,6\}$、$I_{11}=\{0,2,3,6\}$ 与 $I_{12}=\{0,\ldots,7\}$，星号 `*` 表示允许为零的未知差分，图中 $\lll 2$ 等价于 $\operatorname{SHI}^2$
>
> **Figure 4** Key-recovery extension for the single-key 13-round ($1+10+2$) rectangle attack on Splight ($r_b=20$, $r_f=48$, where `*` denotes an unknown difference that may be zero and $\lll 2$ is equivalent to $\operatorname{SHI}^2$)

局部记 $Y_i=S(Xl_i)$、$L_i=\mathcal L(Y_i)$、$Z_i=S(L_i\oplus RK_i)$。线性层对每个四半字节块作用为

$$
(L_i[0],L_i[1],L_i[2],L_i[3])=
(Y_i[0]\oplus Y_i[2]\oplus Y_i[3],\ Y_i[0],\ Y_i[1]\oplus Y_i[2],\ Y_i[0]\oplus Y_i[2]),
$$

第二块采用相同规则。在明文侧第 0 轮，由于 $Xl_0$ 与 $L_0$ 均公开已知，固定一组 20 比特猜测 $g_0=RK_0[I_0]$ 后，对任意明文 $P=Xl_0\parallel Xr_0$ 定义 20 比特部分加密入口状态

$$
\tau_0(P;g_0)=\bigl(S(L_0[j]\oplus RK_0[j])\oplus Xr_0[j]\bigr)_{j\in I_0}.
$$

由 $Xl_1=\operatorname{SHI}^2(Z_0\oplus Xr_0)$ 以及未计入位置 $j\in\{4,5,7\}$ 自动满足 $0\to0$，一对满足明文端截断差分的明文 $(P^{(a)},P^{(b)})$ 经第 0 轮到达核心入口差分 $\alpha$，当且仅当

$$
\tau_0(P^{(a)};g_0)\oplus\tau_0(P^{(b)};g_0)=\mathtt{00200},
$$

其中非零差分 $\mathtt{2}$ 位于 $j=2$。

在密文侧，两轮扩展所需的外层 S 盒输出差分为

$$
b_{12}=\operatorname{SHI}^{-2}(\nabla Xl_{13})\oplus\delta_L,\qquad
b_{11}=\operatorname{SHI}^{-2}(\nabla Xl_{12})\oplus\delta_R,
$$

其中 $Xl_{12}=Xr_{13}$ 直接由密文给出，计算 $L_{11}$ 所需的 $Xl_{11}=Xr_{12}$ 依赖第 12 轮子密钥赋值 $g_{12}=RK_{12}$。对下方向数据对 $(u,v)$，第 $i\in\{11,12\}$ 轮位置 $j$ 的子密钥集合为

$$
H_{i,j}^{(u,v)}=\{k:S(L_i^{(u)}[j]\oplus k)\oplus S(L_i^{(v)}[j]\oplus k)=b_i^{(u,v)}[j]\}.
$$

四元组在两条下边 $(a,c),(b,d)$ 上共享同一子密钥，故取交集 $H_{i,j}=H_{i,j}^{(a,c)}\cap H_{i,j}^{(b,d)}$。明/密文端截断差分与第 12 轮检查成立后，第 11 轮位置 $\{1,4,5,7\}$ 自动成为 $0\to0$，完成 $I_{12},I_{11}$ 全部位置检查后两条下边均回到 $\delta$。

**密钥恢复步骤。** 攻击按以下五个阶段依次执行：

1. **数据收集与预计算。** 令 $\pi_b(P)=Xl_0\parallel Xr_0[4,5,7]$（44 比特），明文端截断差分要求 $\pi_b(P)\oplus\pi_b(P')=t_b=\mathtt{22020200\ 000}$。每个固定标签集合 $\pi_b^{-1}(z)$ 含 $B=2^{20}$ 个明文。将全部标签按 $\{z,z\oplus t_b\}$ 分为 $2^{43}$ 对，无放回均匀选取 $y$ 对并查询完整明文集合，总数据量为

   $$
   D=2yB=y2^{21},\qquad 1\le y\le2^{43}.
   $$

   对每条明密文记录预先计算 $L_0[I_0]$ 与 $L_{12}$，以避免后续循环中的重复计算。

2. **明文侧 20 比特预先猜测与明文配对。** 顺序遍历全部 $2^{20}$ 个猜测 $g_0=RK_0[I_0]$。在每个固定 $g_0$ 下，对已查询的每条明文计算 20 比特部分加密入口状态 $\tau_0(P;g_0)$（每条记录仅需 5 次外层 S 盒）。由于 $Xr_0[I_0]$ 在每个明文结构内遍历全部 $2^{20}$ 个取值，$\tau_0(\cdot;g_0)$ 在每个结构上均为双射。因此在每对结构 $\{\pi_b^{-1}(z),\pi_b^{-1}(z\oplus t_b)\}$ 内，通过 20 比特直接寻址或哈希表查找，每条明文恰有一个满足 $\tau_0(P^{(a)};g_0)\oplus\tau_0(P^{(b)};g_0)=\mathtt{00200}$ 的唯一匹配明文。由此在 $O(D)$ 时间内直接生成全部 $A=D/2$ 个互不相交的无序配对明文集合 $\mathcal P(g_0)$，彻底避免了 $O(DB)$ 的冗余明文对构造。

3. **密文侧 32 比特哈希表碰撞匹配。** 令 $\pi_f(C)=Xr_{13}[2,3,5,7]$（16 比特），其交叉目标差分为 $t_f=\mathtt{2000}$。对当前 $g_0$ 下的每个配对明文 $e=(a,b)\in\mathcal P(g_0)$ 建立 32 比特哈希表索引 $(\pi_f(C^{(a)}),\pi_f(C^{(b)}))$，将另一明文对 $e'=(c,d)$（按字典序限制 $e<e'$）分别与原索引异或 $(t_f,t_f)$ 及交换两字段后异或 $(t_f,t_f)$ 碰撞匹配，得到候选四元组集合 $\mathcal Q(g_0)$。由于 $\mathcal P(g_0)$ 中任意两明文对均不共享明文，筛选前有序配对组合数为 $N_{\mathrm{pre}}(g_0)=2\binom{D/2}{2}$。在随机置换参考模型下，通过 32 比特密文端截断差分的期望四元组数为

   $$
   \mathbb E Q(g_0)=2\binom{D/2}{2}p_f\approx D^22^{-34},
   $$

   其中 $p_f\approx2^{-32}$。

4. **密文侧两轮筛选与局部计数。** 对每个 $q\in\mathcal Q(g_0)$，先执行第 12 轮各位置 DDT 支持检查并按 $I_{12}$ 升序求取满足条件的赋值 $g_{12}$。对每个存活的 $g_{12}$，计算四条消息的 $Xl_{11},L_{11}$，再按 $I_{11}$ 升序检查两条下边得到满足条件的 $g_{11}$。每通过一对 $(g_{11},g_{12})$，对当前 $g_0$ 对应的 48 比特密文侧计数器加 1（同一四元组对同一候选仅计一次）。完成当前 $g_0$ 的全部四元组后，保留高分候选，释放当前 $g_0$ 的明文对表与局部计数工作空间，进入下一个 $g_0$。

5. **候选排名与主密钥恢复。** 汇总全部 $2^{20}$ 个 $g_0$ 的计分结果，对 68 比特扩展轮子密钥候选空间（$N_c=2^{68}$）按计数降序、编码升序排名，保留前 $R_h=\lceil2^{68-h}\rceil$ 个候选编码（$h\in\{0,\ldots,68\}$）。

**轮密钥对应主密钥的信息量与主密钥反推。** 第 0 轮与第 11、12 轮之间相隔 10 轮且中间轮密钥完全未猜。利用 Splight 密钥编排的逆向递推关系

$$
Q_{i-4}=Q_i\oplus G(Q_{i-1})\oplus\gamma_i,\qquad i=12,11,\ldots,4,
$$

其中 $Q_i=RK_i$，展开前侧 5 个目标半字节 $Q_0[I_0]$ 关于 $(Q_9,Q_{10},Q_{11},Q_{12})$ 的闭式表达，它们恰好落在 $(Q_{12},Q_{11},Q_{10},Q_9)$ 的 5 个互不相交的四变量块上，对剩余 80 比特中的 5 个 $Q_9$ 半字节逐一可逆单解，其余 7 个半字节（28 比特）完全自由。穷举表明：68 比特子密钥 $(Q_0[I_0],Q_{11}[I_{11}],Q_{12})$ 之间不存在任何确定性代数依赖关系，扩展轮子密钥候选空间满射且为 $N_c=2^{68}$，对 128 比特主密钥提供 68 比特独立约束信息，且**每一个** 68 比特候选对应 $2^{128-68}=2^{60}$ 个主密钥候选。

因此，恢复阶段既可采用按密文侧 48 比特投影 $(Q_{11}[I_{11}],Q_{12})$ 分组（组数 $F_{\mathrm{keep}}\le\min(2^{48},R_h)$）、每组枚举剩余 80 比特并逆向回推检查 $Q_0[I_0]$ 的通用方式（逆向密钥编排推算次数为 $F_{\mathrm{keep}}2^{80}$，当 $h>20$ 时满足 $F_{\mathrm{keep}}2^{80}<2^{128}$），也可直接利用上述 5 条闭式方程对每个保留的 68 比特候选在 $O(1)$ 内由 60 比特自由变量反解对应 $Q_9$ 分量，再由 $(Q_9,Q_{10},Q_{11},Q_{12})$ 逆推至 $(Q_0,Q_1,Q_2,Q_3)$ 并反解主密钥的四个 32 比特分支：

$$
\begin{aligned}
U_0&=Q_3\oplus G(Q_2)\oplus\gamma_3,&
V_0&=Q_0\oplus G(U_0)\oplus\gamma_0,\\
W_0&=Q_1\oplus G(Q_0)\oplus\gamma_1,&
T_0&=Q_2\oplus G(Q_1)\oplus\gamma_2,
\end{aligned}
$$

最后以未参与计数的明密文记录验证完整 13 轮加密。采用直接闭式反演时，整个主密钥恢复阶段的枚举与验证量为 $V_{\mathrm{keep}}=R_h2^{60}=2^{128-h}$（对任意 $h\ge1$ 均低于 $2^{128}$）。

**数据、时间、存储复杂度与成功概率。** 在所选明文结构下，正确四元组期望与信噪比分别为

$$
\mu_{\mathrm{SK}}=2\binom{D/2}{2}2^{-64}P_{B,\mathrm{SK}}\approx D^22^{-66}P_{B,\mathrm{SK}},\qquad
S_N=2^{64}P_{B,\mathrm{SK}}\approx2^{10.73}\ (\approx1695.69).
$$

在主概率 $P_{B,\mathrm{SK}}\approx2^{-53.27}$ 下，取统一信号期望 $\mu_{\mathrm{SK}}=4$，需选择 $y\approx2^{39.64}$ 对明文结构，总数据量为

$$
D=y2^{21}\approx2^{60.64}
$$

（若取 $\mu_{\mathrm{SK}}=1$ 则仅需 $D\approx2^{59.64}$。对照未聚类单条差分路径基线 $2^{-58.56}$，相同 $\mu_{\mathrm{SK}}=4$ 需 $D\approx2^{63.28}$）。

离线总时间由预计算、$2^{20}$ 次明文侧预先猜测循环（含部分加密配对、32 比特哈希表碰撞匹配与密文侧两轮筛选）、排名及主密钥恢复组成：

$$
\begin{aligned}
T_{\mathrm{off}}={}&C_{\mathrm{public}}
+\sum_{g_0\in\{0,1\}^{20}}\Bigl[D c_{\mathrm{enc},0}+C_{\mathrm{join}}(g_0)
+\sum_{q\in\mathcal Q(g_0)}\bigl(C_f(q)+F_q c_{\mathrm{ctr}}\bigr)\Bigr]\\
&+C_{\mathrm{rank}}+V_{\mathrm{keep}}\bigl(c_{\mathrm{schedule}}+c_{\mathrm{verify}}\bigr),
\end{aligned}
$$

其中 $c_{\mathrm{enc},0}$ 为单条记录第 0 轮 5 次外层 S 盒及状态值配对成本，$C_{\mathrm{join}}(g_0)$ 为当前 $g_0$ 下 $D/2$ 个配对明文的哈希表构建与碰撞匹配成本，$C_f(q)$ 为单个四元组的密文侧两轮局部筛选成本。在主算例 $P_{B,\mathrm{SK}}\approx2^{-53.27}$、$\mu_{\mathrm{SK}}=4$（$D\approx2^{60.64}$）下：
* 部分加密与配对总量为 $2^{20}\cdot D\approx2^{80.64}$ 次 1 轮局部操作。
* 每个 $g_0$ 输出四元组期望为 $D^22^{-34}\approx2^{87.27}$，全部 $2^{20}$ 个预先猜测的累计四元组总输出量为 $2^{20}\cdot2^{87.27}\approx\mathbf{2^{107.27}}$（$\mu_{\mathrm{SK}}=1$ 时为 $2^{105.27}$），且每个四元组在第 12 轮的逐半字节交集检查中平均于前若干位置即快速终止，全过程计数更新总量仅约 $2^{107.27-48}=2^{59.27}$。
* 取优势度 $h=24$（$R_h=2^{44}$），采用直接闭式反演的主密钥恢复验证量为 $V_{\mathrm{keep}}=2^{104}$（即使采用未优化的密文分组回推亦不超过 $2^{124}$）。离线各阶段操作量均显著低于 $2^{128}$。

由于 $2^{20}$ 个明文侧猜测顺序执行，内存无需同时驻留所有猜测的明文对表与计数表。原始明密文与预计算量占 $24D$ 字节，当前 $g_0$ 的 $D/2$ 个配对明文（每条 20 字节）占 $10D$ 字节，当前 $g_0$ 的局部计数器（$2^{48}$ 个 1 字节或稀疏非零表）占 $\le2^{48}$ 字节。峰值存储负载为

$$
M_{\mathrm{raw}}\approx34D+M_{\mathrm{ctr}}(g_0)+M_{\mathrm{rank/recover}},
$$

在主算例 $D\approx2^{60.64}$ 时约为 **$2^{65.72}$ 字节**（$\mu_{\mathrm{SK}}=1$ 时约为 $2^{64.72}$ 字节），彻底消除了无预先猜测基线中 $O(DB)$ 级别的明文对存储瓶颈。

在候选枚举与主密钥反推无遗漏的条件下，成功概率由真实 68 比特子密钥候选进入保留集合的事件决定：

$$
P_{S,\mathrm{SK}}=\Pr\{\operatorname{rank}(\operatorname{Proj}(K))\le R_h\}.
$$

采用 Selçuk 候选排名的正态近似 [@Selcuk2008SuccessProbability]，在 $\mu_{\mathrm{SK}}=4$、$S_N\approx2^{10.73}$ 与 $h=24$（$\rho=2^{-24}$）下，成功概率约为 **$96.93\%$**（取 $h=20$ 时约为 $97.02\%$，对应的泊松信号至少出现 1 次的概率为 $98.17\%$）。

上述推导表明，基于第 3 章聚类概率 $P_{B,\mathrm{SK}}\approx2^{-53.27}$ 构造单密钥 13 轮 $(1+10+2)$ 矩形攻击并结合明文侧 20 比特预先猜测，在统一信号期望 $\mu_{\mathrm{SK}}=4$ 下仅需数据量 $D\approx2^{60.64}$、峰值存储约 $2^{65.72}$ 字节、累计四元组输出量 $2^{107.27}$ 与主密钥验证量 $2^{104}$，即可以约 $96.93\%$ 的估计成功率完成 13 轮全密钥恢复。相比无预先猜测枚举避免了 $O(DB)$ 级明文对存储瓶颈，离线各阶段开销均显著低于 $2^{128}$ 穷举基准。

## 4.2 相关密钥环境下的矩形攻击

相关密钥构造在 18 轮核心两端各扩展两轮，总轮数为 22。前扩展为第 0、1 轮，核心为第 2–19 轮，后扩展为第 20、21 轮。核心边界为

$$
\alpha=\mathtt{0000000002000000},\qquad
\delta=\mathtt{0020000000000002}.
$$

攻击者使用四个具有固定异或关系的加密预言机：

$$
K^{(a)}=K,\quad K^{(b)}=K\oplus\Delta K,\quad
K^{(c)}=K\oplus\nabla K,\quad K^{(d)}=K\oplus\Delta K\oplus\nabla K.
$$

这里 $\Delta K,\nabla K$ 表示完整攻击的主密钥差分。原 18 轮路径记录中的密钥状态差分则对应核心入口，另记为

$$
\Delta\kappa=\mathtt{00000020000002000000200000020000},\qquad
\nabla\kappa=\mathtt{00C0004000000C004000800000020006}.
$$

原数据轮 $i$ 对应完整攻击轮 $i+2$，密钥状态索引同步平移。令 $\Phi_2(K)$ 为两轮密钥更新后的状态，则所用四个密钥须满足

$$
\begin{aligned}
\Phi_2(K^{(a)})\oplus\Phi_2(K^{(b)})
&=\Phi_2(K^{(c)})\oplus\Phi_2(K^{(d)})=\Delta\kappa,\\
\Phi_2(K^{(a)})\oplus\Phi_2(K^{(c)})
&=\Phi_2(K^{(b)})\oplus\Phi_2(K^{(d)})=\nabla\kappa.
\end{aligned}
$$

Splight 的非线性密钥编排使该条件不能简化为 $\Delta K=\Delta\kappa$、$\nabla K=\nabla\kappa$，全部轮密钥均须由四个真实主密钥按完整攻击轮号生成。

**两端扩展与联合子密钥候选。** 两端的明/密文端截断差分为

$$
\begin{aligned}
\Delta Xl_0&=\mathtt{00*000*0},&\Delta Xr_0&=\mathtt{*0***0**},\\
\nabla Xl_{22}&=\mathtt{***0****},&\nabla Xr_{22}&=\mathtt{**0002*0}.
\end{aligned}
$$

记对应的固定位置约束满足、星号任意的空间为 $\mathcal V_b,\mathcal V_f$，则 $r_b=32,r_f=40$。其中密文侧右分支位置 5 的固定非零差分 $\mathtt{2}$ 直接来源于第 20 轮输入差分 $\delta_R=\mathtt{00000002}$ 经循环左移两个半字节后的无活跃传播。扩展传播使用的轮密钥差分条件为

$$
\begin{aligned}
\Delta RK_0&=\mathtt{00020000},&\Delta RK_1&=\mathtt{00000020},\\
\nabla RK_{20}&=\mathtt{00020000},&
\nabla RK_{21}&=(0,0,\eta_2,0,0,0,0,0),
\end{aligned}
$$

其中上方向条件分别施加于 $(a,b),(c,d)$，下方向条件分别施加于 $(a,c),(b,d)$，且 $\eta_2\in\{\mathtt{0,6,A,E}\}$ 由第 21 轮密钥编排中位置 3 的活跃 S 盒输出差分与 $\nabla k_1^{(21)}[2]=\mathtt{8}$ 异或产生，两条下边的具体 $\eta_2$ 不要求相同。对给定的 $\Delta K,\nabla K$，令 $\Omega_K$ 为同时满足四密钥矩形关系、核心两方向密钥编排路径及上述扩展轮密钥条件的基准主密钥集合，以下构造条件于 $K\in\Omega_K$。

每个密钥实例用于检查的轮密钥位置为

$$
\begin{aligned}
I_0&=\{0,2,3,4,6,7\},&I_1&=\{2,6\},\\
I_{20}&=\{0,2,3\},&I_{21}&=\{0,1,2,3,4,6,7\}.
\end{aligned}
$$

单密钥实例共 18 个半字节，即 72 比特。四元组显式表示共有 288 比特位置，其中前侧 128 比特、后侧 160 比特。令 $\operatorname{Proj}(K)$ 提取四个密钥实例这些位置上的实际轮密钥值，定义有效子密钥候选空间

$$
\mathcal G=\{\operatorname{Proj}(K):K\in\Omega_K\},\qquad
N_G=\lvert\mathcal G\rvert\le\lvert\Omega_K\rvert\le2^{128}.
$$

密钥猜测在不同的有效子密钥候选及其部分候选上进行，对应同一子密钥候选的不同主密钥共用一个计数器。

由 Splight 密钥编排的模 4 轨道不变量 $(i+b+j)\bmod 4$ 可知，主密钥状态与全部轮密钥位置可分解为四个互不交叉的独立轨道 $\mathcal F_0,\mathcal F_1,\mathcal F_2,\mathcal F_3$。本实例的 $\Delta\kappa,\nabla\kappa$ 全部集中于单一受约束核心轨道 $\mathcal F_0$，其余三个轨道在全 22 轮中密钥差分恒为零（合计贡献 $2^{96}$ 个自由状态）。对核心轨道 $\mathcal F_0$ 的 32 比特状态空间执行全 22 轮全空间枚举，共得 32 组有效主密钥差分对，每组均满足 $\lvert\Omega_K\vert_{\mathcal F_0}\rvert=N_G(\mathcal F_0)=2^{14}$，即有效密钥域规模为 $\lvert\Omega_{K,22}\rvert=2^{110}$（弱密钥类密度 $\rho_{K,22}=2^{-18}$，32 组差分对的并集覆盖 $2^{115}$ 个基准主密钥），核心轨道上的子密钥候选映射单射。对三个自由零差分轨道 $\mathcal F_1,\mathcal F_2,\mathcal F_3$ 的子密钥候选数与主密钥集合规模由全空间枚举确定：三者的子密钥候选乘子达到满射 $2^{20}\cdot2^8\cdot2^{16}=2^{44}$，密文侧子密钥候选乘子达到 $2^{12}\cdot2^8\cdot2^8=2^{28}$。其中以

$$
\begin{aligned}
\Delta K&=\mathtt{00002000000000000080002000000200},\\
\nabla K&=\mathtt{40008000000A00020040001000000C00}
\end{aligned}
$$

为代表的 8 组最优差分对给出最小的核心轨道密文侧子密钥候选数 $N_{\Gamma_f}(\mathcal F_0)=768=3\cdot2^8$，由此得到有效子密钥候选数与密文侧子密钥候选数：

$$
\lvert\Omega_{K,22}\rvert=2^{110},\qquad
N_G=2^{58},\qquad
N_{\Gamma_f}=3\cdot2^{36}\approx2^{37.58}.
$$

同时，自由轨道 $\mathcal F_3$ 的非均匀性使每个有效子密钥候选对应的主密钥集合规模 $\lvert\mathcal K(g)\rvert$ 在 $\mathcal G$ 上并非相等，但紧密收敛于 $[2^{51.95},2^{52.05}]$（均值 $2^{52}$）。此外，对全部 32 组有效主密钥差分对的全空间枚举亦证实，核心中间有效半字节 $\theta=RK_{10}^{(a)}[5]$ 在每一组 $\Omega_{K,22}$ 上均均匀分布于同一组 8 个高概率取值，因而第 3 章的域内连接概率 $r_{\mathrm{RK}}^{\Omega_K}=3347/16384\approx2^{-2.29}$ 与域内条件数据概率 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}=3347/2^{56}\approx2^{-44.29}$ 在 22 轮坐标下保持完全一致。该扩展结构如图 5 所示。

> 插图文件：[ch04_rk_22r_2_18_2.pdf](../figures/ch04_rk_22r_2_18_2.pdf)（2026-12-25 已重编为统一轮号下标版、中文黑盒标注及 $\Delta/\nabla RK_i$ 列头，基于 COPT `local` 数据，来源及校验见[插图清单](../figures/README.md)）
>
> **图 5** Splight 相关密钥 22 轮（$2+18+2$）矩形密钥恢复扩展图。明/密文端未知差分比特数 $r_b=32,r_f=40$，单密钥实例所需轮密钥位置为 $I_0=\{0,2,3,4,6,7\}$、$I_1=\{2,6\}$、$I_{20}=\{0,2,3\}$ 与 $I_{21}=\{0,1,2,3,4,6,7\}$，前两轮轮密钥列表示上差分 $\Delta RK_i$，后两轮表示下差分 $\nabla RK_i$（第 21 轮位置 2 处 $\eta_2\in\{\mathtt{0,6,A,E}\}$），星号 `*` 表示允许为零的未知差分，图中 $\lll 2$ 等价于 $\operatorname{SHI}^2$
>
> **Figure 5** Key-recovery extension for the related-key 22-round ($2+18+2$) rectangle attack on Splight ($r_b=32$, $r_f=40$, where the round-key column shows $\Delta RK_i$ for rounds 0–1 and $\nabla RK_i$ for rounds 20–21, `*` denotes an unknown difference that may be zero, and $\lll 2$ is equivalent to $\operatorname{SHI}^2$)

**明文结构与无预先猜测直接构造四元组（基线方案）。** 固定明文端截断差分的 32 个零差分位置，遍历另外八个半字节的全部 $2^{32}$ 个取值，构成一个明文结构。选四个预言机共用的 $y$ 个不同结构（记记录 $u$ 所属明文结构编号为 $S(u)\in\{0,\ldots,y-1\}$），每个预言机查询 $D=y2^{32}$ 条记录，总数据量为 $4D$。在相同结构内分别构造 $(a,b)$、$(c,d)$ 的跨密钥明文对，两组各有

$$
\lvert\mathcal S_{ab}\rvert=\lvert\mathcal S_{cd}\rvert=y2^{64}=D2^{32}.
$$

数据按密钥标签区分，同一明文值在不同密钥下的记录仍是不同记录。两组各取一个明文对构成有序四元组，允许两个明文对来自不同结构，每个组合仅生成一次。

令 $\pi_f(C)$ 提取内部密文 $Xl_{22}[3],Xr_{22}[2],Xr_{22}[3],Xr_{22}[4],Xr_{22}[5],Xr_{22}[7]$，共 24 比特，其交叉目标差分为 $t_f=\mathtt{000020}$。对 $(a,b)$ 建立 48 比特哈希表索引 $(\pi_f(C^{(a)}),\pi_f(C^{(b)}))$，对 $(c,d)$ 以 $(\pi_f(C^{(c)})\oplus t_f,\pi_f(C^{(d)})\oplus t_f)$ 查表匹配得到 $\mathcal Q_0$。记 $Q_0=\lvert\mathcal Q_0\rvert$。在两项交叉掩码条件联合通过率近似 $2^{-48}$ 的均匀碰撞模型下，

$$
\mathbb E Q_0\approx(D2^{32})^22^{-48}=D^22^{16}.
$$

对满足密钥条件的任意 $P^{(a)}$，配对明文唯一为

$$
P^{(b)}=(E_b^{(b)})^{-1}(E_b^{(a)}(P^{(a)})\oplus\alpha).
$$

根据第 1、0 轮的上方向轮密钥差分，逆向传播所得明文差分属于 $\mathcal V_b$，因而该配对明文位于同一明文结构中。$(c,d)$ 同理，所以每组候选中恰有 $D$ 个明文对满足 $\alpha$，两组共有 $D^2$ 个满足入口差分的配对组合。

**逐轮检查。** 无预先猜测基线方案先输出 $\mathcal Q_0$，再按第 21、20、0、1 轮顺序逐步扩展并检查有效部分子密钥候选。局部记 $H(x)=\mathcal L(S(x))$，各坐标依赖遵循 4.1 节的线性层。以下索引均按模 8 处理，同一方程分别用于相应边的两个密钥实例，并使用该实例对应的轮密钥值。

第 21 轮由已知的 $Xl_{21}=Xr_{22}$ 出发，对 $i\in I_{21}$ 计算

$$
Xr_{21}[i]=Xl_{22}[i-2]\oplus S(H(Xr_{22})[i]\oplus RK_{21}[i]),
$$

检查两条下边的 $\nabla Xr_{21}[2]=\mathtt{2}$，其他已计算位置差分为零。省略位置 5 满足 $H(Xr_{22})[5]=S(Xr_{22}[4])$，密文端截断差分和轮密钥差分均在相应位置为零，且 $\nabla Xl_{22}[3]=0$，故该位置差分自动为零，得到完整的 $\nabla Xr_{21}=\mathtt{00200000}$。

第 20 轮对 $i\in I_{20}=\{0,2,3\}$ 计算

$$
Xr_{20}[i]=Xl_{21}[i-2]\oplus S(H(Xr_{21})[i]\oplus RK_{20}[i]),
$$

并检查其差分为零。所需 $Xr_{21}$ 实际位置仅为 $\{0,1,2,3\}$，均已由第 21 轮计算。上一轮差分 $\nabla Xr_{21}=\mathtt{00200000}$ 与 $\nabla RK_{20}=\mathtt{00020000}$ 使外层 S 盒的非零差分仅可能位于 $I_{20}$，因此其余位置的外层输出差分自动为零。结合密文端截断差分中的 $\nabla Xl_{21}[2,3,4,5,7]=\mathtt{00020}$，自动保证 $\nabla Xr_{20}[7]=\mathtt{2}$ 且位置 $\{1,4,5,6\}$ 差分为零，从而满足完整 $\delta$（无需猜测 $RK_{20}[7]$）。

明文侧对 $i\in I_0$ 计算 $Xl_1[i-2]=S(H(Xl_0)[i]\oplus RK_0[i])\oplus Xr_0[i]$，检查两条上边的 $\Delta Xl_1=\mathtt{02000000}$。输入掩码与 $\Delta RK_0$ 保证未计算的外层 S 盒位置 1、5 的输出差分为零，其对应的 $Xl_1[7],Xl_1[3]$ 差分也为零。再对 $i\in I_1=\{2,6\}$ 计算

$$
Xl_2[i-2]=S(H(Xl_1)[i]\oplus RK_1[i])\oplus Xl_0[i],
$$

检查所得两个位置差分为零。$H(Xl_1)[2]$ 只需 $Xl_1[1],Xl_1[2]$，$H(Xl_1)[6]$ 只需 $Xl_1[5],Xl_1[6]$，均由前轮获得。由 $\Delta Xl_1$ 和 $\Delta RK_1$，其余位置的外层输出差分自动为零，再结合 $Xr_2=Xl_1$，两条上边均达到 $\alpha$。

每层按位置升序检查两条对应边，任一条件失败即停止当前四元组与候选前缀的后续计算，该前缀仍参与其他四元组的检查。上述位置充分性依赖 $\Omega_K$ 中的轮密钥差分条件，过滤率则由实际联合检查结果确定。

**联合计数与主密钥恢复。** 令 $A(q,g)$ 表示四轮全部边界检查通过，对 $g\in\mathcal G$ 定义

$$
\operatorname{Count}(g)=\sum_{q\in\mathcal Q_0}\mathbf1[A(q,g)].
$$

同一 $(q,g)$ 仅计一次。给定 $h\ge0$ 且 $N_G>0$，保留 $N_{\mathrm{keep}}=\max\{1,\lceil N_G2^{-h}\rceil\}$ 个候选，记保留集合为 $\mathcal G_{\mathrm{keep}}$。排名包含所有零计数候选，并按预先固定的候选字典序（同计数排序规则）处理计分相同的情形。默认 $h=20$ 表示保留约前 $2^{-20}$ 比例，当候选总体较小时，采用实际比例 $\rho=N_{\mathrm{keep}}/N_G$。

对每个保留候选反推其主密钥集合

$$
\mathcal K(g)=\{K\in\Omega_K:\operatorname{Proj}(K)=g\},
$$

并以未参与计数的记录检验完整 22 轮加密。不同候选的主密钥集合互不相交，但其大小不必相等。若真实密钥属于 $\Omega_K$、候选与主密钥枚举无遗漏且验证排除了其他密钥，恢复成功等价于真实子密钥候选进入 $\mathcal G_{\mathrm{keep}}$。

**基础复杂度与成功概率。** 在条件 $K\in\Omega_{K,22}$（$\lvert\Omega_{K,22}\rvert=2^{110},\,\rho_{K,22}=2^{-18}$）下，采用第 3 章确定的域内条件数据主概率 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}=3347/2^{56}\approx2^{-44.29}$，相应的矩形信号模型给出

$$
P_R=2^{-64}P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx2^{-108.29},\qquad
P_{\mathrm{rand}}=2^{-128},\qquad
S_N=P_R/P_{\mathrm{rand}}\approx2^{19.71}\ (\approx856\,832).
$$

$P_R$ 的样本空间是两组满足 $\alpha$ 的明文对组合，因此 $\mu_{\mathrm{RK}}\approx D^2P_R\approx D^22^{-108.29}$。令 $s=\sqrt{\mu_{\mathrm{RK}}}$，得到

$$
D\approx s\,2^{54.15},\qquad y\approx s\,2^{22.15},\qquad D_{\mathrm{total}}=4D\approx s\,2^{56.15}.
$$

取统一主算例信号期望 $\mu_{\mathrm{RK}}=4$（$s=2$），单个预言机数据量为 $D\approx2^{55.15}$（约 $2^{23.15}$ 个明文结构），总查询量为 **$4D\approx2^{57.15}$**（若取 $\mu_{\mathrm{RK}}=1$ 则为 $D\approx2^{54.15}$、$4D\approx2^{56.15}$。若对照搜索联合保守口径 $2^{-52.29}$，$\mu_{\mathrm{RK}}=4$ 对应 $D\approx2^{59.15}$、$4D\approx2^{61.15}$）。在主算例下，两组候选明文对各有 $D2^{32}\approx2^{87.15}$ 个，48 比特无预先猜测哈希表碰撞的输出期望为 $\mathbb E Q_0=D^22^{16}\approx2^{126.29}$ 个。

采用 Selçuk 候选排名的正态近似，在候选计数同质且错误候选分布满足相应统计假设时，

$$
P_{S,\mathrm{RK}}\approx
\Phi\!\left(\frac{\sqrt{\mu_{\mathrm{RK}} S_N}-\Phi^{-1}(1-\rho)}{\sqrt{S_N+1}}\right),
$$

其中 $\Phi$ 为标准正态分布函数。代入 $\mu_{\mathrm{RK}}=4,h=20$ 并取 $\rho=2^{-20}$（$\Phi^{-1}(1-2^{-20})\approx4.7630$），得 **$P_{S,\mathrm{RK}}\approx97.70\%$**（对应的泊松计数模型在阈值 $\tau=2$ 下保留率约为 $90.84\%$，保留候选数 $N_{\mathrm{keep}}=2^{38}$，按均值 $2^{52}$ 计入主密钥验证期望约为 $2^{90}\ll\lvert\Omega_{K,22}\rvert=2^{110}$）。该值是条件于 $K\in\Omega_{K,22}$ 的弱密钥类内成功概率。在完整 128 比特密钥空间下，随机基准主密钥落入选定 $\Omega_{K,22}$ 的概率为 $\rho_{K,22}=2^{-18}$。

以一次 22 轮加密为统一时间单位，记五阶段成本为 $T_i^{\mathrm{base}}$。数据查询和预先猜测分别为 $T_0^{\mathrm{base}}=4D$、$T_1^{\mathrm{base}}=0$。明文对生成及哈希表碰撞匹配为

$$
T_2^{\mathrm{base}}=C_{\mathrm{build}}(2D2^{32})+C_{\mathrm{join}}+c_{\mathrm{emit}}Q_0.
$$

$C_{\mathrm{build}}$ 包括两组明文对及 48 比特哈希表索引的建立，$C_{\mathrm{join}}$ 为哈希表碰撞查找成本，$c_{\mathrm{emit}}$ 为单个四元组的输出成本。令 $N_t(q)$ 为第 $t$ 层实际检查的不同有效部分子密钥候选数，$c_t(q)$ 为相应平均检查成本，则

$$
\begin{aligned}
T_3^{\mathrm{base}}={}&C_{\mathrm{gen}}+C_{\mathrm{init}}
+\sum_{q\in\mathcal Q_0}\sum_{t\in\{21,20,0,1\}}N_t(q)c_t(q)
+C_{\mathrm{count}}+C_{\mathrm{rank}},\\
T_4^{\mathrm{base}}={}&\sum_{g\in\mathcal G_{\mathrm{keep}}}
\left(C_{\mathrm{preimage}}(g)+\lvert\mathcal K(g)\rvert c_{\mathrm{verify}}\right),\\
T_{\mathrm{total}}^{\mathrm{base}}={}&\sum_{i=0}^{4}T_i^{\mathrm{base}}.
\end{aligned}
$$

其中 $C_{\mathrm{gen}},C_{\mathrm{init}},C_{\mathrm{count}},C_{\mathrm{rank}}$ 分别计入候选生成、计数初始化、更新和排名，$C_{\mathrm{preimage}}$ 为全部主密钥反推成本，$c_{\mathrm{verify}}$ 为完整验证的平均成本。四个密钥实例在第 21、20、0、1 轮的局部检查分别需要 60、28、56、24 次状态侧 S 盒，此外还需异或、比较、访存和密钥生成。共享计算及提前失败决定实际平均成本。最终恢复费用由保留候选对应的主密钥集合规模及其生成开销共同确定。

存储按运行期间的峰值计算：

$$
M_{\mathrm{base}}=\max_\tau\{M_0(\tau)+M_1(\tau)+M_2(\tau)+M_{\mathrm{work}}(\tau)\}.
$$

其中 $M_0$ 为原始数据，主算例（$\mu_{\mathrm{RK}}=4,\,4D\approx2^{57.15}$）保存全部记录需 $16\cdot4D\approx2^{61.15}$ 字节。$M_2$ 为明文对与哈希表索引，仅两组记录的两个 64 比特索引即需 $2^{92.15}$ 字节，另加管理开销。若显式保存全部有效子密钥候选，计数表的存储开销为

$$
M_1=\left\lceil\frac{N_G(288+\lceil\log_2(Q_0+1)\rceil)}8\right\rceil\ \text{字节}.
$$

$M_{\mathrm{work}}$ 包含部分候选、候选生成、排序和主密钥反推工作空间。四元组可逐一在线筛选而无需驻留完整四元组表，但时间仍包含 $c_{\mathrm{emit}}Q_0$。基线方案中初步四元组输出期望达 $2^{126.29}$ 且明文对表存储高达 $2^{92.15}$ 字节，因而有必要借助密文侧预先猜测与部分解密重构四元组生成阶段。

**密文侧预先猜测、部分解密与单记录两步哈希匹配。** 为同时消除基线方案中 $D2^{32}$ 级显式明文对构建与 $2^{126.29}$ 级粗筛四元组输出，将第 21、20 轮的密文侧子密钥猜测移至四元组构造之前，并对单条密文执行两轮局部部分解密，基于 64 比特部分解密边界状态执行单记录哈希表碰撞与明文结构编号匹配。该方案保留同一数据集、$\Omega_K$ 和有效子密钥候选空间 $\mathcal G$。

令 $\pi_{\mathrm{key},f}$ 提取四个密钥实例的密文侧子密钥分量，定义

$$
\Gamma_f=\{\pi_{\mathrm{key},f}(g):g\in\mathcal G\},\qquad
N_{\Gamma_f}=\lvert\Gamma_f\rvert,\qquad
\mathcal G(\gamma)=\{g\in\mathcal G:\pi_{\mathrm{key},f}(g)=\gamma\}.
$$

各 $\mathcal G(\gamma)$ 构成 $\mathcal G$ 的不相交划分，且 $N_{\Gamma_f}\le N_G$。单密钥实例密文侧有 40 比特位置，四元组显式表示为 160 比特位置。

固定 $\gamma\in\Gamma_f$ 后，对密钥实例 $u$ 的一条密文，依次利用前述第 21、20 轮逆推方程计算 $R_{21}^{(u)}=Xr_{21}^{(u)}$ 在 $I_{21}$ 的分量和 $R_{20}^{(u)}=Xr_{20}^{(u)}$ 在 $I_{20}$ 的分量，定义 64 比特部分解密边界状态：

$$
\sigma_u(C;\gamma)=\pi_f(C)\parallel R_{21}^{(u)}[I_{21}]\parallel R_{20}^{(u)}[I_{20}],
\qquad \lvert\sigma_u\rvert=24+28+12=64.
$$

令 $\beta=t_f\parallel\delta_L[I_{21}]\parallel0^{12}$，其中 $t_f=\mathtt{000020}$、$\delta_L=\mathtt{00200000}$，$\beta$ 为边界状态编码的目标差分。由遗漏位置的零差分与固定差分推导，对每条下方向边 $(u,v)$，有

$$
\sigma_u(C^{(u)};\gamma)\oplus\sigma_v(C^{(v)};\gamma)=\beta
\quad\Longleftrightarrow\quad
X_{20}^{(u)}\oplus X_{20}^{(v)}=\delta.
$$

必要性来自 $\delta$ 的两轮正向传播，充分性来自边界状态编码中的密文端截断差分及第 21、20 轮已计算分量共同确定全部核心出口差分。

该 64 比特边界状态 $\sigma_u(\cdot;\gamma)$ 在固定 $\gamma$ 下仍是密文空间上的双射。首先从 $\pi_f(C)$ 读出 $Xl_{22}[3]$ 及 $Xr_{22}[2,3,4,5,7]$。再由 $R_{21}[0,1,2,3]$ 计算第 20 轮外层 S 盒输出 $Z_{20}[0,2,3]$，结合 $R_{20}[I_{20}]$ 反解 $Xl_{21}[6,0,1]=Xr_{22}[6,0,1]$，补齐完整右分支 $Xr_{22}$。最后由 $Xr_{22}$ 计算 $Z_{21}[I_{21}]$，结合 $R_{21}[I_{21}]$ 反解除位置 3 外的所有左分支分量。因此任意编码值唯一确定一条密文。

注意到四元组 $(a,b,c,d)$ 通过密文侧全部检查且满足明文侧结构约束的充要条件为：$(a,b)$ 属于同一明文结构（$S(a)=S(b)$）、$(c,d)$ 属于同一明文结构（$S(c)=S(d)$），且两条下边分别满足 $\sigma_a(C^{(a)};\gamma)=\sigma_c(C^{(c)};\gamma)\oplus\beta$ 与 $\sigma_b(C^{(b)};\gamma)=\sigma_d(C^{(d)};\gamma)\oplus\beta$。由此可彻底跳过明文结构内的 $D2^{32}$ 显式明文对枚举，对每个固定 $\gamma\in\Gamma_f$ 采用**密文侧单记录两步哈希匹配**直接构造候选四元组集合 $\mathcal Q_f(\gamma)$：

1. **下边 $(a,c)$ 单记录 64 比特哈希碰撞。** 为 $\mathcal D_a$ 的 $D$ 条记录计算 $\sigma_a(C^{(a)};\gamma)$ 并按 64 比特状态值建立哈希表 $H_a$。随后为 $\mathcal D_c$ 的每条记录计算 $\sigma_c(C^{(c)};\gamma)\oplus\beta$ 并查表 $H_a$，输出全部满足下边核心出口差分 $\delta$ 的密文对列表 $L_{ac}=\{(a,c):\sigma_a=\sigma_c\oplus\beta\}$，并按其所属明文结构编号对 $(S(a),S(c))$ 建表。
2. **下边 $(b,d)$ 单记录哈希碰撞与结构编号匹配。** 释放 $H_a$，同理为 $\mathcal D_b$ 的 $D$ 条记录按 $\sigma_b(C^{(b)};\gamma)$ 建立哈希表 $H_b$，用 $\mathcal D_d$ 的 $D$ 条记录查询 $\sigma_d(C^{(d)};\gamma)\oplus\beta$ 得到下边密文对 $(b,d)$。对每个匹配的 $(b,d)$，立即以结构编号对 $(S(b),S(d))$ 查询 $L_{ac}$ 哈希表，逐一在线输出同时满足 $(S(a),S(c))=(S(b),S(d))$ 的候选四元组 $(a,b,c,d)\in\mathcal Q_f(\gamma)$。
3. **明文侧局部筛选与分批局部计数。** 对在线输出的每个四元组，仅枚举 $\mathcal G(\gamma)$ 中的明文侧补全并检查第 0、1 轮，全部通过后更新当前 $\gamma$ 对应的局部计数器。处理完当前 $\gamma$ 后，仅保留排名所需的高分候选并释放全部临时哈希表与局部计数表，再进入下一个 $\gamma$。

上述密文侧单记录两步哈希匹配在集合论上与基线方案（及显式明文对 128 比特匹配）等价。固定 $g\in\mathcal G$ 所属的 $\gamma$ 唯一，边界状态双射等价性与结构编号相等条件保证接受的 $(q,g)$ 逐元素完全相同，故

$$
\operatorname{Count}_{\mathrm{opt}}(g)=\operatorname{Count}_{\mathrm{base}}(g).
$$

在数据、有效候选空间及同计数排序规则相同时，排名保留集合和最终主密钥恢复结果完全一致。这一等价性不依赖均匀碰撞近似，并已通过小规模真实 22 轮数值等价校验。

由于单条边界状态编码是 64 比特双射，在均匀密文假设下，下边匹配列表的期望规模分别为 $\mathbb E\lvert L_{ac}\rvert=\mathbb E\lvert L_{bd}\rvert=D^22^{-64}\approx s^22^{44.29}$。由于不同明文结构编号对 $(S_1,S_2)$ 共有 $y^2=(D2^{-32})^2=D^22^{-64}$ 个，哈希表 $L_{ac}$ 的平均每桶负载恰为 $\mathbb E\lvert L_{ac}\rvert/y^2\approx1$，与 $L_{bd}$ 按结构编号匹配后，单个 $\gamma$ 输出的四元组期望为

$$
\mathbb E Q_f(\gamma)\approx\frac{(D^22^{-64})^2}{y^2}=D^22^{-64}\approx s^22^{44.29}.
$$

主算例 $\mu_{\mathrm{RK}}=4$（$s=2$）中，每个 $\gamma$ 产生 $\mathbb E\lvert L_{ac}\rvert=\mathbb E\lvert L_{bd}\rvert\approx2^{46.29}$ 个下边匹配及约 $2^{46.29}$ 个候选四元组，全部密文侧候选的总四元组输出期望为 $N_{\Gamma_f}2^{46.29}\approx2^{83.88}$。同一个数据四元组可属于不同 $\gamma$，分别服务于不相交子集 $\mathcal G(\gamma)$ 的计数。

令 $c_\sigma$ 为单条记录的密文侧部分解密边界状态计算成本（仅需 22 次状态侧 S 盒），$c_{\mathrm{hash}}$ 为单条记录的 64 比特哈希表插入或查找成本，$c_{\mathrm{struct}}$ 为结构编号哈希匹配成本，$C_{\mathrm{gen},f},C_{\mathrm{gen},b}$ 分别为密文侧候选及其明文侧补全生成成本，优化后的时间表达为

$$
\begin{aligned}
T_0^{\mathrm{opt}}={}&4D,\\
T_1^{\mathrm{opt}}={}&C_{\mathrm{gen},f}+4DN_{\Gamma_f}c_\sigma,\\
T_2^{\mathrm{opt}}={}&\sum_{\gamma\in\Gamma_f}
\left[C_{\mathrm{hash}}^{64}(4D)+C_{\mathrm{struct}}(\lvert L_{ac}\rvert+\lvert L_{bd}\rvert)+c_{\mathrm{emit}}Q_f(\gamma)\right],\\
T_3^{\mathrm{opt}}={}&C_{\mathrm{gen},b}+C_{\mathrm{init}}
+\sum_{\gamma\in\Gamma_f}\sum_{q\in\mathcal Q_f(\gamma)}\sum_{t\in\{0,1\}}N_t(q\mid\gamma)c_t(q\mid\gamma)
+C_{\mathrm{count}}+C_{\mathrm{rank}},\\
T_4^{\mathrm{opt}}={}&T_4^{\mathrm{base}},\qquad
T_{\mathrm{total}}^{\mathrm{opt}}=\sum_{i=0}^{4}T_i^{\mathrm{opt}}.
\end{aligned}
$$

原始预言机查询只执行一次。$N_t(q\mid\gamma)$ 为相应明文侧有效部分子密钥候选数，密文侧检查已包含在部分解密边界状态碰撞中，不再重复计入复杂度。若对每个输出四元组遍历其全部明文侧补全，以 $c_b$ 表示一次明文侧局部检查成本、$C_{\mathrm{aux}}$ 汇总候选生成、初始化、计数及排名开销，则可比较的主导项上界为

$$
\mathbb E T_{\mathrm{total}}^{\mathrm{opt}}\lesssim
4D+C_{\mathrm{aux}}+
N_{\Gamma_f}\bigl(4Dc_\sigma+4Dc_{\mathrm{hash}}+2D^22^{-64}c_{\mathrm{struct}}+D^22^{-64}c_{\mathrm{emit}}\bigr)
+D^22^{-64}N_Gc_b+T_4^{\mathrm{opt}},
$$

其中 $\lesssim$ 表示略去索引实现常数的期望主导项比较。代入前述最优主密钥差分对的轨道子密钥候选计数（$N_G=2^{58},N_{\Gamma_f}=3\cdot2^{36}\approx2^{37.58}$）与主算例 $\mu_{\mathrm{RK}}=4$（$D\approx2^{55.15},\,4D\approx2^{57.15}$）：
* 密文侧部分解密边界状态计算与单记录 64 比特哈希匹配总量均为 $4DN_{\Gamma_f}\approx\mathbf{2^{94.73}}$（相较显式明文对建表 $N_{\Gamma_f}\cdot2D2^{32}\approx2^{125.73}$ 削减 31 比特）。
* 全部密文侧候选的结构编号匹配与四元组总输出量均为 $N_{\Gamma_f}\mathbb E Q_f(\gamma)\approx\mathbf{2^{83.88}}$。
* 明文侧局部检查总量为 $N_G\mathbb E Q_f(\gamma)\approx\mathbf{2^{104.29}}$（最多涉及 80 次状态侧 S 盒，绝大多数在第 0 轮首若干位置即提前终止）。
* 在 $h=20$（Selçuk 估计成功率 $\approx97.70\%$）下，主密钥反推后进入验证的密钥期望约为 **$\mathbf{2^{90}}$**。
* 作为保守对照，即便按第 3 章搜索联合权重口径 $2^{-52.29}$ 与 $\mu_{\mathrm{RK}}=4$ 计算，单记录匹配项亦仅 $2^{98.73}$、明文侧局部检查项仅 $2^{112.29}$，同样彻底低于 $2^{128}$。

逐个处理 $\gamma\in\Gamma_f$ 时，内存彻底免除了基线方案中的 $2^{92.15}$ 字节显式明文对表以及 $N_G=2^{58}$ 级全局计数表。原始 $4D$ 条明密文及结构编号（每条 20 字节）占 $20\cdot4D\approx2^{61.47}$ 字节。当前 $\gamma$ 的单侧记录哈希表 $H_a$ 或 $H_b$（$D$ 项、每项 16 字节）占 $16D\approx2^{59.15}$ 字节。下边匹配表 $L_{ac}$（$2^{46.29}$ 项、每项 24 字节）仅占 $2^{50.88}$ 字节。由于不同 $\mathcal G(\gamma)$ 互不相交，当前 $\gamma$ 的局部计数器仅需维护平均 $\lvert\mathcal G(\gamma)\rvert\approx N_G/N_{\Gamma_f}\approx2^{20.42}$ 项（不足 32 MB），处理完毕仅保留高分候选即释放。令 $M_\Gamma$ 表示密文侧候选工作空间，则峰值存储为

$$
M_{\mathrm{opt}}=\max_\tau\{M_0(\tau)+M_{\mathrm{hash}}^{64}(\tau)+M_{L_{ac}}(\tau)
+M_{\mathrm{ctr}}(\gamma)+M_\Gamma(\tau)+M_{\mathrm{work}}(\tau)\}\approx\mathbf{2^{62.0}}\ \text{字节}.
$$

对照双重穷举基准可见：在密度 $\rho_{K,22}=2^{-18}$ 的相关密钥弱密钥类 $\lvert\Omega_{K,22}\rvert=2^{110}$（32 组有效主密钥差分对的并集覆盖 $2^{115}$ 个基准主密钥）内，采用密文侧预先猜测部分解密与密文侧单记录两步哈希匹配后，22 轮矩形攻击的全部阶段——数据查询（$4D\approx2^{57.15}$）、部分解密与单记录哈希碰撞（$2^{94.73}$）、四元组输出（$2^{83.88}$）、明文侧局部筛选（$\le2^{104.29}$ 次局部检查）、主密钥验证（$2^{90}$）以及峰值存储（$\approx2^{62.0}$ 字节）——均**全面低于同弱密钥域穷举基准 $2^{110}$ 与 128 比特全空间穷举基准 $2^{128}$**，在纯选择明文模型下以约 $97.70\%$ 的估计成功率实现了对 22 轮 Splight 的有效密钥恢复。
