# V-03-A / V-03-B：全域计数与条件权重执行方案

更新日期：2026-11-23。此分支只推进 V-03-A 和 V-03-B，不修改第三、四章正文。

## 1. 研究对象

沿用 V-03 修正版冻结差分。计数对象始终是四条固定标签轨迹下的基准主密钥 K，不除以 4。基础域为 Omega_K^(0)，加强域为 Omega_K^(m)，后者在相同基础约束上增加 KS_10 条件。

## 2. 计数方法

使用 Z3 对 QF_BV 模型执行 bit-blasting 与 Tseitin CNF 转换，再使用 ApproxMC 对 CNF 做 projected model counting：

- projection set：基准主密钥的 128 个布尔位别名；
- 不投影：轮密钥状态变量、S-box 中间变量及 Tseitin 辅助变量；
- 每个被计数模型对应一个不同的基准主密钥，而不是一个 SMT 辅助变量赋值；
- V-03-A 分别计数基础域与加强域；
- V-03-B 在加强域内对 theta=RK_10^(a)[1] 的 8 个可达值分别计数。

参数设为 epsilon=0.2, delta=0.005。共 10 次计数，按 union bound，所有 PAC 计数区间同时成立的概率下界为 95%。这是概率性近似计数，不是精确 #SAT；报告保存随机种子、CNF、变量映射、SMT-LIB、运行时间和原始返回值。

原 V-03 记录的 enc.py SHA-256 为 feeeaf...，该文件字节未在当前 GitHub 历史或已检索的项目记录中找到。当前 vendored enc.py SHA-256 为 5308c1...。因此计数前增加行为回归：逐条重放修正版归档中的 2,048 个主密钥见证，核对四条 22 轮轮密钥轨迹、两类投影，并确认两个密钥调度 S 盒输入位置均覆盖全部 16 个半字节。该检查通过后才继续；它是见证集行为一致性，不宣称恢复了历史文件或完成全域形式化等价证明。

## 3. 验收条件

1. 通过已知投影计数为 256、全 CNF 模型数大于 256 的自检，确认 ApproxMC 的投影参数确实消除了未投影辅助变量的模型重数。
2. 每次计数都投影到同一组 128 个基准主密钥位；程序强制检查投影变量恰为 128 个且互不重复。
3. 在当前模型上对 theta 的 16 个取值逐一执行精确 SAT/UNSAT 查询：基础域应为 16 值全部 SAT，加强域应仅有 {0,1,2,3,8,9,A,B} SAT；出现 UNKNOWN 或支持集变化立即停止。
4. 加强域计数区间不得与 Omega_K^(m) subset Omega_K^(0) 冲突。
5. 加强域总计数区间必须与 8 个 theta 子域计数区间之和相交。
6. 加强域计数 PAC 下界不得超过已知边缘支持上界 9*2^121。
7. 通过一致性检查后，才计算 pi_m(theta) 和加权局部概率。

## 4. 概率解释边界

pi_m(t)=N_K,t^(m)/N_K^(m)，rbar_m=sum_t pi_m(t) r_RK(t)。

该权重对应“在加强密钥域中均匀抽取基准主密钥”的条件分布。若实际密钥生成机制不是该分布，应另行计算其诱导权重。此处复用的 r_RK(t) 仍是局部两轮模型概率；外部事件条件化后的中间数据分布、完整四路径联合事件及概率乘积假设不由 V-03-A/B 自动证明。

## 5. 代码和归档

- scripts/v03_approx_count.py：CNF 转换、projected ApproxMC 计数及权重计算。
- scripts/v03_model.py：优先使用本目录 vendor/enc.py；模型逻辑不变。
- vendor/enc.py：来自 RanRanii/Splight_figure_generate 的固定源码快照，执行前校验 SHA-256。
- .github/workflows/v03-ab-counting.yml：在独立研究分支运行，结果提交回该分支，不触碰 main。
- artifacts/rk/v03_ab_approx_20261123/：运行结果归档。

## 6. 已完成批次

V-03-A/B 已在独立分支完成一次完整 Projected ApproxMC 运行。结果见 [结果归档 README](artifacts/rk/v03_ab_approx_20261123/README.md)、[运行报告](artifacts/rk/v03_ab_approx_20261123/run-45212734165/report.md) 和 [验证摘要](artifacts/rk/v03_ab_approx_20261123/run-45212734165/validation_summary.md)。该批次完成 10 次投影计数，整体 PAC 覆盖概率下界为 95%。数值仅作为条件性密钥域计数与局部概率权重输入，不等同于完整四路径概率证明。

## 7. 当前状态

**V-03-A 与 V-03-B 已完成一次完整运行**（2026-11-23，GitHub Actions Run 45212734165）。结果与验证摘要已归档：

- `artifacts/rk/v03_ab_approx_20261123/run-45212734165/result.json`
- `artifacts/rk/v03_ab_approx_20261123/run-45212734165/report.md`
- `artifacts/rk/v03_ab_approx_20261123/run-45212734165/validation_summary.md`

当前估计为 (N_0\approx2^{115.0056})、(N_m\approx2^{114})、(N_m/N_0\approx0.498054)，加权局部概率为 (\bar r_m\approx0.07122803)。十次 PAC 计数的整体覆盖概率下界为 95%。

上述结果是条件性密钥域计数和局部概率权重，不构成完整四路径联合概率证明。V-03-C 仍需单独处理外部事件条件化后的中间数据分布及四路径联合事件。
