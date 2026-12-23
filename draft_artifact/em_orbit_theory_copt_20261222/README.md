# Splight 密钥编排模 4 轨道性质与 COPT 新路径 $E_m$ 精确连接概率验证归档

- 日期：2026-12-22（Asia/Shanghai）
- 服务理论文档：
  - [Splight 密钥编排的模 4 轨道不变量与子空间分解性质](../../draft/theory/splight_key_schedule_orbit_properties.md)
  - [Splight 中间过渡段 $E_m$ 飞去来器连接概率推导通用框架](../../draft/theory/splight_em_connectivity_derivation_framework.md)
- 权威区分器来源：
  - RK 18 轮 COPT 新路径：`Splight_H_RK_COPT/results/8-2-8_636`（冻结副本见 `../rk18_copt_new_20261220/source_frozen/copt_new_8-2-8.json`）
  - SK 10 轮 $(3,4,3)$ 区分器：全零中间轮密钥四轮 $E_m$ 模型复核

## 1. 目录结构

```text
em_orbit_theory_copt_20261222/
├── README.md                              # 本说明文档
├── scripts/
│   └── verify_orbit_and_em_copt.py        # 纯 Python 3 标准库精确核验脚本
└── results/
    └── orbit_and_em_verification.json     # 自动生成的完整精确计算与核验结果
```

## 2. 复现命令

在仓库根目录执行（无外部第三方依赖，实测总耗时约 `138.95 s`）：

```powershell
python draft_artifact\em_orbit_theory_copt_20261222\scripts\verify_orbit_and_em_copt.py
```

## 3. 核心验证结果摘要

1. **模 4 轨道不变量与四路 32 比特闭式转移校验（`PASS`）**
   - 随机生成 `500` 个 128 比特主密钥，在轮常数 $c_i=i\bmod 32$（$i=0,\ldots,31$）下校验全部 4 条轨道 $\mathcal{F}_0,\mathcal{F}_1,\mathcal{F}_2,\mathcal{F}_3$ 的 32 轮正向与逆向闭式转移方程，与完整 128 比特密钥编排逐位一致。
   - 验证 COPT 新路径 `8-2-8_636` 的全部非零密钥差分严格隔离于单一核心轨道：在独立 18 轮坐标（$i=0,\ldots,17$）中为 $\mathcal{F}_2$，在 22 轮攻击坐标（核心 $i=2,\ldots,19$）中为 $\mathcal{F}_0$，其余三条轨道恒为零。
   - 核验 SK 13 轮（$1+10+2$）68 比特目标子密钥的四轨道分配（$16,12,20,20$ 比特）与 RK 22 轮（$2+18+2$）72 比特单轨目标子密钥的四轨道分配（$28,20,8,16$ 比特）。

2. **COPT 新 RK 18 轮路径两轮 $E_m$ 条件精确概率 $r_{\mathrm{RK,new}}(\theta)$（`PASS`）**
   - 中间边界：$\Delta X_8=\mathtt{0000200000000000}$、$\nabla X_{10}=\mathtt{0000000000020000}$，$\Delta RK_8=\Delta RK_9=0$、$\nabla RK_8=\mathtt{0E000000}$、$\nabla RK_9=\mathtt{80000000}$。
   - 有效基准轮密钥半字节唯一为 $\theta = RK_8^{(a)}[5]$（22 轮坐标下为 $RK_{10}^{(a)}[5]$），与 $RK_8^{(a)}[4]$ 及基准 $K_9$ 严格无关，且满足对称性 $r(\theta\oplus 8)=r(\theta)$。
   - 方法 A（16 比特局部计数表 $n_8\cdot n_9$）与方法 B（4 比特 $\mathrm{DDT}\times\mathcal{N}_S$ 两变量收缩 $W_\theta(d,v)\mathcal{J}(d,v)$）在全部 16 个 $\theta$ 上整数分子完全一致。
   - **局部 16 值均匀平均**：
     $$\bar r_{\mathrm{RK,new}} = \frac{2\,787\,328}{2^{24}} = \frac{1361}{8192} \approx 0.166138 \approx 2^{-2.589549}.$$
   - **直接 64 比特两轮随机回放核验**（`seed=20261222`，200,000 次均匀随机密钥与明文测试）：命中 `33,446 / 200,000 = 0.167230`（$\approx 2^{-2.5801}$），与理论值 $z=+1.3124$，统计高度吻合。

3. **真实核心轨道合法密钥域上的精确分布 $\pi(\theta)$ 与域内均值（核心发现）**
   - **22 轮攻击坐标（$\mathcal{F}_0$ 轨道，轮常数 $2..19$）**：全部 32 组可实现主密钥差分对（合计 `524,288` 个核心状态，每组精确 `16,384 = 2^14` 个状态，含最优差分对 `02008202 / 48A2410C`）上的 $\theta$ 分布**完全相同**：
     - $\theta$ 严格均匀分布于 8 元高概率子集 $\Theta_{\mathrm{valid}} = \{\mathtt{4,5,6,7,C,D,E,F}\}$（每组差分对内各恰出现 `2,048` 次，精确占比 $1/8$），其余 8 个值（包含全部低概率点 $\{0,2,8,\mathtt{A}\}$）出现次数严格为 `0`！
   - **独立 18 轮区分器坐标（$\mathcal{F}_2$ 轨道，轮常数 $0..17$）**：总计 `524,288` 个合法核心状态，$\theta$ 同样严格均匀分布于 $\{\mathtt{4,5,6,7,C,D,E,F}\}$（各恰 `65,536` 次，其余为 `0`）。
   - **真实合法密钥域 $\Omega_K$ 上的精确 $E_m$ 条件均值**（两种坐标与全部 32 组 22 轮差分对完全一致）：
     $$r_{\mathrm{RK,new}}^{\Omega_K} = \frac{1}{8}\sum_{\theta\in\{4,5,6,7,\mathrm{C},\mathrm{D},\mathrm{E},\mathrm{F}\}} r_{\mathrm{RK,new}}(\theta) = \frac{3347}{16384} = 0.20428466796875 \approx 2^{-2.291347}.$$
   - 结合 $Wu=8, Wl=18$ 时的启发式分量乘积：
     - 16 值均匀平均口径：$2^{-52}\cdot \frac{1361}{8192} = \frac{1361}{2^{65}} \approx 2^{-54.59}$；
     - 真实 $\Omega_K$ 域精确均值口径：$2^{-52}\cdot \frac{3347}{16384} = \frac{3347}{2^{66}} \approx 2^{-54.29}$。

4. **SK 10 轮 $(3,4,3)$ 四轮 $E_m$ 因子图收缩复核（`PASS`）**
   - 独立复算三变量收缩表 $\mathcal{A}(x,d_0,d_1),\mathcal{B}(x,d_0,d_1)$，验证 $n_{\mathrm A}=12\,218\,767\,224\,340\,480$、$r_{\mathrm A}=45\,518\,455/2^{36}\approx 2^{-10.560052}$。

## 4. 核验边界说明

- $r_{\mathrm{RK,new}}(\theta)$ 与 $r_{\mathrm{RK,new}}^{\Omega_K}$ 刻画的是在四密钥满足完整核心路径密钥编排条件且中间 64 比特数据输入均匀时的**两轮 $E_m$ 精确连接概率**；与外部段权重相乘得到的 $p^2 r q^2$ 仍为启发式分量乘积指标（尚未计入外部段差分聚类或评估外部事件对中间数据分布的次级相关性）。
- 本目录仅存放理论推导的支撑脚本与精确验证结果，不直接修改正文 `draft/chapters/` 章节。
