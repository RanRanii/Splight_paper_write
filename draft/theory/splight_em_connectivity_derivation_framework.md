# Splight 中间过渡段 $E_m$ 飞去来器连接概率推导通用框架

> **文档定位：** `draft/theory/` 理论补充文档，建立适用于 Splight 类 Feistel 结构与双层 $S\text{--}\mathcal{L}\text{--}S$ 复合轮函数的中间过渡段 $E_m$ 飞去来器（Boomerang）连接概率通用推导框架。本文涵盖**两轮中间段（$r_m=2$）的条件精确范式**与**多轮中间段（$r_m\ge 3$）的分组联合计数/因子图消元范式**，并给出当前权威 COPT 新路径 RK 18 轮（$8+2+8$）的完整新理论推导（含 16 值均匀均值与真实 $\mathcal{F}_0/\mathcal{F}_2$ 轨道域精确均值）以及 SK 10 轮（$3+4+3$）的统一复核。
>
> **关联文档与验证归档：**
> - 密钥编排轨道理论：[splight_key_schedule_orbit_properties.md](splight_key_schedule_orbit_properties.md)
> - 精确计算脚本与结果：[em_orbit_theory_copt_20261222/README.md](../../draft_artifact/em_orbit_theory_copt_20261222/README.md)、[orbit_and_em_verification.json](../../draft_artifact/em_orbit_theory_copt_20261222/results/orbit_and_em_verification.json)
> - 历史对照（旧 Gurobi 路径与原 SK 推导）：[boomerang_probability_support.md](../../decisions/boomerang_probability_support.md)

---

## 1. 中间段返回事件与复合轮函数的 16 比特分组分解

### 1.1 中间段返回事件定义

在三明治划分 $E = E_1 \circ E_m \circ E_0$ 中，记三段轮数分别为 $r_0, r_m, r_1$，且 $R_0 = r_0 + r_m$。中间段 $E_m$ 覆盖全局轮号 $r_0 \le i < R_0$，其固定边界差分为入口上差分 $\Delta X_{r_0}$ 与出口下差分 $\nabla X_{R_0}$。给定四条执行轨迹 $u \in \{a,b,c,d\}$ 在中间段的轮密钥序列，记对应置换为 $E_m^{(u)}$。对均匀随机选取的 64 比特基准入口状态 $X_{r_0}^{(a)} \in \mathbb{F}_2^{64}$，构造四元组：

$$
\begin{aligned}
X_{r_0}^{(b)} &= X_{r_0}^{(a)} \oplus \Delta X_{r_0},\\
X_{R_0}^{(a)} &= E_m^{(a)}\!\left(X_{r_0}^{(a)}\right),\qquad
X_{R_0}^{(b)} = E_m^{(b)}\!\left(X_{r_0}^{(b)}\right),\\
X_{R_0}^{(c)} &= X_{R_0}^{(a)} \oplus \nabla X_{R_0},\qquad
X_{R_0}^{(d)} = X_{R_0}^{(b)} \oplus \nabla X_{R_0},\\
X_{r_0}^{(c)} &= \bigl(E_m^{(c)}\bigr)^{-1}\!\left(X_{R_0}^{(c)}\right),\qquad
X_{r_0}^{(d)} = \bigl(E_m^{(d)}\bigr)^{-1}\!\left(X_{R_0}^{(d)}\right).
\end{aligned}
$$

中间段返回事件定义为 $X_{r_0}^{(c)} \oplus X_{r_0}^{(d)} = \Delta X_{r_0}$，其条件连接概率为该事件在均匀 64 比特输入下的发生概率 $r$（单密钥情形四条置换相同；相关密钥情形依赖四条中间轮密钥序列的具体关系）。

### 1.2 复合轮函数的 16 比特分组拆解与局部算子

将 Splight 的一轮更新写为 $Xl_{i+1} = \mathcal{H}\!\left(F_{RK_i}(Xl_i) \oplus Xr_i\right)$、$Xr_{i+1} = Xl_i$，其中 $\mathcal{H} = \operatorname{SHI}^2$ 为循环左移 2 个半字节，32 比特非线性复合核心为

$$
F_k(x) = S^{\parallel 8}\!\left(\mathcal{L}\bigl(S^{\parallel 8}(x)\bigr) \oplus k\right).
$$

因为线性层 $\mathcal{L}$ 分别独立作用于半字节 $0\text{--}3$（第一组）与 $4\text{--}7$（第二组），$F_k$ 严格拆分为两个同构的 **16 比特（4 半字节）复合分组函数**：

$$
F_k\bigl(x_{[0:3]} \parallel x_{[4:7]}\bigr) = f_{k_{[0:3]}}\!\left(x_{[0:3]}\right) \;\parallel\; f_{k_{[4:7]}}\!\left(x_{[4:7]}\right),
$$

其中对 4 半字节输入 $v = (v_0,v_1,v_2,v_3) \in (\mathbb{F}_2^4)^4$ 与 16 比特分组轮密钥 $\lambda = (\lambda_0,\lambda_1,\lambda_2,\lambda_3)$，

$$
f_\lambda(v) = S^{\parallel 4}\!\left(M\bigl(S^{\parallel 4}(v)\bigr) \oplus \lambda\right),\qquad
M(q_0,q_1,q_2,q_3) = (q_0\oplus q_2\oplus q_3,\; q_0,\; q_1\oplus q_2,\; q_0\oplus q_2).
$$

对任意映射 $g$ 及输入差分 $\rho,\sigma$，定义一阶差分算子与二阶四元组失配算子（当分组轮密钥在上下方向分别存在差分 $\Delta\lambda,\nabla\lambda$ 时）：

$$
\begin{aligned}
D_\rho g(v) &= g(v) \oplus g(v \oplus \rho),\\
Q_{\rho,\sigma;\,\Delta\lambda,\nabla\lambda} f_\lambda(v) &= f_\lambda(v) \oplus f_{\lambda\oplus\Delta\lambda}(v\oplus\rho) \oplus f_{\lambda\oplus\nabla\lambda}(v\oplus\sigma) \oplus f_{\lambda\oplus\Delta\lambda\oplus\nabla\lambda}(v\oplus\rho\oplus\sigma).
\end{aligned}
$$

当 $\Delta\lambda = \nabla\lambda = 0$ 时简记为 $Q_{\rho,\sigma} f_\lambda(v)$。统一将所有表项定义为整数计数（而非已归一化概率）：

$$
\begin{aligned}
\operatorname{DDT}_g(\rho,\gamma) &= \#\{v : D_\rho g(v) = \gamma\},\\
\operatorname{FBCT}_g(\rho,\sigma) &= \#\{v : Q_{\rho,\sigma} g(v) = 0\},\\
\operatorname{FBDT}_g(\rho,\gamma,\sigma) &= \#\{v : Q_{\rho,\sigma} g(v) = 0,\; D_\rho g(v) = \gamma\}.
\end{aligned}
$$

对于单个 4 比特 S 盒 $S$，为了精确刻画第一层 S 盒在存在非零二阶失配 $\epsilon$ 时进入第二层 S 盒的四元组连接，引入**广义四元组辅助计数表**：

$$
\mathcal{N}_S(\rho, \sigma; \epsilon) = \#\bigl\{z \in \mathbb{F}_2^4 : S(z) \oplus S(z\oplus\rho) \oplus S(z\oplus\sigma) \oplus S(z\oplus\rho\oplus\sigma\oplus\epsilon) = 0\bigr\}.
$$

当 $\epsilon = 0$ 时，它退化为标准 $\operatorname{FBCT}_S(\rho,\sigma)$；当 $\epsilon \ne 0$ 时，它完整保留了双层 $S\text{--}\mathcal{L}\text{--}S$ 复合结构内部由第一层传递给第二层的失配耦合，不可用普通 FBCT 或独立活跃 S 盒连乘 $(2^{-2})^{\mathrm{CAS}}$ 替代。由于 $S$ 为双射，可由 $z_3 = S^{-1}(S(z)\oplus S(z\oplus\rho)\oplus S(z\oplus\sigma))$ 与 $\epsilon = z_3 \oplus z \oplus \rho \oplus \sigma$ 在 $16^3$ 次操作内直接构造整张表。

---

## 2. 通用推导范式一：两轮中间段（$r_m = 2$，条件精确无 Markov 假设）

当中间段恰好为 2 轮（全局轮号 $i = r_0, r_0+1$）且满足单边/正交分组支撑条件时，连接概率可以在**不引入任何逐轮 Markov 独立重采样假设**的前提下化为严格恒等式。

### 2.1 两轮 Feistel 正交消去定理

**命题 1（两轮基准左分支严格独立性与首轮正交消去准则）：**
记第 $r_0$ 与 $r_0+1$ 轮的基准左分支为 $\ell_0 = Xl_{r_0}^{(a)}$、$\ell_1 = Xl_{r_0+1}^{(a)}$。设边界满足 $\Delta X_{r_0} = (A, 0)$、$\nabla X_{r_0+2} = (0, B)$，且四条轨迹在第 $r_0, r_0+1$ 轮满足仿射轮密钥差分 $\Delta RK_{r_0} = \Delta RK_{r_0+1} = 0$，下轮密钥差分记为 $\nabla RK_{r_0} = \tau_0$、$\nabla RK_{r_0+1} = \tau_1$。

1. **双射独立性：** 因为 $\ell_1 = \mathcal{H}(F_{RK_{r_0}^{(a)}}(\ell_0) \oplus Xr_{r_0}^{(a)})$，对任意固定轮密钥，映射 $(\ell_0, Xr_{r_0}^{(a)}) \mapsto (\ell_0, \ell_1)$ 是 $\mathbb{F}_2^{64}$ 上的双射。故均匀 64 比特输入使 $\ell_0, \ell_1$ **严格独立且各自均匀分布于 $\mathbb{F}_2^{32}$**。
2. **返回条件充要化简：** 记第 $r_0$ 轮向第 $r_0+1$ 轮传递的上状态差分为 $U(\ell_0) = \mathcal{H}(D_A F_{RK_{r_0}^{(a)}}(\ell_0))$，第 $r_0+1$ 轮逆向产生的下输出差分为 $V(\ell_1) = F_{RK_{r_0+1}^{(a)}}(\ell_1) \oplus F_{RK_{r_0+1}^{(a)}\oplus \tau_1}(\ell_1 \oplus B)$。若在 32 比特状态的两个 16 比特分组 $\{[0\text{--}3], [4\text{--}7]\}$ 上：
   - 上输入差分 $A$ 仅在**其中一个分组**（记为活跃上分组 $G_u$）非零；
   - 下出口差分 $B$、下轮密钥差分 $\tau_1$ 与首轮下轮密钥差分 $\tau_0$ 均仅在**另一个互补分组**（记为活跃下分组 $G_l = \overline{G_u}$）非零；
   
   则 $V(\ell_1)$ 亦仅在 $G_l$ 非零。因 $F_k$ 按两组独立作用，第 $r_0$ 轮四元组失配在 $G_u$ 上无下差分与下密钥差分、在 $G_l$ 上无上差分与上密钥差分，故第 $r_0$ 轮连接条件恒成立。完整两轮返回事件**充要等价于**第 $r_0+1$ 轮的四元组零失配条件：
   $$
   r\!\left(RK_{r_0}^{(a)}, RK_{r_0+1}^{(a)}\right)
   = \Pr_{\ell_0, \ell_1}\!\left[Q_{U(\ell_0),\, B;\; 0,\, \tau_1} F_{RK_{r_0+1}^{(a)}}(\ell_1) = 0\right].
   $$

### 2.2 16 比特双表收缩与 4 比特两变量化简流程

按命题 1，推导两轮精确连接概率遵循标准四步：

1. **提取跨轮共享差分 $(u, v)$：** 将 $G_u$ 在第 $r_0$ 轮的输出经 $\mathcal{H} = \operatorname{SHI}^2$ 循环左移两个半字节，仅保留落入第 $r_0+1$ 轮活跃下分组 $G_l$ 的半字节差分分量（当 $A$ 仅单半字节活跃于组内位置 $[0]$ 时，经线性层 $M$ 仅组内 $[0],[1],[3]$ 活跃，经 $\operatorname{SHI}^2$ 后恰好有 2 个半字节落入互补分组 $G_l$ 的局部位置 $[2],[3]$，记为 $(u, v) \in (\mathbb{F}_2^4)^2$）。
2. **16 比特双表精确收缩：** 利用 $\ell_0, \ell_1$ 的独立均匀性，将 64 比特联合概率精确化为两张 16 比特分组计数表之积的求和：
   $$
   r(\theta) = 2^{-32} \sum_{u,v \in \mathbb{F}_2^4} n_{r_0}(u, v; \theta)\, n_{r_0+1}(u, v).
   $$
   其中 $n_{r_0}$ 仅依赖与第一层复用同一 S 盒输出 $S(t)$ 的那一个第二层轮密钥半字节 $\theta$（其余轮密钥半字节仅平移均匀输入，不改变计数）；$n_{r_0+1}$ 因待检查第二层 S 盒的基准输入由未受限的自由半字节均匀平移，对基准轮密钥 $RK_{r_0+1}^{(a)}$ 完全不变。
3. **4 比特 $\mathrm{DDT} \times \mathcal{N}_S$ 展开与提前收缩：** 设 $A|_{G_u} = (\alpha_0, 0, 0, 0)$、$B|_{G_l} = (0, 0, 0, \beta_3)$、$\tau_1|_{G_l} = (\tau^*, 0, 0, 0)$，定义局部辅助表：
   $$
   \begin{aligned}
   C(d, p) &= \sum_{u \in \mathbb{F}_2^4} \operatorname{DDT}_S(d, u)\operatorname{DDT}_S(u, p),\\
   G(v, p) &= \sum_{z \in \mathbb{F}_2^4} \mathcal{N}_S\!\left(p \oplus D_v S(z),\; D_{\beta_3} S(z) \oplus \tau^*;\; Q_{v, \beta_3} S(z)\right),\\
   \mathcal{J}(d, v) &= \sum_{p \in \mathbb{F}_2^4} C(d, p)\, G(v, p),\\
   W_\theta(d, v) &= \#\bigl\{t \in \mathbb{F}_2^4 : D_{\alpha_0} S(t) = d,\; D_d S(S(t) \oplus \theta) = v\bigr\}.
   \end{aligned}
   $$
   则固定 $\theta$ 时的精确连接概率化简为仅 $16^2$ 项的两变量整数求和，而 16 值局部均匀平均进一步化为仅遍历非零 $\operatorname{DDT}_S(\alpha_0, d)$ 的四项求和：
   $$
   r(\theta) = 2^{-20} \sum_{d,v \in \mathbb{F}_2^4} W_\theta(d, v)\,\mathcal{J}(d, v),\qquad
   \bar r = \frac{1}{16}\sum_{\theta=0}^{15} r(\theta) = 2^{-24} \sum_{d,v \in \mathbb{F}_2^4} \operatorname{DDT}_S(\alpha_0, d)\operatorname{DDT}_S(d, v)\,\mathcal{J}(d, v).
   $$
4. **衔接真实密钥域分布 $\pi(\theta)$：** 结合 [密钥编排轨道性质](splight_key_schedule_orbit_properties.md) 推论 3.3，定位 $\theta$ 所属轨道 $m^*$，按真实合法密钥域 $\Omega_K$ 上无损求得的分布 $\pi(\theta)$ 计算域内真实条件均值：
   $$
   r^{\Omega_K} = \sum_{\theta \in \mathbb{F}_2^4} \pi(\theta)\, r(\theta).
   $$

---

### 2.3 标准算例：权威 COPT 新路径 RK 18 轮（$8+2+8$）的精确推导与计算

对于当前采用的权威路径 `Splight_H_RK_COPT/results/8-2-8_636`（冻结源 `copt_new_8-2-8.json`），中间两轮（全局第 8、9 轮）的具体边界与轮密钥差分为：

$$
\begin{aligned}
\Delta X_8 &= \mathtt{0000200000000000} & (G_u &= \text{第二组 } [4\text{--}7],\;\alpha_0=\mathtt{2}),\\
\nabla X_{10} &= \mathtt{0000000000020000} & (G_l &= \text{第一组 } [0\text{--}3],\;\beta_3=\mathtt{2}),\\
\Delta RK_8 &= \Delta RK_9 = \mathtt{00000000}, &
\nabla RK_8 &= \mathtt{0E000000},\quad \nabla RK_9 = \mathtt{80000000}\;(\tau^*=\mathtt{8}).
\end{aligned}
$$

**验证命题 1 条件：** $\Delta X_8$ 仅在第二组（位置 4）非零；$\nabla X_{10}$、$\nabla RK_8$（位置 1）与 $\nabla RK_9$（位置 0）均严格位于第一组（位置 $0\text{--}3$），两组完全正交！因此第 8 轮四元组失配恒为零，所有非平凡返回条件集中于第 9 轮第一组；第 8 轮第二组输出局部位置 $[0],[1]$（全局位置 $4,5$）经 $\operatorname{SHI}^2$ 移位进入第 9 轮第一组局部位置 $[2],[3]$（全局位置 $2,3$），唯一有效基准轮密钥半字节为

$$
\theta = RK_8^{(a)}[5] \qquad (\text{在 22 轮完整攻击坐标下对应 } RK_{10}^{(a)}[5]).
$$

利用 [verify_orbit_and_em_copt.py](../../draft_artifact/em_orbit_theory_copt_20261222/scripts/verify_orbit_and_em_copt.py) 同时通过方法 A（16 比特双表 $n_8\cdot n_9$）与方法 B（4 比特两变量收缩 $W_\theta\mathcal{J}$）计算，全部 16 个 $\theta$ 的精确结果完全一致（且具有对称性 $r(\theta\oplus 8)=r(\theta)$）：

| $\theta = RK_8^{(a)}[5]$ | $2^{20}\,r_{\mathrm{RK,new}}(\theta)$ | 约化分数 $r_{\mathrm{RK,new}}(\theta)$ | $-\log_2 r_{\mathrm{RK,new}}(\theta)$ | 真实 $\Omega_K$ 域出现概率 $\pi(\theta)$ |
| :---: | :---: | :---: | :---: | :---: |
| `0` / `8` | 53,120 | $415/8192$ | 4.3030 | $0$（不可达） |
| `1` / `9` | 218,496 | $1707/8192$ | 2.2628 | $0$（不可达） |
| `2` / `A` | 55,040 | $215/4096$ | 4.2518 | $0$（不可达） |
| `3` / `B` | 210,176 | $821/4096$ | 2.3188 | $0$（不可达） |
| **`4` / `C`** | **178,816** | **$1397/8192$** | **2.5519** | **$1/8$** |
| **`5` / `D`** | **246,400** | **$1925/8192$** | **2.0894** | **$1/8$** |
| **`6` / `E`** | **176,896** | **$691/4096$** | **2.5675** | **$1/8$** |
| **`7` / `F`** | **254,720** | **$995/4096$** | **2.0414** | **$1/8$** |

由此得到两个严格区分口径的精确解析结果：

1. **局部 16 值均匀密钥平均（对应局部两轮均匀随机采样模型）：**
   按非零 $\operatorname{DDT}_S(2, d) = 4$ 的四项（$d \in \{2,6,8,\mathtt{E}\}$ 对应分子 $929\,792$、$513\,024$、$830\,464$、$514\,048$）求和：
   $$
   \bar r_{\mathrm{RK,new}} = \frac{2\,787\,328}{2^{24}} = \frac{1361}{8192} = 0.1661376953125 \approx 2^{-2.589549}.
   $$
   独立 64 比特两轮直接回放测试（`200,000` 次均匀采样）观测到 `33,446 / 200,000 = 0.167230`（$\approx 2^{-2.5801}$，$z = +1.3124$），与理论值高度一致。

2. **真实合法密钥域 $\Omega_K$ 上的精确条件均值（基于模 4 核心轨道无损穷举）：**
   无论在独立 18 轮坐标（$\mathcal{F}_2$ 轨道，524,288 个合法核心状态）还是在 22 轮完整攻击坐标的全部 32 组可实现主密钥差分对（每组在 $\mathcal{F}_0$ 上精确有 $16\,384 = 2^{14}$ 个合法核心状态）下，$\theta$ 均**严格均匀分布于高概率 8 元子集 $\{\mathtt{4,5,6,7,C,D,E,F}\}$**，彻底排除了所有低概率点 $\{0,2,8,\mathtt{A}\}$。精确域内条件均值为：
   $$
   r_{\mathrm{RK,new}}^{\Omega_K}
   = \frac{1}{8}\sum_{\theta \in \{4,5,6,7,\mathrm{C},\mathrm{D},\mathrm{E},\mathrm{F}\}} r_{\mathrm{RK,new}}(\theta)
   = \frac{3347}{16384} = 0.20428466796875 \approx 2^{-2.291347}.
   $$
   相比 16 值局部均匀平均高约 $0.30$ 比特，相比旧版 Gurobi 路径（$1145/16384 \approx 2^{-3.84}$）高约 $1.55$ 比特，且**彻底消除了关于 $\theta$ 均匀性的未证假设**。

---

## 3. 通用推导范式二：多轮中间段（$r_m \ge 3$，分组联合计数与因子图收缩）

当中间段跨越 3 轮及以上时，相邻三轮以上的基准左分支受 Feistel 递推关系约束而不再无条件独立，难以在 64 比特全空间直接无近似解析求和。此时须采用显式声明模型边界的**五步分组联合计数与因子图消元范式**。

### 3.1 显式声明的两项模型假设

- **假设 A（内部轮边界逐轮零失配）：** 要求四条执行轨迹不仅在中间段两端满足返回条件，而且在每个内部轮边界 $r_0 \le i \le R_0$ 均满足 $X_i^{(a)}\oplus X_i^{(b)}\oplus X_i^{(c)}\oplus X_i^{(d)} = 0$。
- **假设 B（跨轮 16 比特活跃分组 Markov 重采样）：** 给定各保留轮次中活跃 16 比特分组的上下输入差分后，假设各活跃分组的 16 比特基准输入相互独立均匀重采样；**但严格保留每个 16 比特分组内部两层 S 盒与线性层 $M$ 之间的精确相关性**，不拆散为孤立 4 比特 S 盒乘积。

### 3.2 通用五步推导流程

1. **双向符号传播：** 令 $\Delta F_i, \nabla F_i$ 表示第 $i$ 轮 32 比特复合核心的上下输出差分，沿 Feistel 正向与逆向递推写出全部内部轮边界的上下状态差分表达式，并与 $\mathcal{H} = \operatorname{SHI}^2$ 对齐。
2. **惰性分组边缘化：** 将每轮拆为两个 16 比特分组；若某分组的上下输入差分中至少一方恒为零（或仅作用于互不干扰的输出坐标且输出差分不参与后续连接约束），则该分组在求和消去不受约束输出后精确贡献概率因子 1，予以剔除。
3. **提取共享内部差分变量集 $\boldsymbol{\xi}$：** 仅保留跨轮传递并共同影响多轮非线性检查的 4 比特半字节差分变量集合 $\boldsymbol{\xi}$。
4. **建立 16 比特分组整数计数表：** 对每个保留的活跃分组 $k = 1,\ldots,M$，在全部 $2^{16}$ 个 16 比特基准输入上穷举构造整数计数因子 $n_k(\boldsymbol{\xi}_k)$（同时包含必要的 $D_\rho f_\lambda$ 差分输出条件与 $Q_{\rho,\sigma} f_\lambda = 0$ 连接条件）。
5. **因子图分步变量消元求和：** 模型内精确连接概率为
   $$
   r_{\mathrm{Markov}} = 2^{-16 M} \sum_{\boldsymbol{\xi}} \prod_{k=1}^{M} n_k(\boldsymbol{\xi}_k).
   $$
   利用稀疏因子图按树宽最小的变量顺序提前收缩（如消去仅出现在相邻两个因子中的局域变量），在不改变有限整数和的前提下大幅降低求值复杂度。

### 3.3 标准算例：SK 10 轮 $(3,4,3)$ 四轮 $E_m$（全局第 3–6 轮）

- **边界与轮密钥设定：** $\Delta X_3 = \mathtt{0200000000000000}$、$\nabla X_7 = \mathtt{0000000000000002}$，中间四轮轮密钥全零（$RK_3=RK_4=RK_5=RK_6=0$）。
- **活跃分组与共享变量：** 8 个轮/分组单元中仅有 $M = 4$ 个活跃分组（第 3、4 轮第一组与第 5、6 轮第二组），保留 7 个 4 比特共享差分变量 $\boldsymbol{\xi} = (x,y,d_0,d_1,w,z_2,z_3)$：
  $$
  r_{\mathrm A} = 2^{-64} \sum_{x,y,d_0,d_1,w,z_2,z_3 \in \mathbb{F}_2^4}
  n_3(x,y)\, n_4(x,d_0,d_1,y)\, n_5(d_0,d_1,w,z_2,z_3)\, n_6(x,w,z_2,z_3).
  $$
- **因子图变量消元（7 变量 $\to$ 3 变量）：** 定义两个 3 变量辅助表
  $$
  \mathcal{A}(x,d_0,d_1) = \sum_{y \in \mathbb{F}_2^4} n_3(x,y)\,n_4(x,d_0,d_1,y),\qquad
  \mathcal{B}(x,d_0,d_1) = \sum_{w,z_2,z_3 \in \mathbb{F}_2^4} n_5(d_0,d_1,w,z_2,z_3)\,n_6(x,w,z_2,z_3),
  $$
  从而严格等价化简为 $r_{\mathrm A} = 2^{-64} \sum_{x,d_0,d_1} \mathcal{A}(x,d_0,d_1)\mathcal{B}(x,d_0,d_1)$。
- **独立复算结果**（[orbit_and_em_verification.json](../../draft_artifact/em_orbit_theory_copt_20261222/results/orbit_and_em_verification.json)）：
  $$
  n_{\mathrm A} = 12\,218\,767\,224\,340\,480,\qquad
  r_{\mathrm A} = \frac{45\,518\,455}{2^{36}} \approx 0.000662381 \approx 2^{-10.560052}.
  $$
  与真实四轮全零轮密钥 8,000 万次实验观测频率 `50,150 / 80,000,000 ≈ 2^{-10.6395}` 相比，模型值偏高约 $5.66\%$，反映了跨轮基准输入相关性带来的轻微偏差；因此该值作为逐轮零失配 Markov 模型的精确估计使用，不宣称为固定密钥四轮的无条件精确值。

---

## 4. 全区分器概率组合的三层口径与边界规范

为避免在论文第 3 章与第 4 章混用不同层次的概率指标，统一区分以下三层口径：

| 层次 | 表达式 | 所依赖前提与适用位置 | 当前权威数值参考 |
| :--- | :--- | :--- | :--- |
| **层 1：搜索筛选粗估** | $P_{\mathrm{est}} = 2^{-2Wu-2Wl-2\mathrm{CAS}}$ | 独立性假设 + 每个共同活跃 S 盒估为 $2^{-2}$；**仅用于第 3.2 节不同三段划分的统一横向比较** | SK 10r：$2^{-56}$；RK 18r：$2^{-56}$ |
| **层 2：单特征启发式组合** | $P_{\mathrm{heur}} = 2^{-2Wu-2Wl}\, r$ | 外部段单条特征 DDT 权重乘积 + 本文 $E_m$ 推导值 $r$；属于启发式分量乘积 | SK 10r：$2^{-58.56}$；<br>RK 18r（COPT 新路径）：局部均匀 $2^{-54.59}$，**真实 $\Omega_K$ 域精确均值 $2^{-54.29}$** |
| **层 3：外部固定端点聚类组合** | $P_B \approx \hat p^2\, r\, \hat q^2$ | 固定外部端点下枚举所有可行差分路径求聚类和 $(\hat p, \hat q)$，再与 $r$ 组合；用于精细化攻击数据复杂度评估 | SK 10r（$\hat p=\hat q=5/2^{13}$）：$2^{-53.27}$；<br>RK 18r（COPT 新路径）：外部段聚类待按需补跑 |

> **写作边界提醒：**
> 1. 无论层 2 还是层 3，将外部段概率与中间段连接概率直接相乘仍依赖外部事件与中间数据分布近似独立的启发式组合前提，不应宣称为经过全 10 轮或全 18 轮四元组直接采样证实的严格下界；
> 2. 展示数值按指数保留小数点后两位（如 $2^{-54.29}$、$2^{-53.27}$），所有后续数据复杂度与成功率推导均须使用精确分数进行计算。
