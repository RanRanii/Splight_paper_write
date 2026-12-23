# RK 18 轮 $(8,2,8)$ 区分器（COPT-new 权威解）固定端点外部段差分路径聚类归档

- 生成日期：2026-12-23
- 冻结输入：`source_frozen/copt_new_8-2-8.json`（源自 `Splight_H_RK_COPT/results/8-2-8_636/8-2-8_636.json` 及 `draft_artifact/rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json`，SHA-256：`C59E643ED06A0E59B26D957F5F9496E268438F6C1B0E7DF823969570A5B3E3A2`）
- 求解器环境：Python 3.12 + `z3 4.16.0`（纯布尔 CNF + 精确 Pseudo-Boolean 基数约束 + 纯差分变量投影阻断）

## 1. 复现命令

```powershell
python draft_artifact\external_trail_clustering\rk18_copt_clustering_20261223\scripts\cluster_rk18_copt.py
```

实测端到端总耗时约 `54.86 s`（含 5 个 8 轮 Z3 建模实例构建、上下界 `UNSAT` 排空、逐权重精确枚举与纯 Python 独立重算校验）。

## 2. 固定端点与三种聚类口径定义

- **Upper ($E_0$，全局第 0–7 轮，8 轮)**：
  - 数据端点：$\alpha = \mathtt{0000000002000000} \to \Delta X_8 = \mathtt{0000200000000000}$
  - 密钥边界：$KS_0 = \mathtt{00000020000002000000200000020000}$，$KS_8 = \mathtt{00000020000002000000000000000000}$
  - 基础单条特征权重：$W_D = 8,\; W_K = 0,\; W_T = 8$
- **Lower ($E_1$，全局第 10–17 轮，8 轮)**：
  - 数据端点：$\nabla X_{10} = \mathtt{0000000000020000} \to \delta = \mathtt{0020000000000002}$
  - 密钥边界：$KS_{10} = \mathtt{8000000000020008000000000E000000}$，$KS_{18} = \mathtt{00000000000200000080000000000000}$
  - 基础单条特征权重：$W_D = 14,\; W_K = 4,\; W_T = 18$

脚本同时独立运行并归档了三种口径：
1. **`fixed`（固定轮密钥差分口径）**：逐轮固定接受特征的 32-bit 轮密钥差分 $rk_0,\dots,rk_7$，仅在数据状态 $(x,y,ak,z)$ 上枚举，保证所有聚类路径严格共享同一相关密钥可行域 $\Omega_K$ 与精确 $E_m$ 概率 $r_{\mathrm{RK,new}}^{\Omega_K} = 3347/16384$。
2. **`segment_fixed_ks18`（两端固定 128-bit 密钥状态口径）**：联合编码数据状态与局部密钥扩展，$E_0$ 固定 $(KS_0, KS_8)$，$E_1$ 固定 $(KS_{10}, KS_{18})$，按联合权重 $W_T = W_D + W_K$ 枚举。
3. **`segment_free_ks18`（历史 `Splight_test` Stage-2 兼容口径）**：$E_0$ 固定 $(KS_0, KS_8)$，$E_1$ 仅固定起点 $KS_{10}$ 并放开终点 $KS_{18}$，按联合权重 $W_T = W_D + W_K$ 枚举。

## 3. 完整枚举结果（零截断全局完备）

**核心发现：对于 COPT-new 权威解，三种口径（`fixed`、`segment_fixed_ks18`、`segment_free_ks18`）在全局无截断搜索下收敛为完全同一批路径集合——Upper 唯一 1 条、Lower 精确 3 条，且全部共享唯一密钥路径与唯一终点 $KS_{18}$。**

### 3.1 Upper ($E_0$, 8 轮)

| 口径 | 下界排空 | 上界排空 | 完备窗口 | 路径总数 | $(W_D, W_K)$ 分布 | 精确概率 $P_U$ | $-\log_2 P_U$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `fixed` | `W_D <= 7 UNSAT` | `W_D >= 9 UNSAT` | $[8, 8]$ | 1 | $(8, 0): 1$ | $1/256$ | $8.00$ |
| `segment_fixed_ks18` | `W_T <= 7 UNSAT` | `W_T >= 9 UNSAT` | $[8, 8]$ | 1 | $(8, 0): 1$ | $1/256$ | $8.00$ |
| `segment_free_ks18` | 同上 | 同上 | $[8, 8]$ | 1 | $(8, 0): 1$ | $1/256$ | $8.00$ |

### 3.2 Lower ($E_1$, 8 轮)

| 口径 | 下界排空 | 上界排空 | 完备窗口 | 路径总数 | 不同 $KS$ 路径数 | $(W_D, W_K)$ 分布 | 精确概率 | $-\log_2 P$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `fixed`（纯数据） | `W_D <= 13 UNSAT` | `W_D >= 16 UNSAT` | $[14, 15]$ | 3 | 1（固定） | $(14,4):1,\;(15,4):2$ | $P_{L,\mathrm{data}} = 1/8192$ | $13.00$ |
| `fixed`（含固定 $W_K=4$） | 同上 | 同上 | $[14, 15]$ | 3 | 1（固定） | $(14,4):1,\;(15,4):2$ | $P_L = 1/131072$ | $17.00$ |
| `segment_fixed_ks18` | `W_T <= 17 UNSAT` | `W_T >= 20 UNSAT` | $[18, 19]$ | 3 | 1 | $(14,4):1,\;(15,4):2$ | $P_L = 1/131072$ | $17.00$ |
| `segment_free_ks18` | `W_T <= 17 UNSAT` | `W_T >= 20 UNSAT` | $[18, 19]$ | 3 | 1（唯一 $KS_{18}$） | $(14,4):1,\;(15,4):2$ | $P_L = 1/131072$ | $17.00$ |

- **Lower 3 条路径的结构成因**：在局部第 0–6 轮（全局第 10–16 轮）所有数据与密钥差分状态完全刚性唯一；仅在局部第 7 轮（全局第 17 轮，$X_{17} = \mathtt{00000002\,00000000}$, $RK_{17} = 0$, $Z_{17} = \mathtt{00002000}$）出现单个活动半字节的 $S_1 \to \mathcal{L} \to S_2$ 分支：
  - $2 \xrightarrow{S_1} 2 \xrightarrow{\mathcal{L}} 2 \xrightarrow{S_2} 2$（权重 $2+2=4$，总 $W_D=14$）
  - $2 \xrightarrow{S_1} 6 \xrightarrow{\mathcal{L}} 6 \xrightarrow{S_2} 2$（权重 $2+3=5$，总 $W_D=15$）
  - $2 \xrightarrow{S_1} \mathtt{E} \xrightarrow{\mathcal{L}} \mathtt{E} \xrightarrow{S_2} 2$（权重 $2+3=5$，总 $W_D=15$）
  三者局部概率和为 $2^{-4} + 2^{-5} + 2^{-5} = 2^{-3}$，使 $P_L$ 相比单条特征精确提升 **+1 bit**（$P_L^2$ 提升 **+2 bit**）。

## 4. 独立校验与历史基线交叉验证

1. **逐路径纯 Python 独立校验**：全部路径均通过逐轮 Feistel 递推、线性层 $\mathcal{L}$、密钥扩展递推、全部数据/密钥 S 盒 DDT 权重重算、投影 SHA-256 唯一性检查以及原始接受特征包含性断言。
2. **完全无权重约束穷举复核**：对 `segment_free_ks18/lower` 与 `segment_free_ks8/upper` 移除全部 Pseudo-Boolean 权重约束后直接穷举，Z3 分别在 `0.781 s` 和 `0.407 s` 内证明全部空间仅含上述 **3 条**（Lower）与 **1 条**（Upper）路径（`exhausted=True`）。
3. **历史 Gurobi RK 18 轮基线交叉验证**：使用同一 `RKSegmentZ3` 建模类对历史旧解 `Splight_test/distinguishers/RK-BD-18r_8-2-8_636/truncated_0001` 执行无约束穷举，在 `0.797 s` / `0.391 s` 内逐比特复现了原 PySAT/Glucose4 的全部结果——Upper 唯一 1 条 $(8,0)$，Lower 精确 4 条 $(14,4),(15,4),(17,4),(18,4)$（分属 2 个不同 $KS_{18}$ 终点，联合和 $27/2^{22}$），确认本脚本的 Z3 编码与原验证项目完全等价且无任何漏解。

## 5. 与 COPT-new $E_m$ 精确概率组合结果（供 $P_B$ 口径决策）

结合 `draft_artifact/em_orbit_theory_copt_20261222` 得到的精确 $E_m$ 概率（$\Omega_K$ 域精确值 $r_{\mathrm{RK,new}}^{\Omega_K} = \frac{3347}{16384} \approx 2^{-2.2913}$；16 值均匀均值 $\bar r_{\mathrm{RK,new}} = \frac{1361}{8192} \approx 2^{-2.5895}$）：

| 组合口径 | $P_U$ | $P_L$ | $r_{\mathrm{RK,new}}$ | 精确分数 $P_{B,\mathrm{RK}} = P_U^2 P_L^2 r$ | $-\log_2 P_{B,\mathrm{RK}}$ | 说明 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| 保守联合口径（含 $W_K=4$，与三种模式一致）+ $r^{\Omega_K}$ | $1/256$ | $1/131072$ | $3347/16384$ | $3347 / 2^{64}$ | **$52.29$** | 与历史论文口径可比（旧 Gurobi 聚类后为 $2^{-55.02}$）；但在 $K\in\Omega_K$ 条件下对 $E_1$ 密钥权重存在重复计费 |
| 保守联合口径（含 $W_K=4$）+ $\bar r$ | $1/256$ | $1/131072$ | $1361/8192$ | $1361 / 2^{63}$ | $52.59$ | 对应 16 值均匀平均参考下界 |
| $\Omega_K$ 域内纯数据口径（不含 $W_K=4$）+ $r^{\Omega_K}$ | $1/256$ | $1/8192$ | $3347/16384$ | $3347 / 2^{56}$ | **$44.29$** | 给定 $K\in\Omega_K$（已通过 $|\Omega_K|=2^{110}$ 支付全局 22 轮密钥差分概率 $2^{-18}$）时的域内条件数据飞去来器概率 |

## 6. 产物清单

- `source_frozen/copt_new_8-2-8.json`：冻结输入特征
- `scripts/cluster_rk18_copt.py`：三种口径联合求解与独立校验脚本
- `results/summary.json`：完整精确分数、边界查询日志与组合摘要
- `results/weight_distribution.csv`：全部模式与侧别的 $(W_D, W_K, W_T)$ 分布表
- `results/fixed_{upper,lower}_trails.jsonl`、`results/segment_fixed_ks18_{upper,lower}_trails.jsonl`、`results/segment_free_ks18_lower_trails.jsonl`：全部路径投影见证
