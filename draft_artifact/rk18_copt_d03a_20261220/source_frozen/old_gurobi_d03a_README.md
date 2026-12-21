# D-03-A：原始独立 18 轮 RK-Boomerang 区分器核验

日期：2026-11-24。基线为冻结的 D-01/D-02 提交 20723d5c92ace7098244f7dcb533df1190ec1ab7；本任务独立使用 research/v03-d03a-original18-20261124 分支，未向 main 合并，未修改前置 A/B/C/D01/D02 分支或论文正文。

**状态：D03A_COMPLETE_FIXED_CHARACTERISTIC_UNSAT / ENDPOINT_EVENT_UNRESOLVED。** 原始独立 18 轮的完整具体差分特征，在四个真实相关主密钥和原上下外部轮密钥差分同时成立的条件下，不存在联合四元组。这个结论并不等于仅指定输入/输出差分的全部 18 轮 Boomerang 事件概率为零。

## 1. 原始对象和模型口径

原始数据来源为 RanRanii/Splight_test 的 distinguishers/RK-BD-18r_8-2-8_636/.json/8-2-8.json；使用 D-01 冻结的原始源记录，blob 6316247cf7d546dc11494c952078eed4e5b96253。全程采用独立 18 轮轮号 0..17、轮常数 0..17，真实 Splight 密钥编排与轮函数，无 22 轮外扩约束，不使用完整攻击主密钥差分或 Omega_K^(0)、Omega_K^(m)。

四主密钥由任意 128-bit 基准主密钥 K 及原始差分 DeltaK=00200000020000002000000000000002、NablaK=002000A0000008002000000000020002 定义。upper 边为 (a,b)、(c,d)，lower 边为 (a,c)、(b,d)。

原 E0 为 0..7 轮，Em 为 8..9 轮，E1 为 10..17 轮。原数据边界 alpha=0000000000000200，beta=2000000000000000，gamma=0000000000000004，delta=00A0000000000000；数据状态采用内部 L||R 顺序，不做输出分支交换。

## 2. 验证层次

- entry：只限制四主密钥的原始 XOR 关系，不固定后续轮密钥差分。
- outer_rk：在 entry 上固定上下两条平行边的原外部具体轮密钥差分，upper 轮 0..7、lower 轮 10..17。
- recorded_ks：进一步固定原记录中的 upper KS0..8 与 lower KS0..18 具体密钥状态差分。
- middle：固定 X8 的两条 upper 差分 beta 和 X10 的两条 lower 差分 gamma，真实传播第 8、9 轮。
- last_upper_middle：在 middle 的必要条件上固定原 E0 末轮前 X7 的两条 upper 差分为零，同时执行真实第 7、8、9 轮。该三轮事件是原完整具体特征的必要条件。
- endpoints：只固定 X0 的两条 upper 差分 alpha 和 X18 的两条 lower 差分 delta，执行全部 18 轮，不固定内部状态或后续轮密钥差分。

原截断模型中的 upper RK8[1]、RK9[0] 非零活动另外检验，不作为原具体外部特征三轮核验的附加约束，避免由于错误截断掩码而得到无关的 UNSAT。

## 3. 已执行结果

GitHub Actions Run 45411176416 已成功运行，Splight 已知答案测试通过；以下数据来自 [result.json](run-45411176416/result.json)。

| 查询 | 密钥条件 | 数据条件 | 结果 | 秒 |
|---|---|---|---|---:|
| core_entry_key_domain | entry | 无 | SAT/PASS | 0.079 |
| truncated_upper_rk8_active | entry | 无，原 RK8 活动 | UNSAT | 0.155 |
| truncated_upper_rk9_active | entry | 无，原 RK9 活动 | UNSAT | 0.134 |
| recorded_outer_rk_key_domain | outer_rk | 无 | SAT/PASS | 0.165 |
| recorded_key_characteristics | recorded_ks | 无 | SAT/PASS | 0.098 |
| standalone_middle | entry | middle | SAT/PASS | 2.085 |
| last_upper_middle_entry | entry | last_upper_middle | SAT/PASS | 15.987 |
| last_upper_middle_outer_rk | outer_rk | last_upper_middle | UNSAT | 11.156 |
| last_upper_middle_recorded_ks | recorded_ks | last_upper_middle | UNSAT | 2.376 |
| full_original_concrete_characteristic | recorded_ks | 完整原具体特征 | UNSAT，由必要子系统推出 | — |
| endpoint_only_distinguisher | entry | endpoints | UNKNOWN(timeout) | 90.065 |

所有 SAT 见证均保存实际主密钥、轮密钥差分及对应数据状态，并由普通 Python 密钥编排、轮函数回放。UNSAT 依据归档 QF_BV 编码及 Z3 结果，未生成独立证明证书。完整固定特征的 UNSAT 是由其必要三轮子系统 UNSAT 推出，不是另行运行完整 18 轮模型得到的结果。

## 4. 原始 18 轮的截断中间轮密钥活动

从原 upper 主密钥差分出发，前 10 轮 key-core 两个 S 盒输入差分均为零，因此不依赖实际密钥取值，逐轮 upper RK 差分为：

| r | Delta RK |
|---:|---|
| 0 | 00000000 |
| 1 | 20000000 |
| 2 | 00000000 |
| 3 | 00200000 |
| 4 | 02000000 |
| 5 | 00000000 |
| 6 | 00000000 |
| 7 | 00200000 |
| 8 | 00000000 |
| 9 | 00000000 |

与原截断图中第 8、9 轮 upper 非零 RK 活动不一致。因此该活动错误在独立 18 轮中已存在，不是扩展到 22 轮引入。

## 5. 三轮接口的决定性对照

固定原 E0 最后一轮前的共同 upper 差分 Delta X7=0、中间入口 Delta X8=2000000000000000、以及中间出口共同 lower 差分 Nabla X10=0000000000000004，要求四条真实第 7..9 轮数据轨迹。

只固定原主密钥差分时，此事件 SAT/PASS。实际基准主密钥为 5B6FD87700ABAAB3DB95B473B5AC207E；两条 upper 的 RK7..9 差分依次为 00200000、00000000、00000000，两条 lower 的 RK7..9 差分依次为 00F000A0、0F000C00、F0008000。

仅固定原上下外部轮密钥差分时，密钥域本身 SAT/PASS，见证基准主密钥 0AC339AE5BA1C3C07AAF393738A3934E；该见证的 lower RK7..9 差分为 00000000、00000000、00002000。原精确密钥状态记录亦可实现，见证基准主密钥 3B3274450454537076E2593BB6007BD6。

但是同时施加原上下外部轮密钥差分与该三轮数据连接时，全符号 128-bit 基准主密钥及四路径 SMT 返回 UNSAT。此查询不固定任何 E1 数据差分，也不施加 22 轮外扩条件，更没有使用错误截断中间活动。因此冲突已经属于原始独立 18 轮的指定具体特征，而非单纯由 22 轮外扩导致。

设 E 为原具体外部路径事件，M 为原两轮中间连接事件。若 E 包含归档的外部轮密钥差分和上述 E0 末轮数据差分条件，则 E 与 M 的交集为空。在任何支持这些真实四密钥与数据轨迹的分布下，该指定特征的联合贡献均为零（而不是 p^2 r q^2 的正值）。独立 E0/E1 路径、独立 Em 实验及其 DDT 权重不因这一结论失效；失效的是把这些局部概率视作同一个指定真实四路径事件的概率乘积。

## 6. 未决范围及后续

仅固定 alpha、delta 的 18 轮广义 Boomerang 事件返回 UNKNOWN，不能断言不存在其他兼容路径，也不能把区分器整体概率判为零。独立两轮连接的正概率也不能作为完整区分器的存在证明。

D-03-A 已给出原固定具体特征的否定性结论。后续 D-03-B（基础 22 轮密钥域）可用于核验外扩条件的影响，但不可能单凭移除加强域恢复已证明不兼容的原固定 18 轮特征；应优先讨论是否保留原主密钥差分和外部数据端点、重新搜索可联合的外部/中间路径，或者研究更换中间边界及相关主密钥差分。未经新的完整四路径见证与概率分析，不修改论文中的完整区分器概率。

## 7. 复现入口

- [独立 18 轮审计源码](../../../scripts/d03a_original18.py)
- [完整机器结果](run-45411176416/result.json)
- [GitHub Actions 执行记录](https://github.com/RanRanii/Splight_paper_write/actions/runs/45411176416)
- [冻结的原始区分器源数据](../v03_d_20261124/source_frozen/original_8-2-8.json)
