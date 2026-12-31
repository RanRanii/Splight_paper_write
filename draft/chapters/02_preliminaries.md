# 第 2 章 预备知识

<!--
中文修订稿，2026-12-30（Asia/Shanghai）。
结构：
- 2.1 Splight 算法简介：密钥编排变换统一为原论文记号 f'；无中文括号表述；密钥编排结构观察采用无冗余方案 A（仅保留模 4 不变量 t=(i+b+j) mod 4 与独立轨道 F_t）。
- 2.2 飞去来器与矩形攻击：按“飞去来器 → 放大飞去来器 → 矩形（\beta_i\neq\gamma_j 路径聚合）→ 三明治（E_m 刻画依赖关系）→ 相关密钥”顺序精简呈现；仅保留单一概率符号 P_B，矩形以 2^{-n}P_B 行内说明；正文提前引用图 2(a)、图 2(b) 与图 3，图片位置保持不变；沿用密钥恢复参数与五段式记账移至第 4 章开头。
所有数学竖线统一使用 \lvert ... \rvert；正文不使用中文全角括号；引用键均来自 ../literature/references.bib。
-->

## 2.1 Splight 算法简介

Splight 是一种采用 Feistel 型结构的轻量级分组密码，分组长度为 $n=64$ 比特，主密钥长度为 $k=128$ 比特，完整加密过程包含 32 轮 [@ZhouEtAl2026Splight]。记第 $i$ 轮输入状态为 $X_i=Xl_i\parallel Xr_i$，其中左右分支各为 32 比特，轮号从 $i=0$ 开始。以 4 比特半字节为基本单位，64 比特状态的半字节位置从左至右编号为 $j=0,\ldots,15$，左右分支内部均编号为 $j=0,\ldots,7$，因此 $Xl_i[j]=X_i[j]$、$Xr_i[j]=X_i[8+j]$。符号 $\oplus$ 表示按位异或，$\parallel$ 表示拼接。

每轮依次对左分支执行 S 盒替换、线性变换、轮密钥加和第二次 S 盒替换，再与右分支异或并循环左移两个半字节，原左分支作为下一轮的右分支。记第 $i$ 轮线性层输出为 $L_i=\mathcal L(S(Xl_i))$，32 比特轮密钥为 $RK_i$，则一轮更新为

$$
\begin{aligned}
Xl_{i+1}&=\operatorname{SHI}^{2}\!\left(S\!\left(L_i\oplus RK_i\right)\oplus Xr_i\right),\\
Xr_{i+1}&=Xl_i.
\end{aligned}
$$

Splight 每轮包含两层共 16 个 4 比特状态 S 盒，其中 $S$ 对分支中的各半字节独立作用，其十六进制取值如表 2 所示。

**表 2** Splight 的十六进制 4 比特 S 盒定义

**Table 2** 4-bit S-box of Splight in hexadecimal

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | A | B | C | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| $S(x)$ | A | D | C | F | 9 | E | 1 | 0 | 7 | 2 | 5 | 4 | 3 | 6 | B | 8 |

线性层 $\mathcal L$ 分别作用于位置 $0$—$3$ 和 $4$—$7$ 的两组半字节。对任一组输入 $(y_0,y_1,y_2,y_3)$，输出 $(\ell_0,\ell_1,\ell_2,\ell_3)$ 满足

$$
\begin{aligned}
\ell_0&=y_0\oplus y_2\oplus y_3,&\qquad \ell_1&=y_0,\\
\ell_2&=y_1\oplus y_2,&\qquad \ell_3&=y_0\oplus y_2.
\end{aligned}
$$

对于任意 8 个半字节组成的分支 $x$，$\operatorname{SHI}^{s}$ 表示循环左移 $s$ 个半字节，即 $\operatorname{SHI}^{s}(x)[j]=x[(j+s)\bmod 8]$。明文对应 $X_0$，原算法完整加密的密文按 $Xr_{32}\parallel Xl_{32}$ 输出。本文分析约化轮密码时统一保留内部状态顺序 $X_R=Xl_R\parallel Xr_R$，其中 $R$ 为所分析的轮数，后文密文侧的差分与位置均采用这一顺序。

密钥编排将第 $i$ 轮的 128 比特密钥状态记为 $KS_i=k_0^{(i)}\parallel k_1^{(i)}\parallel k_2^{(i)}\parallel k_3^{(i)}$，其中每个分块为 32 比特，初始状态为主密钥 $K=KS_0$，并记 $KS_i[b,j]=k_b^{(i)}[j]$ 表示第 $b\in\{0,1,2,3\}$ 分块的第 $j\in\{0,\ldots,7\}$ 个半字节。记 $f'$ 为先对输入分块中位置 $j=3,7$ 的半字节施加同一 S 盒 $S$、其余位置保持不变，再执行 $\operatorname{SHI}^{1}$ 的变换。第 $i$ 轮的密钥更新及轮密钥提取为

$$
\begin{aligned}
k_0^{(i+1)}&=f'\!\left(k_0^{(i)}\right)\oplus k_1^{(i)}
                 \oplus(0^{27}\parallel c_i),\\
k_1^{(i+1)}&=k_2^{(i)},\qquad k_2^{(i+1)}=k_3^{(i)},\qquad k_3^{(i+1)}=k_0^{(i)},\\
RK_i&=k_0^{(i+1)}.
\end{aligned}
$$

本文采用的轮常数约定为 $c_i=i\bmod 32$，其中 $i=0,\ldots,31$，以 5 比特编码，故 $c_0=0$。原始接受稿的轮常数文字采用从 1 开始的编号，与本文采用的约定不同，本文结果以此处给出的算法定义为准。Splight 单轮轮函数与密钥编排结构如图 1 所示，其中密钥编排轮常数 $c_i$ 在异或前补零为 $0^{27}\parallel c_i$，局部 S 盒 $S_{\{3,7\}}$ 仅作用于半字节位置 3 与 7。

> 插图文件：(a) [ch02_splight_round.pdf](../figures/ch02_splight_round.pdf) (b) [ch02_splight_ks.pdf](../figures/ch02_splight_ks.pdf)
>
> **图 1** Splight 算法结构示意图
>
> **Figure 1** Structure of the Splight block cipher

**密钥编排的结构观察。** 对第 $i$ 轮密钥状态 $KS_i$ 中任意半字节 $k_b^{(i)}[j]$，其中 $b\in\{0,1,2,3\}$ 且 $j\in\{0,\ldots,7\}$，其所属轨道编号由模 4 不变量 $t=(i+b+j)\bmod 4\in\{0,1,2,3\}$ 唯一确定。由于 $f'$ 仅对单个半字节施加局部 S 盒再执行 $\operatorname{SHI}^1$，且满足 $8\equiv 0\pmod 4$ 与 $4\equiv 0\pmod 4$，分块轮换保持 $i+b\bmod 4$ 不变，故下一轮任意分量 $k_b^{(i+1)}[j]$ 仅依赖于上一轮具有相同编号 $t$ 的状态分量与轮常数，不同轨道之间不存在数据耦合。特别地，第 $i$ 轮轮密钥半字节 $RK_i[j]=k_0^{(i+1)}[j]$ 恒属于轨道 $\mathcal F_t$，其中 $t=(i+1+j)\bmod 4$。由此，Splight 的 128 比特密钥编排状态空间严格分解为四个相互独立的 32 比特可逆子系统：

$$
(\mathbb F_2^4)^{32}\;\cong\;\mathcal F_0\times\mathcal F_1\times\mathcal F_2\times\mathcal F_3.
$$

在每个轨道 $\mathcal F_t$ 中，每轮每分块恰含两个相距 4 的半字节，且仅当相位 $(t-i)\bmod 4=3$ 时触发一次双半字节 S 盒转移。这一分解性质使后文能够在 32 比特单轨道上对相关密钥状态与子密钥候选空间完成全空间枚举，而无需依赖启发式近似。

## 2.2 飞去来器与矩形攻击

飞去来器攻击将两段较短的高概率差分路径拼接为长轮数区分器，其结构如图 2(a) 所示 [@Wagner1999Boomerang]。将分组密码 $E$ 划分为 $E=E_1\circ E_0$，设上段 $E_0$ 存在概率为 $p$ 的差分 $\alpha\to\beta$，下段 $E_1$ 存在概率为 $q$ 的差分 $\gamma\to\delta$。攻击者随机选取满足 $P^a\oplus P^b=\alpha$ 的明文对并加密得密文对 $(C^a,C^b)$，令 $C^c=C^a\oplus\delta$、$C^d=C^b\oplus\delta$ 后解密得明文对 $(P^c,P^d)$，再检验返回差分是否满足 $P^c\oplus P^d=\alpha$。在上下差分相互独立且相容的理想假设下，该区分器的返回概率为 $p^2q^2$。

为去除飞去来器攻击对解密询问的要求，Kelsey 等人提出放大飞去来器攻击 [@KelseyKohnoSchneier2000Amplified]，将其转化为仅需选择明文查询的区分器。攻击者批量加密满足输入差分 $\alpha$ 的配对明文，在密文端筛选同时满足 $P^a\oplus P^b=P^c\oplus P^d=\alpha$ 与 $C^a\oplus C^c=C^b\oplus C^d=\delta$ 的正确四元组。对于 $n$ 比特分组密码，在中间状态近似均匀且差分相容的假设下，任意两组满足输入差分 $\alpha$ 的配对明文构成正确四元组的概率变为 $2^{-n}p^2q^2$。在此基础上，Biham 等人提出矩形攻击 [@BihamDunkelmanKeller2001Rectangle]，指出固定明密文端点差分 $\alpha$ 与 $\delta$ 后，对上下两段所有满足 $\beta_i\neq\gamma_j$ 的相容中间差分进行路径聚合，可将上述概率提升至 $2^{-n}\hat p^2\hat q^2$，其中

$$
\hat p=\sqrt{\sum_{\beta_i}\Pr^2(\alpha\to\beta_i)},\qquad
\hat q=\sqrt{\sum_{\gamma_j}\Pr^2(\gamma_j\to\delta)}.
$$

然而，上述概率估计均建立在上下两段差分相互独立的假设之上，而实际密码中两段差分在连接边界处往往存在显著的依赖关系，甚至导致路径不相容。为此，Dunkelman 等人提出三明治区分器框架，其结构如图 2(b) 所示 [@DunkelmanKellerShamir2010Kasumi]，将密码进一步划分为 $E=E_1\circ E_m\circ E_0$，由中间段 $E_m$ 显式刻画并吸收上下两段之间的全部依赖关系。记中间段 $E_m$ 在固定边界差分 $(\beta,\gamma)$ 下的连接概率为

$$
r=\Pr\Bigl[E_m^{-1}\bigl(E_m(X)\oplus\gamma\bigr)\oplus E_m^{-1}\bigl(E_m(X\oplus\beta)\oplus\gamma\bigr)=\beta\Bigr],
$$

则单路径三明治区分器的总返回概率为 $P_B=p^2rq^2$，当 $r=0$ 时上下路径在中间段不相容。若固定明密文端点差分 $(\alpha,\delta)$ 及中间边界 $(\beta,\gamma)$，叠加外部段 $E_0$ 与 $E_1$ 内全部相容差分路径得到固定端点聚类概率 $\hat p$ 与 $\hat q$，总返回概率则提升为 $P_B=\hat p^2r\hat q^2$。相应地，在矩形攻击模型下任意两组满足输入差分 $\alpha$ 的配对明文构成正确四元组的概率为 $2^{-n}P_B$，而随机置换下相同事件的发生概率为 $2^{-2n}$，因此只要 $P_B>2^{-n}$ 即可构成有效矩形区分器。

> 插图文件：(a) [ch02_boomerang_attack.pdf](../figures/ch02_boomerang_attack.pdf) (b) [ch02_sandwich_attack.pdf](../figures/ch02_sandwich_attack.pdf)
>
> **图 2** 飞去来器攻击与三明治攻击结构示意图
>
> **Figure 2** Structures of the boomerang attack and the sandwich attack

相关密钥设定下，允许攻击者在给定主密钥差分关系下发起查询，而基准主密钥 $K$ 仍保持未知 [@KimEtAl2012RelatedKey]。如图 3 所示，记上、下主密钥差分分别为 $\Delta K$ 与 $\nabla K$，四元组对应的四个主密钥满足

$$
K^a=K,\qquad K^b=K\oplus\Delta K,\qquad K^c=K\oplus\nabla K,\qquad K^d=K\oplus\Delta K\oplus\nabla K.
$$

明文 $P^a,P^b,P^c,P^d$ 分别在对应主密钥下加密为密文 $C^a,C^b,C^c,C^d$，其中上差分 $\Delta$ 对应配对 $(a,b)$ 与 $(c,d)$，下差分 $\nabla$ 对应配对 $(a,c)$ 与 $(b,d)$。此时，相关密钥飞去来器区分器的返回概率为

$$
P_B=\Pr\Bigl[E_{K^c}^{-1}\bigl(E_{K^a}(P)\oplus\delta\bigr)\oplus E_{K^d}^{-1}\bigl(E_{K^b}(P\oplus\alpha)\oplus\delta\bigr)=\alpha\Bigr].
$$

实际分析中，四条执行轨迹的各轮密钥均须由相应主密钥经真实密钥编排生成，不能在轮间独立指定。单密钥情形即为 $\Delta K=\nabla K=0$ 的特例。

> 插图文件：[ch02_rk_boomerang_attack.pdf](../figures/ch02_rk_boomerang_attack.pdf)
>
> **图 3** 相关密钥飞去来器攻击结构示意图
>
> **Figure 3** Structure of the related-key boomerang attack
