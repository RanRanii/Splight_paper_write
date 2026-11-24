# V-03-D01/D02：2026-11-24 最终研究结论与复现归档

研究分支：`research/v03-d-path-search-20261124`；从 V-03-C 冻结提交 `6624a88ef3a052c1181687b0998a69a6049cac57` 建立，不修改已冻结的 A/B/C 分支和论文 `main`。

本批 GitHub Actions [Run 45398945390](https://github.com/RanRanii/Splight_paper_write/actions/runs/45398945390) 全部步骤运行成功，保留脚本、测试、初始源数据、逐轮具体见证与机器可读报告。该 CI 成功表示规定的求解/回放流程成功执行，**不表示完整 18 轮 SAT 得到确定性解**。


## 最终研究结论（更新于 2026-11-24）

**D-01 COMPLETE，D-02 COMPLETE_WITH_NO_GO_FOR_FROZEN_SHARED_UPPER_TRAIL。** 已证明原上下外部 8 轮轮密钥差分在全部 \(\Omega_K^{(m)}\) 上与历史路径相符，但原 E0 末轮差分和修订中间事件无法构成同一标准上路径差分特征。对真实密钥编排与整个加强域施加 \(\Delta X_{10}=\mathtt{2000000000000000}\)、\(\nabla X_{12}=\mathtt{0000000000000004}\)、\(\Delta RK_9=\mathtt{00200000}\)，允许两条 upper 边采用共同 \(\Delta X_9\) 的全部可能值 \(\{0,4,A,C\}\)（位于右分支位置 [2]），全域 SMT 确定 UNSAT。该结论不否定其他差分边界或其他密钥域的 RK-Boomerang 区分器。

**优先阅读：[D-01/D-02 完整技术报告](D01_D02_FINAL_2026-11-24.md)**；此前 `run-45398945390` 是第一批数据，不代表最终所有核验结果。

### 后续补充的机器证据

- [单密钥切分模型的完整 18 轮 UNSAT](split-run-45400037911/split.json)，[运行记录](https://github.com/RanRanii/Splight_paper_write/actions/runs/45400037911)。
- [16 个有效主密钥：15 UNSAT、1 UNKNOWN](diagnostic-run-45400828738/multikey.json)，[下外部前缀 0 已 UNSAT](diagnostic-run-45400828738/lower_prefix.json)。
- [固定密钥上外部后缀从深度 0 的 SAT 到深度 1 的 UNSAT](upper-depth-run-45401555005/upper_suffix.json)。
- [实际轮密钥值放宽后第 9–11 轮 SAT](free-key-run-45401983903/free_roundkey.json)。
- [真实全域加强密钥编排下 \(\Delta X_9=0\) 的三轮 UNSAT](symbolic-run-45402218392/symbolic_domain.json)。
- [固定密钥 \(X_9\) 稀疏替代差分搜索](alternative-run-45402621329/alternative_X9.json)。
- [整个加强域上 \(\{0,4,A,C\}\) 四种可能共同 X9 差分均 UNSAT](x9-choice-run-45403000483/x9_candidates.json)，[最终运行记录](https://github.com/RanRanii/Splight_paper_write/actions/runs/45403000483)。


## 文件索引

- [D01-D02 技术报告](run-45398945390/report.md)。
- [机器摘要](run-45398945390/summary.json)。
- [D-01 基线、概率口径和全域轮密钥条件 SMT](run-45398945390/d01.json)。
- [D-02 四条外部路径数据 SAT、八个中间四元组回放、完整 18 轮联合 SAT 探测](run-45398945390/d02.json)。
- [冻结原搜索输出及两个 accepted.json](source_frozen/)。
- [研究方案](../../../v03_d_research_protocol.md)，[D-01 程序](../../../scripts/v03_d_baseline.py)，[D-02 程序](../../../scripts/v03_d_search_paths.py)，[回归测试](../../../tests/test_v03_d.py)。

## D-01 已确定的结论

1. 选择方案 A：固定此前 V-03-A/B 的真实相关主密钥差分与加强域 Omega_m。
2. 对整个 Omega_m 的 SMT 查询证明：原 E0（完整第 2–9 轮）和 E1（完整第 12–19 轮）**外部轮密钥差分序列全部恒定等于原具体路径记录**；upper/lower 的任何不匹配密钥不存在（两次独立 UNSAT）。这是整个密钥域的轮密钥差分结论，不是整个数据路径概率结论。
3. 原 upper 权重 8=状态 8+密钥编排 0；原 lower 权重 18=状态 14+密钥编排 4。对于固定 Ωm 的数据概率，旧 p²q² 的外部指数 52 包含密钥调度 DDT 贡献，不能直接视为外部独立数据事件概率。仅以状态权重提出的指数 44 仍然需要数据独立性等额外假设。
4. C-01 已确定原图中间两轮的非零 upper 轮密钥活动与 Ωm 不兼容；本次没有修改或掩盖该冲突。其余外部路径不必因此自动舍弃。

## D-02 已确定的结论

| 范围 | 结果 | 证据强度 |
|---|---|---|
| 上外部路径 a/b | SAT / PASS | 8 轮逐轮真实状态差分和具体执行回放 |
| 上外部路径 c/d | SAT / PASS | 同上 |
| 下外部路径 a/c | SAT / PASS | 同上 |
| 下外部路径 b/d | SAT / PASS | 同上 |
| 修订中间两轮八种 theta | 8/8 具体四路径回放 PASS | 中间 2 轮局部事件 |
| 18 轮完整联合四路径 + 上下外部具体差分 | UNKNOWN（60 秒超时） | 无法判断可满足性，不能当作 SAT 或 UNSAT |

四条独立边的见证不要求共享完整的数据四元组；与 8 个局部中间成功四元组也不能随意拼接。当前尚未提供一个同时满足原上下外部具体路径和修订中间条件的完整 18 轮四路径数据见证。

## 阶段结论和后续

**D-01 已完成；D-02 已证明冻结的相同上路径末轮差分与修订中间事件在整个加强域中不可联合。** 早期完整 18 轮端点求解的 UNKNOWN 已由更强的局部全域 UNSAT 证据明确其特定组合的阻塞原因，但并不代表其他攻击实例均不可能。下一阶段必须先改变密钥域或中间数据边界等研究条件，再搜索新的完整区分器。
