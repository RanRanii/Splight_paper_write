# SK 10 轮 $(3,4,3)$ 区分器固定端点外部段差分路径聚类归档

- 复核归档日期：2026-12-23（原始 PySAT 完整聚类完成于 2026-10-28）
- 冻结输入：`source_frozen/3-4-3_636.json`（源自 `Splight_H_COPT/results/3-4-3_636-1020/3-4-3_636.json`，SHA-256：`A00039E8D4C3B7CA57C50AAA871429602E5B77782D7E27173BB2A1D74E3CD7E8`；**2026-12-23 已裁定作为正文采纳版本**，与当前第 3、4 章正文及 SK 13 轮攻击完全一致；未采纳的新版对称解 `2026-12-22` 对照归档见 `../../supplementary_materials/sk10_343_copt_vB_comparison_20261223/`）
- 求解器环境：Python 3.12 + `z3 4.16.0`（纯布尔 CNF + 精确 Pseudo-Boolean 基数约束 + 纯差分变量投影阻断）

## 1. 复现命令

```powershell
python draft_artifact\external_trail_clustering\sk10_343_clustering_20261223\scripts\cluster_sk10_343.py
```

实测端到端耗时约 `12 s`。

## 2. 固定端点与完整枚举结果

- **Upper ($E_0$，第 0–2 轮，3 轮)**：$\alpha = \mathtt{2000000022020200} \to \Delta X_3 = \mathtt{0200000000000000}$
- **Lower ($E_1$，第 7–9 轮，3 轮)**：$\nabla X_7 = \mathtt{0000000000000002} \to \delta = \mathtt{0020020000002000}$

| 权重 $W$ | Upper 路径数 | Lower 路径数 | 单权重贡献 | 状态 |
| :---: | :---: | :---: | :---: | :---: |
| $\le 11$ | 0 | 0 | $0$ | `UNSAT`（`PbLe(11)` 一次性排空） |
| 12 | 1 | 1 | $2^{-12}$ | `COMPLETE` |
| 13 | 2 | 2 | $2\cdot 2^{-13}$ | `COMPLETE` |
| 14 | 0 | 0 | $0$ | `COMPLETE`（`UNSAT`） |
| 15 | 2 | 2 | $2\cdot 2^{-15}$ | `COMPLETE` |
| 16 | 4 | 4 | $4\cdot 2^{-16}$ | `COMPLETE` |
| $\ge 17$ | 0 | 0 | $0$ | `UNSAT`（`PbGe(17)` 一次性排空） |
| **合计** | **9** | **9** | **$5/2^{13} \approx 2^{-10.6781}$** | **全局 100% 完备（零截断误差）** |

- **外部段聚类和**：$\hat p = \hat q = \frac{5}{2^{13}} \approx 2^{-10.678072}$，$\hat p^2 \hat q^2 = \frac{625}{2^{52}} \approx 2^{-42.712288}$。
- **与 SK 四轮 $E_m$ Markov 模型值组合**（$r_{\mathrm A} = \frac{45\,518\,455}{2^{36}} \approx 2^{-10.560052}$）：
  $$
  P_{B,\mathrm{SK}} = \hat p^2 r_{\mathrm A} \hat q^2 = \frac{28\,449\,034\,375}{2^{88}} \approx 2^{-53.272339} \approx 2^{-53.27}.
  $$
- **独立校验**：全部 9+9 条路径逐 S 盒重算 DDT 权重无误、投影哈希唯一、原始接受路径均包含在内，且与 2026-10-28 原 PySAT/Glucose4 聚类结果完全一致。

## 3. 产物清单
- `results/summary.json`：完整精确分数、边界查询与组合摘要
- `results/weight_distribution.csv`：逐权重路径数与贡献表
- `results/upper_trails.jsonl`、`results/lower_trails.jsonl`：全部 9+9 条投影差分见证
