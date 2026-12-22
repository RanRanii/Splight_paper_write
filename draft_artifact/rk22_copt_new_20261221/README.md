# RK 22-Round (2+18+2) Rectangle Key Recovery — COPT-New Path Artifact

本目录存放基于 COPT 新路径 `copt_new_8-2-8.json` 构造的 Splight 22 轮（$2+18+2$）相关密钥 Rectangle 攻击的扩展数据、$\mathcal{F}_0$ 轨道密钥域无损精确计数脚本及结果，用于支撑论文第 4.2 节的理论推导与数值更新。

## 1. 路径与参数基线

- **核心区分器来源**：`../rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json`（$8+2+8$，单侧 SAT / PASS）
- **核心边界差分**：$\alpha = \mathtt{0000000002000000}$，$\delta = \mathtt{0020000000000002}$
- **核心入口密钥状态差分（完整第 2 轮）**：
  - $\Delta\kappa = \mathtt{00000020000002000000200000020000}$
  - $\nabla\kappa = \mathtt{00C0004000000C004000800000020006}$
- **第 4.2 节采用的核心概率口径**：$P_B = 2^{-56}$
- **两端扩展自由度与子密钥位置**：
  - $r_b = 32$ 比特，$r_f = 40$ 比特
  - $I_0=\{0,2,3,4,6,7\}$，$I_1=\{2,6\}$，$I_{20}=\{0,2,3\}$，$I_{21}=\{0,1,2,3,4,6,7\}$（单轨 18 半字节 / 72 比特，四轨显式 288 比特）
  - 精确边界签名：64 比特双射签名 $\sigma_u(C;\gamma)$（$24+28+12$ 比特，单条 22 次数据通路 S 盒）

## 2. 目录结构

```text
rk22_copt_new_20261221/
├── README.md                                            # 本说明文件
├── source_frozen/
│   ├── copt_new_8-2-8.json                              # 冻结的核心 18 轮路径 JSON
│   └── xrright_keyrecovery_rk_filled_data_copt_local.tex # 2+18+2 扩展绘图与数据核验源
├── scripts/
│   └── count_f0_copt_rk22.py                            # F0 轨道无损精确枚举脚本（纯 Python 3）
└── results/
    └── f0_exact_count.json                              # 脚本自动生成的精确计数结果
```

## 3. 复现步骤

在仓库根目录或本目录下使用 Python 3 执行（无外部第三方库依赖）：

```bash
python draft_artifact/rk22_copt_new_20261221/scripts/count_f0_copt_rk22.py
```

脚本按 Splight 密钥编排的模 4 轨道不变量 $(i+b+j)\bmod 4$，在轮常数约定 $c_i = i \bmod 32$（$i=0,\ldots,21$）下对核心受约束轨道 $\mathcal{F}_0$ 执行无损精确枚举（搜索空间 $8\,388\,608$，实测耗时约 $53.55\text{ s}$），运行结束后自动将完整统计结果写入 `results/f0_exact_count.json`。

## 4. 精确计数结果摘要（2026-12-21 运行完成，耗时 53.55s）

- **可实现主密钥差分对 $(\Delta K|_{\mathcal{F}_0}, \nabla K|_{\mathcal{F}_0})$ 总数**：32 组（总有效 $\mathcal{F}_0$ 状态数 $524\,288 = 2^{19}$）
- **密钥域与联合投影共性**：全部 32 组差分对均满足 $|\Omega_K|_{\mathcal{F}_0}| = N_G(\mathcal{F}_0) = 16\,384 = 2^{14}$（即核心轨道上的联合投影严格单射），完整密钥域规模均为 $|\Omega_K| = 2^{14}\cdot 2^{96} = 2^{110}$，完整联合投影上界 $N_G \le 2^{14}\cdot 2^{44} = 2^{58}$。
- **密文侧投影分档统计**（按 $\Delta K|_{\mathcal{F}_0}$ 分组，每组含 8 个 $\nabla K|_{\mathcal{F}_0}$）：
  - $\Delta K|_{\mathcal{F}_0} = \mathtt{02008202}$：8 组均为 $N_{\Gamma_f}(\mathcal{F}_0) = 768 = 3\cdot 2^8$（$N_{\Gamma_f} \le 3\cdot 2^{36} \approx 2^{37.58}$，最优）
  - $\Delta K|_{\mathcal{F}_0} \in \{\mathtt{02002202}, \mathtt{02006202}\}$：各 4 组为 $1280$（$\approx 2^{38.32}$）、4 组为 $1536$（$\approx 2^{38.58}$）
  - $\Delta K|_{\mathcal{F}_0} = \mathtt{0200E202}$：4 组为 $1792$（$\approx 2^{38.81}$）、4 组为 $2304$（$\approx 2^{39.17}$）
- **密文侧投影最优代表实例**（$\Delta K|_{\mathcal{F}_0} = \mathtt{02008202}$ 族共 8 组并列最优，取首项）：
  - $\Delta K|_{\mathcal{F}_0} = \mathtt{02008202}$，对应 128 比特主密钥差分 $\Delta K = \mathtt{00002000\ 00000000\ 00800020\ 00000200}$
  - $\nabla K|_{\mathcal{F}_0} = \mathtt{48A2410C}$，对应 128 比特主密钥差分 $\nabla K = \mathtt{40008000\ 000A0002\ 00400010\ 00000C00}$
  - $|\Omega_K|_{\mathcal{F}_0}| = 16\,384 = 2^{14} \implies |\Omega_K| = 2^{110}$
  - $N_G(\mathcal{F}_0) = 16\,384 = 2^{14} \implies N_G \le 2^{58}$
  - $N_{\Gamma_f}(\mathcal{F}_0) = 768 = 3\cdot 2^8 \approx 2^{9.58} \implies N_{\Gamma_f} \le 3\cdot 2^{36} \approx 2^{37.58}$

## 5. 核验边界与正文对应

1. **双边严格校验**：脚本在核心轨道 $\mathcal{F}_0$ 上对全 22 轮四轨迹 $(a,b,c,d)$ 同步校验上方向第 $2\text{--}10$ 轮（$(a,b),(c,d)$）、下方向第 $2\text{--}20$ 轮（$(a,c),(b,d)$）及第 0 轮四密钥矩形关系，并使用 Python `tuple` 执行无损去重（无采样误差与整型截断）。
2. **自由轨道乘子**：$\mathcal{F}_1,\mathcal{F}_2,\mathcal{F}_3$ 在全 22 轮中密钥差分恒为零，其有效基准状态数严格为 $2^{96}$，扩展轮目标位置数对应联合投影上界 $2^{20+16+8}=2^{44}$ 与密文侧投影上界 $2^{12+8+8}=2^{28}$；这三个自由轨道像空间的精确紧致度尚待进一步核定。
3. **正文对应**：本目录结果直接对应 `draft/chapters/04_rectangle_attack.md` 第 4.2 节；在 $P_B = 2^{-56}$、$s=1$（$D=2^{60}, 4D=2^{62}$）条件下，精确边界签名方案的签名计算量（$\le 2^{99.58}$）、四元组输出量（$\le 2^{93.58}$）与明文侧局部检查量（$\le 2^{114}$）均低于 $2^{128}$，当前唯一超出 $2^{128}$ 的项为显式消息对重复建表项 $N_{\Gamma_f}2^{93} \le 2^{130.58}$。
