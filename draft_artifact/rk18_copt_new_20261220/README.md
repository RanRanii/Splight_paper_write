# RK18-COPT-NEW-D03A-20261220 — 本地新跑 COPT `8-2-8_636` 的 D-03-A 同法 18 轮核验

- 日期：2026-12-20（Asia/Shanghai）
- 目的：**沿用 D-03-A 方法**（不重新搜索）核验**本地新跑**的 COPT RK 18 轮结果 `Splight_BD_search/Splight_H_RK_COPT/results/8-2-8_636`（目录时间戳 2026-12-20 22:55:07，终端记录总求解时间 2007.56 s）。
- 与上一任务 `rk18_copt_d03a_20261220` 的区别：上一个任务核验的是 `results.zip` 中的 `8-2-8_636`；本地新跑的该目录是一条**不同的 lower 路径**（upper 相同、lower 不同），因此单独用本目录重新核验。

## 1. 输入冻结与数据差异

冻结文件在 `source_frozen/`：

| 文件 | 来源（本地新跑目录） | SHA-256 |
|---|---|---|
| `copt_new_8-2-8.json` | `.json/8-2-8.json` | `C59E643ED06A0E59B26D957F5F9496E268438F6C1B0E7DF823969570A5B3E3A2` |
| `exact_summary.json` | `exact_summary.json` | `318E7BDCA2156B8CA10F9D995253D559A9F911561D251A9406E21DDFFB409B6F` |
| `upper_accepted.json` | `truncated_0001/upper/accepted.json` | `5CFD900B1B4B24BD981F546A4F3B3D151B7DC43953759378F06E3B26126BA31E` |
| `lower_accepted.json` | `truncated_0001/lower/accepted.json` | `4AA3BDF2C4CF2D01C7849B6159F5FC067BE829CB30C481E837157C6EA37735FB` |
| `truncated_path.json` | `truncated_0001/truncated_path.json` | `2E8DFF1D292CFCBCBC686BA8BE778F7044A0C98C7032D7A63CA5AD592780D3D5` |
| `8-2-8.txt`、`terminal_print.txt`、`8-2-8_distinguisher.md`、`bmd.tex` | 同目录对应文件 | — |

### 1.1 与 zip 版的区分器数值差异（关键）

| 项目 | zip 版 `8-2-8_636` | 本地新跑 `results/8-2-8_636` |
|---|---|---|
| upper 具体路径（`diff_upper_trail`） | — | **完全相同**（121 字段一致） |
| upper `x_0` | `0000000002000000` | 相同 |
| upper `x_8` | `0000200000000000` | 相同 |
| upper `master_key_diff` | `00000020000002000000200000020000` | 相同 |
| upper 权重 | 8 | 8 |
| `middle_part.s_1` / common active | `0001000010000000` / 2 | 相同 |
| **lower `master_key_diff`** | `00C000B000000200000090000002000E` | `00C0004000000C004000800000020006` |
| **lower `x_0`** | `00000000000E0000` | `0000000000020000` |
| **lower `x_1`** | `0800000000000000` | `0A00000000000000` |
| **lower `x_2`** | `0000000008000000` | `000000000A000000` |
| lower `x_8`（$\delta$） | `0020000000000002` | 相同 |
| lower 权重 | 18 | 18 |
| `probtest` | `true` | `false` |

差异集中在 `diff_lower_trail`（131 字段中 39 个不同：`x_0..x_2`、`rk_1`、`y_1`、`l_1`、`z_0`、`z_2`、`master_key_diff`、多轮 `ks_global_*` 等）以及 `lower_trail` 的 8 个字段（`mk`、`ks_global_0/1/8/9/10/11`、`kc_global_8`）。upper 具体路径、upper 截断活动、`middle_part` 完全一致。

本地新跑的主密钥差分：

- upper $\Delta K=\mathtt{00000020000002000000200000020000}$；
- lower $\nabla K=\mathtt{00C0004000000C004000800000020006}$。

## 2. 方法（与 D-03-A 相同）

使用 `scripts/d03a_copt_new18.py`（自 `d03a_copt18.py` 复制，只在数据源、任务标签与来源说明处做了最小适配）。查询与模式完全沿用 D-03-A：

- 密钥模式：`entry`（只限四主密钥 XOR 关系）、`outer_rk`（再加固定 upper/lower 外部轮密钥差分）、`recorded_ks`（再加固定 recorded `KS` 差分）；
- 数据范围：`middle`、`last_upper_middle`、`full`、`endpoints`；
- 截断活跃检查位置来自本地 `upper_trail`：`rk_8` 位置 5（`00000100`）、`rk_9` 位置 4（`00001000`）；
- 所有 SAT 都要求 Z3 + 普通 Python 回放 PASS。

环境：Python 3.12.10、z3 4.16.0；`vendor/enc.py` 为 D-03-A 分支同一实现（git blob SHA-256 `5308c1fe…`，行为自检通过）。

复现命令：

```powershell
cd scripts
python d03a_copt_new18.py --out ..\results\result.json --timeout-ms 30000 --full-timeout-ms 90000
python verify_witness.py
```

## 3. 核验结果（本地新跑）

| 查询 | 状态 | 秒 | 超时(ms) |
|---|---|---:|---:|
| `core_entry_key_domain` | sat | 0.27 | 30000 |
| `truncated_upper_rk8_active`（位置 5） | unsat | 0.33 | 30000 |
| `truncated_upper_rk9_active`（位置 4） | unsat | 0.36 | 30000 |
| `recorded_outer_rk_key_domain` | sat | 0.89 | 30000 |
| `recorded_key_characteristics` | sat | 0.33 | 30000 |
| `standalone_middle` | sat | 7.56 | 30000 |
| `last_upper_middle_entry` | sat | 6.95 | 30000 |
| `last_upper_middle_outer_rk` | **sat** | 14.76 | 30000 |
| `last_upper_middle_recorded_ks` | **sat** | 3.00 | 30000 |
| `full_original_concrete_characteristic` | **sat** | 67.56 | 90000 |
| `endpoint_only_distinguisher` | unknown (timeout) | 95.26 | 90000 |

与 zip 版结果形态一致：两个截断 upper 中间轮密钥活跃检查为 UNSAT，`last_upper_middle_*` 与 `full_original_concrete_characteristic` 全部 SAT，`endpoint_only` 仍超时。

## 4. 结论与 witness

- **本地新跑的 `8-2-8_636` 具体 18 轮特征达到 SAT**：`full_original_concrete_characteristic` 在 `recorded_ks` + `full` 范围返回 sat（67.56 s），脚本内回放 PASS；独立复核脚本 `verify_witness.py` 返回 **PASS**（`results/witness_independent_check.json`）。
- 四个真实主密钥（SAT witness）：
  - `BE728AD1346C1056A98E741E088F56A1`
  - `BE728AF1346C1256A98E541E088D56A1`
  - `BEB28A91346C1C56E98EF41E088D56A7`
  - `BEB28AB1346C1E56E98ED41E088F56A7`
- 中间三轮轮密钥差分（`middle_rk_differences`）：
  - 第 7 轮：upper 边 `00000020`，lower 边 `00000000`
  - 第 8 轮：upper 边 `00000000`，lower 边 `0E000000`
  - 第 9 轮：upper 边 `00000000`，lower 边 `80000000`
- 与旧 Gurobi路径不同，本地 COPT 路径未命中 D-03-A 的三轮接口 UNSAT；因此按 D-03-A 方法，本地新跑路径也属于“存在兼容四元组（SAT）”的可实现特征。

## 5. 边界

- SAT 只证明存在性；不证明区分器概率、不计算攻击复杂度，也不构成完整攻击。
- 截断活动在中间轮密钥位置（`rk_8` 位置 5、`rk_9` 位置 4）的 UNSAT 仍是截断模型的粗化现象，不推翻具体接受特征。
- `endpoint_only_distinguisher` 为 unknown（90 s 超时），未决。
- 未修改任何仓库或论文文件；本目录独立保存脚本、冻结输入与结果。

## 6. 目录

```text
rk18_copt_new_20261220/
├── README.md
├── scripts/
│   ├── d03a_copt_new18.py      # 本任务适配脚本（源 = 本地新跑 copt_new_8-2-8.json）
│   ├── d03a_original18.py      # D-03-A 原脚本参考
│   ├── v03_model.py / v03_enumerate.py / v03_c_fourpath_verify.py / v03_c_middle_probability.py
│   ├── verify_witness.py       # 独立回放（纯 Python + vendor enc.py）
│   └── reference_workflow_v03-d03a.yml
├── vendor/enc.py、vendor/README.md
├── source_frozen/              # 本地新跑 8-2-8_636 冻结文件
└── results/
    ├── result.json
    └── witness_independent_check.json
```
