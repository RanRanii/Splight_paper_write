# 摘要（`00_abstract.md`）↔ artifact 对照

说明：`00_abstract.md` 含中文摘要与英文 Abstract，二者表述同一组结论；下表按中文摘要的断言单元编号，英文段对应同一行。状态图例见 [README.md](README.md)。

| ID | 正文位置 | 断言单元（类型） | 正文值 / 内容摘要 | 对应 artifact（路径 + 字段 / 节） | 状态 | 备注 |
|---|---|---|---|---|---|---|
| A-01 | 第 1 段（中/英） | 研究对象定义 | Splight 为 S–P–S 两层 4 比特 S 盒 + 32 比特线性层轮函数、含 S 盒的非线性密钥编排 | `decisions/terminology_and_scope.md` §5；`Splight_github/Splight_B_Search/Splight_implement/implement_py/enc.py`、`dec.py`；`Splight_github/paper-splight/profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md` | ✅ | 与第 2 章同源 |
| A-02 | 第 1 段 | 两阶段自动化搜索方法 | 半字节级截断 MILP 搜索 + DDT/SAT 具体差分实例化；三明治中间连接分析 | `decisions/search_model_specification.md` §3–5；`Splight_github/Splight_B_Search/Splight_H_COPT/{boom.py,truncboom.py,truncdiff.py,diff.py,solver_backend.py,tools/exact_verify.py}`；`Splight_H_RK_COPT/{rkboom.py,rktruncboom.py,rktruncdiff.py,rkdiff.py,keydiff.py,copt_solver.py,tools/{rk_exact_verify.py,rk_bm_exact_verify.py}}` | ✅ | 方法总括 |
| A-03 | 第 1 段 | SK 10 轮区分器 + 启发式概率 | $(3,4,3)$，$P_{\mathrm{heur,SK}}=2^{-58.56}$ | `BDLOCAL/Splight_H_COPT/results/3-4-3_636/{exact_summary.json,3-4-3_636.json,truncated_0001/{upper,lower}/accepted.json}`（COPT）；`decisions/boomerang_probability_support.md` §4；`Splight_github/Extension_for_Splight/Theoretical_Boomerang_Connectivity_Probability/Case_Studies/SK/3-4-3_636/README.md`（r_A=45518455/2^36，2^-58.56 的乘式在正文 3.2） | ✅ | 详见第 3 章 S-14、S-19、S-20 |
| A-04 | 第 1 段 | RK 18 轮区分器 + 启发式概率 | $(8,2,8)$，$P_{\mathrm{heur,RK}}=2^{-55.84}$ | `Splight_github/Extension_for_Splight/Theoretical_Boomerang_Connectivity_Probability/Case_Studies/RK/8-2-8_636/results/em_probability_summary.json`（`heuristic.minus_log2_total_theory=55.8388`）；`decisions/boomerang_probability_support.md` §5；结果来源见第 3 章 S-23 | ✅ | 数值有来源；路径版本冲突见 S-23 与 gap G-01 |
| A-05 | 第 1 段 | 中间过渡段理论连接概率与局部验证 | 对 $E_m$ 的理论连接概率（SK $r_A$、RK $\bar r_{\mathrm{RK}}$）与单侧/局部验证结果 | `decisions/boomerang_probability_support.md` §4–5；`Extension_for_Splight/.../Case_Studies/{SK/3-4-3_636,RK/8-2-8_636}/`；`OLD/Splight-H-RK/rk-bd_verify/8-2-8_636/{em,full}/summary.json` | ⚠️ | 理论值与局部验证有来源；RK full 未决、旧图条件差异（S-26、S-27） |
| A-06 | 第 1 段 | 两端各扩 2 轮 → 14 轮 SK / 22 轮 RK Rectangle 密钥恢复流程 | 14 轮 SK、22 轮 RK | `other_docs/Splight_SK10_Basic_Rectangle_Key_Recovery.md`；`other_docs/Splight_RK18_Basic_Rectangle_Key_Recovery.md`；`support/chapter04_rectangle_attack/{sk_derivation.md,rk_derivation.md}` | ✅ | 条件性流程；数值算例状态见第 4 章 |
| A-07 | 第 1 段 | 推导扩展轮子密钥依赖、非线性密钥编排桥接关系、参数化资源开销 | 扩展轮密钥依赖、桥接关系、数据/时间/存储参数化表达 | `other_docs/Splight_SK10_Key_Bridging_Derivation.md`；`other_docs/Splight_SK10_Basic...` §15–19；`other_docs/Splight_RK18_Basic...` §4/8/10；`support/.../sk_derivation.md`（SK-01..SK-12）、`rk_derivation.md`（RK-01..RK-14） | ✅ | — |
| A-08 | 第 1 段 | RK 64 比特精确边界签名连接方案 + 计数等价 | 基于 64 比特精确边界签名的连接方案；与无预先猜测基线的计数等价 | `other_docs/Splight_RK18_Rectangle_Optimization.md` §3–7；`support/chapter04_rectangle_attack/rk_derivation.md` RK-08（签名）、RK-09（双射）、RK-10（计数等价） | ✅ | 理论等价性有推导；数值复杂度仍是条件性 |

## 核对结论

- 摘要共登记 8 个断言单元：✅ 7，⚠️ 1（A-05），❌ 0，🕒 0。
- 中英文摘要为同一组数值的两种语言表述，未发现互相矛盾。
- 摘要中的 $P_{\mathrm{heur,SK}}=2^{-58.56}$ 与 $P_{\mathrm{heur,RK}}=2^{-55.84}$ 与第 3 章 3.2 节启发式乘积一致；额外注意：`support/chapter04_rectangle_attack/assumptions_and_parameters.md` 后续选定的 SK 新输入为 $2^{-53.27}$，属于第 4 章“后续分析参数”，不改变摘要所引的启发式乘积值（见 `gap_summary.md` G-03）。
