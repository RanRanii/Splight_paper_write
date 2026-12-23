# ACPC 飞去来器密钥恢复备选章节归档 (`acpc_boomerang_kr_archive_20261223`)

- **归档日期**：2026-12-23
- **归档状态**：**已完成精确优化与核验，未纳入本次纯 CP 主线正文（ARCHIVED_STANDALONE）**
- **原文件位置**：`draft/chapters/optional_boomerang_key_recovery.md`
- **关联精确验证归档**：[`../../boomerang_kr_verification_20261223/`](../../boomerang_kr_verification_20261223/README.md)

## 1. 归档原因与正文关系

本稿基于论文冻结的两条权威区分器（SK 10 轮版本 A 与 RK 18 轮 COPT-new）在自适应选择明密文（ACPC）模型下完成了系统优化，给出 SK 12 轮（`0+10+2` 优于 `2+10+0`）、RK 20 轮单侧（`0+18+2` 完整保留 $\lvert\Omega_K\rvert=2^{115}$；`2+18+0` 峰值存储仅 $2^{37}\text{ B}$）与 RK 21 轮双侧（`1+18+2`，7 比特前端预猜、数据 $2^{55.30}$、时间 $2^{90}\ll 2^{110}$）的完整精确结论。

鉴于论文第 4 章在纯选择明文（CP）模型下已通过记录级两步哈希匹配使 **22 轮 RK Rectangle 攻击（`2+18+2`）全面严格低于同弱密钥域穷举基准 $2^{110}$**（与 13 轮 SK Rectangle 构成纯净、统一的纯 CP 双主打），本次投稿正文决定聚焦纯选择明文模型，不再并行引入需解密预言机的 ACPC 攻击章节。本稿完整保留于此归档，可供后续扩展论文或同行评议补充材料直接复用。

## 2. 文件清单

- [`optional_boomerang_key_recovery.md`](optional_boomerang_key_recovery.md)：已对齐最新冻结主概率（$2^{-53.27}$ / $2^{-44.29}$）与 $\mu=4$ 的优化版完整底稿
