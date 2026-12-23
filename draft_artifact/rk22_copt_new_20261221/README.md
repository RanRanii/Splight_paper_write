# RK 22-Round (2+18+2) Rectangle Key Recovery — COPT-New Path Artifact

本目录存放基于 COPT 新路径 `copt_new_8-2-8.json` 构造的 Splight 22 轮（$2+18+2$）相关密钥 Rectangle 攻击的扩展数据、$\mathcal{F}_0$ 轨道密钥域无损精确计数脚本及结果，用于支撑论文第 4.2 节的理论推导与数值更新。

## 1. 路径与参数基线

- **核心区分器来源**：`../rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json`（$8+2+8$，单侧 SAT / PASS）
- **核心边界差分**：$\alpha = \mathtt{0000000002000000}$，$\delta = \mathtt{0020000000000002}$
- **核心入口密钥状态差分（完整第 2 轮）**：
  - $\Delta\kappa = \mathtt{00000020000002000000200000020000}$
  - $\nabla\kappa = \mathtt{00C0004000000C004000800000020006}$
- **第 4.2 节采用的核心概率口径**：$\Omega_{K,22}$ 域内条件数据主概率 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}=3347/2^{56}\approx 2^{-44.29}$（统一主算例 $\mu_{\mathrm{RK}}=4$）
- **两端扩展自由度与子密钥位置**：
  - $r_b = 32$ 比特，$r_f = 40$ 比特
  - $I_0=\{0,2,3,4,6,7\}$，$I_1=\{2,6\}$，$I_{20}=\{0,2,3\}$，$I_{21}=\{0,1,2,3,4,6,7\}$（单轨 18 半字节 / 72 比特，四轨显式 288 比特）
  - 密文侧部分解密边界状态编码：64 比特紧凑双射编码 $\sigma_u(C;\gamma)$（$24+28+12$ 比特，单条 22 次数据通路 S 盒），配合记录级两步哈希匹配（下边 64 比特碰撞 + 明文结构编号匹配）

## 2. 目录结构

```text
rk22_copt_new_20261221/
├── README.md                                            # 本说明文件
├── source_frozen/
│   ├── copt_new_8-2-8.json                              # 冻结的核心 18 轮路径 JSON
│   └── xrright_keyrecovery_rk_filled_data_copt_local.tex # 2+18+2 扩展绘图与数据核验源
├── scripts/
│   ├── count_f0_copt_rk22.py                            # F0 轨道无损精确枚举脚本（纯 Python 3）
│   ├── check_rk22_free_orbits.py                        # F1..F3 自由轨道精确像空间与 FWHT 原像极值验证
│   ├── verify_rk22_signature_and_replay.py              # 64 比特双射边界编码与计数等价校验
│   └── verify_rk22_record_level_join.py                 # 真实 22 轮三算法（基线/显式对/记录级两步哈希）等价与规模化验证
└── results/
    ├── f0_exact_count.json                              # 核心轨道 F0 精确计数结果
    ├── rk22_free_orbits_exact.json                      # 自由轨道 F1..F3 与完整 128 比特精确投影结果
    └── rk22_record_level_join_verification.json         # 记录级两步哈希匹配等价与加速实测结果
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
2. **自由轨道精确核定（2026-12-22 补齐）**：`check_rk22_free_orbits.py` 已证实 $\mathcal F_1,\mathcal F_2,\mathcal F_3$ 的联合投影乘子严格达到满射 $2^{44}$、密文侧乘子严格达到 $2^{28}$，并经 FWHT 得出完整主密钥原像规模精确收敛于 $[2^{51.95}, 2^{52.05}]$（详见 `results/rk22_free_orbits_exact.json`）。
3. **正文对应与记录级两步哈希匹配升级（2026-12-23 更新）**：本目录结果直接对应 `draft/chapters/04_rectangle_attack.md` 第 4.2 节。经 `verify_rk22_record_level_join.py` 在真实 22 轮 Splight 与真实 $\Omega_{K,22}$ 四密钥见证上实测证实，记录级两步哈希匹配（下边 64 比特部分解密边界碰撞 + 明文结构编号对匹配）与无预猜基线及显式消息对连接 100% 逐元素等价。在 $P_{B,\mathrm{RK}}^{\Omega_K\text{-data}}\approx 2^{-44.29}$、$\mu_{\mathrm{RK}}=4$ 下，数据（$4D\approx 2^{57.15}$）、部分解密与记录级哈希匹配（$2^{94.73}$）、四元组输出（$2^{83.88}$）、明文侧筛选（$\le 2^{104.29}$）、原像验证（$2^{90}$）与峰值存储（$\approx 2^{62.0}\text{ B}$）全部阶段均严格显著低于同弱密钥域穷举基准 $\lvert\Omega_{K,22}\rvert=2^{110}$ 与全空间穷举基准 $2^{128}$。
