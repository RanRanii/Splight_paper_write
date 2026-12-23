# Splight 外部段固定端点差分路径聚类总归档 (`external_trail_clustering`)

本目录统一归档论文两个核心飞去来器区分器在外部段 $(E_0, E_1)$ 上的固定端点差分路径聚类实验、独立复核脚本与完整路径见证，与中间段 $E_m$ 精确概率归档 [`draft_artifact/em_orbit_theory_copt_20261222/`](../em_orbit_theory_copt_20261222/README.md) 配套使用。

## 1. 目录结构

```text
draft_artifact/external_trail_clustering/
├── README.md                              # 本总览说明
├── sk10_343_clustering_20261223/          # SK 10 轮 (3,4,3) 外部段聚类复核与归档
│   ├── README.md
│   ├── source_frozen/3-4-3_636.json       # 冻结自 3-4-3_636-1020（2026-12-23 已裁定采纳）
│   ├── scripts/cluster_sk10_343.py
│   └── results/
│       ├── summary.json
│       ├── weight_distribution.csv
│       └── {upper,lower}_trails.jsonl
└── rk18_copt_clustering_20261223/         # RK 18 轮 (8,2,8) COPT-new 权威解外部段聚类
    ├── README.md
    ├── source_frozen/copt_new_8-2-8.json
    ├── scripts/cluster_rk18_copt.py
    └── results/
        ├── summary.json
        ├── weight_distribution.csv
        ├── fixed_{upper,lower}_trails.jsonl
        ├── segment_fixed_ks18_{upper,lower}_trails.jsonl
        └── segment_free_ks18_lower_trails.jsonl
```

## 2. 核心结果总览（均为零截断全局完备）

| 区分器 | 子目录 | 模式 | $E_0$ 路径数 / 完备区间 / $P_U$ | $E_1$ 路径数 / 完备区间 / $P_L$ | 配套 $r$（精确值） | 组合 $P_B = P_U^2 P_L^2 r$ |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **SK 10 轮 $(3,4,3)$**<br>(`3-4-3_636-1020`) | `sk10_343_clustering_20261223/` | 单密钥固定端点 | 9 条 / $[12,16]$ / $\frac{5}{2^{13}} \approx 2^{-10.68}$ | 9 条 / $[12,16]$ / $\frac{5}{2^{13}} \approx 2^{-10.68}$ | $r_{\mathrm A} = \frac{45\,518\,455}{2^{36}} \approx 2^{-10.56}$ | $\frac{28\,449\,034\,375}{2^{88}} \approx \mathbf{2^{-53.27}}$ |
| **RK 18 轮 $(8,2,8)$**<br>(`copt_new_8-2-8`) | `rk18_copt_clustering_20261223/` | 保守联合口径<br>(`fixed` 含 $W_K=4$ / `segment_fixed_ks18` / `segment_free_ks18` 完全一致) | 1 条 / $[8,8]$ / $\frac{1}{2^8} = 2^{-8.00}$ | 3 条 / $[18,19]$ / $\frac{1}{2^{17}} = 2^{-17.00}$ | $r_{\mathrm{RK,new}}^{\Omega_K} = \frac{3347}{2^{14}} \approx 2^{-2.29}$ | $\frac{3347}{2^{64}} \approx \mathbf{2^{-52.29}}$ |
| **RK 18 轮 $(8,2,8)$**<br>(`copt_new_8-2-8`) | `rk18_copt_clustering_20261223/` | $\Omega_K$ 域内纯数据口径<br>(`fixed` 不计重复 $W_K=4$) | 1 条 / $[8,8]$ / $\frac{1}{2^8} = 2^{-8.00}$ | 3 条 / $[14,15]$ / $\frac{1}{2^{13}} = 2^{-13.00}$ | $r_{\mathrm{RK,new}}^{\Omega_K} = \frac{3347}{2^{14}} \approx 2^{-2.29}$ | $\frac{3347}{2^{56}} \approx \mathbf{2^{-44.29}}$ |

## 3. 统一验证保障与待决策事项

1. **求解器与零截断完备性**：两组实验均基于 Python 3.12 + `z3 4.16.0`，分别给出了显式的下界与上界 `UNSAT` 排空证明；RK 18 轮还通过完全移除权重约束的穷举复核，以及对历史 Gurobi RK 18 轮基线的交叉复现（精确还原 1+4 条、$27/2^{22}$），验证建模零误差。
2. **尚未修改正文章节**：本目录仅归档计算与验证产物，`draft/chapters/` 与 `iie-word/draft_latex/` 待最终口径明确后统一同步：
   - **决策 1（已裁定，2026-12-23）**：SK 10 轮 $(3,4,3)$ 最终采纳 **`3-4-3_636-1020`**（与当前正文及 SK 13 轮攻击一致）；未采纳的新版 `2026-12-22` 对称解对照推导归档于 [`../supplementary_materials/sk10_343_copt_vB_comparison_20261223/`](../supplementary_materials/sk10_343_copt_vB_comparison_20261223/README.md)；
   - **决策 2（待定）**：RK 18 轮及 RK 22 轮 Rectangle 攻击最终采用的 $P_{B,\mathrm{RK}}$ 口径（保守联合 $2^{-52.29}$ vs $\Omega_K$ 域内条件数据 $2^{-44.29}$）。
