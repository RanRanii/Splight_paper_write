# 第 1 章 引言

<!--
中文修订稿，2026-12-18。参照中文密码学期刊（ESF / LILLIPUT）引言结构与 nature-writing 漏斗规范整理。
采用五段式正文 + 表 1（已有区分器与本文分析结果对比），不设二级小节，贡献合并为单一连续段落。
数值与结论边界以当前第 3、4 章为准；引用键来自 ../literature/references.bib。
-->

随着物联网、工业传感网络与资源受限嵌入式终端的广泛部署，轻量级分组密码成为保障端侧数据机密性的核心原语，其抵抗差分型分析的安全裕量备受关注。作为差分分析的重要扩展，Wagner [@Wagner1999Boomerang] 提出飞去来器（Boomerang）攻击，把密码分解为上下两段、各取较短高概率差分路径拼接为更长轮数的区分器。为放宽其自适应选择明密文（ACPC）查询条件，Kelsey 等 [@KelseyKohnoSchneier2000Amplified] 提出放大飞去来器攻击，Biham 等 [@BihamDunkelmanKeller2001Rectangle] 进而引入矩形（Rectangle）攻击，在仅需选择明文（CP）的设定下以四元组结构构造区分器。此后，Biham 等 [@BihamDunkelmanKeller2005Kasumi] 与 Kim 等 [@KimEtAl2012RelatedKey] 将这两类攻击推广至相关密钥（Related-Key）环境，利用主密钥差分与子密钥差分的抵消效应。然而，Murphy [@Murphy2011Return] 指出上下差分路径并非相互独立，局部约束可能导致切换段不兼容、使返回概率恒为零。为刻画这一连接关系，Dunkelman 等 [@DunkelmanKellerShamir2010Kasumi] 提出三明治（Sandwich）框架，把密码划分为 $E=E_1\circ E_m\circ E_0$ 并单独评估中间段 $E_m$ 的连接概率 $r$；Cid 等 [@CidEtAl2018BCT] 提出飞去来器连接表（BCT）量化单层 S 盒的切换效应，Boukerrou 等 [@BoukerrouEtAl2020FBCT] 则针对 Feistel 结构给出 Feistel 飞去来器连接表（FBCT），刻画分支异或与轮函数交互对中间连接的影响。

在三明治框架基础上，混合整数线性规划（MILP）等约束求解技术被引入飞去来器区分器自动化搜索。Mouha 等 [@MouhaEtAl2012MILP] 将 MILP 用于分组密码差分与线性活跃 S 盒下界计算，Sun 等 [@SunEtAl2014Automatic] 进一步扩展到相关密钥差分特征搜索，确立以数学规划刻画差分传播的范式。针对代换置换网络（SPN），Hadipour 等 [@HadipourBagheriSong2021Rectangle] 引入 DBCT、UBCT、LBCT 等细化连接表，区分中间 S 盒仅上活跃、仅下活跃与共同活跃三类，并将搜索延伸到密钥恢复；Hadipour 等 [@HadipourNagelerEichlseder2022Feistel] 进而把这类搜索扩展到 Feistel 结构，以 FBCT 约束刻画分支交换与中间连接，用于 CLEFIA、WARP 与 LBlock 等算法。Bariant 等 [@BariantLeurent2023Truncated] 提出截断飞去来器攻击，以截断差分取代精确差分、借两侧结构成批构造候选四元组，并以 MILP 统一搜索截断路径与密钥恢复参数，用于 AES 与 Kiasu-BC 等密码。Zeng 等 [@ZengTanXu2025Improved] 按 DDT、DDT²、FBCT 及变体为中间段各型 S 盒设不同权重，缓解活跃盒更少而真实概率更低的排序误差；Wu 等 [@WuEtAl2026Lilliput] 在单密钥环境动态分配中间活跃 S 盒并以 FBCT、FBDT 与 DDT 联合计多轮连接，在相关密钥环境建立比特级密钥差分传播，统一覆盖两种环境。对于含 S 盒的非线性密钥编排，Derbez 等 [@DerbezEtAl2022AES] 将密钥状态差分与轮状态差分联合建模，Shi 等 [@ShiRenChen2026HALFLOOP] 进一步从密钥编排导出约束提前剔除无效轨迹，并把阶梯切换引入相关密钥差分。区分器之外，Yang 等 [@YangEtAl2024OptimizingRectangleBoomerang] 提出统一的矩形与飞去来器密钥恢复复杂度优化框架，自动选择使总开销最小的攻击参数。

Splight 是 Zhou 等 [@ZhouEtAl2026Splight] 新近提出的一种面向物联网与嵌入式平台的轻量级分组密码，采用 64 比特分组长度、128 比特主密钥长度和 32 轮两分支类 Feistel（Feistel-like）迭代结构。与传统单层 S 盒轮函数的 Feistel 密码不同，Splight 的轮函数 $F_{\mathrm{S}}$ 采用两层 4 比特非线性 S 盒夹一层 32 比特线性置换的 S–P–S 复合设计，并在两层 S 盒输入前分别异或两个独立的 32 比特轮子密钥；同时，其密钥编排在两个 64 比特寄存器状态更新中直接调用同一 4 比特 S 盒与跨字节白化置换。在原设计论文中，作者利用 MILP 模型评估了差分与线性活跃 S 盒下界，并给出了 11 轮不可能差分、10 轮零相关线性和 9 轮积分区分器 [@ZhouEtAl2026Splight]；此外，Bellini 等 [@BelliniRachidiTiwari2026CLAASPMp] 在基于单项式预测的自动化工具 CLAASP-MP 中补充了外部积分分析，报告了输入立方体维数分别为 52 和 63 的 10 轮与 11 轮积分区分器。然而，现有公开分析均局限于单向传播性质，迄今尚无针对 Splight 的飞去来器或矩形区分器及相应密钥恢复攻击的研究。将飞去来器与矩形分析应用于 Splight 面临三项由算法结构引发的技术挑战：其一，轮函数内部的 S–P–S 双层非线性结构使单轮差分扩散显著增强，直接在全轮尺度上求解精确的逐比特差分与切换模型会导致约束规模急剧膨胀；其二，相关密钥环境下非线性密钥编排中的 S 盒差分传播与主状态上下差分路径相互耦合，单轮内部两个 32 比特子密钥的差分注入可能改变切换层 $E_m$ 的相容性并引入隐式主密钥约束；其三，扩展轮的 S–P–S 结构使明密文端部分加解密涉及大量交叉依赖的子密钥半字节，如何在统一密钥恢复框架下组织候选四元组过滤与子密钥猜测仍有待明确。

针对上述挑战，本文系统研究了 Splight 算法在单密钥与相关密钥环境下的飞去来器区分器自动化搜索方法及矩形密钥恢复攻击。在区分器构造方面，本文结合 Splight 的 S–P–S 轮函数与非线性密钥编排特性，提出了一种“半字节级截断 MILP 搜索 + 差分分布表（DDT）/SAT 具体差分实例化”的两阶段搜索流程：第一阶段在三明治划分 $R = r_0 + r_m + r_1$ 下同步搜索上下截断差分路径、相关密钥截断状态传播并惩罚切换段 $E_m$ 的共同活跃 S 盒重叠；第二阶段利用精确 DDT 约束固定单轮转移权重并检验路径与密钥条件的可满足性。基于该流程，本文给出了全范围三段拆分下的系统搜索结果，构造出启发式乘积概率为 $P_{\mathrm{heur,SK}} = 2^{-58.56}$ 的单密钥 10 轮 $(3, 4, 3)$ 飞去来器区分器，以及启发式乘积概率为 $P_{\mathrm{heur,RK}} = 2^{-55.84}$ 的相关密钥 18 轮 $(8, 2, 8)$ 飞去来器区分器，并对中间过渡段 $E_m$ 的理论连接机制、密钥条件约束及局部采样验证进行了深入剖析。在密钥恢复分析方面，本文以所得区分器为核心，在单密钥 10 轮与相关密钥 18 轮区分器的明文端和密文端各扩展 2 轮，分别构建了 14 轮单密钥与 22 轮相关密钥矩形密钥恢复分析流程，详细推导了扩展轮活跃路径、非线性密钥编排诱导的子密钥桥接关系以及数据、存储与时间复杂度的参数化模型；同时，针对 22 轮相关密钥攻击中的四元组生成瓶颈，本文设计了基于 64 比特精确边界签名的两阶段桶连接算法，在完全保持正确四元组与候选密钥计数的条件下消除了 $O(N^2)$ 的逐对枚举开销。表 1 汇总了 Splight 算法的已有公开分析结果与本文分析结果的对比。

\begin{table}[H]
  \centering
  \iieCaptionZh{表1\quad Splight 分组密码区分器结果对比}
  \iieCaptionEn{Table 1\quad Comparison of distinguishers for Splight}
  \vspace{1.5bp}
  \begin{iietablefont}
    \setlength{\tabcolsep}{3bp}
    \renewcommand{\arraystretch}{1.18}
    \begin{tabularx}{\columnwidth}{
      @{}
      >{\raggedright\arraybackslash}X
      >{\centering\arraybackslash}p{36bp}
      >{\centering\arraybackslash}p{48bp}
      >{\centering\arraybackslash}p{24bp}
      @{}
    }
      \toprule[1.5bp]
      分析方法 & 密钥环境 & 区分器轮数 & 文献 \\
      \midrule[0.75bp]
      积分分析 & 单密钥 & 9 & [31] \\
      零相关线性分析 & 单密钥 & 10 & [31] \\
      不可能差分分析 & 单密钥 & 11 & [31] \\
      积分分析 & 单密钥 & 11 & [32] \\
      飞去来器分析 & 单密钥 & 10 & 本文 \\
      飞去来器分析 & 相关密钥 & 18 & 本文 \\
      \bottomrule[1.5bp]
    \end{tabularx}
  \end{iietablefont}
\end{table}

本文其余章节安排如下：第 2 章简要介绍 Splight 分组密码的轮函数与密钥编排结构，并给出飞去来器、矩形攻击及相关密钥分析的符号约定与复杂度模型；第 3 章建立面向 Splight 的两阶段自动化搜索模型，给出单密钥 10 轮与相关密钥 18 轮飞去来器区分器的具体差分路径，并分析中间过渡段的连接概率与实验验证结果；第 4 章在所得区分器基础上构造 14 轮单密钥与 22 轮相关密钥矩形密钥恢复流程，推导子密钥关系、精确边界签名过滤机制及参数化资源复杂度；第 5 章总结全文工作并展望后续研究方向。
