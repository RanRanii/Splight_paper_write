# RK18-COPT-D03A-20261220 — COPT `8-2-8_636` 的 D-03-A 同法 18 轮核验

- 日期：2026-12-20（Asia/Shanghai）
- 目的：**沿用 D-03-A 的方法**（不重新搜索）核验 COPT 搜索工程 `Splight_B_Search` 的 RK 18 轮结果 `8-2-8_636` 是否也存在旧 Gurobi 路径中由 D-03-A 定位到的联合可实现性问题。
- 基线与数据源：`E:\Codex_project\Splight_研究辅助\Splight_BD_search\Splight_H_RK_COPT\results.zip`（BDLOCAL，commit `c4e8ae73f0ff3d4211cb0d228c52113d7806e84e`，branch `main`）；`8-2-8_636/.json/8-2-8.json` 等条目已冻结到本目录 `source_frozen/`。
- 方法来源：`Splight_paper_write` 分支 `research/v03-d03a-original18-20261124`（commit `11418162b4d5ee194a664cadeb1f814c4bd6a757`，2026-11-24），脚本与本目录内的 `scripts/d03a_copt18.py` 同源。

## 1. 方法（与 D-03-A 相同）

D-03-A 的核心做法：把原独立 18 轮 RK-Boomerang 区分器的具体差分特征，用 Z3 `QF_BV` 编码为四条真实 18 轮密钥编排 + 四条真实加密轨迹（四主密钥仅由 128-bit 基准主密钥 $K$ 及两个差分 $\Delta K,\nabla K$ 生成），再分层次核验：

- **密钥模式**
  - `entry`：只限制四主密钥的原始 XOR 关系；
  - `outer_rk`：在 `entry` 上再固定上下两条平行边的原外部具体轮密钥差分（upper 轮 0..7、lower 轮 10..17）；
  - `recorded_ks`：在 `outer_rk` 上再固定原记录中的 upper `KS0..8` 与 lower `KS0..18` 具体密钥状态差分。
- **数据范围**
  - `middle`：固定 $X_8$ 的 upper 差分与 $X_{10}$ 的 lower 差分，执行真实第 8、9 轮；
  - `last_upper_middle`：固定 $\Delta X_7=0$、$\Delta X_8$、$\nabla X_{10}$，执行真实第 7、8、9 轮（原完整具体特征的必要子系统）；
  - `full`：从 `cutpoint=X_8` 向两端重建完整 18 轮，核对全部 `x/y/l/ak/z/ks_global/rk` 具体差分；
  - `endpoints`：只固定 $X_0$ 的两条 upper 差分 $\alpha$ 与 $X_{18}$ 的两条 lower 差分 $\delta$，执行全部 18 轮，不固定内部差分。
- 所有 SAT 都要求 Z3 模型外加普通 Python 回放 PASS 才算数；`UNSAT` 由 Z3 给出；`UNKNOWN/TIMEOUT` 保持未决。

### 1.1 为适配 COPT 所做的最小改动

1. `SRC` 由旧 Gurobi 冻结源 `original_8-2-8.json` 改为本目录 `source_frozen/copt_8-2-8.json`。
2. 两个“截断 upper 中间轮密钥活跃”查询的活跃位置改为从 COPT `upper_trail` 动态读取（旧版硬编码 `(8,1)`、`(9,0)`）：
   - COPT `upper_trail.rk_8 = 00000100` → 位置 **5**（旧版为位置 1）；
   - COPT `upper_trail.rk_9 = 00001000` → 位置 **4**（旧版为位置 0）。
3. 任务标签为 `D-03-A-COPT`，并在输出中记录 COPT 来源路径；其余模型与查询逻辑未变。

### 1.2 环境与复现

- Python 3.12.10；`z3` 4.16.0；无需 COPT/Gurobi（纯 Z3 SMT）。
- `vendor/enc.py` 来自 D-03-A 分支 `support/chapter04_rectangle_attack/vendor/enc.py`（同 `Splight_figure_generate` 提交 `96bb1dc3…`；git blob SHA-256 `5308c1fe…`；本目录解压后为 CRLF、本地文件字节 SHA-256 `ec8c3101…`，归一化换行后与 blob 一致。行为自检通过：`encrypt_state`/`decrypt_state` 测试向量 `1A6CC67730856F30`）。

在本目录下运行：

```powershell
cd scripts
python d03a_copt18.py --out ..\results\result.json --timeout-ms 30000 --full-timeout-ms 90000
python verify_witness.py
```

## 2. 冻结输入（COPT `8-2-8_636`）

| 文件（`source_frozen/`） | 说明 | SHA-256 |
|---|---|---|
| `copt_8-2-8.json` | `results.zip` 的 `8-2-8_636/.json/8-2-8.json`（含 `parameters/upper_trail/middle_part/lower_trail/diff_upper_trail/diff_lower_trail`） | `BD5C16FC9FBD6591826972AB23CC4F0AE7E7832CC0E25D4E8EF6FD5F71D40BE5` |
| `exact_summary.json` | COPT exact 双层搜索结果 | `E5CDFAB239BC227899C150D23886F13DB1829A41962B67A0D270D2FF8F7C8478` |
| `upper_accepted.json` | COPT upper accepted（weight 8，SAT/PASS） | `30956B3E624E790598246722AD2F22A4D0D82C925DBF08287804F5E5470EECCA` |
| `lower_accepted.json` | COPT lower accepted（weight 18，SAT/PASS） | `20BF80EB8CE8FB7F43FB6F9D7413C068998CD17DFE32A3243CE5CAE62DE84B6E` |
| `truncated_path.json` | COPT truncated 路径（`s_1=0001000010000000`，活跃索引 3、8） | `D84B1D3EC86138472721C7832586D0C9A87B2232BEC1DF23B9C74B618B90CBF1` |
| `8-2-8.txt`、`terminal_print.txt` | 结果摘要与终端日志 | — |
| `old_gurobi_8-2-8.json`、`old_gurobi_d03a_README.md`、`old_gurobi_d03a_result.json` | 旧 Gurobi D-03-A 冻结源与结果（仅供对照） | — |

COPT 的关键输入参数（来自 `copt_8-2-8.json`）：

- 主密钥差分：upper $\Delta K=\mathtt{00000020000002000000200000020000}$、lower $\nabla K=\mathtt{00C000B000000200000090000002000E}$（与旧 Gurobi 不同）；
- 数据端点：$\alpha=\mathtt{0000000002000000}$、$\delta=\mathtt{0020000000000002}$（与旧 Gurobi 不同）；
- 中间边界：$\Delta X_8=\mathtt{0000200000000000}$、$\nabla X_{10}=\mathtt{00000000000E0000}$；
- upper 权重 8、lower 权重 18；`middle_part.s_1=0001000010000000`（共同活跃位置 (9,3),(9,8)）。

## 3. 结果

### 3.1 全部查询（COPT vs 旧 Gurobi）

| 查询 | COPT 状态 | COPT 秒 | 旧 Gurobi（D-03-A）状态 |
|---|---|---:|---|
| `core_entry_key_domain` | sat | 0.16 | sat |
| `truncated_upper_rk8_active`（COPT 位置 5 / 旧位置 1） | **unsat** | 0.28 | unsat |
| `truncated_upper_rk9_active`（COPT 位置 4 / 旧位置 0） | **unsat** | 0.30 | unsat |
| `recorded_outer_rk_key_domain` | sat | 0.35 | sat |
| `recorded_key_characteristics` | sat | 0.25 | sat |
| `standalone_middle` | sat | 3.83 | sat |
| `last_upper_middle_entry` | sat | 1.70 | sat |
| `last_upper_middle_outer_rk` | **sat** | 2.30 | **unsat** |
| `last_upper_middle_recorded_ks` | **sat** | 2.07 | **unsat** |
| `full_original_concrete_characteristic` | **sat** | 88.80 | unsat_by_necessary_subsystem |
| `endpoint_only_distinguisher`（90 s 超时） | unknown | 90.10 | unknown |

### 3.2 结论

1. **COPT `8-2-8_636` 的原具体 18 轮特征在完整 recorded_ks 模型下是 SAT。** `full_original_concrete_characteristic` 使用真实 18 轮密钥编排与轮函数、四路径、全部记录的具体 `ks_global/rk/x/y/l/ak/z` 差分，Z3 返回 `sat`（88.80 s），脚本内 Python replay 通过；独立复核脚本 `verify_witness.py` 也返回 `PASS`（见 `results/witness_independent_check.json`）。
2. **旧 Gurobi 路径命中的三轮接口矛盾（`last_upper_middle_outer_rk/recorded_ks = UNSAT`）在 COPT 路径上不再出现：** 对应两项均为 SAT（2.30 s / 2.07 s）。因此旧 D-03-A 的否定结论**不适用于 COPT 这条新路径**。
3. **COPT 的 truncated 活动仍然在中间轮密钥活动处与真实密钥编排不一致**：`truncated_upper_rk8_active` 与 `truncated_upper_rk9_active` 在 COPT 自己的位置（8,5）与（9,4）仍是 UNSAT。这与旧版“`upper_trail` 标出 `rk_8`、`rk_9` 活跃但实际真实差分调度不可能非零”属于同类截断粗化现象（截断模型未施加真实密钥编排抵消）。**它不推翻具体接受特征**，因为 `diff_upper_trail` 只记录 `rk_0..7`，且完整 recorded_ks 模型已 SAT。
4. `endpoint_only_distinguisher` 仍为 `unknown`（90 s 超时）；这与旧版一致，不能据此断言或否认仅端点条件下存在其他路径。

### 3.3 SAT witness（`full_original_concrete_characteristic`）

- 四个真实主密钥：
  - `8C22FA2F2B986A3C7F83A45D2BA2D59F`（$K^{(a)}$）
  - `8C22FA0F2B98683C7F83845D2BA0D59F`（$K^{(b)}$）
  - `8CE2FA9F2B98683C7F83345D2BA0D591`（$K^{(c)}$）
  - `8CE2FABF2B986A3C7F83145D2BA2D591`（$K^{(d)}$）
- 中间三轮的轮密钥差分（`middle_rk_differences`）：
  - 第 7 轮：upper 边 `00000020`，lower 边 `00400000`
  - 第 8 轮：upper 边 `00000000`，lower 边 `02000000`
  - 第 9 轮：upper 边 `00000000`，lower 边 `80000000`
- 全部四条轨迹的 `data_states`（`X_0..X_18`）与四套 18 轮密钥状态均在 `results/result.json` 中；独立复核（`verify_witness.py`）已按 vendor `enc.py` 逐轮重算通过。

## 4. 边界与未完成项

- 本任务是 **存在性核验**：SAT 只证明存在一组兼容四元组，不证明区分器概率、不计算攻击复杂度，也不构成完整攻击。
- `endpoint_only_distinguisher` 未决；若需“仅端点条件下的广义 18 轮 Boomerang 事件”，需要更长超时或更强求解策略。
- 未修改任何仓库或论文文件；本目录独立保存核验脚本、冻结输入和结果。
- 与旧 Gurobi 的路径差异（第 3 章引用旧路径）仍是独立问题，需作者决定论文采用哪条路径。

## 5. 目录

```text
rk18_copt_d03a_20261220/
├── README.md
├── scripts/
│   ├── d03a_copt18.py          # 自 d03a_original18.py 最小适配（COPT 源 + COPT 活跃位置）
│   ├── d03a_original18.py      # D-03-A 原脚本（参考副本）
│   ├── v03_model.py / v03_enumerate.py / v03_c_fourpath_verify.py / v03_c_middle_probability.py
│   ├── verify_witness.py       # 独立回放 SAT witness（纯 Python + vendor enc.py）
│   └── reference_workflow_v03-d03a.yml
├── vendor/
│   ├── enc.py
│   └── README.md
├── source_frozen/
│   ├── copt_8-2-8.json / exact_summary.json / upper_accepted.json / lower_accepted.json
│   ├── truncated_path.json / 8-2-8.txt / terminal_print.txt
│   ├── old_gurobi_8-2-8.json / old_gurobi_d03a_README.md / old_gurobi_d03a_result.json
└── results/
    ├── result.json
    └── witness_independent_check.json
```
