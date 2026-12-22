# 摘要

<!--
来源：iie-word/draft_latex/sections/abstract_zh.tex、abstract_en.tex
迁移日期：2026-12-20。内容原样迁移，仅做 LaTeX 到 Markdown 的格式转换。
-->

针对轻量级类 Feistel 分组密码 Splight 的飞去来器与矩形分析问题，结合其 S–P–S 轮函数和含 S 盒的非线性密钥编排，提出一种半字节级截断 MILP 搜索与 DDT/SAT 具体差分实例化相结合的两阶段自动化搜索方法，并借助三明治中间连接分析评估候选路径的传播与可实现性。基于该流程，给出单密钥 10 轮 $(3,4,3)$ 与相关密钥 18 轮 $(8,2,8)$ 飞去来器区分器，其启发式乘积概率分别为 $2^{-58.56}$ 和 $2^{-55.84}$，并对中间过渡段的理论连接概率与局部验证结果进行分析。进一步在两类区分器两端各扩展 2 轮，构造 14 轮单密钥与 22 轮相关密钥 Rectangle 密钥恢复流程，推导扩展轮子密钥依赖、非线性密钥编排桥接关系与参数化资源开销；针对相关密钥流程，给出基于 64 比特精确边界签名的连接方案及其与无预先猜测基线的计数等价关系。

**关键词：** Splight；轻量级分组密码；飞去来器区分器；矩形攻击；自动化搜索；混合整数线性规划

## Abstract

Focusing on boomerang and rectangle cryptanalysis of the lightweight Feistel-like block cipher Splight, we take into account its S–P–S round function and nonlinear S-box-based key schedule, and propose a two-stage automated search method combining nibble-level truncated MILP search with DDT/SAT-based concrete differential instantiation. Results are evaluated using sandwich middle-connection analysis together with local validation. The search yields a single-key 10-round $(3,4,3)$ boomerang distinguisher with heuristic product probability $2^{-58.56}$ and a related-key 18-round $(8,2,8)$ distinguisher with heuristic product probability $2^{-55.84}$; the theoretical middle-connection probabilities and local verification records are analyzed. By extending both distinguishers by two rounds at each end, 14-round single-key and 22-round related-key Rectangle key-recovery procedures are constructed, including the derived round-key dependencies, nonlinear key-schedule bridging relations and parameterized resource expressions. For the related-key procedure, an exact 64-bit boundary-signature joining scheme is presented and shown to preserve the accepted key counts of the unguessed baseline.

**Keywords:** Splight; lightweight block cipher; boomerang distinguisher; rectangle attack; automated search; mixed integer linear programming
