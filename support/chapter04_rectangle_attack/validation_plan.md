# 第四章：命题清单与验证计划

更新日期：2026-11-23。本包侧重理论推导，局部实验用于检查等式、计数及模型实现，不以完整密钥恢复运行为验收条件。命题详情见 [SK 推导](sk_derivation.md)、[RK 推导](rk_derivation.md)。

## 1. 本轮已经取得的证据

| 项目 | 本次结果 | 能支持的内容 | 不能支持的内容 |
|---|---|---|---|
| SK 原局部脚本重跑 | PASS：8000 次边界比较、2000 次主密钥恢复／桥接检查、4096 个局部方程；缩小空间连接与穷举一致 | 现有扩展检查、恢复映射与计数实现 | 核心概率、排名分布、总攻击耗时 |
| RK 原局部脚本重跑 | PASS：20000 项边界相关检查、2000 次签名逆恢复 | 局部检查及签名实现 | 完整四主密钥兼容、投影数量、最终恢复成功率 |
| RK 局部允许值集合枚举 | PASS：对输入差分 2、8 各枚举 16 个 S 盒输入 | $\eta_2\in\{8,9,A,B,D,F\}$、$\eta_6\in\{2,4,8,C\}$ 的局部来源 | 所有 24 种组合在全局密钥编排下可实现 |
| 新概率参数复算 | PASS：精确路径和／组合分数、4 个算例、最少整数结构边界检查 | 选定条件性公式的数值一致性 | 模型假设本身成立或复杂度优势 |
| SK 聚类来源复核 | 读取远端报告，保存 blob 标识与关键计数 | 作者采用的外部路径和可追溯 | 本次已重新执行原 SAT 聚类 |
| V-01 条件对应及 SK 构造 | 轮号／常数／条件表完成；全零中段唯一主密钥回放 PASS | 平移后的局部条件性命题与全零密钥条件的可实现性 | 一般 SK 密钥适用性、cluster 联合概率及 RK 条件平均 |
| V-02 完整四密钥约束 | 基础／增加中段条件两配置均 SAT；固定见证复核及回放均 PASS | 所列候选固定差分下基础域及加强域非空 | 全密钥覆盖、完整核心数据路径、投影计数和概率分解 |
| V-03 修正版 | 同一冻结差分下域严格包含、两域各 17 个有效半字节查询、加强域 512 个主密钥半字节查询；两域各 1,024 个完整回放见证，4 个有限切片对照通过 | 可达支持、可回放的计数／投影下界及边缘支持上界 | 精确域规模、域内概率权重、完整数据路径及总候选生成成本 |

SK 运行记录见 [stdout](artifacts/sk/local_checks_20261122/stdout.txt)、[manifest](artifacts/sk/local_checks_20261122/manifest.json)；RK 见 [stdout](artifacts/rk/local_checks_20261122/stdout.txt)、[manifest](artifacts/rk/local_checks_20261122/manifest.json)。补充枚举见 [eta_support.json](artifacts/rk/eta_support.json)，数值复算见 [parameters.json](artifacts/numerical/parameters.json)。

## 2. 旧脚本的覆盖差异

RK 原脚本的第 21 轮位置 6 从 $D_S(2)=\{2,6,8,E\}$ 取样，而正文的轮密钥差分应是异或已有半字节 $A$ 后的 $D_S(2)\oplus A=\{2,4,8,C\}$。本次保留原脚本与输出，单独增加集合枚举证据，不静默修改历史脚本。旧脚本验证的是给定局部轮密钥下的支撑／签名方程，不能将 PASS 解释为正文全部最终密钥条件已验证。

旧 RK stdout 同时打印旧 $P_B=2^{-56}$ 下的 $75.83\%$ 排名算例。该行只作为原脚本输出保留；新参数以 numerical/ 中的复算为准。脚本运行用时是局部检查用时，不能按比例外推成完整攻击时间。

## 3. 后续理论命题与验收条件

本轮状态：**V-01/V-02 已交付；V-03 已修正验证代码与证据口径，全域计数任务仍未完成。** 详见 [V-01 核验](v01_conditions.md)、[V-02 见证](v02_key_domain.md)、[V-03 修正版](v03_key_domain_counting.md)。加强域为基础域真子集，$\theta$ 的 bit2 恒为 0，故不能采用 16 值均匀；8 个可达值是否等概率仍未知。截断 SAT 频数不是分布证据，旧版“高度非均匀”“远超简单枚举规模”的判断撤回。新见证给两域各 1,024 个密钥下界，边缘支持给 $N_K^{(m)}\le9\cdot2^{121}$；这些界不等于精确计数。SK 的 V-04 可并行推进，不替代 RK 的覆盖、权重和投影分析。

| 工作编号 | 问题 | 优先方法 | 验收产物 |
|---|---|---|---|
| V-01 | 核心平移后的概率与密钥条件 | 对照完整轮号、轮常数及条件分布，说明模型衔接 | 条件对应表与可采用的条件性命题，不重新选择已确认概率 |
| V-02 | RK 固定主密钥差分下 $\Omega_K$ 非空 | 完整密钥编排约束推导；必要时有限 SAT/SMT 求见证并回放 | 固定差分、完整四密钥见证、全部条件检查；超时记未决 |
| V-03 | RK 密钥域覆盖及联合投影数量（部分完成） | 固定差分 SMT、具体／外部回放、有限切片穷举及结构计数 | 已有域关系、支持及可核验界；仍需全域覆盖、条件权重、投影界与生成成本 |
| V-04 | SK 候选四元组主导成本 | 分析输出前等价筛选或聚合的可能性，保留基线作比较 | 得分等价论证与完整新增成本；不只统计筛选后的输出 |
| V-05 | SK 局部候选与桥接计数 | 兼容集合交集、前缀树及桥接标签计数 | $B_q,F_q,J_q$、前缀数的界或指定分布下统计 |
| V-06 | RK 全部原像恢复 | 完备的密钥补全／求原像算法及复杂度分析 | $|\mathcal K(g)|$、生成开销、去重与验证规则 |
| V-07 | 排名成功率 | 先推导离散计数模型，再做明确分布下模拟 | 同分规则、候选依赖、保留概率和近似误差说明 |
| V-08 | 最终资源比较 | 同一运算单位、统一成功率目标和存储模型 | 数据／时间／存储／成功率／密钥覆盖汇总 |

V-02 的一个见证仅证明非空，不能替代 V-03 的覆盖率；V-07 若采用人工分布，只能检验该分布下的排名公式，不能替代实际候选统计。缩小空间结果须记录缩减对象和保留性质，不能直接外推原规模指数。

## 4. 复现命令

从仓库根目录运行：

```powershell
python -B support/chapter04_rectangle_attack/scripts/recompute_parameters.py
python -B support/chapter04_rectangle_attack/scripts/run_local_checks.py --mode sk
python -B support/chapter04_rectangle_attack/scripts/run_local_checks.py --mode rk
python -B support/chapter04_rectangle_attack/scripts/check_rk_eta_support.py
python -B support/chapter04_rectangle_attack/scripts/verify_v01_sk_zero_middle.py
python -B support/chapter04_rectangle_attack/scripts/verify_v02_key_domain.py --profile baseline --timeout-ms 20000
python -B support/chapter04_rectangle_attack/scripts/verify_v02_key_domain.py --profile with_middle --timeout-ms 20000
python -B support/chapter04_rectangle_attack/scripts/certify_v02_artifacts.py
python -B support/chapter04_rectangle_attack/scripts/check_support_integrity.py
```

数值复算只依赖 Python 标准库。其余脚本依赖 manifest 中记录的外部 `enc.py`；SK 旧脚本使用固定路径，RK 与新增集合检查支持 `--implementation`。本次不复制外部实现，也不修改既有审计脚本。同一运行目录的复跑会更新 stdout 与 manifest，若要比较不同实现版本应使用新的归档目录并保留旧结果。

每份新证据至少记录日期、输入／脚本哈希、命令、样本数和种子（如有）、输出与结论边界。无随机性的参数复算与有限枚举不需要随机种子。

V-02 求解／复核另依赖 `z3-solver`，本次版本 4.16.0。SK 新构造脚本只使用标准库及原实现；它证明全零中段对应唯一主密钥，未重新运行 cluster 或完整概率实验。V-02 的新集合约束已使用正文的 $\eta_6\in\{2,4,8,C\}$，不受旧局部脚本采样差异影响。

本轮收尾检查见 [v01_v02_integrity.json](artifacts/v01_v02_integrity.json)：本支撑包的本地链接、JSON、Python 语法及 Markdown 数学定界符均通过检查；输入清单中 11 份正文、规范、来源及图片的 SHA-256 与本轮开始时相同。此检查仅证明文件完整性，不替代数学论证。

上段为 V-01/V-02 的历史完整性记录，本轮不覆盖该文件。V-03 新证据及重载复核独立存放于 [v03_corrected_20261123](artifacts/rk/v03_corrected_20261123/)，详细命令与历史结果降级说明见 [V-03 第 2、6 节](v03_key_domain_counting.md)。旧目录 `v03_20261123/` 只作历史记录，不能据旧统计声称全部见证已回放。
