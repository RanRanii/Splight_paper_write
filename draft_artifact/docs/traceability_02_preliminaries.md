# 第 2 章 预备知识（`02_preliminaries.md`）↔ artifact 对照

说明：本章只含 2.1、2.2 两节，无二级以下标题。算法定义对应 `decisions/terminology_and_scope.md`、参考实现与 profile 冻结；符号与攻击定义对应 `decisions/` 与文献。

| ID | 正文位置 | 断言单元（类型） | 正文值 / 内容摘要 | 对应 artifact（路径 + 字段 / 节） | 状态 | 备注 |
|---|---|---|---|---|---|---|
| P-01 | 2.1 第 1 段 | Splight 基本参数与状态表示 | 64-bit 分组、128-bit 主密钥、32 轮 Feistel-like；$X_i=Xl_i\parallel Xr_i$ 左/右各 32-bit 8 nibble；$i$ 从 0 起；$Xl_i[j]=X_i[j]$、$Xr_i[j]=X_i[8+j]$ | `decisions/terminology_and_scope.md` §5–6；`Splight_github/Splight_B_Search/Splight_implement/implement_py/enc.py`、`dec.py`；`Splight_github/paper-splight/profile_freeze/SPLIGHT_PROFILE_FREEZE_v1.md` §1、§3 | ✅ | 与 profile 冻结一致 |
| P-02 | 2.1 第 2–6 段 | 轮函数、S3 S 盒、线性层、SHI 旋转、明文/密文与约化轮内部状态顺序 | $Xl_{i+1}=\mathrm{SHI}^2(S(\mathcal L(S(Xl_i))\oplus RK_i)\oplus Xr_i)$，$Xr_{i+1}=Xl_i$；S3 表；$\mathcal L$ 两半字节组公式；$\mathrm{SHI}^s(x)[j]=x[(j+s)\bmod8]$；完整密文 $Xr_{32}\parallel Xl_{32}$；约化轮内部顺序 $Xl_R\parallel Xr_R$ | `Splight_github/Splight_B_Search/Splight_implement/implement_py/enc.py`、`dec.py`；`Splight_github/Splight_optimize/artifact/reference.py`；`SPLIGHT_PROFILE_FREEZE_v1.md` §1、§3.1–3.2；`decisions/terminology_and_scope.md` §5.2–5.3 | ✅ | 冻结 Profile 记录 S3 与轮函数/输出半交换 |
| P-03 | 2.1 第 7 段 | 密钥编排 | $K=k_0\parallel k_1\parallel k_2\parallel k_3$；$G$ = 位置 3、7 过 $S$ 后 $\mathrm{SHI}^1$；更新 $k_0^{(i+1)}=G(k_0^{(i)})\oplus k_1^{(i)}\oplus(0^{27}\parallel c_i)$、$k_1^{(i+1)}=k_2^{(i)}$、$k_2^{(i+1)}=k_3^{(i)}$、$k_3^{(i+1)}=k_0^{(i)}$、$RK_i=k_0^{(i+1)}$ | `Splight_implement/implement_py/enc.py`（密钥编排）；`Splight_github/Splight_B_Search/Splight_H_RK_COPT/{rkdiff.py,keydiff.py}` 中 key-core 与轮密钥建模；`SPLIGHT_PROFILE_FREEZE_v1.md` §1（key-core 位置 3、7；RK 索引）；`Splight_optimize/artifact/reference.py` | ✅ | — |
| P-04 | 2.1 第 7 段末 | 轮常数约定与版本声明 | $c_i=i\bmod32$，$i=0,\ldots,31$，5-bit，$c_0=0$；“原始接受稿的轮常数文字采用从 1 开始的编号，与本文不同，本文结果以此定义为准” | `SPLIGHT_PROFILE_FREEZE_v1.md` §1、§2（$C_r=r\bmod32$，起点 0；仅作者接受稿、正式出版版不可得）；`Splight_github/paper-splight/PAPER_STATUS.md`（T5 来源限制） | ⚠️ | 约定已冻结且实现一致；但正式 IEEE 出版版规格不可取得，属已知来源限制（T5），应保留边界声明 |
| P-05 | 2.1 图位 | Splight 算法结构示意图（a 轮函数 / b 密钥编排） | 图位占位，“暂不生成图片，图号留待整稿排版确定” | 候选图：`Splight_github/Splight_figure_generate/Splight_FIG_tex/output/Splight_round.pdf`、`Splight_KS.pdf`（生成器 `generators/plot_splight_round.py`、`plot_splight_ks.py`；本地 `Splight算法绘图/Splight_FIG_tex/output/` 同步存在） | ⚠️ | 正文尚未插入图；候选 TikZ 图存在，需作者确认采用并同步图注/排版 |
| P-06 | 2.2 全文 | 飞去来器 / 矩形 / 相关密钥攻击定义与四标签符号 | $E=E_1\circ E_0$、$p^2q^2$；矩形四元组条件；相关密钥四主密钥 $K^{(a)}=K$、$K^{(b)}=K\oplus\Delta K$、$K^{(c)}=K\oplus\nabla K$、$K^{(d)}=K\oplus\Delta K\oplus\nabla K$；配对 $(a,b),(c,d)$ 与 $(a,c),(b,d)$；单密钥 $\Delta K=\nabla K=0$ | `decisions/terminology_and_scope.md` §3、§6–7；`decisions/key_recovery_notation_and_generic_strategy.md` §2–3；文献键 `Wagner1999Boomerang`、`BihamDunkelmanKeller2001Rectangle`、`KimEtAl2012RelatedKey`（`references.bib`；P02 PDF 可用） | ✅ | 标准定义；与第 3、4 章符号一致 |

## 核对结论

- 共登记 6 个断言单元：✅ 4（P-01、P-02、P-03、P-06），⚠️ 2（P-04 来源限制声明、P-05 图位），❌ 0，🕒 0。
- 第 2 章所有算法公式均可在 `enc.py` / `reference.py` / `SPLIGHT_PROFILE_FREEZE_v1.md` 中找到对应；无需新增推导 artifact。
