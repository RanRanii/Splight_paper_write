# 飞去来器区分器整体概率 $P_B$ 组合与有效密钥域 $\Omega_K$ 条件化通用理论

> **文档定位：** `draft/theory/` 通用方法论文档。本文面向任意 $n$ 比特分组、$k$ 比特主密钥的迭代分组密码（不预先绑定特定算法），先从第一性原理建立**飞去来器（Boomerang）区分器整体概率 $P_B$ 组合、有效主密钥域 $\Omega_K$ 条件化及弱密钥类分析的抽象通用理论**，对文中出现的全部符号与变量作自包含定义；随后分别给出 **单密钥（SK）** 与 **相关密钥（RK）** 的完整具体示例（以 Splight 为例）辅助理解，为区分器评价与密钥恢复复杂度核算提供统一口径规范。
>
> **关联理论与归档文档：**
> - 密钥编排轨道分解理论：[splight_key_schedule_orbit_properties.md](splight_key_schedule_orbit_properties.md)
> - 中间段 $E_m$ 连接概率推导框架：[splight_em_connectivity_derivation_framework.md](splight_em_connectivity_derivation_framework.md)
> - 密钥恢复策略与复杂度模型：[boomerang_rectangle_key_recovery_strategy.md](boomerang_rectangle_key_recovery_strategy.md)
> - 精确计算与聚类验证归档：[em_orbit_theory_copt_20261222/README.md](../../draft_artifact/em_orbit_theory_copt_20261222/README.md)、[external_trail_clustering/README.md](../../draft_artifact/external_trail_clustering/README.md)

---

## 0. 全局符号与变量总表（自包含索引）

为确保本文可独立阅读，下表集中定义正文所涉的全部符号与变量（首次在公式中出现时亦辅以文字说明）：

| 符号 / 变量 | 空间 / 类型 | 完整含义 |
| :--- | :--- | :--- |
| $n,\; k$ | 正整数 | 分组密码的数据分组长度（比特）与主密钥长度（比特） |
| $E_K$ | $\mathbb{F}_2^n \to \mathbb{F}_2^n$ | 在主密钥 $K \in \mathbb{F}_2^k$ 控制下的加密置换；三明治分解记为 $E_K = E_1 \circ E_m \circ E_0$ |
| $E_0,\; E_m,\; E_1$ | 轮段置换 | 三明治分解的上外部段（$r_0$ 轮）、中间过渡段（$r_m$ 轮）与下外部段（$r_1$ 轮），总核心轮数 $R = r_0 + r_m + r_1$ |
| $u \in \{a,b,c,d\}$ | 轨迹标签 | 飞去来器四元组中的四条执行轨迹；上方向配对为 $(a,b),(c,d)$，下方向配对为 $(a,c),(b,d)$ |
| $K,\; K^{(u)}$ | $\mathbb{F}_2^k$ | 未知基准主密钥 $K = K^{(a)}$ 及四条轨迹实际使用的主密钥 $K^{(b)} = K\oplus\Delta K$、$K^{(c)} = K\oplus\nabla K$、$K^{(d)} = K\oplus\Delta K\oplus\nabla K$ |
| $\Delta K,\; \nabla K$ | $\mathbb{F}_2^k$ | 相关密钥攻击中由攻击者指定的上方向、下方向主密钥异或差分（单密钥情形恒取 $\Delta K = \nabla K = 0$） |
| $\Delta\kappa,\; \nabla\kappa$ | $\mathbb{F}_2^k$ | 密钥恢复攻击引入前扩展段 $E_b$ 时，核心区分器 $E_d$ 入口处的密钥状态差分（经前扩展轮密钥编排由 $\Delta K, \nabla K$ 演化而来） |
| $KS^{(i)},\; RK_i^{(u)}$ | 密钥状态 / 轮密钥 | 轨迹 $u$ 在第 $i$ 轮的密钥编排状态与提取出的轮密钥；$\Delta RK_i, \nabla RK_i$ 分别为上、下方向预设轮密钥差分 |
| $P,\; C$ | $\mathbb{F}_2^n$ | 明文输入与密文输出；四元组明文为 $(P^{(a)}, P^{(b)}, P^{(c)}, P^{(d)})$，密文为 $(C^{(a)}, C^{(b)}, C^{(c)}, C^{(d)})$ |
| $\alpha,\; \delta$ | $\mathbb{F}_2^n \setminus \{0\}$ | 核心区分器的固定明文输入差分（上边界）与固定密文输出差分（下边界） |
| $\Delta X_{r_0},\; \nabla X_{r_0+r_m}$ | $\mathbb{F}_2^n \setminus \{0\}$ | 固定中间段边界差分：上段 $E_0$ 出口差分 $\Delta X_{r_0}$ 与下段 $E_1$ 入口差分 $\nabla X_{r_0+r_m}$ |
| $\mathcal{B}(K, P)$ | 布尔事件 | 给定基准主密钥 $K$ 与随机明文 $P$，四元组经由 $E_K$ 发生飞去来器返回（即 $P^{(c)}\oplus P^{(d)} = \alpha$）的完整事件 |
| $P_B(K)$ | $[0, 1]$ | **固定密钥条件返回概率**：固定 $K$ 时对均匀随机明文 $P \xleftarrow{\$} \mathbb{F}_2^n$ 的返回概率 $\Pr_P[\mathcal{B}(K,P)]$ |
| $\mathcal{C}_{\mathrm{KS}}(K)$ | 布尔谓词 | 密钥编排差分实现条件：主密钥四元组 $(K^{(a)},K^{(b)},K^{(c)},K^{(d)})$ 在全部受控轮次上满足预设轮密钥差分转移 |
| $\Omega_K$ | $\subseteq \mathbb{F}_2^k$ | **有效主密钥域（弱密钥类）**：满足 $\mathcal{C}_{\mathrm{KS}}(K)$ 的全体基准主密钥集合 $\Omega_K = \{K \in \mathbb{F}_2^k : \mathcal{C}_{\mathrm{KS}}(K)\}$ |
| $\rho_K$ | $(0, 1]$ | **有效密钥域密度（密钥覆盖率）**：$\rho_K = |\Omega_K| / 2^k$（单密钥与全密钥覆盖情形 $\rho_K = 1$） |
| $W_u^{\mathrm{data}},\; W_u^{\mathrm{key}}$ | 非负实数 | 单条上段特征的数据通路差分权重与密钥编排非线性差分权重；$W_u = W_u^{\mathrm{data}} + W_u^{\mathrm{key}}$ 为联合权重（下段 $W_l^{\mathrm{data}}, W_l^{\mathrm{key}}, W_l$ 同理） |
| $\hat p_{\mathrm{data}},\; \hat q_{\mathrm{data}}$ | $(0, 1]$ | 固定端点与固定轮密钥差分下，上段 $E_0$ 与下段 $E_1$ 的**纯数据差分路径聚类概率**（仅累加 $2^{-W_D}$） |
| $\hat p_{\mathrm{joint}},\; \hat q_{\mathrm{joint}}$ | $(0, 1]$ | 固定端点下，同时包含密钥编排权重 $W_K$ 的**联合差分路径聚类概率**（累加 $2^{-(W_D+W_K)}$） |
| $\theta,\; \pi_{\Omega_K}(\theta)$ | 局部轮密钥 / 分布 | 影响中间段 $E_m$ 返回概率的局部轮密钥分量 $\theta$，及其在 $K \xleftarrow{\$} \Omega_K$ 均匀抽样下诱导的精确边缘概率分布 |
| $r(\theta),\; \bar r,\; r^{\Omega_K}$ | $[0, 1]$ | 固定 $\theta$ 时的中间连接概率 $r(\theta)$；对 $\theta$ 取均匀平均得 $\bar r$；按真实域分布加权得 $r^{\Omega_K} = \sum_\theta \pi_{\Omega_K}(\theta)\,r(\theta)$ |
| $P_B^{\Omega_K\text{-data}}$ | $[0, 1]$ | **域内条件数据飞去来器概率**：给定 $K \in \Omega_K$ 后的三明治组合概率 $\hat p_{\mathrm{data}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{data}}^2$ |
| $P_B^{\mathrm{joint}}$ | $[0, 1]$ | **搜索联合权重名义概率**：沿用搜索目标联合权重的保守组合值 $\hat p_{\mathrm{joint}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{joint}}^2$ |
| $P_B^{\mathrm{full}}$ | $[0, 1]$ | **全密钥空间期望概率**：对 $K \xleftarrow{\$} \mathbb{F}_2^k$ 与 $P \xleftarrow{\$} \mathbb{F}_2^n$ 同时求期望的整体返回概率 $\mathbb{E}_K[P_B(K)]$ |
| $D,\; \mu,\; S_N$ | 攻击参数 | 单轨迹数据量 $D$、正确信号四元组期望 $\mu$、矩形攻击信噪比 $S_N = 2^n P_B$ |

---

## 第一部分：抽象通用理论

### 1.1 攻击模型的两个正交维度：为何“相关密钥”不等同于“弱密钥”

在对称密码分析中，评价一个区分器或密钥恢复攻击必须同时指明**两个相互独立的维度**：

1. **预言机能力维度（单密钥 SK vs 相关密钥 RK）**：
   - **单密钥（SK）**：攻击者仅能访问单个未知主密钥 $K$ 下的加密/解密预言机（形式上即 $\Delta K = \nabla K = 0$）。
   - **相关密钥（RK）**：攻击者可访问四个满足指定差分关系的未知密钥 $K^{(a)}=K$、$K^{(b)}=K\oplus\Delta K$、$K^{(c)}=K\oplus\nabla K$、$K^{(d)}=K\oplus\Delta K\oplus\nabla K$ 的预言机。注意，**基准密钥 $K$ 仍随机生成且对攻击者未知**，攻击者能指定的仅仅是差分关系 $(\Delta K, \nabla K)$（若连 $K$ 都由攻击者自行挑选，则属于选择密钥/已知密钥模型，而非密钥恢复模型）。
2. **密钥适用范围维度（全密钥空间 All-Key vs 弱密钥类 Weak-Key）**：
   - **全密钥空间（$\rho_K = 1$）**：攻击对全部 $2^k$ 个任意未知基准密钥 $K \in \mathbb{F}_2^k$ 均有效。
   - **弱密钥类（$\rho_K < 1$）**：攻击仅对主密钥空间的真子集 $\Omega_K \subsetneq \mathbb{F}_2^k$ 成立；当真实密钥 $K \notin \Omega_K$ 时，预设路径失效。

两维正交组合形成四类分析模型：

| | **全密钥空间（$|\Omega_K| = 2^k,\;\rho_K = 1$）** | **弱密钥类（$|\Omega_K| < 2^k,\;\rho_K < 1$）** |
| :--- | :--- | :--- |
| **单密钥（SK）** | 单密钥全密钥攻击（常规标准模型） | 单密钥弱密钥攻击（如特定轮密钥子集诱导高差分概率） |
| **相关密钥（RK）** | 相关密钥全密钥攻击（**非弱密钥攻击**；常见于线性密钥编排或零活跃密钥 S 盒构造） | 相关密钥弱密钥攻击（常见于非线性密钥编排触发活跃密钥 S 盒时） |

---

### 1.2 为什么非线性密钥编排必然引入有效密钥域 $\Omega_K$？

给定固定边界差分 $(\alpha, \delta)$ 与预设主密钥差分 $(\Delta K, \nabla K)$，对任意固定基准密钥 $K \in \mathbb{F}_2^k$ 及随机明文 $P^{(a)} \xleftarrow{\$} \mathbb{F}_2^n$，飞去来器返回事件定义为

$$
\mathcal{B}(K, P^{(a)}) :\Longleftrightarrow
E_{K^{(c)}}^{-1}\!\bigl(E_{K^{(a)}}(P^{(a)})\oplus\delta\bigr)
\;\oplus\;
E_{K^{(d)}}^{-1}\!\bigl(E_{K^{(b)}}(P^{(a)}\oplus\alpha)\oplus\delta\bigr)
= \alpha.
$$

固定 $K$ 时的真实观测返回概率为

$$
P_B(K) := \Pr_{P^{(a)} \xleftarrow{\$} \mathbb{F}_2^n}\!\bigl[\mathcal{B}(K, P^{(a)})\bigr].
$$

当密码的密钥编排是**线性**的（或所选相关密钥路径不经过任何非线性密钥元件）时，四条轨迹的轮密钥差分 $\Delta RK_i^{(a,b)} = \Delta RK_i^{(c,d)}$ 与 $\nabla RK_i^{(a,c)} = \nabla RK_i^{(b,d)}$ 是**与 $K$ 无关的常量**，所有密钥共享同一组差分转移条件，因而 $\Omega_K = \mathbb{F}_2^k$。

相反，当密钥编排包含**非线性部件（如密钥 S 盒或模加）**且 $(\Delta K, \nabla K)$ 激活了其中若干非线性元件时，某条预设轮密钥差分路径是否成立完全取决于基准主密钥 $K$ 的具体取值，由此必然定义出有效主密钥域：

$$
\Omega_K := \bigl\{ K \in \mathbb{F}_2^k : \mathcal{C}_{\mathrm{KS}}(K)\text{ 在四条轨迹全部受控轮次上成立} \bigr\},
\qquad
\rho_K := \frac{|\Omega_K|}{2^k}.
$$

引入 $\Omega_K$ 在数学上具有**三条不可替代的必然性**：

1. **静态密钥空间与动态明文空间的概率测度分离**：
   在一次实际的区分实验或密钥恢复攻击中，未知主密钥 $K$ **只抽取一次并在全部查询期间保持固定**，而明文 $P$ 被独立抽取 $D$ 次。因此 $P_B(K)$ 作为关于 $K$ 的随机变量呈**强双峰分布**：
   - 若 $K \in \Omega_K$，全部预设密钥编排差分以概率 $1$ 恒成立，每次明文查询只需穿越数据通路，$P_B(K)$ 维持在高位 $P_B^{\Omega_K\text{-data}}$；
   - 若 $K \notin \Omega_K$，至少一个活跃密钥非线性元件产生偏离的轮密钥差分，原三明治通道中断，$P_B(K)$ 退化至随机本底 $2^{-n}$（或极弱域外路径贡献）。
   不引入 $\Omega_K$，仅报一个含糊的平均数既不能反映合法密钥的真实触发率，也不能说明对多少比例的密钥有效。
2. **全概率公式决定静态密钥密度只能乘一次，绝不能平方**：
   将全密钥空间按 $\Omega_K$ 与其补集 $\overline{\Omega_K}$ 划分，由全概率公式立得
   $$
   P_B^{\mathrm{full}}
   = \mathbb{E}_{K \xleftarrow{\$} \mathbb{F}_2^k}\!\bigl[P_B(K)\bigr]
   = \rho_K \cdot \mathbb{E}_{K \xleftarrow{\$} \Omega_K}\!\bigl[P_B(K)\bigr]
   + (1 - \rho_K) \cdot \mathbb{E}_{K \xleftarrow{\$} \overline{\Omega_K}}\!\bigl[P_B(K)\bigr]
   \;\ge\; \rho_K \cdot \mathbb{E}_{K \xleftarrow{\$} \Omega_K}\!\bigl[P_B(K)\bigr].
   $$
   只要真实密钥落入 $\Omega_K$ 这一静态事件发生一次（概率 $\rho_K$），四条轨迹在 $E_0, E_m, E_1$ 中的预设密钥差分便**同时确定成立**，绝不存在“上边和下边各自独立抽取两次密钥”的平方因子。
3. **中间连接概率 $r$ 依赖 $\Omega_K$ 诱导的轮密钥边缘分布**：
   若中间段 $E_m$ 的精确返回概率 $r(\theta)$ 依赖某些具体轮密钥分量 $\theta$，则密钥编排约束 $\mathcal{C}_{\mathrm{KS}}(K)$ 可能屏蔽 $\theta$ 的部分取值，使其在 $\Omega_K$ 上的真实分布 $\pi_{\Omega_K}(\theta)$ 偏离均匀分布。因此域内精确中间连接概率必须定义为
   $$
   r^{\Omega_K} := \sum_{\theta} \pi_{\Omega_K}(\theta)\, r(\theta),
   $$
   而非盲目套用局部均匀均值 $\bar r = |\Theta|^{-1}\sum_{\theta} r(\theta)$。

---

### 1.3 三明治概率的三构件精确分解与“双向记账陷阱”

在固定外部边界 $(\alpha,\delta)$、固定中间边界 $(\Delta X_{r_0}, \nabla X_{r_0+r_m})$ 与固定密钥域 $\Omega_K$ 后，区分器的三明治概率由三个清晰解耦的构件组成：

1. **外部段固定端点差分路径聚类概率（纯数据 vs 联合权重）**：
   - **固定轮密钥差分口径（`fixed` 模式，共享同一 $\Omega_K$）**：固定每轮轮密钥差分，仅对数据通路差分路径 $(X, Y, \dots)$ 枚举，定义
     $$
     \hat p_{\mathrm{data}} = \sum_{\tau \in \mathcal{T}_0^{\mathrm{fixed}}} 2^{-W_D(\tau)},
     \qquad
     \hat q_{\mathrm{data}} = \sum_{\tau \in \mathcal{T}_1^{\mathrm{fixed}}} 2^{-W_D(\tau)}.
     $$
     因为所有路径 $\tau$ 共享完全相同的轮密钥差分序列，它们在同一密钥 $K \in \Omega_K$ 下真正可叠加。
   - **段联合权重口径（`segment` 模式）**：放开局部密钥编排中间状态并按联合权重 $W_T = W_D + W_K$ 累加：
     $$
     \hat p_{\mathrm{joint}} = \sum_{\tau \in \mathcal{T}_0^{\mathrm{seg}}} 2^{-(W_D(\tau) + W_K(\tau))},
     \qquad
     \hat q_{\mathrm{joint}} = \sum_{\tau \in \mathcal{T}_1^{\mathrm{seg}}} 2^{-(W_D(\tau) + W_K(\tau))}.
     $$
     注意：若 `segment` 模式裂出多条不同的密钥路径，则不同密钥路径实际上对应**互不相交的子密钥域**，不能在同一个固定主密钥下简单相加；只有当所有聚类路径共享唯一密钥路径时，才有 $\hat p_{\mathrm{joint}} = 2^{-W_u^{\mathrm{key}}} \hat p_{\mathrm{data}}$、$\hat q_{\mathrm{joint}} = 2^{-W_l^{\mathrm{key}}} \hat q_{\mathrm{data}}$。
2. **密钥域诱导的中间连接概率 $r^{\Omega_K}$**：由局部精确计数或因子图消元求得 $r(\theta)$，再按 $\Omega_K$ 精确分布 $\pi_{\Omega_K}(\theta)$ 加权。
3. **有效密钥域密度 $\rho_K = |\Omega_K|/2^k$**：在真实完整轮密钥编排下（涵盖 $E_0, E_m, E_1$ 乃至扩展轮 $E_b, E_f$ 的四边联合约束）精确计数或严密下界化。

由此可清晰剖析自动化搜索中常见的**“双向记账陷阱（Accounting Pitfall）”**：

在 MILP/SAT 自动搜索中，常用目标函数为最小化单侧总权重 $W_u = W_u^{\mathrm{data}} + W_u^{\mathrm{key}}$、$W_l = W_l^{\mathrm{data}} + W_l^{\mathrm{key}}$，随后习惯性地把联合概率直接代入经典乘积公式得到**保守联合名义值**：

$$
P_B^{\mathrm{joint}} := \hat p_{\mathrm{joint}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{joint}}^2
= 2^{-2(W_u^{\mathrm{key}} + W_l^{\mathrm{key}})} \cdot P_B^{\Omega_K\text{-data}}
\qquad\text{（唯一密钥路径情形）}.
$$

这一名义值在概率意义上同时存在两方面的偏差：
- **放在域内（$K \in \Omega_K$）看：过度惩罚（重复平方计费）**。密钥条件在 $K \in \Omega_K$ 时已确定成立，却被人为扣除了 $2^{-2(W_u^{\mathrm{key}} + W_l^{\mathrm{key}})}$，导致用于计算矩形攻击所需数据量 $D \propto P_B^{-1/2}$ 时，数据量被平白放大 $2^{W_u^{\mathrm{key}} + W_l^{\mathrm{key}}}$ 倍。
- **放在全空间（$K \in \mathbb{F}_2^k$）看：统计不完整（口径错配）**。MILP 仅在 $E_0$ 统计 $\Delta K$ 权重、在 $E_1$ 统计 $\nabla K$ 权重，并未在 $P_B^{\mathrm{joint}}$ 中计入 $\nabla K$ 穿越 $E_0 \cup E_m$ 或 $\Delta K$ 穿越 $E_m \cup E_1$ 乃至前后扩展轮所付出的密钥编排约束，因此 $2^{-2(W_u^{\mathrm{key}}+W_l^{\mathrm{key}})}$ 一般既不等于 $\rho_K$，也不是严格的 $\rho_K$ 下界。

---

### 1.4 区分器整体 $P_B$ 的三层统一表征与选取准则

基于上述分解，对任意分组密码的飞去来器区分器，应按**三层清晰分离的指标**进行表征，并根据分析任务严格对口选取：

| 层级 | 定义式 | 严格概率含义 | 正确使用场景 |
| :--- | :--- | :--- | :--- |
| **层 1：域内条件数据概率** | $P_B^{\Omega_K\text{-data}} = \hat p_{\mathrm{data}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{data}}^2$<br>（配对声明密钥域密度 $\rho_K = |\Omega_K|/2^k$） | $\mathbb{E}_{K \in \Omega_K}[P_B(K)]$（在独立段假设下） | ① **单密钥（$\rho_K=1$）的唯一主值**；<br>② **RK 弱密钥域内区分器的真实触发率**；<br>③ **条件于 $K\in\Omega_K$ 的 Rectangle/Boomerang 密钥恢复数据量 $D$、信号期望 $\mu$ 与信噪比 $S_N$ 计算**；<br>④ 固定合法密钥上的实验验证对照 |
| **层 2：全密钥空间一次性下界** | $P_B^{\mathrm{full,lb}} = \rho_K \cdot P_B^{\Omega_K\text{-data}}$ | $\Pr_{K \in \mathbb{F}_2^k,\, P \in \mathbb{F}_2^n}[\mathcal{B}(K,P) \land K \in \Omega_K] \le P_B^{\mathrm{full}}$ | 检验随机均匀抽取 128 比特主密钥时的整体平均返回概率是否显著高于随机置换本底 $2^{-n}$ |
| **层 3：搜索联合名义保守值** | $P_B^{\mathrm{joint}} = \hat p_{\mathrm{joint}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{joint}}^2$ | 沿用搜索阶段“状态+密钥联合权重”习惯的保守名义值 | ① 自动化搜索（MILP/COPT）候选排序；<br>② 与仅报告联合权重 $2^{-2W_u-2W_l}r$ 的历史文献做横向保守对比（**须明示其重复计费 $2^{-2W_K}$ 的边界**） |

**面向密钥恢复的补充评估原则**：当攻击属于弱密钥类攻击（$\rho_K < 1$）时，时间复杂度评价应同时给出两把标尺——**全密钥空间穷举 $2^k$** 与 **同弱密钥域内穷举 $|\Omega_K| = \rho_K 2^k$**，以清晰界定该攻击是“全密钥攻击”“弱密钥类有效密钥恢复攻击”还是“弱密钥类条件性框架”。

---

## 第二部分：具体实例辅助理解（以 Splight 为例）

以下分别用 **单密钥（SK）** 与 **相关密钥（RK）** 两个完整实例，演示上述抽象理论如何落到具体数值计算与口径选择中。

### 2.1 单密钥（SK）示例：Splight 10 轮 $(3,4,3)$ 区分器与 13 轮攻击

在单密钥环境下（以已裁定采纳的版本 A `3-4-3_636-1020` 为例，数据分组 $n=64$、主密钥 $k=128$）：

1. **密钥域退化为全空间**：因为 $\Delta K = \nabla K = 0$，所有轮密钥差分恒为零（$W_u^{\mathrm{key}} = W_l^{\mathrm{key}} = 0$），密钥编排不对 $K$ 施加任何差分过滤，因此
   $$
   \Omega_K = \mathbb{F}_2^{128}, \qquad |\Omega_K| = 2^{128}, \qquad \rho_K = 1.
   $$
   三层指标中的“层 1、层 2、层 3”**完全重合为同一个量**，不存在弱密钥限制，也不存在密钥权重重复计费问题。
2. **三构件精确取值**：
   - 边界：$\alpha = \mathtt{2000000022020200} \to \Delta X_3 = \mathtt{0200000000000000}$，$\nabla X_7 = \mathtt{0000000000000002} \to \delta = \mathtt{0020020000002000}$。
   - **外部段聚类**（Z3 零截断全局完备，上/下段各有 9 条路径分布于 $W \in [12, 16]$，下界 $W\le 11$ 与上界 $W\ge 17$ 均为 `UNSAT`）：
     $$
     \hat p = \hat q = 2^{-12} + 2\cdot 2^{-13} + 2\cdot 2^{-15} + 4\cdot 2^{-16} = \frac{5}{2^{13}} \approx 2^{-10.68}.
     $$
     （对比单条最优特征 $p_0 = q_0 = 2^{-12}$，聚类在每侧各带来 $+1.32\text{ bit}$ 增益，在 $\hat p^2 \hat q^2$ 中合计带来 $+5.29\text{ bit}$ 增益。）
   - **中间 4 轮 $E_m$ 连接概率**（因子图精确消元）：
     $$
     r_{\mathrm{A}} = \frac{45\,518\,455}{2^{36}} \approx 2^{-10.56}.
     $$
3. **整体 $P_B$ 与密钥恢复落点**：
   - **单特征未聚类基线**：$p_0^2 r_{\mathrm{A}} q_0^2 = \frac{45\,518\,455}{2^{84}} \approx 2^{-58.56}$（若按工程保守取整算例记为 $2^{-58}$，对应 13 轮 Rectangle $\mu=1$ 时 $D = 2^{62}$）。
   - **完整聚类主值（唯一无歧义推荐值）**：
     $$
     P_{B,\mathrm{SK}} = \hat p^2 \cdot r_{\mathrm{A}} \cdot \hat q^2 = \frac{28\,449\,034\,375}{2^{88}} \approx \mathbf{2^{-53.27}}.
     $$
     代入 13 轮 $(1+10+2)$ Rectangle 攻击，仅需 $D \approx 2^{59.64}$ 即可达到 $\mu=1$（累计四元组量降至 $2^{105.27}$，全阶段严格低于 $2^{128}$）。

---

### 2.2 相关密钥（RK）示例：Splight 18 轮 $(8,2,8)$ 区分器与 22 轮攻击

在相关密钥环境下（权威 COPT-new 路径 `copt_new_8-2-8.json`），Splight 非线性密钥编排的每轮 2 个 S 盒使 $\Omega_K$ 成为分析核心：

1. **为什么必须引入 $\Omega_K$？**
   - 核心入口密钥状态差分为 $\Delta\kappa = \mathtt{00000020000002000000200000020000}$、$\nabla\kappa = \mathtt{00C0004000000C004000800000020006}$，由模 4 轨道不变量可知，所有非零密钥差分严格局限于单一 32 比特核心轨道（独立 18 轮坐标下为 $\mathcal{F}_2$，22 轮攻击坐标下为 $\mathcal{F}_0$），其余 3 个轨道共 96 比特完全自由。
   - **精确无损枚举结果**：
     - **独立 18 轮区分器**（固定 $\Delta\kappa,\nabla\kappa$）：核心轨道 $\mathcal{F}_2$ 中满足全 18 轮四边密钥编排约束的状态恰有 $524\,288 = 2^{19}$ 个，故
       $$
       |\Omega_{K,18}| = 2^{19}\cdot 2^{96} = 2^{115}, \qquad \rho_{K,18} = 2^{-13}.
       $$
     - **22 轮 $(2+18+2)$ 密钥恢复攻击**（逆推两轮形成 32 组可实现主密钥差分对 $(\Delta K,\nabla K)$）：每组固定差分对在核心轨道 $\mathcal{F}_0$ 上均严格对应 $16\,384 = 2^{14}$ 个合法状态，故对任选一组最优主密钥差分对，
       $$
       |\Omega_{K,22}| = 2^{14}\cdot 2^{96} = 2^{110}, \qquad \rho_{K,22} = 2^{-18}.
       $$
     （32 组可实现差分对的并集恰覆盖 $32\times 2^{110} = 2^{115}$ 个基准主密钥。）
2. **三构件精确取值**：
   - **外部段固定端点聚类**（Z3 零截断全局完备，且 `fixed`、`segment_fixed_ks18`、`segment_free_ks18` 三种口径收敛到完全同一批路径与唯一 $KS_{18}$）：
     - Upper ($E_0$, 8 轮)：唯一 **1 条**路径 $(W_D,W_K)=(8,0)$，故 $\hat p_{\mathrm{data}} = \hat p_{\mathrm{joint}} = 1/2^8 = 2^{-8.00}$。
     - Lower ($E_1$, 8 轮)：精确 **3 条**路径 $(14,4)\times 1,\; (15,4)\times 2$（共享唯一密钥路径 $W_K=4$，仅末轮单半字节分支带来精确 $+1\text{ bit}$ 聚类增益），故
       $$
       \hat q_{\mathrm{data}} = \frac{1}{2^{14}} + \frac{2}{2^{15}} = \frac{1}{2^{13}} = 2^{-13.00},
       \qquad
       \hat q_{\mathrm{joint}} = 2^{-4}\cdot \hat q_{\mathrm{data}} = \frac{1}{2^{17}} = 2^{-17.00}.
       $$
   - **中间 2 轮 $E_m$ 连接概率**：影响返回概率的唯一有效轮密钥半字节为 $\theta = RK_8^{(a)}[5]$（18 轮坐标，22 轮中为 $RK_{10}^{(a)}[5]$）。
     - 若盲目假设 $\theta$ 均匀取全部 16 值：$\bar r = \frac{1361}{8192} \approx 2^{-2.59}$；
     - 在真实的 $\Omega_{K,18}$ 以及全部 32 组 $\Omega_{K,22}$ 上无损枚举表明：**$\theta$ 严格均匀分布于 8 个高概率取值 $\{\mathtt{4,5,6,7,C,D,E,F}\}$**（其余 8 个低概率值出现次数为 $0$），从而精确域内中间概率为
       $$
       r^{\Omega_K} = \frac{3347}{16384} \approx 2^{-2.29}.
       $$
3. **三层 $P_B$ 数值直观对照（体现 $\Omega_K$ 的决定性作用）**：
   - **层 1（$\Omega_K$ 域内条件数据主值）**：
     $$
     P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}
     = \hat p_{\mathrm{data}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{data}}^2
     = 2^{-16} \cdot \frac{3347}{16384} \cdot 2^{-26}
     = \frac{3347}{2^{56}} \approx \mathbf{2^{-44.29}}
     \qquad (\text{18 轮 } \rho_{K,18}=2^{-13};\ \text{22 轮 } \rho_{K,22}=2^{-18}).
     $$
     （注：若不含 Lower 外部聚类的 $+2\text{ bit}$，单特征域内纯数据值为 $\frac{3347}{2^{58}} \approx 2^{-46.29}$。）
   - **层 2（全密钥空间一次性乘积下界）**：
     - 独立 18 轮区分器：$\rho_{K,18}\cdot P_{B,\mathrm{RK}}^{\Omega_K\text{-data}} = \frac{3347}{2^{69}} \approx \mathbf{2^{-57.29}} \gg 2^{-64}$（即使对完全随机的 128 比特主密钥求整体平均，仍高出随机本底 $6.71\text{ bit}$）；
     - 22 轮单组主密钥差分：$\rho_{K,22}\cdot P_{B,\mathrm{RK}}^{\Omega_K\text{-data}} = \frac{3347}{2^{74}} \approx \mathbf{2^{-62.29}} > 2^{-64}$。
   - **层 3（搜索联合权重名义保守值）**：
     $$
     P_{B,\mathrm{RK}}^{\mathrm{joint}}
     = \hat p_{\mathrm{joint}}^2 \cdot r^{\Omega_K} \cdot \hat q_{\mathrm{joint}}^2
     = 2^{-16} \cdot \frac{3347}{16384} \cdot 2^{-34}
     = \frac{3347}{2^{64}} \approx \mathbf{2^{-52.29}}
     \qquad (\text{单特征未聚类为 } \frac{3347}{2^{66}} \approx 2^{-54.29}).
     $$
     可见 $P_{B,\mathrm{RK}}^{\mathrm{joint}}$ 与 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}$ 之间恰好相差 $(2^{-W_l^{\mathrm{key}}})^2 = 2^{-8}$，其根源正是层 3 将下段 $W_K=4$ 的静态密钥条件在两条下边上各重复计费了一次。
