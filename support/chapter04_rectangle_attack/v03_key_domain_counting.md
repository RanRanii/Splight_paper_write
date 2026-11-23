# V-03：RK 固定差分密钥域的计数与投影（修正版）

更新日期：2026-11-23。**本轮完成模型与证据修正；V-03 的全域计数、条件权重及候选生成成本仍未完成。** 本文替代旧版结论口径，不修改第三、四章正文。

## 1. 冻结对象与边界

沿用作者确认的同一组差分：
$$
\Delta K^*=\mathtt{20000000000000000020008002000000},\qquad
\nabla K^*=\mathtt{200000000002000000C0002000000800}.
$$
基准主密钥为 $K=K^{(a)}$，其余三条轨迹分别由异或 $\Delta K^*$、$\nabla K^*$ 和二者之和得到。上边为 $(a,b),(c,d)$，下边为 $(a,c),(b,d)$；半字节从左至右零编号，轮密钥遵循现有索引。

$\Omega_K^{(0)}$ 同时满足 $KS_2$ 核心入口及第 $0,1,20,21$ 轮扩展条件；$\Omega_K^{(m)}$ 在其上增加
$$
\Delta KS_{10}=(\mathtt{00200000},\mathtt{02000000},0,0),\qquad
\nabla KS_{10}=(0,0,\mathtt{00002000},\mathtt{00020002}).
$$
每种差分在相应两条平行边均施加。两域都没有加入完整中间数据路径、DDT 权重及四元组返回事件；计数对象是带固定轨迹标签的基准主密钥，不除以 4。V-02 的旧 `baseline` 使用另一组差分，不能与本次加强域作嵌套计数比较。

## 2. 旧版结论的纠正

| 旧问题 | 修正口径 |
|---|---|
| 用截断枚举中 11,999/12,000 的频数判断密钥域高度非均匀 | SAT 枚举不是均匀取样；该频数不能证明域内分布非均匀，也不能估计权重 |
| 声称旧计数的每条轨迹均通过原实现回放 | 旧 `v03_count.py` 未执行该检查，也未保存完整见证；撤回这一声明 |
| 用 $x=x+1\pmod {16}$ 判断半字节固定 | 该约束恒不成立，不能判断自由度；已删除检验 |
| 半字节查询丢弃 `UNKNOWN`，并以 $2^{\sum_j|S_j|}$ 计算规模 | 保留三种求解状态；边缘支持只能给笛卡尔积上界，不能证明独立性 |
| 断言域远大于 12,000、精确计数不可行 | 达到枚举上限只给下界，不能证明规模量级或其他计数方法不可行 |

[旧输出目录](artifacts/rk/v03_20261123/)保留作历史记录：12,000/4,000 及对应投影数未由本轮逐见证复核，不列为当前已认证下界。新的有限运行旨在补齐证据链，规模较小不表示实际密钥域缩小。

## 3. 本轮重新验证的结构结论

### 3.1 两域严格包含

统一固定差分模型通过构造保证 $\Omega_K^{(m)}\subseteq\Omega_K^{(0)}$。基础模型加中间条件的否定为 SAT；保存的反例经具体判定确实属于基础域而不属于加强域。另保存加强域非空见证。因此
$$
\varnothing\ne\Omega_K^{(m)}\subsetneq\Omega_K^{(0)}.
$$
见[域关系结果](artifacts/rk/v03_corrected_20261123/relation/result.json)与[完整查询及四密钥见证](artifacts/rk/v03_corrected_20261123/relation/queries.json)。

### 3.2 有效半字节支持集

定义 $\theta=RK_{10}^{(a)}[1]$，对应第三章核心局部索引的 $RK_8^{(a)}[1]$。逐值可满足性检查结果为：

| 域 | 可达 $\theta$（十六进制） | 额外检查 |
|---|---|---|
| $\Omega_K^{(0)}$ | 全部 16 值 | bit2 非零可实现 |
| $\Omega_K^{(m)}$ | $T=\{0,1,2,3,8,9,A,B\}$ | bit2 非零约束为 UNSAT |

两域各 16 个逐值查询及 1 个 bit2 查询均得到确定结果，没有 `UNKNOWN`；每个 SAT 查询保存并回放四条 22 轮轨迹。见[基础域](artifacts/rk/v03_corrected_20261123/theta_baseline/result.json)、[加强域](artifacts/rk/v03_corrected_20261123/theta_with_middle/result.json)。UNSAT 是归档约束上的 Z3 求解结果，可重新装载复查；本轮没有提供独立形式化证明证书。

这排除了加强域上的“16 值均匀”，**没有判定 8 个可达值是否等概率**。基础域的 16 值均可达也不证明其等概率。

### 3.3 主密钥边缘支持与上界

加强域的 512 个逐值查询中，位置 $0,15,29$ 各有 8 个可达值，位置 $4,11$ 各有 12 个，其余 27 个位置各有 16 个。由集合包含可得
$$
N_K^{(m)}=|\Omega_K^{(m)}|\le\prod_{j=0}^{31}|S_j|
=8^3\cdot12^2\cdot16^{27}=9\cdot2^{121}\approx2^{124.17}.
$$
这是边缘支持乘积给出的上界，不是精确计数或独立性结论。对应均匀 128 比特主密钥空间的覆盖率上界为 $9/128$；它不是攻击成功率。若查询出现 `UNKNOWN`，上界必须把未决值计入可能支持，本次全部查询已决。见[半字节支持结果](artifacts/rk/v03_corrected_20261123/nibbles_with_middle/result.json)。

## 4. 可回放的枚举下界与局部回归

| 对象 | 基础域 $\Omega_K^{(0)}$ | 加强域 $\Omega_K^{(m)}$ |
|---|---|---|
| 已保存且逐解回放的不同基准主密钥 | 1,024 | 1,024 |
| 联合投影去重数 | 1,021 | 930 |
| 密文侧投影去重数 | 976 | 779 |
| 停止原因 | 达到预设上限 `capped` | 达到预设上限 `capped` |

数据分别见[基础域结果](artifacts/rk/v03_corrected_20261123/count_baseline/result.json)、[加强域结果](artifacts/rk/v03_corrected_20261123/count_with_middle/result.json)。同目录 `witnesses.jsonl` 保存所有基准密钥、四主密钥、具体条件检查、四条完整轮密钥轨迹、$\theta$ 及两类投影。每个新解在计入前均比较 SMT、独立具体调度与原 `enc.py`，遇到不一致立即失败。

联合投影仍按 $I_0=\{0,2,3,4,6,7\}$、$I_1=\{2,6\}$、$I_{20}=\{0,2,3,7\}$、$I_{21}=\{0,1,2,3,4,6,7\}$ 提取四条轨迹；密文侧使用后两轮。原始投影长度分别为 304、176 比特，并非独立密钥熵。上述去重数仅给 $N_G,N_\gamma$ 的下界；始终有 $N_\gamma\le N_G\le N_K$。各域截断枚举顺序不同，不能比较样本频数推断域大小之比。

额外固定两个已知见证的其余 120 比特，对位置 $0,15$ 的全部 256 种组合分别检查两域。四个切片的具体判定与 SMT 穷尽密钥集合、两类投影集合完全一致，接受数依次为 $1,1,1,0$；全部 1,024 个具体试验（含不满足条件者）均核对四条外部轮密钥轨迹。见[回归结果](artifacts/rk/v03_corrected_20261123/regression/result.json)。该检查验证有限切片上的实现一致性，不外推全域计数。

## 5. 对理论概率的准确影响

若明确在加强域内均匀抽取主密钥，所需权重是
$$
\pi_m(t)=\frac{|\{K\in\Omega_K^{(m)}:\theta(K)=t\}|}{|\Omega_K^{(m)}|},\qquad
\bar r_m=\sum_{t\in T}\pi_m(t)r_{\mathrm{RK}}(t).
$$
其他主密钥抽样规则需使用其实际诱导权重。当前没有得到 $\pi_m$，也不能用截断 SAT 频数代替。对上式使用[概率支撑文件第 5 节](../../decisions/boomerang_probability_support.md)的局部表，还必须满足相应轮密钥关系及均匀中间数据输入条件；密钥域约束本身不证明外部事件条件化后数据仍均匀。

在这些局部模型条件成立时，由 $T$ 上的最小、最大表值可写
$$
\frac{261}{4096}\le\bar r_m\le\frac{337}{4096}.
$$
**若再采用外部因子 $2^{-52}$ 及所需概率组合假设**，则条件性组合值满足
$$
\frac{261}{2^{64}}\le 2^{-52}\bar r_m\le\frac{337}{2^{64}},
\qquad 2^{-55.97}\lesssim 2^{-52}\bar r_m\lesssim2^{-55.60}.
$$
这不是已验证的全局攻击概率区间。旧值 $1145/2^{66}\approx2^{-55.84}$ 位于其中；其“16 值均匀”推导不能直接用于加强域，但本次没有证明该数值必错，也没有证明 RK 攻击失效。原正文输入继续保留条件性身份，待补齐权重及数据分布后再提交作者确认。

## 6. 证据复核与复现

统一模型位于 [v03_enumerate.py](scripts/v03_enumerate.py)，具体判定为 [v03_model.py](scripts/v03_model.py)，回放与归档为 [v03_evidence.py](scripts/v03_evidence.py)。[v03_audit.py](scripts/v03_audit.py)负责域关系、支持和有限穷举；[v03_count.py](scripts/v03_count.py)负责带见证的有界枚举。原辅助脚本均改为兼容入口，不再维护第二份模型。

新证据在 [v03_corrected_20261123](artifacts/rk/v03_corrected_20261123/) 单独归档，记录版本、命令、固定差分、求解器种子、超时／上限及哈希。初始源文件保存在 `source_initial/`：半字节检查因 Windows 文件写入冲突中断后改用持续追加日志，从完整检查点继续，最终查询集合保存为 `queries_final.json`；已完成的其他任务保留原记录和对应源版本。续跑结果的源哈希对应最终恢复程序，查询一致性由归档约束的重载复核保证。恢复时核对约束 AST 及已有查询，不将未运行部分计为完成。

独立重载复核见 [certification.json](artifacts/rk/v03_corrected_20261123/certification.json)，脚本为 [certify_v03_artifacts.py](scripts/certify_v03_artifacts.py)。它重新核对见证、投影、查询与输入哈希，不将历史旧批次升级为新证据。

本包链接、JSON、Python 语法与 11 份冻结输入另由 [check_v03_package_integrity.py](scripts/check_v03_package_integrity.py)检查，输出 [v03_integrity.json](artifacts/v03_integrity.json)，不覆盖 V-01/V-02 的历史完整性报告。

从仓库根目录运行；请为新实验选择空的输出目录：

```powershell
$v03Output = 'support/chapter04_rectangle_attack/artifacts/rk/v03_reproduction'
python -B support/chapter04_rectangle_attack/scripts/v03_audit.py --mode all --outdir $v03Output
python -B support/chapter04_rectangle_attack/scripts/v03_count.py --cap 1024 --max-seconds 180 --outdir $v03Output
python -B support/chapter04_rectangle_attack/scripts/v03_count.py --middle --cap 1024 --max-seconds 180 --outdir $v03Output
python -B support/chapter04_rectangle_attack/scripts/certify_v03_artifacts.py --outdir $v03Output
python -B support/chapter04_rectangle_attack/scripts/check_v03_package_integrity.py
```

依赖 `z3-solver` 与清单中的外部 `enc.py`。精确结构结论应复现；截断枚举的具体见证与去重数可能随求解器版本变化。`capped`、`wall_limit_partial`、`unknown_partial` 均仅给下界；只有穷尽为 UNSAT 才给对应枚举域的精确计数。

## 7. 接下来需要完成的工作

1. 继续 V-03：推导条件方程的结构，给 $N_K^{(0)},N_K^{(m)}$ 及 $N_{K,t}^{(m)}$ 的有效界或可核验计数；如采用近似方法，必须报告误差和置信语义，不能称为精确计数。
2. 确定加强域相对基础域及全密钥空间的覆盖，并区分域内条件成功率与全空间成功率。不能仅凭非空性声称一般密钥攻击。
3. 对 $N_G,N_\gamma$ 做投影计数或直接给有效界；主密钥分区的投影可能重叠，不能简单相加。候选生成与全部原像恢复的成本仍需计入。
4. 验证权重与外部事件后的中间数据分布，再评估条件概率组合。当前支持集只解决可达性。
5. SK 的 V-04 输出前筛选／聚合可并行推进，它不替代 RK 的 V-03。是否调整攻击方案应由覆盖、概率适用性和完整成本共同决定。
