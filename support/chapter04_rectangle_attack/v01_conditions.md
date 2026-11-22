# V-01：第四章核心概率的轮号与适用条件核验

日期：2026-11-22。范围：核对本地材料和实现，登记局部代数关系、SK 全零中段的构造回放及 V-02 的 RK 联合密钥见证；未重跑完整概率实验。条件对照由子智能体独立核对，构造、求解与回放由主代理完成。本文不修改第三、四章正文、基线或已选概率，不引入 `other_docs` 扩充路线。

## 1. 已选输入与轮号映射

本轮采用 [参数登记 §1](assumptions_and_parameters.md#1-概率输入)：$P_{B,\mathrm{SK}}=28\,449\,034\,375/2^{88}\approx2^{-53.27}$，$P_{B,\mathrm{RK}}=1145/2^{66}\approx2^{-55.84}$。旧稿中的单路径组合及历史基线仅用于辨认条件，不作为重新选择概率的依据。

| 对象 | 原区分器编号 | 完整攻击编号 |
|---|---|---|
| 核心入口（数据／密钥状态） | $X_0,KS_0$ | $X_2,KS_2$ |
| SK 核心及三段 | $0..9$；$(3,4,3)$ | $2..11$；前段 $2..4$、中段 $5..8$、后段 $9..11$ |
| SK 中间边界 | $\Delta X_3,\nabla X_7$ | $\Delta X_5,\nabla X_9$ |
| RK 核心及三段 | $0..17$；$(8,2,8)$ | $2..19$；前段 $2..9$、中段 $10..11$、后段 $12..19$ |
| RK 中间边界／入口密钥 | $\Delta X_8,\nabla X_{10},KS_8$ | $\Delta X_{10},\nabla X_{12},KS_{10}$ |
| 两端扩展 | 原核心之外 | SK：$0,1,12,13$；RK：$0,1,20,21$ |

来源：[第三章 SK 参数](../../draft/chapters/03_boomerang_search.md:169)、[第三章 RK 参数](../../draft/chapters/03_boomerang_search.md:216)、[参数登记 §3](assumptions_and_parameters.md#3-轮号与结构参数)。以上是索引对应，不是实际密钥轨迹或概率的等价证明。

## 2. 实现约定与常数作用

记 $KS_i=(k_0^{(i)},k_1^{(i)},k_2^{(i)},k_3^{(i)})$ 为第 $i$ 轮更新前状态，$G$ 在位置 $[3],[7]$ 施加 S3 后左移一个半字节。实现给出
$$
KS_{i+1}=\bigl(G(k_0^{(i)})\oplus k_1^{(i)}\oplus\gamma_i,\ k_2^{(i)},\ k_3^{(i)},\ k_0^{(i)}\bigr),\qquad RK_i=k_0^{(i+1)},\qquad\gamma_i=0^{27}\parallel c_i,\quad c_i=i\bmod32.
$$
这里使用默认 `round_const_start=0`、`round_const_bits=5`，半字节从十六进制串左端以零编号。依据：[实现参数](<E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py:24>)、[常数编码](<E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py:158>)、[更新与取轮密钥](<E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py:192>)。

同一轮的两条执行使用相同 $\gamma_i$，故 $\Delta RK_i=G(k_0^{(i,a)})\oplus G(k_0^{(i,b)})\oplus\Delta k_1^{(i)}$；下差分同理。常数显式消去不代表非线性项与实际基准密钥无关。[第三章常数说明](../../draft/chapters/03_boomerang_search.md:64)

跨轮比较则把 $\gamma_i$ 改为 $\gamma_{i+2}$：若更新前基准状态相同，本次输出相差 $\gamma_i\oplus\gamma_{i+2}$，该差异还会进入后续非线性更新。因此同轮差分消去不能证明整段轨迹在平移后保持。原 RK 常数 $8,9$ 对应完整 $10,11$；来源局部实验的 $0,1$ 又是另一配置。[来源实验范围 §5.6](../../decisions/boomerang_probability_support.md#56-来源实验记录的解释范围)

数据轮仍为 $Xl_{i+1}=\operatorname{SHI}^2(F_{RK_i}(Xl_i)\oplus Xr_i)$、$Xr_{i+1}=Xl_i$，其中 $F_k=S\circ(\mathcal L\circ S\oplus k)$。条件相同的局部计数式不显含轮号；这允许在重新满足轮密钥和输入分布条件时保留表达形式。回放须用内部顺序 $Xl\parallel Xr$；`encrypt_block` 另交换末端分支。[轮函数](<E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py:145>)、[状态迭代及输出](<E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py:207>)

## 3. SK：全零中间轮密钥与 cluster 的依赖

原 $RK_3=RK_4=RK_5=RK_6=0$ 平移后的待满足条件为 $RK_5=RK_6=RK_7=RK_8=0$，边界为 $\Delta X_5=\mathtt{0200000000000000}$、$\nabla X_9=\mathtt{0000000000000002}$。这要求轮密钥值为零，不能用“SK 轮密钥差分为零”替代。[支撑 §4.1](../../decisions/boomerang_probability_support.md#41-边界和两个附加假设)

沿用模型还须在 $5\le i\le9$ 满足 $X_i^{(a)}\oplus X_i^{(b)}\oplus X_i^{(c)}\oplus X_i^{(d)}=0$，并对保留的轮／分组因子采用独立均匀的 16 比特基准输入重采样。复合函数内共享变量保持联合计数；因子间的重采样不能由真实连续四轮自动推出。[支撑 §§4.2–4.3](../../decisions/boomerang_probability_support.md#43-四个整数因子与共享变量求和)

在这些条件下，原四个计数因子依次对应完整第 $5,6,7,8$ 轮，$r_{\mathrm A}=45\,518\,455/2^{36}\approx2^{-10.56}$ 保持同一模型表达。它不是已证明的固定真实密钥四轮返回概率；已有抽样摘要也未证明所有成功输入零失配或消除跨轮相关性。[支撑 §4.4](../../decisions/boomerang_probability_support.md#44-数值和能够支持的解释)

cluster 记录给出两侧各在权重 $12,13,15,16$ 下有 $1,2,2,4$ 条路径，故各侧模型路径和为 $\hat p=\hat q=5/2^{13}\approx2^{-10.68}$。固定端点分别连接 $\alpha\to\Delta X_5$、$\nabla X_9\to\delta$；枚举完备性是来源报告的结论，本任务未重跑。[本地 cluster 来源记录](artifacts/sk/clustering_source.json)

选定组合为 $P_{B,\mathrm{SK}}=\hat p^2r_{\mathrm A}\hat q^2\approx2^{-53.27}$。固定端点相同不保证各路径在同一真实密钥域上具有 DDT 乘积概率，也不保证与全零中段兼容；四条外部边和中间事件的乘积依赖仍需声明。即使得到兼容密钥见证，也不等于证明全部 cluster 的联合概率分解。[条件 A-01、A-02、A-04](assumptions_and_parameters.md#2-条件清单)、[支撑 §6](../../decisions/boomerang_probability_support.md#6-与外部路径权重及第三章概率表述的衔接)

**SK-1 构造与回放：PASS。** 令 $KS_5=(a,b,c,d)$，由连续四次输出为零，反向得到
$$
a=G(0)\oplus\gamma_8,\qquad b=G(a)\oplus\gamma_5,\qquad
c=G(0)\oplus\gamma_6,\qquad d=G(0)\oplus\gamma_7.
$$
故 $KS_5=(\mathtt{00A000A8},\mathtt{0AA00A75},\mathtt{00A000A6},\mathtt{00A000A7})$ 唯一确定。每次更新的逆映射为 $(q,c,d,a)\mapsto(a,q\oplus G(a)\oplus\gamma_i,c,d)$，因此按完整第 $4,3,2,1,0$ 轮逆推，得到唯一主密钥 `0A000AB4AAA0A13CAA00A044AA00A744`。用原实现重新执行完整 14 轮，确有 $RK_5=RK_6=RK_7=RK_8=0$。[构造脚本](scripts/verify_v01_sk_zero_middle.py)、[全部轮密钥与检查结果](artifacts/sk/v01_20261122/zero_middle.json)

这证明该全零条件可实现，也证明在当前 128 比特主密钥编排中它仅对应一个主密钥，不能将其直接视为一般 SK 密钥条件。这里只证明全零中段的密钥可实现性，未检查该密钥下全部外部 cluster 的路径事件及其概率。若要将 $r_{\mathrm A}$ 推广至一般密钥，仍需另证密钥不变性或给出适当的密钥平均；不能把这个唯一密钥的存在当作该推广，也不能直接给已选 $P_B$ 乘上 $2^{-128}$ 作为攻击结论。

## 4. RK：两轮入口关系与条件概率

原两轮入口的 $\Delta KS_8=(\mathtt{00200000},\mathtt{02000000},0,0)$、$\nabla KS_8=(0,0,\mathtt{00002000},\mathtt{00020002})$ 平移为完整攻击的 $\Delta KS_{10},\nabla KS_{10}$。四个状态必须构成仿射四元组：两条上边同取 $\Delta KS_{10}$，两条下边同取 $\nabla KS_{10}$；不能仅检查基准状态的一条上边和一条下边。[支撑 §5.1](../../decisions/boomerang_probability_support.md#51-将密钥状态条件转换为轮密钥关系)

由 §2 更新式直接作差分代数展开，得到下表；[V-02](v02_key_domain.md) 已进一步在完整四密钥见证上回放这些关系。

| 更新前状态 | 上差分四分块 | 下差分四分块 |
|---|---|---|
| $KS_{10}$ | $(\mathtt{00200000},\mathtt{02000000},0,0)$ | $(0,0,\mathtt{00002000},\mathtt{00020002})$ |
| $KS_{11}$ | $(0,0,0,\mathtt{00200000})$ | $(0,\mathtt{00002000},\mathtt{00020002},0)$ |
| $KS_{12}$ | $(0,0,\mathtt{00200000},0)$ | $(\mathtt{00002000},\mathtt{00020002},0,0)$ |

两次更新的 $k_0[3],k_0[7]$ 上、下差分均为零；第一次 $G$ 将上差分 $\mathtt{00200000}$ 移成 $\mathtt{02000000}$，与 $\Delta k_1$ 抵消。故不依赖基准值即可推出
$$
\Delta RK_{10}=\Delta RK_{11}=\nabla RK_{10}=0,\qquad\nabla RK_{11}=\mathtt{00002000},\qquad\theta=RK_{10}^{(a)}[1].
$$
相应地，$RK_{10}$ 四组相同；$RK_{11}^{(b)}=RK_{11}^{(a)}$，$RK_{11}^{(c)}=RK_{11}^{(d)}=RK_{11}^{(a)}\oplus\mathtt{00002000}$。局部密钥差分因子为 1，只表示给定入口后的确定性传播，不是入口条件在全局密钥域出现的概率。

状态边界为 $\Delta X_{10}=\mathtt{2000000000000000}$、$\nabla X_{12}=\mathtt{0000000000000004}$。固定上述轮密钥后，均匀 64 比特中间输入经 Feistel 双射使 $Xl_{10}^{(a)},Xl_{11}^{(a)}$ 独立均匀；两分组支撑关系使第一轮连接恒成立。因而原两表公式可在完整第 $10,11$ 轮保持形式，$n_{10},n_{11}$ 只是原 $n_8,n_9$ 的重编号：[支撑 §§5.2–5.4](../../decisions/boomerang_probability_support.md#52-两轮返回条件为何只剩第-9-轮的非平凡连接)。
$$
r_{\mathrm{RK}}(\theta)=2^{-32}\sum_{u,v\in\mathbb F_2^4}n_{10}(u,v;\theta)n_{11}(u,v),\qquad
\bar r_{\mathrm{RK}}=\frac1{16}\sum_\theta r_{\mathrm{RK}}(\theta)=\frac{1145}{16384}\approx2^{-3.84}.
$$
第一式是给定轮密钥关系和均匀中间输入的精确局部概率；第二式另须 $\theta$ 均匀。若局部基准 $KS_{10}$ 在全部 128 比特状态上均匀，则 $k_1^{(10)}[1]$ 独立均匀，使 $RK_{10}^{(a)}[1]$ 均匀；固定入口差分定义其余三组不会限制这个基准取样空间。该论证不包含外部路径或扩展约束。[支撑 §5.5](../../decisions/boomerang_probability_support.md#55-固定半字节概率与密钥平均)、[实现更新](<E:/Codex_project/Splight_研究辅助/Splight算法绘图/Splight_implement_py/enc.py:194>)

若完整联合条件诱导 $\pi(\theta)$，应使用 $\sum_\theta\pi(\theta)r_{\mathrm{RK}}(\theta)$；局部常数平移保持均匀变量的计数，不能据此认定受约束主密钥的 $\pi(\theta)=1/16$。外部事件条件化后的中间数据分布也需核对。选定 $P_{B,\mathrm{RK}}=1145/2^{66}\approx2^{-55.84}$ 继续作为声明条件下的分析输入。[条件 A-03、A-04](assumptions_and_parameters.md#2-条件清单)

## 5. 全局接口与核验结论

核心入口 $KS_2$ 与中间入口 $KS_{10}$ 不同。第四章给定 $\Delta\kappa=\mathtt{00200000020000002000000000000002}$、$\nabla\kappa=\mathtt{002000A0000008002000000000020002}$，它们须施加于四个 $\Phi_2(K^{(s)})$；不能直接作为完整主密钥差分 $\Delta K,\nabla K$。V-02 的 `with_middle` 见证已证明：存在一组固定主密钥差分，使核心入口、§4 中间入口及两端扩展密钥条件在完整常数下同时成立。它未加入核心数据路径约束。[第四章核心入口](../../draft/chapters/04_rectangle_attack.md:204)、[V-02 见证](v02_key_domain.md)

原 $\Omega_K$ 仅登记核心入口及扩展轮条件：两条上边的 $\Delta RK_0=\mathtt{00000002}$、$\Delta RK_1=\mathtt{00200000}$，两条下边的 $\nabla RK_{20}=\mathtt{00080002}$、$\nabla RK_{21}=(0,0,\eta_2,0,0,0,\eta_6,0)$；$\eta_2\in\{8,9,A,B,D,F\}$、$\eta_6\in\{2,4,8,C\}$，两条下边可取不同值。不能把其定义视为已经蕴含 §4 中间条件或完整核心路径。[第四章密钥域](../../draft/chapters/04_rectangle_attack.md:235)

第三章还记录旧图原第 $8,9$ 轮上轮密钥活动分别在 $[1],[0]$，与理论零上差分不一致；平移成完整第 $10,11$ 轮后该差异仍存在。须追溯图和路径实例身份，不能以扩展检查通过消除这一缺口。[第三章差异记录](../../draft/chapters/03_boomerang_search.md:231)

| 核验标识 | 已核实内容 | 仍缺条件 |
|---|---|---|
| SK-1（§3） | 全零中段可实现且唯一确定主密钥；模型假设、cluster 路径和已对齐 | 该密钥下外部路径／cluster 的联合概率；一般密钥推广依据 |
| RK-1（§4） | 指定入口确定性推出两轮密钥差分，完整 22 轮见证回放 PASS | 局部关系之外的完整数据路径及概率适用性 |
| RK-2（§5） | V-02 两配置均 SAT；加强配置同时覆盖两条上边、两条下边、两端扩展及中间入口 | 固定候选差分的作者采纳、联合域计数及核心路径身份对应 |
| RK-3（§4） | 固定 $\theta$ 局部式及均匀平均的前提 | 完整联合密钥域诱导的 $\pi(\theta)$ 与数据条件分布；单个 SAT 见证不能补齐 |
| JOIN-1（§3–5） | 已选两概率的分量代数组合 | 四外部边与中间事件的相关性／乘积分解依据；局部回放不能证明全局平均 |

**V-01 验收状态：轮号／条件对应及条件性命题已完成，概率向真实攻击域的无条件迁移尚未证明。** SK 与 RK 分别保留 $2^{-53.27}$、$2^{-55.84}$ 为既定模型输入。新增见证解决部分密钥兼容性问题；没有解决 cluster 联合概率、$\pi(\theta)$ 或四外部边与中段事件的分解问题。
