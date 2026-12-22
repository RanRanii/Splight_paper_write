**`draft/theory/boomerang_rectangle_key_recovery_strategy.md`**（与仓库中现有的 `draft/theory/boomerang_probability_derivation.md` 并列，既可作为领域入门与组内技术规范，也可直接节选改写进第 2 章 2.3 节及后续攻击章节）[cite: 1]。

以下为可直接复制保存的完整技术说明与论文级正文（使用标准 Markdown + LaTeX 公式及项目稳定引用键 `[@Key]`）。

# 飞去来器与矩形攻击密钥恢复策略：从零基础直觉到严谨复杂度模型

> **文档定位：** 面向对称密码分组密码分析的技术说明与论文方法论底稿。本文不预设读者具有差分、飞去来器或矩形攻击背景，从基本直觉出发，逐步拆解**单密钥（SK）**与**相关密钥（RK）**环境下**飞去来器（Boomerang）**与**矩形（Rectangle）**两类攻击的完整密钥恢复流程、优化策略、代数细节、统计模型及复杂度核算规则。

------

## 1. 零基础直觉导读与核心概念

### 1.1 为什么“区分器”能用来“猜钥匙”？

一个安全的分组密码（例如分组长度 $n=64$ 比特、主密钥长度 $k=128$ 比特的算法）应当表现得像一个**随机置换**：在不知道秘密主密钥 $K$ 的前提下，攻击者即使观察大量明密文对，也无法发现任何可预测的输入输出规律。

密码分析通常分为两个阶段：

1. **第一阶段：构造区分器（Distinguisher）。** 攻击者找到密码中一段内部轮数 $E_d$（称为核心区分器），使得当明文满足某种特定差值关系时，密文以**高于随机情况的概率**呈现另一种特定差值关系。仅凭这种“微小偏差”，就能把加密算法和随机置换区分开。
2. **第二阶段：密钥恢复（Key Recovery）。** 把加密算法看作一个在核心区分器前面加了几轮 $E_b$、后面加了几轮 $E_f$ 的更长函数 $E_K = E_f \circ E_d \circ E_b$。攻击者的目标是利用外部观察到的明密文，反推出秘密主密钥 $K$。其核心思想如同**“给每把候选钥匙装一个计票器”**：
   - 攻击者先收集一批满足松散外部条件的数据组合，并逐一猜测外层扩展轮 $E_b, E_f$ 的局部子密钥；
   - 使用**正确子密钥**做几轮部分加解密，数据就会恰好退回到核心区分器 $E_d$ 的边界，从而触发内部的高概率规律，让正确子密钥的计数器以较高频率“加 1”；
   - 使用**错误子密钥**做部分加解密，相当于多混入了几轮随机扰动，内部规律通常被破坏，错误子密钥的计数器往往只能靠纯运气偶尔“加 1”；
   - 处理完所有数据后，得分排在最前列的一小批候选子密钥就大概率包含真实子密钥，最后只需围绕这些候选补全剩余主密钥比特并用额外明密文核验即可。

### 1.2 领域基本术语与攻击模型速查

下文统一采用以下概念和记号：

| **术语 / 记号**              | **通俗解释**                   | **形式化定义**                                               |
| ---------------------------- | ------------------------------ | ------------------------------------------------------------ |
| 分组密码 $E_K$               | 带秘密钥匙的可逆混洗器         | 将 $n$ 比特明文 $P$ 在 $k$ 比特主密钥 $K$ 控制下双射映射为 $n$ 比特密文 $C = E_K(P)$ |
| 异或差分 $\Delta$            | 两条数据“哪些比特不同”         | 对两状态 $X, X'$，定义按位异或差分 $\Delta X = X \oplus X'$；常以十六进制半字节（4 比特）表示 |
| 差分特征与概率               | 差分沿加密轮次的传播规律       | 若输入差分 $\alpha$ 经 $E$ 后以概率 $p$ 变为输出差分 $\beta$，记作 $\alpha \xrightarrow{p} \beta$ |
| 截断差分（含 `*`）           | 只管某位是否为零，不管具体值   | 掩码中 `0` 表示固定为零，`*` 表示允许取任意值（包含零），固定非零十六进制数表示确定差分 |
| S 盒与 DDT                   | 唯一的非线性替换元件及其概率表 | 差分分布表（DDT）记录对每个输入差分 $\Delta x$ 和输出差分 $\Delta y$，有多少个输入 $x$ 满足 $S(x)\oplus S(x\oplus \Delta x)=\Delta y$ |
| 预言机（Oracle）             | 可查询但不露钥匙的加密黑箱     | **CP（选择明文）**：只能自选明文获密文；**ACPC（自适应选择明密文）**：既可加密也可基于密文计算后自适应解密 |
| 单密钥（SK）与相关密钥（RK） | 是一把钥匙还是四把关联钥匙     | **SK**：所有查询共用同一未知 $K$；**RK**：查询四个固定差分关系的密钥 $(K, K\oplus\Delta K, K\oplus\nabla K, K\oplus\Delta K\oplus\nabla K)$ |
| 四元组（Quartet）            | 同时检验上下两段差分的数据组   | 由 4 条明文 $(P^{(a)}, P^{(b)}, P^{(c)}, P^{(d)})$ 及对应密文 $(C^{(a)}, C^{(b)}, C^{(c)}, C^{(d)})$ 组成 |
| 复杂度与全码本               | 衡量攻击是否“有效”的三项指标   | **数据** **$D$**（总查询次数，上限为全码本 $2^n$）、**时间** **$T$**（折算为目标轮数加密次数，需低于穷举基准）、**存储** **$M$**（运行峰值字节数） |

其中，SK 与 RK 下的四密钥关系及“上方向 $(a,b),(c,d)$、下方向 $(a,c),(b,d)$”的配对语义沿用相关密钥飞去来器/矩形理论 `[@KimEtAl2012RelatedKey]`[cite: 4]。

------

## 2. 区分器结构与密钥恢复的通用数学框架

### 2.1 核心区分器（三明治框架）

传统的差分攻击需要一条贯穿整个 $E_d$ 的长差分特征，轮数一长概率就会迅速衰减。Wagner 提出的**飞去来器（Boomerang）攻击** `[@Wagner1999Boomerang]` 采用“分而治之”的策略：把核心 $E_d$ 切为上段 $E_0$ 与下段 $E_1$，分别挑选两条较短但概率较高的差分特征 $\alpha \xrightarrow{p} \beta$ 和 $\gamma \xrightarrow{q} \delta$[cite: 3, 4]。在两段相互独立且相容的理想假设下，若加密一对满足 $P^{(a)}\oplus P^{(b)}=\alpha$ 的明文得到 $C^{(a)}, C^{(b)}$，分别施加输出差分令 $C^{(c)}=C^{(a)}\oplus\delta, C^{(d)}=C^{(b)}\oplus\delta$ 后再解密，则 $P^{(c)}\oplus P^{(d)}=\alpha$ 的返回概率约为 $p^2q^2$[cite: 4]。

然而，Murphy `[@Murphy2011Return]` 指出上下两段在交界处未必相容，极端情况下返回概率可能恒为零[cite: 3]。为此，Dunkelman 等 `[@DunkelmanKellerShamir2010Kasumi]` 引入**三明治（Sandwich）框架**，将核心区分器细分为三段 $E_d = E_1 \circ E_m \circ E_0$，单独评估中间过渡段 $E_m$ 的连接概率 $r$（后续研究进一步发展了 BCT `[@CidEtAl2018BCT]`、BCT 推广 `[@SongQinHu2019BCTRevisited]` 及 Feistel 结构下的 FBCT `[@BoukerrouEtAl2020FBCT]` 等工具来量化切换层连接概率）[cite: 3, 9]。

在进入密钥恢复阶段时，攻击者把整个核心 $E_d$ 视为一个**具有已知输入差分** **$\alpha$、已知输出差分** **$\delta$、有效返回概率为** **$P_B$** **的黑箱**，而在具体分析中，需要明确 $P_B$ 究竟是基于单特征近似 $p^2 r q^2$、差分聚类估计还是实验采样结果，以及它是否依赖特定的密钥条件[cite: 4, 8]。

### 2.2 扩展轮划分与符号契约

遵循 Song 等 `[@SongEtAl2022OptimizingRectangle]` 与 Yang 等 `[@YangEtAl2024OptimizingRectangleBoomerang]` 的通用密钥恢复框架[cite: 9]，将待攻击的约化轮密码写作三段复合：

$$E_K = E_f \circ E_d \circ E_b,$$

其各关键参数定义如下：

- **核心边界：** 核心 $E_d$ 的入口差分为 $\alpha \neq 0$，出口差分为 $\delta \neq 0$，有效返回概率记为 $P_B$。
- **明文端扩展** **$E_b$** **与外部掩码** **$\mathcal{V}_b$****：** 将 $\alpha$ 沿 $E_b$ **逆向**传播至明文端，把经过非线性 S 盒后取值不确定的比特标记为 `*`，得到截断输入差分掩码空间 $\mathcal{V}_b$。设未知自由位置总数为 $r_b$ 比特，固定位置总数为 $n - r_b$ 比特；提取全部固定位置的函数记为 $\pi_b(\cdot)$，这些固定位置对应的目标差分记为 $t_b$（即任意满足 $\Delta P \in \mathcal{V}_b$ 的明文对必满足 $\pi_b(P)\oplus \pi_b(P')=t_b$）。
- **密文端扩展** **$E_f$** **与外部掩码** **$\mathcal{V}_f$：** 将 $\delta$ 沿 $E_f$ **正向**传播至密文端，得到截断输出差分掩码空间 $\mathcal{V}_f$。设未知自由位置总数为 $r_f$ 比特，固定过滤位置总数为 $n - r_f$ 比特；提取固定位置的函数记为 $\pi_f(\cdot)$，目标差分记为 $t_f$。
- **扩展轮子密钥集合：** 在 $E_b$ 中实际影响“从外部明文对判断其是否到达精确 $\alpha$”的子密钥位置集合记为 $k_b$（位宽 $m_b$ 比特）；在 $E_f$ 中实际影响“从外部密文对判断其是否回到精确 $\delta$”的子密钥位置集合记为 $k_f$（位宽 $m_f$ 比特）。注意：某些子密钥位置本身可能不直接提供差分过滤，但因为它们会影响上一轮或下一轮中间状态的计算，仍须纳入 $k_b$ 或 $k_f$ 中[cite: 6]。
- **预先猜测子集：** 将在四元组连接**之前**提前猜测的子密钥子集记为 $k'_b \subseteq k_b$ 与 $k'_f \subseteq k_f$，留在四元组连接**之后**才筛选的子密钥记为 $k_b\setminus k'_b$ 与 $k_f\setminus k'_f$。
- **目标信号期望** **$\mu$：** 攻击预期在数据中捕获的正确四元组（即同时到达核心边界 $\alpha,\delta$ 并触发区分器事件的四元组）平均个数。

### 2.3 线性密钥编排与非线性密钥编排的本质差异

对于初学者最容易混淆的一点，是“猜出了 $m$ 比特轮密钥，就等于知道了 $m$ 比特主密钥吗？”

- **线性密钥编排且单密钥（SK）情形：** 若不同轮的子密钥之间仅通过移位、置换或线性异或关联，且只有一条密钥轨迹，那么 $m_b + m_f$ 个独立轮密钥比特通常直接提供等量的线性约束；如果前后侧轮密钥还满足额外代数方程（即**密钥桥接**），则可消去冗余比特，名义候选数为 $N_c = 2^{m_b+m_f-\text{约束数}}$，每个候选对应的剩余主密钥搜索空间通常均匀地为 $2^{k - \log_2 N_c}$。
- **非线性密钥编排及/或相关密钥（RK）情形：** 当密钥编排含有 S 盒，且 RK 攻击同时涉及四条相关轨迹 $K^{(a)}, K^{(b)}, K^{(c)}, K^{(d)}$ 时[cite: 4, 6]，传统“按比特数独立猜测、再乘 $2^{k-m}$”的记法往往不再严谨，原因有三：
  1. **四轨迹强耦合：** 四条轨迹各自有 $m_b+m_f$ 比特扩展轮密钥位置，显式拼接高达 $4(m_b+m_f)$ 比特，常常远超主密钥长度 $k$，不能各自独立枚举[cite: 6]。
  2. **存在密钥域限制：** 非线性密钥编排中的 S 盒差分转移（例如 $S(x)\oplus S(x\oplus \Delta x)=\Delta y$）并非对所有主密钥都成立，因此只有一部分基准主密钥能同时满足固定主密钥差分 $(\Delta K,\nabla K)$ 及路径所需的全部密钥侧条件[cite: 6, 8]。
  3. **原像大小未必均匀：** 同一个扩展轮子密钥组合可能对应不同数量的主密钥见证，不能未经核验就假设每个候选都有相同的剩余穷举量[cite: 6]。

为此，严谨的密钥恢复框架引入四个集合论对象[cite: 6]：

1. **密钥域（Key Domain）$\Omega_K$：** 所有同时满足四密钥矩形关系、核心两方向密钥编排条件与扩展轮密钥差分条件的基准主密钥 $K$ 的集合。在单密钥下，$\Omega_K = \{0,1\}^k$。
2. **联合密钥投影（Joint Key Projection）$\operatorname{Proj}(K)$** **与候选总体** **$\mathcal{G}$：** 对任意 $K\in\Omega_K$，提取四条轨迹在 $k_b \cup k_f$ 全部位置上的真实轮密钥值形成投影 $g = \operatorname{Proj}(K)$；全部去重后的可实现候选总体记为 $\mathcal{G} = \{\operatorname{Proj}(K) : K \in \Omega_K\}$，其规模记为 $N_G = |\mathcal{G}|$。
3. **单侧投影集合** **$\Gamma_b, \Gamma_f$：** 仅截取 $\mathcal{G}$ 中明文侧（或密文侧）子密钥分量得到的去重集合，例如 $\Gamma_f = \{\pi_{\mathrm{key},f}(g) : g \in \mathcal{G}\}$，规模 $N_{\Gamma_f} = |\Gamma_f| \le N_G$；给定 $\gamma \in \Gamma_f$，其可实现的另一侧补全集合为 $\mathcal{G}(\gamma) = \{g \in \mathcal{G} : \pi_{\mathrm{key},f}(g)=\gamma\}$。
4. **主密钥原像（Preimage）$\mathcal{K}(g)$：** 对每个存活投影 $g$，所有能生成该子密钥组合的合法主密钥集合 $\mathcal{K}(g) = \{K \in \Omega_K : \operatorname{Proj}(K) = g\}$。

> **基准公平性原则：** 若攻击假定真实主密钥位于真子集 $\Omega_K \subsetneq \{0,1\}^k$ 中，则衡量攻击是否有效的时间复杂度基准是**同域穷举成本** **$|\Omega_K|$**，而非仅与全空间 $2^k$ 比较；同时报告 $|\Omega_K|/2^k$ 的密钥覆盖率有助于区分“弱密钥/特定差分域攻击”与“全密钥攻击”[cite: 8]。

------

## 3. 飞去来器（Boomerang）密钥恢复详细策略（ACPC 模型）

飞去来器密钥恢复工作在**自适应选择明密文（ACPC）**模型下。其最大优势是攻击者可以直接调用解密预言机，绕开密文侧的随机碰撞惩罚；其核心局限在于当两端同时扩展时，查询开销会因未知密文端密钥而急剧膨胀。

### 3.1 单侧扩展攻击示意图与设计原因

以**明文端扩展 $E_b$（$r_b > 0$）、密文端不扩展（$E_f = \varnothing, r_f = 0$）**为例（密文端单侧扩展的逻辑完全对称，只需将明密文与加解密互换）：

```text
明文端结构 S (固定 n-r_b 比特, 遍历 r_b 比特)
   P^(a), P^(b)  [满足 pi_b(P^(a)) ^ pi_b(P^(b)) = t_b]
        │  (经未知 E_b，需局部子密钥 k_b)
        ▼
  X_in^(a) ^ X_in^(b) = alpha  ──┐
        │                        │ 核心区分器 E_d
        │   加密 E_K             │ 返回概率 P_B
        ▼                        │
  C^(a), C^(b)  [密文端无扩展!]  │
        │  直接异或输出差分 delta │
        ▼                        │
  C^(c) = C^(a) ^ delta          │
  C^(d) = C^(b) ^ delta          │
        │                        │
        │   自适应解密 E_K^{-1}   │
        ▼                        │
  X_in^(c) ^ X_in^(d) = alpha  ──┘
        │  (逆向经未知 E_b)
        ▼
   P^(c), P^(d)  [用哈希桶检查 pi_b(P^(c)) ^ pi_b(P^(d)) = t_b]
```

**为什么要使用“结构（Structure）”而不是随机挑选明文？**

如果随机抽取两个明文，它们恰好满足 $\Delta P \in \mathcal{V}_b$ 的概率只有 $2^{-(n-r_b)}$，几乎不可能撞上。而**把** **$n-r_b$** **个固定比特锁死为一个常数** **$z$、把其余** **$r_b$** **个自由比特全部枚举**，就构成一个大小为 $B = 2^{r_b}$ 的**明文结构** $\pi_b^{-1}(z)$。在这个结构内，**任意两条明文**都自动满足固定位置的掩码要求，而且借助可逆性，精确入口伙伴一定落在配套结构之中，不会遗漏。

### 3.2 单侧扩展的六步详细执行流程

以下按工程实现颗粒度，逐一说明单侧扩展（$r_b > 0, r_f = 0$）每一步在做什么、为什么这样做以及如何计算开销。

#### 步骤 1：结构组织与配对保证（精确入口伙伴覆盖）

- **具体操作：**
  - 将全部 $n-r_b$ 比特固定位置标签空间 $\{0,1\}^{n-r_b}$ 根据偏移量 $t_b$ 划分：
    - 若 $t_b \neq 0$，将标签配成互不相交的无序对 $\{z, z\oplus t_b\}$（共 $2^{n-r_b-1}$ 对），选取 $y$ 对，每对查询两个完整结构 $S_0 = \pi_b^{-1}(z)$ 与 $S_1 = \pi_b^{-1}(z\oplus t_b)$（每个结构含 $B = 2^{r_b}$ 条明文）。
    - 若 $t_b = 0$，每个结构自我配对，选取 $y$ 个完整结构 $S = \pi_b^{-1}(z)$。
  - **SK 下：** 对每对结构（或单结构）使用同一密钥 $K$。
  - **RK 下：** 在结构内固定标签 $z$（给 $K^{(a)}, K^{(c)}$）和 $z\oplus t_b$（给 $K^{(b)}, K^{(d)}$）；当 $t_b = 0$ 时四个预言机查询同一批明文集合。
- **为什么不会漏掉正确配对？（数学原理）** 定义映射 $\psi_K(P) = (E_b^{(b)})^{-1}(E_b^{(a)}(P) \oplus \alpha)$（SK 下 $E_b^{(a)} = E_b^{(b)} = E_b$）。由于 $\alpha \neq 0$，该映射将任一明文 $P \in \pi_b^{-1}(z)$ 唯一映射到满足精确核心入口差分 $\alpha$ 的伙伴 $P' = \psi_K(P)$；又因为 $\alpha$ 逆向经 $E_b$ 传播所得明文差分一定落在 $\mathcal{V}_b$ 内，必有 $\pi_b(P') = z \oplus t_b$，即伙伴 $P'$ 必然在同时查询的配套结构内。
  - 在 **SK** 下，$\psi_K$ 是无固定点的对合（$\psi_K(\psi_K(P))=P$ 且 $\psi_K(P)\neq P$），因此每 $2B$ 条（或 $B$ 条）查询明文恰好产生 $B$ 个（或 $B/2$ 个）互不相交的无序精确入口对；记总查询明文数为 $D_{\mathrm{enc}}$，则精确入口对总数 $A = D_{\mathrm{enc}}/2$[cite: 6]。
  - 在 **RK** 下，$(a,b)$ 分属不同密钥，每个 $P^{(a)}$ 对应唯一伙伴 $P^{(b)}$，因此每批 $B$ 条 $K^{(a)}$ 查询与 $B$ 条 $K^{(b)}$ 查询恰好产生 $A = yB$ 个精确入口对[cite: 6]。

#### 步骤 2：批量加密与自适应解密（一次只处理一组结构）

- **具体操作：** 顺序循环处理所选的 $y$ 组结构（处理完一组立刻释放该组内存，**无需**把所有历史明密文全部存在内存里）：
  - **SK 情形（$t_b \neq 0$** **为例）：** 对当前结构对 $(S_0, S_1)$ 的全部 $2B$ 条明文调用加密得 $C$；立刻令 $C' = C \oplus \delta$ 并调用解密预言机得返回明文 $P' = E_K^{-1}(C')$。为 $S_0$ 中的每条记录保存二元组 $(P^{(a)}, P^{(c)}) = (P, P')$，为 $S_1$ 保存 $(P^{(b)}, P^{(d)}) = (P, P')$。
  - **RK 情形：** 对当前结构的全部 $B$ 条明文分别调用 $K^{(a)}$ 和 $K^{(b)}$ 加密得 $C^{(a)}, C^{(b)}$；立刻令 $C^{(c)} = C^{(a)}\oplus \delta$、$C^{(d)} = C^{(b)}\oplus \delta$，再分别调用 $K^{(c)}, K^{(d)}$ 解密得 $P^{(c)}, P^{(d)}$，保存 $(P^{(a)}, P^{(c)})$ 与 $(P^{(b)}, P^{(d)})$ 两张表。
- **关键细节：** 实际统计信号时须排除“退化/重复明文”（在 SK 下若 $\delta \neq 0$，通常还需排除 $P^{(c)}\in\{P^{(a)}, P^{(b)}\}$ 等共享明文情况）。
- **本步开销：** 每个精确入口对对应 2 次加密与 2 次解密（SK：每无序对含 2 条明文各 1 加 1 解；RK：$a,b$ 各 1 加，$c,d$ 各 1 解），故累计 ACPC 查询量为：

$$D_{\mathrm{total}} = 4A.$$

#### 步骤 3：结构内碰撞匹配（哈希桶快速生成候选四元组）

- **具体操作：** 攻击者希望找出同时满足“加密前 $(a,b)$ 在 $\mathcal{V}_b$ 内”和“解密后 $(c,d)$ 也在 $\mathcal{V}_b$ 内”的四元组。由于当前结构内的任意一对 $(a,b)$ **已经**满足前者，只需检查后者 $\pi_b(P^{(c)}) \oplus \pi_b(P^{(d)}) = t_b$：

  1. 开辟一个以 $(n-r_b)$ 比特标签为键的哈希表（或直接寻址桶数组）；
  2. 遍历左表（$S_0$ 或密钥 $a,c$）中的每条记录 $(P^{(a)}, P^{(c)})$，计算标签 $v = \pi_b(P^{(c)})$，将其存入桶 `Table[v]`；
  3. 遍历右表（$S_1$ 或密钥 $b,d$）中的每条记录 $(P^{(b)}, P^{(d)})$，计算目标标签 $v' = \pi_b(P^{(d)}) \oplus t_b$，读取 `Table[v']` 中存储的所有左表记录，逐一拼装成候选四元组 $q = (P^{(a)}, P^{(b)}, P^{(c)}, P^{(d)})$ 并直接送入步骤 4（流式处理，不落盘存储四元组）。

  - （若 SK 下 $t_b = 0$，则只在同一结构内建桶，要求按记录编号升序配对以避免重复和自身配对。）

- **为什么要建桶而不是双重循环？** 双重循环需要 $B^2$ 次比较；哈希桶把寻找匹配伙伴的均摊成本降至 $O(1)$，只输出真正通过 $(n-r_b)$ 比特固定掩码过滤的组合。

- **输出规模估计：** 在返回明文固定标签近似均匀分布的模型下，每组结构内产生的候选四元组期望数为：

$$\mathbb{E} Q_{\mathrm{struct}} = \begin{cases} B^2 \cdot 2^{-(n-r_b)} = 2^{3r_b - n}, & \text{SK } (t_b\neq 0)\text{ 或 RK},\\ \binom{B}{2} \cdot 2^{-(n-r_b)} \approx 2^{3r_b - n - 1}, & \text{SK } (t_b = 0). \end{cases}$$

全部 $y$ 组结构累计输出的候选四元组总数为 $\mathbb{E} Q = y \cdot \mathbb{E} Q_{\mathrm{struct}}$。

#### 步骤 4：扩展轮 $E_b$ 局部子密钥逐轮筛选、DDT 查表与去重计数

拿到一个候选四元组 $q = (P^{(a)}, P^{(b)}, P^{(c)}, P^{(d)})$ 后，需要找出所有“把 $(a,b)$ 和 $(c,d)$ 同时加密过 $E_b$ 后，两边都恰好变成 $\alpha$”的合法子密钥。

- **逐轮筛选与交集（Meet-in-the-DDT）：** 对每个非线性 S 盒位置，与其盲目枚举全部 $2^4$（或 $2^w$）个子密钥值，不如利用已知输入状态 $x_1, x_2$ 和目标输出差分 $\Delta y$ 构造兼容子密钥集合[cite: 6]：

$$H^{(u,v)} = \{k : S(x^{(u)}\oplus k) \oplus S(x^{(v)}\oplus k) = \Delta y^{(u,v)}\}.$$

  该集合大小等于相应 DDT 表项（对于 4 比特常见 S 盒，绝大多数合法差分只有 0、2 或 4 个兼容密钥，大约有一半左右的情况集合直接为空）。四元组在两条平行上边 $(a,b)$ 和 $(c,d)$ 上若使用同一子密钥（SK）或具有固定密钥差分的子密钥（RK），只需取对应兼容集合的交集[cite: 6]：

- **SK：** $H = H^{(a,b)} \cap H^{(c,d)}$；
- **RK：** 若两边的轮密钥差分为 $\Delta_{\mathrm{key}}$，检查各自轨迹满足方程并要求子密钥赋值符合 $\Omega_K$ 的联合映射关系[cite: 6]。
- **提前终止（Early Abort）：** 从最靠近明文的一轮开始，逐 S 盒位置检查兼容集合；**一旦某个位置交集为空，立刻放弃当前分支并跳向下一组候选或下一个四元组**，无需再计算后续轮次[cite: 6]。
- **状态依赖与去重计数：**
  - 多轮扩展（如 2 轮）中，第 2 轮输入状态往往依赖第 1 轮已猜出的子密钥（包括某些不参与第 1 轮差分过滤、却影响线性层扩散的半字节），必须按轮保持这种树状依赖[cite: 6]；
  - 对通过全部 $E_b$ 校验的每个可实现明文侧投影 $\gamma_b \in \Gamma_b$，将其计数器 `Counter[γ_b]` 加 1。**注意去重规则：** 同一个四元组 $q$ 对同一个投影 $\gamma_b$ 最多只计一次[cite: 6]（在单密钥简单树状搜索下通常天然唯一；在相关密钥多见证下须确保按去重投影编号计票）。
- **过滤率验证：** 在随机错误四元组下，两条边到达精确 $\alpha$ 的已知条件共提供约 $2r_b$ 比特的等价过滤（两条边各自还需匹配自由度 $r_b$ 比特）。因此每个错误四元组平均让单个错误候选投影通过的概率约为 $2^{-2r_b}$。据此检查计数器期望：
  - 对任意错误投影：每组结构有 $B^2 \cdot 2^{-(n-r_b)}$ 个四元组，乘以通过率 $2^{-2r_b}$，期望加票数为 $B^2 \cdot 2^{-(n-r_b)} \cdot 2^{-2r_b} = B \cdot 2^{-n}$；累计 $y$ 组结构后，每个错误候选的总期望票数为 $A \cdot 2^{-n}$。
  - 对正确投影：因为 $A$ 个精确入口对满足核心区分器概率 $P_B$，正确候选的总期望票数为 $\mu = A \cdot P_B$。
  - 于是**信噪比**恰为 $S_N = \mu / (A \cdot 2^{-n}) = 2^n P_B$！

#### 步骤 5：候选排名保留（或阈值筛选）

全部 $y$ 组结构处理完毕后，内存中保存着计数表 `Counter`（未出现的投影视为零分，可隐式处理以省内存）[cite: 6]。有两种标准筛选规则：

- **排名规则（Ranking / Advantage** **$h$）：** 将全体 $|\Gamma_b|$ 个候选按计票降序排列（同分按固定字典序打破），保留排在最前面的 $N_{\mathrm{keep}} = \max\{1, \lceil |\Gamma_b| \cdot 2^{-h} \rceil\}$ 个候选，其中 $h \ge 0$ 称为**优势度（Advantage）**[cite: 6]。例如 $h=20$ 表示过滤掉约 $1-2^{-20}$ 的错误子密钥。
- **阈值规则（Threshold** **$\tau$）：** 预先设定整数门槛 $\tau$（如 $\tau = 2$），仅保留所有满足 $\operatorname{Counter}[\gamma_b] \ge \tau$ 的候选；保留数量为随机变量[cite: 8]。

#### 步骤 6：主密钥原像枚举与完整验证

- **具体操作：** 对步骤 5 存活的每个子密钥投影 $\gamma_b \in \Gamma_{\mathrm{keep}}$：
  1. 求出全部能通过密钥编排生成该 $\gamma_b$ 的主密钥原像 $\mathcal{K}(\gamma_b)$（在单密钥线性编排下，即把剩余 $k - m_b$ 比特全部遍历；在非线性编排下，利用可逆密钥更新方程反解或借助轨道分解/约束求解枚举全部合法原像）[cite: 6]；
  2. 用**未参与计数**的若干组明密文对（通常需要 $\lceil k/n \rceil$ 组，例如 $n=64, k=128$ 时取 2～3 组）执行完整的 $E_K$ 加密验证；
  3. 当某主密钥通过全部验证记录后，输出恢复结果。
- **为什么要预留额外验证记录？** 如果数据量接近全码本，不能随意假设总能再找到未用过的明密文；同时，仅靠 1 对 64 比特明密文验证 128 比特密钥时，随机错误密钥通过的概率是 $2^{-64}$，仍有约 $2^{128-64} = 2^{64}$ 个假阳性，通常需要至少 2～3 对独立明密文才能把误报压至接近零。

### 3.3 单侧扩展复杂度公式汇总（SK 与 RK）

令信号期望 $\mu = A \cdot P_B$，则 $A = \mu P_B^{-1}$：

- **数据复杂度：** $D_{\mathrm{total}} = 4A = 4\mu P_B^{-1}$（当 $t_b \neq 0$ 时 SK 同样每无序对 2 加 2 解；若 $y$ 需向上取整为整数结构，则以实际 $y$ 重算）。
- **时间复杂度（折算为目标轮数加密次数）：** $$ T_{\mathrm{Boom,1-side}} = D_{\mathrm{total}} + C_{\mathrm{match}}(\mathbb{E} Q) + \sum_{q\in\mathcal{Q}} C_b(q) + C_{\mathrm{rank}} + \sum_{\gamma_b\in\Gamma_{\mathrm{keep}}}\left[C_{\mathrm{preimage}}(\gamma_b) + |\mathcal{K}(\gamma_b)|c_{\mathrm{verify}}\right]. $$ 其中 $C_{\mathrm{match}}$ 为建桶与匹配开销（通常与结构总数和输出四元组数 $\mathbb{E} Q$ 线性相关），$C_b(q)$ 为单个四元组的 $E_b$ 局部检查成本（多数在早期即失败），最终恢复项在排名规则下大致随 $|\Omega_K| \cdot 2^{-h}$ 缩放（需核验原像均匀性与生成成本 $C_{\mathrm{preimage}}$）。
- **峰值存储复杂度：** 由于结构顺序处理且四元组流式消耗，峰值存储仅约为单组结构的记录与哈希表大小（每条 $(P, P')$ 占 $2n/8$ 字节，RK 两组表共 $2\cdot B \cdot (n/4)$ 字节）加上计数器表空间： $$ M_{\mathrm{Boom,1-side}} \approx M_{\mathrm{struct}} + M_{\mathrm{ctr}} + M_{\mathrm{work}}. $$

### 3.4 为什么飞去来器在“双侧扩展”下容易撞墙？

当攻击者同时在明文端扩展 $E_b$（$r_b > 0$）和密文端扩展 $E_f$（$r_f > 0$）时，流程发生了本质恶化：

```text
明文端结构 (2^{r_b} 条明文) ──[加密]──► 密文 C^(a)
                                          │
                 但未知 E_f 的子密钥 k_f! │ 无法算出精确的 C^(c)!
                                          ▼
                   必须自适应解密 C^(a) 所在的整个 2^{r_f} 密文结构!
```

- 拿到一条密文 $C^{(a)}$ 后，因为不知道密文侧子密钥 $k_f$，攻击者只知道正确返回伙伴 $C^{(c)}$ 一定藏在以 $C^{(a)}$ 固定位置异或 $t_f$ 为标识的**整个** **$2^{r_f}$** **密文结构**里。
- 要不漏掉任何一个精确返回伙伴，平均需要为每个精确入口对配套查询约 $2^{r_f}$ 次解密（前提是尚未撞到全码本重复）。因此从明文端发起需要约 $O(\mu P_B^{-1} \cdot 2^{r_f})$ 次查询；对称地，若从密文端发起并向明文端扩展结构，则需要约 $O(\mu P_B^{-1} \cdot 2^{r_b})$ 次查询。取较便宜的一侧，双侧飞去来器的数据复杂度量级为：

$$D_{\mathrm{Boom,2-side}} = \min\!\left\{2^n,\ \Theta\!\left(\mu P_B^{-1} \cdot 2^{\min(r_b, r_f)}\right)\right\}.$$

（注：此处 $2^n$ 为单密钥全码本上限；在 RK 四密钥下上限为 $4\cdot 2^n$。）一旦核心概率 $P_B$ 接近分组长度上限，即使只扩展 1 轮（$\min(r_b, r_f)$ 哪怕只有 8～16 比特），$\mu P_B^{-1} 2^{\min(r_b, r_f)}$ 也很容易达到或超过 $2^n$，从而使双侧飞去来器失效。这正是需要转入 **Rectangle 攻击**的根本原因 `[@YangEtAl2024OptimizingRectangleBoomerang]`[cite: 9]。

------

## 4. 矩形（Rectangle）密钥恢复详细策略（CP 模型）

Kelsey 等 `[@KelseyKohnoSchneier2000Amplified]` 与 Biham 等 `[@BihamDunkelmanKeller2001Rectangle]` 提出了仅需**选择明文（CP）*****\*查询的矩形攻击\**** ***\*`[@BihamDunkelmanKeller2001Rectangle]`\*******\*[cite: 3, 4]。其核心妙处在于：不再在密文端做自适应修改和解密，而是同时加密大量明文，然后\******在电脑本地“事后配对”**，看哪些密文恰好凑成输出差分 $\delta$。

### 4.1 矩形四元组直觉与 $2^{-n}$ 碰撞代价

```text
   明文对 (a,b):  P^(a) ──[E_b]──► X_in^(a) ──┐
                  P^(b) ──[E_b]──► X_in^(b)   │ 入口差分 = alpha
                                              ▼
                                          [加密 E_d] ──► (a,b) 产出一对中间状态
                                              ▲
                                              │ 交叉碰撞: 概率约 2^{-n} * P_B
                                              ▼
                                          [加密 E_d] ──► (c,d) 产出一对中间状态
                                              ▲
   明文对 (c,d):  P^(c) ──[E_b]──► X_in^(c)   │ 入口差分 = alpha
                  P^(d) ──[E_b]──► X_in^(d) ──┘
                                              │
                                              ▼ (经过 E_f)
                          要求交叉密文差分 (a,c),(b,d) ∈ V_f
```

- **与飞去来器的根本交换：**
  - 在飞去来器中，你**强制** $C^{(c)} = C^{(a)}\oplus \delta$，所以只要命中核心区分器就返回（概率 $P_B$）。
  - 在矩形攻击中，两个独立的明文对 $(a,b)$ 和 $(c,d)$ 各自加密后，其核心出口状态 $X_{\mathrm{out}}^{(a)}$ 与 $X_{\mathrm{out}}^{(c)}$ **碰巧**相差 $\delta$ 的概率在理想随机模型下只有 $2^{-n}$，因此每组精确入口配对形成正确四元组的概率降至： $$ P_R = 2^{-n} P_B. $$
  - 但**惊喜在于组合数是平方级的！** 若你查询了 $D$ 条明文，大约有 $O(D)$ 个精确入口对，两两组合就有 $O(D^2)$ 个候选配对机会！于是正确四元组期望变成 $O(D^2 \cdot 2^{-n} P_B)$，反解数据量只需 **$D = O(\sqrt{\mu \cdot 2^n P_B^{-1}})$**——而且**无论** **$E_b, E_f$** **各扩展多少轮，只要明文结构覆盖范围允许，数据复杂度几乎不再随** **$r_b, r_f$** **指数膨胀！**

### 4.2 基础数据收集与正确信号期望推导

#### 步骤 1：构造完整明文结构并执行 CP 查询

- **SK 情形：** 按明文端掩码 $\pi_b(\cdot)$ 选取 $y$ 对配套结构 $\{z, z\oplus t_b\}$（若 $t_b = 0$ 则选 $y$ 个单结构），每个结构含 $B = 2^{r_b}$ 条明文，总查询量为 $D = 2yB$（或 $yB$）。由于映射 $\psi_K$ 是无固定点对合，这 $D$ 条明文中恰好包含 **$A = D/2$** **个互不相交的无序精确入口对**[cite: 6]。
  - 任选两个不同的无序精确入口对 $\{a,b\}$ 和 $\{c,d\}$，可以构成 **2 种**不同的交叉方向配对（$a\leftrightarrow c, b\leftrightarrow d$ 或 $a\leftrightarrow d, b\leftrightarrow c$）。故正确信号四元组期望为[cite: 4, 6]： $$ \mu_{\mathrm{SK}} = 2\binom{D/2}{2}\cdot 2^{-n} P_B \approx D^2 \cdot 2^{-(n+2)} P_B \implies D_{\mathrm{SK}} \approx 2\sqrt{\mu_{\mathrm{SK}}\cdot 2^n P_B^{-1}}. $$
- **RK 情形：** 在四个相关密钥 $K^{(a)}, K^{(b)}, K^{(c)}, K^{(d)}$ 下各查询 $D = yB$ 条明文（若 $t_b \neq 0$，$(a,c)$ 取标签 $z$ 的结构，$(b,d)$ 取 $z\oplus t_b$ 的结构），**总查询量为** **$D_{\mathrm{total}} = 4D$**[cite: 4, 6]。两组 $(a,b)$ 与 $(c,d)$ 各有恰好 $D$ 个精确入口对；因为四条轨迹密钥标签各不相同、交叉方向已固定，组合数恰为 $D^2$，故信号期望为[cite: 6]： $$ \mu_{\mathrm{RK}} \approx D^2 \cdot 2^{-n} P_B \implies D \approx \sqrt{\mu_{\mathrm{RK}}\cdot 2^n P_B^{-1}},\qquad D_{\mathrm{total}} = 4D \approx 4\sqrt{\mu_{\mathrm{RK}}\cdot 2^n P_B^{-1}}. $$

### 4.3 关键分化：三种候选四元组生成与密钥猜测策略

在矩形攻击中，**步骤 2 与步骤 3（生成上方向对 → 密文侧连接出四元组）是整个攻击最大的性能和存储瓶颈**。根据 $k_b, k_f$ 的大小与结构，学术界通常在三种执行范式间权衡 `[@SongEtAl2022OptimizingRectangle;@YangEtAl2024OptimizingRectangleBoomerang]`[cite: 6, 9]：

#### 策略 A：无预先猜测基线（$k'_b = k'_f = \varnothing$）

最直观、最容易验证正确性的基准方法[cite: 6]：

1. **生成全部结构内候选上方向对：** 不猜任何密钥，只要两条明文位于同一对配套结构内就输出为一个候选对。
   - **SK：** $N_P = y B^2 = D\cdot 2^{r_b - 1}$（$t_b=0$ 时为 $y\binom{B}{2}\approx D\cdot 2^{r_b - 1}$），筛选前不共享消息的带方向组合数为 $N_{\mathrm{pre}} = 2\left[\binom{N_P}{2} - D\binom{B}{2}\right] \approx D^2\cdot 2^{2r_b - 2}$[cite: 6]。
   - **RK：** $|\mathcal{S}_{ab}| = |\mathcal{S}_{cd}| = yB^2 = D\cdot 2^{r_b}$，组合数为 $D^2\cdot 2^{2r_b}$[cite: 6]。
2. **按密文固定掩码做** **$2(n-r_f)$** **比特碰撞连接：** 对上方向对 $(u,v)$ 建立索引键 $(\pi_f(C^{(u)}), \pi_f(C^{(v)}))$（长度 $2(n-r_f)$ 比特），寻找与其异或 $(t_f, t_f)$ 相等的另一上方向对（SK 下还需检查交换字段匹配与排除共享明文），**允许跨不同明文结构匹配**，输出初步四元组集合 $\mathcal{Q}_0$[cite: 6]。在均匀随机碰撞模型下： $$ \mathbb{E} Q_{0,\mathrm{SK}} \approx D^2 \cdot 2^{2r_b + 2r_f - 2n - 2},\qquad \mathbb{E} Q_{0,\mathrm{RK}} \approx D^2 \cdot 2^{2r_b + 2r_f - 2n}. $$
3. **事后联合筛选与桥接：** 对每个 $q \in \mathcal{Q}_0$ 依次执行 $E_f$ 与 $E_b$ 的逐位置 DDT 兼容筛选（按前文 $H^{(u,v)}$ 交集与提前终止规则）；若 $k_b, k_f$ 之间存在代数桥接关系（例如某些轮密钥半字节可由另一侧半字节通过密钥编排消元得到），仅保留满足桥接等式的组合并去重计票[cite: 6]。

- **优缺点：** 无需重复扫描数据；但当 $r_b + r_f$ 较大时，$N_P$ 级的消息对存储和 $\mathbb{E} Q_0$ 级的四元组输出极易突破 $2^n$ 乃至 $2^k$，成为致命瓶颈[cite: 6]。

#### 策略 B：明文侧预先猜测（$k'_b \neq \varnothing$，适用于 $m_b$ 较小）

当明文端扩展轮数较短（例如 1 轮）、所需子密钥位宽 $m_b$ 较小（例如 16～24 比特）时，把 $k_b$ 提到连接**之前**枚举，收益极其显著：

1. **外层顺序循环遍历全部** **$g_b \in \Gamma_b$**（SK 下为全部 $2^{m_b}$ 种赋值；处理完一个 $g_b$ 后立刻释放其内存）。
2. **部分加密并精确配对：** 对当前 $g_b$，把已查询的每条明文 $P$ 经过 $E_b$ 前向部分加密（只算影响 $\alpha$ 检验的少量 S 盒），提取 $r_b$ 比特（或 $m_b$ 比特）的入口状态标签 $\tau_b(P; g_b)$。因为在结构内自由比特一一对应到核心入口状态，每条明文在配套结构中**恰好只有一个满足核心差分** **$\alpha$** **的唯一精确伙伴**！借助直接寻址表或哈希表，在 $O(D)$ 时间内即可精确抽出 $A$ 个消息对（SK 为 $D/2$ 个，RK 各组为 $D$ 个），彻底避免了 $O(D\cdot 2^{r_b})$ 的冗余消息对存储和输出。
3. **密文侧碰撞连接：** 对这仅有的 $A$ 个精确消息对建立 $2(n-r_f)$ 比特密文掩码索引并匹配。每个 $g_b$ 产生的四元组期望骤降为： $$ \mathbb{E} Q_{\mathrm{SK}}(g_b) \approx \frac{D^2}{4}\cdot 2^{-2(n-r_f)} = D^2\cdot 2^{2r_f - 2n - 2},\qquad \mathbb{E} Q_{\mathrm{RK}}(g_b) \approx D^2\cdot 2^{2r_f - 2n}. $$ 累计全部 $|\Gamma_b|$ 个猜测的总四元组数仅约为 $|\Gamma_b|\cdot \mathbb{E} Q(g_b)$——当 $m_b < 2r_b$ 时，这比策略 A 节省了 $2^{2r_b - m_b}$ 倍的四元组处理量，且峰值消息对存储从 $O(D\cdot 2^{r_b})$ 骤降至 $O(D)$！
4. **密文侧筛选与局部计数：** 对输出四元组仅需执行 $E_f$ 筛选（不再重复检查 $E_b$），更新当前 $g_b$ 对应的局部计数器表并保留高分候选，进入下一个 $g_b$。

#### 策略 C：密文侧预先猜测与精确边界签名（$k'_f \neq \varnothing$，适用于 $r_f$ 较大但 $N_{\Gamma_f}$ 可控）

当密文侧扩展较宽、无密钥掩码过滤太弱（导致 $\mathbb{E} Q_0$ 巨大），但密文侧可实现联合投影总数 $N_{\Gamma_f}$ 相对不大时，可以把 $k_f$ 移到连接**之前**，并将复杂的密文端多轮精确检查压缩成一个可查表的**边界签名**[cite: 6]：

1. **定义紧凑边界签名** **$\sigma_u(C; \gamma)$：** 固定一个密文侧投影 $\gamma \in \Gamma_f$ 后，对轨迹 $u$ 的每条密文 $C$ 按 $E_f^{-1}$ 逐层逆推至核心出口，把外部掩码固定分量 $\pi_f(C)$ 与所有检查所需的中间逆推分量拼接成一个 $s_{\mathrm{sig}}$ 比特的整数签名 $\sigma_u(C; \gamma)$（当所选分量恰好能够反解全部 $n$ 比特密文时，$s_{\mathrm{sig}} = n$，该签名还是密文空间上的**双射**）[cite: 6]。同时构造目标签名差分 $\beta$（包含 $t_f$、核心出口差分 $\delta$ 对应已计算分量以及零差分校验位），使得对每条下方向边 $(u,v)$ 严格满足： $$ \sigma_u(C^{(u)}; \gamma) \oplus \sigma_v(C^{(v)}; \gamma) = \beta \quad\Longleftrightarrow\quad X_{\mathrm{out}}^{(u)} \oplus X_{\mathrm{out}}^{(v)} = \delta. $$
2. **外层顺序遍历** **$\gamma \in \Gamma_f$：**
   - 为全部查询记录计算一次签名（SK 计算 $D$ 次，RK 计算 $4D$ 次）；
   - 为候选上方向消息对建立长度高达 $2s_{\mathrm{sig}}$ 比特的连接键（对 $(a,b)$ 建键 $(\sigma_a, \sigma_b)$，对 $(c,d)$ 建键 $(\sigma_c\oplus\beta, \sigma_d\oplus\beta)$），通过哈希分桶或排序连接输出精确出口匹配集合 $\mathcal{Q}_f(\gamma)$[cite: 6]；
   - 对每个 $q \in \mathcal{Q}_f(\gamma)$，只需枚举 $\mathcal{G}(\gamma)$ 中的明文侧补全并检验 $E_b$，然后更新计数。
3. **计数等价性与权衡提醒：**
   - 由于每个联合投影 $g \in \mathcal{G}$ 唯一归属于 $\gamma = \pi_{\mathrm{key},f}(g)$，且签名条件与精确出口检查充要等价，策略 C 与策略 A 接受的 $(q, g)$ 集合完全一致，严格保持 $\operatorname{Count}_{\mathrm{opt}}(g) = \operatorname{Count}_{\mathrm{base}}(g)$（不依赖均匀碰撞假设）[cite: 6]。
   - 在双射签名（$s_{\mathrm{sig}} = n$）的联合均匀碰撞模型下，单个 $\gamma$ 输出的四元组期望从 $\mathbb{E} Q_0$ 骤降至： $$ \mathbb{E} Q_f(\gamma) \approx \begin{cases} D^2\cdot 2^{2r_b - 2n - 2} & (\text{SK}),\ D^2\cdot 2^{2r_b - 2n} & (\text{RK}). \end{cases} $$
   - **务必核算隐藏开销！** 签名连接虽然大幅压低了四元组输出量，但它把**签名计算**与**消息对建表/连接**重复执行了 $N_{\Gamma_f}$ 次[cite: 6]；在总时间评估中必须把 $N_{\Gamma_f}\cdot 4D c_\sigma$ 和 $N_{\Gamma_f}\cdot C_{\mathrm{build}}(2D\cdot 2^{r_b})$ 如实计入，避免只盯着单一输出项产生乐观误判[cite: 6]。

### 4.4 统一时间与峰值存储核算公式（五阶段法）

为防止遗漏任何阶段，推荐以“一次目标轮数完整加密”为统一时间单位，将矩形攻击总时间拆分为五项之和（$T_{\mathrm{total}} = T_0 + T_1 + T_2 + T_3 + T_4$）[cite: 6]：

- **$T_0$（在线数据查询）：** SK 为 $D$（外加少量验证记录 $v$），RK 为 $4D$[cite: 6]。
- **$T_1$（预先猜测与部分加解密）：** 策略 A 为 $0$；策略 B 为 $|\Gamma_b|\cdot D c_{\mathrm{enc},b}$；策略 C 为 $C_{\mathrm{gen},f} + N_{\Gamma_f}\cdot D_{\mathrm{total}} c_\sigma$[cite: 6]。
- **$T_2$（消息对生成、建索引与碰撞输出）：** 包括生成消息对、建立哈希/排序索引（若使用排序索引需计入 $O(N_P\log N_P)$ 比较开销）、扫描匹配桶及单次四元组输出成本 $c_{\mathrm{emit}} Q$[cite: 6]。
- **$T_3$（剩余轮筛选、计数更新与候选排名）：** 包括候选生成、计数器初始化、每个存活四元组的逐层 DDT 检查成本、桥接检查、计数器更新以及全量排名/零分补足与分组[cite: 6]。
- **$T_4$（主密钥原像恢复与最终验证）：** 对每个存活投影 $g \in \mathcal{G}_{\mathrm{keep}}$ 累加原像生成开销 $C_{\mathrm{preimage}}(g)$ 与完整加密验证开销 $|\mathcal{K}(g)|c_{\mathrm{verify}}$[cite: 6]。

**存储复杂度（以字节计）*****\*应取运行全周期内的\******同时驻留峰值**[cite: 6]：

$$M = \max_{\tau}\bigl\{M_{\mathrm{data}}(\tau) + M_{\mathrm{cache}}(\tau) + M_{\mathrm{pair}}(\tau) + M_{\mathrm{ctr}}(\tau) + M_{\mathrm{work}}(\tau)\bigr\}.$$

其中每条 $(P,C)$ 记录占 $2n/8$ 字节；若显式保存消息对索引表，每条记录需保存两个数据编号（如各 64 比特）与索引/签名键，例如 128 比特键加双 64 比特编号共 32 字节；计数器表若全量打包需 $\lceil N_G(\text{投影位宽} + \text{计数位宽})/8\rceil$ 字节，若稀疏存储则按非零项数 $Z$ 计费；分阶段顺序释放内存可有效压低峰值，但若采用分块或外存处理则须同时把重复扫描和 I/O 代价计入时间[cite: 6]。

------

## 5. 统计信号模型、成功概率与低计数警示

为什么往往只需捕获 **$\mu = 1$** **到** **$4$** **个**正确四元组，就能在数以万亿计的错误子密钥里挑出真钥匙？理解以下三个统计量即可：

### 5.1 信号概率、噪声概率与信噪比 $S_N$

- **正确候选（Signal）：** 在矩形平均模型下，每对精确入口组合触发核心碰撞的概率为 $P_R = 2^{-n} P_B$；单侧飞去来器下每对精确入口对触发返回的概率为 $P_B$。给定目标组合数，正确候选计数均值为 $\mu$。
- **错误候选（Noise）：** 使用错误子密钥相当于经过随机置换，在矩形（$2n$ 比特双边约束）与完备筛选的单侧飞去来器（$n$ 比特约束）下，每组组合让单个错误候选加票的基准概率分别为 $P_{\mathrm{rand}} = 2^{-2n}$ 和 $P_{\mathrm{rand}} = 2^{-n}$[cite: 6]。
- **信噪比（Signal-to-Noise Ratio）：** $$ S_N = \frac{P_R}{P_{\mathrm{rand}}} = 2^n P_B. $$ **直观数值算例：** 假设分组长度 $n=64$、核心概率 $P_B = 2^{-56}$，则矩形攻击下 $P_R = 2^{-120}$、$P_{\mathrm{rand}} = 2^{-128}$，信噪比 $S_N = 2^8 = 256$[cite: 6]。当设计数据量使 $\mu = 1$ 时，正确密钥平均得分是 **1**，而任意一个错误密钥平均得分只有 **$1/256 \approx 0.0039$**！因此即使正确密钥只“中了 1 票”，超过 99.6% 的错误密钥都还是 0 票，正确密钥自然会跃升到极其靠前的排名位置！

### 5.2 两种标准成功概率公式

1. **Selçuk 排名近似公式（配合排名规则 / 优势度** **$h$）** `[@Selcuk2008SuccessProbability]`[cite: 6, 9]： 在候选计数近似服从正态分布、错误候选同质且相互独立的假设下，保留比例为 $\rho = N_{\mathrm{keep}}/N_G \approx 2^{-h}$ 时，正确投影进入保留集合的概率近似为[cite: 6]： $$ P_S \approx \Phi!\left(\frac{\sqrt{\mu S_N} - \Phi^{-1}(1 - \rho)}{\sqrt{S_N + 1}}\right), $$ 其中 $\Phi$ 为标准正态分布累计函数。仍以 $S_N = 256, \mu = 1, h = 20$（$\rho \approx 2^{-20}, \Phi^{-1}(1-2^{-20})\approx 4.7630$）为例，代入可得 $P_S \approx \Phi((16 - 4.7630)/\sqrt{257}) \approx 75.83\%$[cite: 6]。若提高数据量使 $\mu = 4$（数据仅增至 2 倍），$\sqrt{\mu S_N}$ 翻倍为 32，成功概率会急剧升至接近 95% 以上。
2. **Poisson 阈值公式（配合固定计数阈值** **$\tau$）**[cite: 8]： 在低计数场景（$\mu$ 仅个位数）中，用 Poisson 分布刻画离散加票更为直观：正确候选计数近似 $\operatorname{Poisson}(\mu)$，每个错误候选计数近似 $\operatorname{Poisson}(\mu/S_N)$。若保留规则为“计数 $\ge \tau$”，则[cite: 8]： $$ P_{\mathrm{keep,true}} \approx 1 - \sum_{i=0}^{\tau-1} e^{-\mu}\frac{\mu^i}{i!},\qquad \mathbb{E} N_{\mathrm{keep,wrong}} \approx (N_G - 1)\left(1 - \sum_{i=0}^{\tau-1} e^{-\mu/S_N}\frac{(\mu/S_N)^i}{i!}\right). $$ 例如取 $\mu = 4, \tau = 2$ 时，正确密钥至少中 2 票的概率为 $1 - 5e^{-4} \approx 90.84\%$；而当 $S_N = 2^{16}$ 时，单个错误密钥误中 2 票的概率约为 $(\mu/S_N)^2 / 2 = 2^{-29}$[cite: 8]。

### 5.3 模型假设与常见误区警示

初学者在评估论文结果时，应重点核查以下五点，避免把近似模型误当成无条件定理：

1. **低计数近似误差：** 当 $\mu \approx 1$ 时，正态近似与离散真实分布之间可能存在不可忽视的偏差，并列（tie）排序规则会直接影响实际保留率[cite: 6]。
2. **错误候选非均匀与相关性：** 某些错误密钥可能只改动了 1 个不影响关键传播的半字节（与正确密钥高度重合），其误报率会显著高于平均噪声 $\mu/S_N$[cite: 8]。
3. **密钥权重不要重复扣算：** 在相关密钥弱密钥分析中，密钥编排 S 盒转移条件决定了哪些主密钥属于 $\Omega_K$，一旦密钥固定并满足条件，重选明文不会重新抽取密钥侧概率事件；但在把路径权重拆为数据权重与密钥权重后，必须明确区分“条件于 $K\in\Omega_K$ 的域内概率 $P_B^{\mathrm w}$”与“全密钥空间下的返回概率 $(|\Omega_K|/2^k)P_B^{\mathrm w}$”[cite: 8]。
4. **单位换算透明性：** 比较时间复杂度与穷举基准时，不能把“一次 S 盒查表”或“一次哈希表访存”不加折算地等同于“一次完整 $R$ 轮加密”，也不能忽略显式消息对建表和四元组输出的带宽/时间开销[cite: 6]。
5. **有效攻击判定标准：** 一个完整可声称“有效密钥恢复”的结果，通常需要同时满足：(a) 数据复杂度低于全码本（SK 下 $D < 2^n$，RK 下单密钥查询 $< 2^n$）；(b) 在同一运算模型下，涵盖全部阶段的总时间复杂度 $T_{\mathrm{total}}$ 严格低于相应穷举基准（全空间为 $2^k$，弱密钥域/固定差分域为 $|\Omega_K|$）；(c) 明确给出峰值存储与成功概率估计条件。

------

## 6. 全策略横向对比与选型指南

下表在相同分组长度 $n$、主密钥长度 $k$、核心概率 $P_B$、目标信号期望 $\mu$ 及同域规模 $|\Omega_K|$ 下，统一对比两类攻击与各执行策略（复杂度式均以渐近主导项表达，精确常数与假设条件见第 3～5 节）：

| **攻击模型与策略**                | **查询模型** | **密钥环境** | **总数据复杂度 $D_{\mathrm{total}}$**               | **候选四元组规模（期望）**                             | **典型优势**                                 | **典型瓶颈 / 局限**                                 |
| --------------------------------- | ------------ | ------------ | --------------------------------------------------- | ------------------------------------------------------ | -------------------------------------------- | --------------------------------------------------- |
| 飞去来器（单侧，$r_f=0$）         | ACPC         | SK / RK      | $4\mu P_B^{-1}$                                     | $y\cdot 2^{3r_b-n}$（结构内）                          | 无 $2^{-n}$ 碰撞惩罚；逐结构释放内存，存储低 | 需要自适应解密预言机；只能向一侧扩展轮数            |
| 飞去来器（双侧，$r_b,r_f>0$）     | ACPC         | SK / RK      | $\min\{2^n,\Theta(\mu P_B^{-1}2^{\min(r_b,r_f)})\}$ | 依赖解密结构覆盖范围                                   | 理论可增轮数                                 | 极易触及 $2^n$ 全码本上限                           |
| 矩形（策略 A：无预猜基线）        | CP           | SK           | $\approx 2\sqrt{\mu 2^n P_B^{-1}}$                  | $\approx D^2 2^{2r_b+2r_f-2n-2}$                       | 仅需 CP；逻辑简单、适合作为等价验证基准      | 宽扩展下 $N_P$ 存储与 $Q_0$ 输出易爆炸              |
| 矩形（策略 A：无预猜基线）        | CP           | RK           | $\approx 4\sqrt{\mu 2^n P_B^{-1}}$                  | $\approx D^2 2^{2r_b+2r_f-2n}$                         | 仅需 CP；可跨结构碰撞                        | 同上；四轨迹子密钥强耦合需在 $\mathcal{G}$ 上筛选   |
| 矩形（策略 B：明文侧预猜 $k'_b$） | CP           | SK / RK      | 同对应矩形基准                                      | $|\Gamma_b|\cdot D^2 2^{2r_f-2n(-2)}$                  | 直接提取 $A$ 个精确对，消息对存储降至 $O(D)$ | 要求 $m_b$ 或 $|\Gamma_b|$ 足够小，否则外层循环过大 |
| 矩形（策略 C：密文侧预猜+签名）   | CP           | SK / RK      | 同对应矩形基准                                      | $N_{\Gamma_f}\cdot D^2 2^{2r_b-2s_{\mathrm{sig}}(-2)}$ | 与基线严格计数等价，大幅削减输出四元组数     | 签名计算与消息对建表须重复执行 $N_{\Gamma_f}$ 次    |

**快速选型决策顺序：**

1. 若允许 **ACPC** 且目标是在更低数据、时间、存储下攻破尽量多轮数 $\rightarrow$ 优先考察**单侧扩展飞去来器**（$r_f=0$ 或 $r_b=0$）。
2. 若仅允许 **CP**，或目标是在双侧扩展下突破 $2^n$ 码本墙以覆盖更多轮数 $\rightarrow$ 采用**矩形攻击**。
3. 在矩形攻击内部：若 $m_b$（或 $m_f$）很小，优先使用**策略 B**（提前配对消除冗余对）；若两端扩展都较宽但某侧联合投影数 $N_{\Gamma_f}$ 可控，优先引入**策略 C** 的精确边界签名压缩四元组输出，并同步核算重复建表成本与原像恢复成本。

------

## 7. 实例映射示意（以轻量级密码 Splight 为参照）

为帮助读者把上述抽象符号与真实密码参数对应起来，下表列出本文在 Splight（$n=64, k=128$，S–P–S 轮函数、含 S 盒非线性密钥编排）上的典型映射参数：

- **SK 14 轮矩形基线（策略 A，2+10+2）：** 基于 10 轮 $(3,4,3)$ 区分器[cite: 5]，$r_b=r_f=48$，子密钥位宽 $m_b=52, m_f=48$，非线性桥接消去 1 个半字节后名义空间 $N_c=2^{96}$；在 $P_B=2^{-58}, \mu\approx 1$ 下 $D=2^{62}$，产生 $N_P=2^{109}$ 候选对与 $\mathbb{E}Q\approx 2^{186}$ 初步四元组，远超 $2^{128}$[cite: 6]。
- **SK 13 轮矩形优化（策略 B，1+10+2）：** 同一 10 轮核心改为明文端扩 1 轮（$r_b=20, m_b=20$）、密文端扩 2 轮（$r_f=48, m_f=48$）；预先猜测 $k'_b = RK_0[I_0]$（20 比特）即可在 $O(D)$ 时间内定位精确入口对，在 $D=2^{62}$（$P_B=2^{-58}$）下累计输出总四元组骤降至 $2^{110}$（外部聚类口径 $P_B\approx 2^{-53.27}$ 下数据量降至 $D\approx 2^{59.64}$、总四元组约 $2^{105.28}$）[cite: 10]。
- **RK 22 轮矩形优化（策略 C，2+18+2）：** 基于 COPT 新路径 18 轮 $(8,2,8)$ 区分器[cite: 11]，$r_b=32, r_f=40$，每轨 18 个半字节（72 比特，四轨显式 288 比特）；借助模 4 轨道不变量对核心轨道 $\mathcal{F}_0$ 执行无损精确枚举，得出固定最优主密钥差分对下 $|\Omega_K|=2^{110}$、$N_G\le 2^{58}$、$N_{\Gamma_f}\le 3\cdot 2^{36}\approx 2^{37.58}$[cite: 14]。在 $P_B=2^{-56}, s=1$ 下 $D=2^{60}$（总查询 $4D=2^{62}$），64 比特双射边界签名将单候选输出从 $\mathbb{E}Q_0\approx 2^{136}$ 压至 $2^{56}$，签名计算（$\le 2^{99.58}$）、总输出（$\le 2^{93.58}$）与明文检查（$\le 2^{114}$）均低于 $2^{128}$，当前瓶颈收敛于重复建表项 $N_{\Gamma_f}\cdot 2^{93}\le 2^{130.58} c_{\mathrm{pair}}$[cite: 6, 14]。
- **单侧飞去来器参照（ACPC）：** 在相同核心与 $P_B$ 口径下，SK 12 轮（`2+10+0`）无需碰撞损耗，达 $\mu=1$ 仅需 $D_{\mathrm{total}}=2^{60}$、峰值存储约 $2^{53}$ 字节、主导恢复量（$h=20$）约 $2^{108}$；RK 20 轮（`2+18+0`）仅需 $D_{\mathrm{total}}=2^{58}$、候选四元组 $2^{56}$、峰值存储约 $2^{37}$ 字节，在 $h=20$ 且原像均匀假设下恢复量约 $2^{90} < 2^{110}$[cite: 6, 14]。

------

## 8. 参考文献说明

以下文献均与本说明文件中的核心概念、流程及建模框架直接对应，引用键沿用项目统一书目库 `references.bib`（完整卷期与 DOI 见该文件；个别条目当前无本地 PDF 副本，终稿前需复核书目字段）[cite: 9]：

- **飞去来器、放大飞去来器与矩形基础构造：**
  - `[@Wagner1999Boomerang]` — *The Boomerang Attack* (1999)：提出飞去来器攻击与 $p^2q^2$ 基本概率模型。
  - `[@KelseyKohnoSchneier2000Amplified]` — *Amplified Boomerang Attacks Against Reduced-Round MARS and Serpent* (2000)：将 ACPC 放宽至选择明文设定。
  - `[@BihamDunkelmanKeller2001Rectangle]` — *The Rectangle Attack—Rectangling the Serpent* (2001)：系统提出矩形四元组构造与 $2^{-n}p^2q^2$ 估计。
  - `[@BihamDunkelmanKeller2005Kasumi]` — *A Related-Key Rectangle Attack on the Full KASUMI* (2005)：将矩形攻击推广至相关密钥环境。
  - `[@KimEtAl2012RelatedKey]` — *Related-Key Boomerang and Rectangle Attacks: Theory and Experimental Analysis* (2012)：奠定四密钥相关密钥飞去来器与矩形攻击理论基础[cite: 9]。
- **三明治框架、相容性与连接表工具：**
  - `[@DunkelmanKellerShamir2010Kasumi]` — *A Practical-Time Related-Key Attack on the KASUMI Cryptosystem Used in GSM and 3G Telephony* (2010)：提出 $E_1\circ E_m\circ E_0$ 三明治划分。
  - `[@Murphy2011Return]` — *The Return of the Cryptographic Boomerang* (2011)：揭示上下路径不独立导致的切换不兼容风险。
  - `[@CidEtAl2018BCT]` — *Boomerang Connectivity Table: A New Cryptanalysis Tool* (2018)：提出 BCT 量化单层 S 盒切换效应。
  - `[@SongQinHu2019BCTRevisited]` — *Boomerang Connectivity Table Revisited. Application to SKINNY and AES* (2019)：拓展多轮连接分析。
  - `[@BoukerrouEtAl2020FBCT]` — *On the Feistel Counterpart of the Boomerang Connectivity Table: Introduction and Analysis of the FBCT* (2020)：给出 Feistel 结构的 FBCT。
  - `[@KidmoseTiessen2022Formal]` — *A Formal Analysis of Boomerang Probabilities* (2022)：飞去来器概率形式化分析背景[cite: 9]。
- **通用密钥恢复框架、复杂度优化与统计成功率：**
  - `[@SongEtAl2022OptimizingRectangle]` — *Optimizing Rectangle Attacks: A Unified and Generic Framework for Key Recovery* (2022)：建立矩形攻击通用密钥恢复流程与参数化时间/数据/存储优化框架。
  - `[@YangEtAl2024OptimizingRectangleBoomerang]` — *Optimizing Rectangle and Boomerang Attacks: A Unified and Generic Framework for Key Recovery* (2024, Article 19)：将上述通用框架推广至飞去来器攻击，统一刻画单/双侧扩展与预先猜测策略。
  - `[@Selcuk2008SuccessProbability]` — *On Probability of Success in Linear and Differential Cryptanalysis* (2008)：给出基于优势度 $h$ 的正态排名成功概率近似公式。
  - `[@BariantLeurent2023Truncated]` — *Truncated Boomerang Attacks and Application to AES-Based Ciphers* (2023, EUROCRYPT 2023)：截断飞去来器及结构化密钥恢复联合建模[cite: 9]。
- **自动化建模、非线性密钥编排与同类攻击实例：**
  - `[@HadipourBagheriSong2021Rectangle]` — *Improved Rectangle Attacks on SKINNY and CRAFT* (2021)：结合细化连接表与密钥恢复的自动化矩形攻击案例。
  - `[@QinEtAl2021KeyRecovery]` — *Automated Search Oriented to Key Recovery on Ciphers with Linear Key Schedule: Applications to Boomerangs in SKINNY and ForkSkinny* (2021)：面向密钥恢复的搜索目标建模。
  - `[@HadipourNagelerEichlseder2022Feistel]` — *Throwing Boomerangs into Feistel Structures: Application to CLEFIA, WARP, LBlock, LBlock-s and TWINE* (2022) 与 `[@LallemandMinierRouquette2022WARP]` — *Automatic Search of Rectangle Attacks on Feistel Ciphers: Application to WARP* (2022)：Feistel 结构自动化飞去来器/矩形攻击代表作。
  - `[@DerbezEtAl2022AES]` — *Revisiting Related-Key Boomerang Attacks on AES Using Computer-Aided Tool* (2022) 与 `[@ShiRenChen2026HALFLOOP]` — *Related-Key Boomerang Attacks on Two Larger Variants of HALFLOOP* (2026)：非线性密钥编排联合约束与阶梯切换建模。
  - `[@ZengTanXu2025Improved]` — *Improved Search of Boomerang Distinguishers for Generalized Feistel and Application to WARP* (2025)、`[@WuEtAl2026Lilliput]` — *Improved Search Models of Boomerang Distinguishers and Application to LILLIPUT* (2026) 与 `[@NagelerEtAl2025AutoDiVer]` — *AutoDiVer: Automatically Verifying Differential Characteristics and Learning Key Conditions* (2025)：区分器加权搜索与 SAT 密钥条件提取。
  - `[@LiEtAl2026ESFRectangle]` — 《19 轮 ESF 算法的相关密钥 Rectangle 攻击》(2026)：中文期刊类 Feistel 密码相关密钥矩形攻击流程参照。
  - `[@ZhouEtAl2026Splight]` — *Splight: A Lightweight Block Cipher for Resource-Constrained Embedded Devices* (2026)：第 7 节参照算法 Splight 的原始定义[cite: 9]。
- **待选扩展背景（尚未纳入项目** **`references.bib`****）：**
  - 本地研究资料库 P12《*Key Guessing Strategies for Linear Key-Schedule Algorithms in Rectangle Attacks*》可在进一步讨论“线性密钥编排与非线性密钥编排的猜测策略差异”时按需补录书目信息[cite: 9]。

