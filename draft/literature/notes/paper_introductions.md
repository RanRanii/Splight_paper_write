<!-- 2026-12-18：从 Splight_research/docs/paper_introductions.md 复制；保留原简读正文，仅更新 PDF 链接。P05/P12/P14/P17/P21 仍链接外部原件。原笔记的研究建议不自动作为本稿结论。 -->

# Paper Introductions for Splight Boomerang Research

## Purpose and reading map

本文档面向 Splight 的 boomerang/rectangle 密码分析，逐篇回答四个问题：论文试图解决什么问题、为什么采用该方法、得到了什么结果、对 Splight 有什么直接意义。这里的“对 Splight 的意义”是基于论文方法与 Splight 结构的迁移判断，不等同于论文作者对 Splight 的原始结论。

建议按以下顺序阅读：

1. **目标规格与理论基础**：P01–P06；
2. **自动化区分器搜索与 Feistel 专用模型**：P07–P11；
3. **从区分器到密钥恢复**：P12–P15；
4. **更精细的 Feistel 搜索、精确验证与相关密钥**：P16–P20；
5. **双 S 盒与弱密钥复合建模**：P21。

场景标签：`SK` 表示单密钥，`RK` 表示相关密钥，`D` 表示区分器搜索，`KR` 表示密钥恢复，`V` 表示精确验证。

## Part I — Target Specification and Foundations

### P01. Splight: A Lightweight Block Cipher for Resource-Constrained Embedded Devices

**标签：** `目标密码` `SK/RK 基础规格`

**研究问题。** 论文希望设计一种面向资源受限嵌入式设备的轻量级分组密码，在硬件功耗、吞吐率、软件性能和常见密码分析安全性之间取得平衡。Splight 使用 64 比特分组、128 比特主密钥和 32 轮 Feistel-like 全状态迭代结构；轮函数是两层并行 4 比特 S 盒夹一层线性置换的 S–P–S 结构，密钥编排每轮也包含非线性 S 盒操作。

**方法设计。** 作者从实现效率出发选择小型 4 比特 S 盒、比特置换和轻量级轮密钥生成，再分别从差分、线性、不可能差分和积分等角度评估安全余量。设计论文给出的差分/线性活跃 S 盒下界可作为搜索模型的合理性基线，但它们并不自动推出 boomerang 概率界，因为上下差分在中间轮存在依赖与放大效应。

**主要结果。** 论文报告了 SMIC 180 nm 工艺下约 3.44 mW 功耗、约 1.14 Gbps 吞吐率，以及软件加/解密约 224.16/386.57 Mbps。安全分析覆盖多类经典攻击，但没有系统研究 boomerang/rectangle 区分器及对应密钥恢复攻击。

**对 Splight 研究的意义。** 这是所有模型的唯一规范来源：必须据此固定轮边界、左右支路交换、轮密钥异或位置、S 盒编号、置换方向和密钥编排。其明显空白恰好是本项目的研究入口；尤其是非线性密钥编排使 RK 搜索不能只传播“差分活跃性”，而要检查具体主密钥四元组是否真实存在。

[Local PDF](<../papers/01_Splight_A_Lightweight_Block_Cipher_for_Resource-Constrained_Embedded_Devices.pdf>)

### P02. The Boomerang Attack

**标签：** `SK/RK 理论基础` `D` `KR`

**研究问题。** Wagner 研究当整个密码不存在一条足够高概率的长差分时，能否把密码拆成两个部分，各用一条较短、较强的差分，并通过自适应选择明文/密文把它们组合起来。

**方法设计。** 设密码分解为 $E=E_1\circ E_0$，上半差分概率为 $p$，下半逆向差分概率为 $q$。攻击者先构造输入差分对，得到密文后施加输出差分并请求解密，最终检查回到输入侧的差分；在理想独立近似下，四元组成功概率约为 $p^2q^2$。这种结构把“一条长差分”替换为“两条可在中间连接的短差分”，也是后续 sandwich、rectangle 和 BCT 系方法的原点。

**主要结果。** 论文给出对 COCONUT98 的攻击，仅需约 $2^{16}$ 个自适应选择文本，并改进或提出对 Khufu-16、FEAL-6 和 16 轮 CAST-256 的攻击。更重要的长期结果是确立了 boomerang 区分器的实验接口与随机置换比较基线。

**对 Splight 研究的意义。** Splight 的第一版实验器应直接复现该四元组流程，并明确区分自适应 boomerang 与非自适应 rectangle 数据模型。后续任何“概率提升”都必须说明它提升的是 (p)、(q)、中间连接概率 (r)，还是 quartet 生成/筛选效率。

[Local PDF](<../papers/02_The_Boomerang_Attack.pdf>)

### P03. Boomerang Connectivity Table: A New Cryptanalysis Tool

**标签：** `SK/RK 概率基础` `D`

**研究问题。** 经典估计 $p^2q^2$ 默认上下差分在连接处独立，但实际 S 盒输入输出条件可能互相促进或完全冲突。论文试图精确刻画单个 S 盒上的 boomerang 兼容性。

**方法设计。** 作者提出 Boomerang Connectivity Table（BCT），直接计数给定上下差分在 S 盒及其逆映射中同时成立的输入值。BCT 把“两个 DDT 概率的乘积”替换为对四条相关 S 盒调用的联合计数，并形式化 ladder switch、S-box switch 等中间连接现象。

**主要结果。** BCT 能解释某些区分器远高于独立估计的概率，也能识别局部差分看似可行但组合后不兼容的情况。论文将方法用于 Deoxys-BC，并显示 boomerang 概率的关键常常位于中间 S 盒而非上下外侧差分。

**对 Splight 研究的意义。** Splight 不能直接套用 SPN 的单层 BCT，但 BCT 提供了最重要的建模思想：中间部分必须以联合事件计数，而非单独 DDT 权重相加。对 Splight 的 S–P–S 轮函数，应把这一思想转化为 FBCT、DDT² 或小规模精确枚举。

[Local PDF](<../papers/03_Boomerang_Connectivity_Table.pdf>)

### P04. Boomerang Connectivity Table Revisited: Application to SKINNY and AES

**标签：** `SK/RK` `D` `中间边界`

**研究问题。** 早期 BCT 应用往往人为指定一层 S 盒作为 switch，但真实依赖可能跨越多轮；错误的中间边界会低估概率、遗漏强区分器，或接受不可兼容路径。

**方法设计。** 论文重新定义 boomerang 的中间部分 $E_m$，从上下差分依赖传播来决定边界，而不是预先固定为一轮。它把区分器拆为独立外部部分与需要联合分析的中间部分，并对中间多轮进行更准确的概率计算。

**主要结果。** 对 SKINNY，真实中间部分可跨 5–6 轮，得到的概率明显高于朴素估计；对 AES，方法排除了不兼容轨迹，并给出 6 轮 AES-128 相关子密钥区分器，概率约为 $2^{-109.42}$。

**对 Splight 研究的意义。** Splight 的左右支路与 S–P–S 内部扩散会让上下依赖跨轮传播，因此 $E_m$ 必须由依赖分析动态确定。搜索模型应输出“中间相关区域”而不是只输出一个固定 switch round。

[Local PDF](<../papers/04_Boomerang_Connectivity_Table_Revisited.pdf>)

### P05. Boomerang Switch in Multiple Rounds: Application to AES Variants and Deoxys

**标签：** `SK/RK` `D` `多轮 switch`

**研究问题。** 当扩散较慢时，boomerang 的上下轨迹可能在多轮内持续相互影响；单轮 BCT 无法精确计算这种多轮 switch。

**方法设计。** 作者提出 Boomerang Difference Table（BDT）及多轮 switch 分析，将中间若干轮看作整体，追踪四元组差分之间的依赖。这样可以利用稀疏扩散带来的概率增益，并避免把相关事件错误乘成独立概率。

**主要结果。** 方法改进了 AES 变体与 Deoxys 的分析，包括对 10 轮 AES-256 的相关密钥攻击（两个相关密钥、约 $2^{75}$ 次计算），并改善全轮 AES-192 与 Deoxys 的既有攻击结果。

**对 Splight 研究的意义。** Splight 每轮扩散结构较轻，局部差分影响很可能跨越多轮。应至少比较“固定一轮 FBCT”“多轮局部精确枚举”和“全 $E_m$ SAT/计数”三种概率估计，避免把真实多轮 switch 压缩成单轮。

[Local PDF](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/05_Boomerang_Switch_in_Multiple_Rounds.pdf>)

### P06. On the Feistel Counterpart of the Boomerang Connectivity Table: Introduction and Analysis of the FBCT

**标签：** `Feistel 核心` `SK/RK` `D`

**研究问题。** BCT 最初针对 SPN 中的双射 S 盒层，而 Feistel 结构的非线性函数不一定可逆，且差分通过交换和异或连接。论文希望建立适合 Feistel 轮函数的对应理论。

**方法设计。** 作者提出 Feistel Boomerang Connectivity Table（FBCT），证明其条目与轮函数二阶导数的抵消次数相联系，并推导两轮及多轮 Feistel switch 的概率公式。FBCT 因而能直接处理“同一轮函数在四条路径上被相关输入调用”的联合条件。

**主要结果。** 论文给出 Feistel 情形下中间连接的系统计数方法，解释何时可以得到概率 1 的抵消、何时必须付出额外概率，以及多轮连接如何组合。

**对 Splight 研究的意义。** 这是 Splight 区分器搜索最直接的理论基础。实现上需要针对 Splight 的 32→32 位轮函数建立可分解的局部 FBCT/派生表，并验证 S–P–S 内两层 S 盒与置换是否允许按 nibble 独立计数；若不允许，就必须扩大局部精确建模窗口。

[Local PDF](<../papers/06_Feistel_Boomerang_Connectivity_Table.pdf>)

## Part II — Automated Distinguisher Search

### P07. Catching the Fastest Boomerangs: Application to SKINNY

**标签：** `SK/RK` `D` `MILP+CP`

**研究问题。** 手工选择中间轮和逐条试验无法覆盖巨大搜索空间；仅最小化活跃 S 盒又不等于最大化真实 boomerang 概率。论文希望自动发现并实例化高概率区分器。

**方法设计。** 首先用 MILP 搜索截断 boomerang 结构并自动处理上下依赖的中间轮；随后用约束规划（CP）为截断模式赋具体差分值；最后对中间部分做系统概率计算。分层设计的理由是：MILP 擅长快速筛结构，CP 擅长离散赋值，而精确概率计算负责消除粗模型误差。

**主要结果。** 方法为 SKINNY 各 tweakey 版本找到最长达 24 轮的区分器。对 18 轮 SKINNY-128-256，概率相对既有结果提高约 $2^{30}$ 倍，说明“结构筛选—值实例化—精确计算”比单一模型有效得多。

**对 Splight 研究的意义。** 这应成为 Splight SK 管线的骨架：MILP 产生候选截断结构，第二阶段实例化具体 nibble 差分，第三阶段用 FBCT/枚举/蒙特卡洛验证。MILP 输出不能直接被当作最终区分器概率。

[Local PDF](<../papers/07_Catching_the_Fastest_Boomerangs.pdf>)

### P08. Improved Rectangle Attacks on SKINNY and CRAFT

**标签：** `RK` `D` `KR`

**研究问题。** 多轮 boomerang switch 需要比普通 BCT 更细的局部表，同时区分器若不能有效扩展到轮外并进行密钥筛选，其密码分析价值有限。

**方法设计。** 论文引入和组合 DBCT、UBCT、LBCT 等细化表，区分中间 S 盒在上轨、下轨和共同活跃时的不同约束；再通过启发式自动搜索找到高概率相关 tweakey 区分器，并设计 rectangle 密钥恢复过程。

**主要结果。** 对 SKINNY 不同版本获得 19/21/23/25 轮相关 tweakey 区分器，并构造 23/24/29/30 轮攻击；对 CRAFT 给出首批系统 boomerang 结果，包括 14 轮区分器和 18 轮攻击。

**对 Splight 研究的意义。** Splight 中间 S–P–S 层也应区分“仅上活跃、仅下活跃、共同活跃”三类 S 盒，而不是统一赋一个权重。该文还是从候选区分器向 RK 密钥攻击过渡的重要模板，但 Splight 的非线性密钥编排要求额外的全局可实现性检查。

[Local PDF](<../papers/08_Improved_Rectangle_Attacks_on_SKINNY_and_CRAFT.pdf>)

### P09. Automated Search Oriented to Key Recovery on Ciphers with Linear Key Schedule

**标签：** `RK` `D+KR 联合优化`

**研究问题。** 概率最高的区分器未必产生复杂度最低的密钥恢复攻击，因为轮外扩展可能需要猜测过多子密钥位。论文要让自动搜索直接面向最终攻击成本。

**方法设计。** 作者在统一 MILP 中同时编码区分器传播和前后扩展的密钥猜测代价，目标函数综合区分器概率、筛选能力和猜测密钥量。这样，搜索器能牺牲少量中心概率，换取显著更便宜的外部密钥恢复。

**主要结果。** 对 SKINNY 和 ForkSkinny 的相关 tweakey rectangle 攻击通常增加 1–2 轮，并改善既有复杂度。论文明确展示了“best distinguisher”与“best attack”并非同一优化问题。

**对 Splight 研究的意义。** Splight 的目标函数不能长期停留在最小活跃 S 盒或最大 $p^2q^2r$。在候选区分器稳定后，应加入首尾轮活跃子密钥、等价主密钥自由度、quartet 过滤率和部分加/解密成本，形成 attack-aware 排名。

[Local PDF](<../papers/09_Automated_Search_Oriented_to_Key_Recovery.pdf>)

### P10. Throwing Boomerangs into Feistel Structures: Application to CLEFIA, WARP, LBlock, LBlock-s and TWINE

**标签：** `Feistel 核心` `SK` `D` `KR`

**研究问题。** 既有自动化 boomerang 搜索主要面向 SPN，不能直接表达广义 Feistel 中的交换、分支和 FBCT 连接。论文希望建立通用的 Feistel sandwich 搜索框架。

**方法设计。** 作者基于 FBCT 建立 MILP，自动搜索上差分、中间 $E_m$ 和下差分的截断结构，再实例化具体差分并计算概率。模型针对不同广义 Feistel 类型调整分支传播约束，并将所得区分器扩展为实际密钥恢复攻击。

**主要结果。** 对 WARP 的 20/21 轮区分器分别提高约 $2^{38.28}$/$2^{36.56}$，并达到 23 轮；对 CLEFIA 给出 9 轮区分器和 11 轮密钥恢复攻击，其中 7 轮区分器以约 $2^{-32.67}$ 的概率做了实践验证；TWINE、LBlock 和 LBlock-s 结果也得到改进。

**对 Splight 研究的意义。** 这是最接近 Splight SK 搜索的直接基线，项目中的 Hadipour 风格模型应以它为对照。迁移时需特别检查 Splight 是两支 Feistel-like 全状态迭代而非 WARP 式多分支 GFN，不能机械复用分支编号和中间权重。

[Local PDF](<../papers/10_Throwing_Boomerangs_into_Feistel_Structures.pdf>)

### P11. Automatic Search of Rectangle Attacks on Feistel Ciphers

**标签：** `Feistel 核心` `SK` `D+KR`

**研究问题。** Feistel 区分器搜索之外，还需要自动决定如何生成 quartet、在哪里加轮、猜哪些子密钥，以及密钥异或位置如何影响过滤效率。

**方法设计。** 论文把针对 SKINNY 的自动化框架改造到 Feistel 密码，自动识别中间依赖并搜索 rectangle 区分器，再围绕首尾轮结构设计密钥恢复。分析中特别考虑密钥加法相对非线性层的位置，因为这会显著改变可预计算信息和猜测顺序。

**主要结果。** 对 WARP 得到 23 轮、概率约 $2^{-124}$ 的区分器，并构造 26 轮 rectangle 攻击，时间约 $2^{115.9}$、数据约 $2^{120.6}$。论文示例表明，利用密钥加法位置可带来高达 $2^{75}$ 量级的时间差异。

**对 Splight 研究的意义。** Splight 的轮密钥注入点与双 S 盒层之间的相对位置必须进入扩展模型。该文适合作为 SK 密钥恢复的第一模板：先固定一个可信区分器，再系统枚举前后扩展轮数和猜测顺序。

[Local PDF](<../papers/11_Automatic_Search_of_Rectangle_Attacks_on_Feistel_Ciphers.pdf>)

## Part III — Key Recovery and Attack Optimization

### P12. Key Guessing Strategies for Linear Key-Schedule Algorithms in Rectangle Attacks

**标签：** `RK` `KR` `参数优化`

**研究问题。** rectangle 攻击中，无效 quartet 也可能偶然满足局部非线性关系；何时猜密钥、何时生成 quartet、如何早停，会产生复杂的数据—时间—内存权衡。

**方法设计。** 论文系统比较“先猜部分密钥再造 quartet”和“先形成 quartet 再逐层过滤”等策略，并自动优化每一步的猜测单元、计数器规模和早停阈值。核心思想是用实际候选数量和过滤率驱动流程，而非只统计总猜测位数。

**主要结果。** 对 SKINNY-128-384 的 32 轮 RK 密钥恢复增加两轮；对其他 SKINNY/ForkSkinny、Deoxys 和 GIFT 结果通常增加一轮或降低复杂度；也改进了单密钥 10 轮 Serpent 攻击。

**对 Splight 研究的意义。** Splight 密钥恢复应记录每一步 quartet 数、误报率、等价子密钥候选数和部分加/解密成本。虽然本文聚焦线性密钥编排，流程优化思想可迁移；非线性 Splight 中则要把“猜轮密钥”映射回“满足编排约束的主密钥集合”。

[Local PDF](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/12_Key_Guessing_Strategies_for_Linear_Key-Schedule_Algorithms.pdf>)

### P13. Revisiting Related-Key Boomerang Attacks on AES Using Computer-Aided Tools

**标签：** `RK` `D+KR` `非线性密钥编排`

**研究问题。** AES 密钥编排包含 S 盒，直接联合搜索状态差分、轮密钥差分和密钥恢复参数代价高昂；早期攻击也可能因人工固定模式而错过更低复杂度方案。

**方法设计。** 论文建立能处理非线性密钥编排的 MILP，并通过 hints/先验结构约束缩小搜索空间；随后直接以攻击复杂度为导向选择区分器和扩展，而非先独立找最高概率区分器。

**主要结果。** 对全轮 AES-192 给出相关密钥/相关子密钥攻击，时间约 $2^{124}$、数据约 $2^{124}$、内存约 $2^{79.8}$，相对 2009 年结果时间降低约 $2^{52}$。论文还强调，相似区分器可能对应完全不同的密钥恢复复杂度。

**对 Splight 研究的意义。** Splight RK 研究与此文最相似之处是非线性密钥编排。可借鉴“粗模型 + hints + 精确回代”的策略，但 Splight 当前证据已表明局部 DDT 可行并不保证状态—密钥全局耦合可行，因此 hints 之后仍必须做 SAT/Z3 全模型验证。

[Local PDF](<../papers/13_Revisiting_Related-Key_Boomerang_Attacks_on_AES.pdf>)

### P14. Probabilistic Extensions: A One-Step Framework for Differential and Boomerang Attacks

**标签：** `SK/RK` `D+KR` `概率扩展`

**研究问题。** 传统攻击通常只在区分器外添加概率 1 的轮，以便分析简单，但这会错过“增加少量概率代价却显著增加攻击轮数”的方案。

**方法设计。** 作者把区分器与外部扩展视为一个整体，在单步框架中允许概率小于 1 的前后扩展，并用 split-and-bunch 等技术组织数据和筛选。优化目标同时包含中心概率、扩展概率、密钥猜测和数据组织成本。

**主要结果。** 论文给出首个 15 轮 Deoxys-BC-384 攻击，并将若干 SKINNY/ForkSkinny 结果改进；对 CRAFT 的差分攻击增加两轮。结果说明“概率 1 扩展”是人为限制，而非最优性要求。

**对 Splight 研究的意义。** Splight 若只能用确定性扩展得到很短的攻击，可引入低概率外轮，并把额外概率损失与减少/增加的猜钥成本一起优化。这一阶段应建立在区分器概率和主密钥可实现性都已验证之后。

[Local PDF](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/14_Probabilistic_Extensions_One-Step_Framework.pdf>)

### P15. Optimizing Rectangle and Boomerang Attacks

**标签：** `SK/RK` `KR` `通用优化器`

**研究问题。** 既有 rectangle/boomerang 密钥恢复算法各自适用于特定参数区间，没有单一方案能在所有 quartet 数量、过滤强度和猜钥规模下保持最优。

**方法设计。** 论文提出统一、通用的 rectangle 密钥恢复算法，覆盖四类既有算法并导出五类新攻击形态；同时给出 boomerang 对应算法和参数自动选择框架。输入一个区分器及扩展结构后，框架搜索使时间复杂度最小的攻击参数。

**主要结果。** 在 Serpent、AES-192、CRAFT、SKINNY 和 Deoxys-BC-256 上，多次找到被旧算法遗漏的更优攻击。统一框架还可扩展到 retracing boomerang、mixture differential 和 boomeyong 等利用 quartet 非随机性的攻击。

**对 Splight 研究的意义。** 这是最终复杂度核算的理想模板。Splight 不应只给出一个人工挑选的密钥恢复流程，而应在给定区分器后自动枚举数据量、结构数、计数阈值、猜钥分组和早停位置，并统一输出时间、数据、内存及成功率。

[Local PDF](<../../../other_docs/2024-1197.pdf>)

## Part IV — Refined Feistel Search and Exact Related-Key Validation

### P16. Improved Search of Boomerang Distinguishers for Generalized Feistel and Application to WARP

**标签：** `Feistel` `SK` `D+KR` `精细权重`

**研究问题。** 只最小化共同活跃 S 盒会忽略中间部分的 semi-active S 盒；因此活跃盒更少的截断模式，真实概率反而可能更低。

**方法设计。** 论文按 DDT、DDT²、FBCT 及其变体细分 $E_m$ 内 S 盒类型，为不同类型设置不同权重，并在多个权重配置下输出候选，再实例化并实验估计连接概率。该设计承认 MILP 目标只是候选排序近似，而非精确概率本身。

**主要结果。** 对 WARP 14–23 轮均找到改进区分器；15 轮概率提高约 $2^{5.78}$，23 轮区分器概率为 $2^{-111.36}$。基于 21 轮区分器，26 轮 rectangle 攻击时间降至约 $2^{111.5}$，并给出首个 27 轮攻击；TWINE 和 LBlock-s 也有改进。

**对 Splight 研究的意义。** 该文对应项目中 Zeng 风格搜索，是 SK 模型升级的重要基线。需要实证校准 Splight 的各类权重，因为 Splight 只有两支且轮函数内部为 S–P–S，论文也指出其模型对多分支 GFN 更有利，迁移效果不能预设。

[Local PDF](<../papers/16_Improved_Search_of_Boomerang_Distinguishers_for_Generalized_Feistel.pdf>)

### P17. Improved Method of Searching for Boomerang Distinguishers on Feistel Structures

**标签：** `Feistel` `SK` `D` `候选广搜`

**研究问题。** 最小加权活跃 S 盒解未必具有最高真实概率；若自动搜索只保留该最优解，就会系统性漏掉更好的区分器。

**方法设计。** 作者扩大截断模式搜索范围，在总活跃 S 盒数和中间活跃 S 盒数的多个取值上枚举候选；先实例化中间部分，再补全上下轨迹并比较完整概率。其本质是用较宽的候选集换取对近似目标误差的鲁棒性。

**主要结果。** 对 WARP 得到 15 轮概率 $2^{-25.13}$ 的更优区分器，且该区分器并非最小加权活跃 S 盒解；同时改进 TWINE、LBlock、LBlock-s 和 ALLPC 的已有结果。论文的结论是：最小活跃盒加权和不能充当最终最优性证明。

**对 Splight 研究的意义。** Splight 搜索应实现 top-k/解池、目标窗口枚举和 no-good cuts，而不是每组轮数只保存一条 MILP 最优解。P16 的“更细权重”和 P17 的“扩大搜索范围”应并用：前者改善排序，后者降低排序错误造成的漏解。

[Local PDF](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/17_Improved_Method_to_Search_for_Boomerang_Distinguishers.pdf>)

### P18. AutoDiVer: Automatically Verifying Differential Characteristics

**标签：** `SK/RK` `V` `SAT/模型计数`

**研究问题。** 差分特征通常假设随机独立轮密钥或随机密钥下的 stochastic equivalence，但实际密钥编排会使某些特征只对一小部分密钥成立，甚至完全不可能。

**方法设计。** AutoDiVer 用 SAT 编码完整密码及真实密钥编排：检查特征是否可满足，估计其概率，近似计数有效密钥集合，并从解空间提取线性/非线性密钥条件。工具以可扩展描述线性层与密钥编排为设计中心，并输出机器可读证据。

**主要结果。** 工具应用于 GIFT、PRESENT、RECTANGLE、SKINNY、Midori、WARP、SPECK 和 SPEEDY 等密码；它重新确认某些文献特征不可能，并在多种特征中发现限制有效密钥集合的条件。对一些无法直接实验验证的 WARP/Midori 特征，也能给出精确或近似概率证据。

**对 Splight 研究的意义。** 这为“搜索器只是候选生成器”提供方法论依据。Splight 尤其是 RK 场景应建立 AutoDiVer 式验证层：检查完整状态与密钥编排耦合 SAT 性、定位最短 UNSAT 前缀、提取冲突约束，并把冲突转成 no-good cut 回灌 MILP。限制是 AutoDiVer 一次验证单条差分特征，因此 boomerang 四路径需要扩展编码。

[Local PDF](<../papers/18_AutoDiVer.pdf>)

### P19. Improved Search Models of Boomerang Distinguishers for LILLIPUT

**标签：** `Feistel/GFN` `SK+RK` `D`

**研究问题。** 单密钥模型如何更准确分配中间活跃 S 盒，相关密钥模型又如何处理 bit-level 密钥编排，是同一密码上两类不同但相关的自动搜索问题。

**方法设计。** 在 SK 场景，论文动态遍历中间活跃 S 盒的分配方案，用 FBCT/FBDT 和 DDT 联合计算多轮 switch；在 RK 场景，建立比特级密钥差分传播模型，并选择使中间连接概率为 1 的结构。动态分配避免了固定模板对真实概率的过度简化。

**主要结果。** 对 LILLIPUT 得到 8–13 轮 SK boomerang 区分器，13 轮区分攻击数据复杂度降低约 $2^{3.172}$；得到 15 轮、概率 $2^{-58}$ 的 RK 区分器，是该密码当时最长的相关密钥结果。

**对 Splight 研究的意义。** 这是同一研究中同时覆盖 SK 与 RK 的近邻先例，适合借鉴统一数据结构和结果格式。但其 RK 结论依赖特定 bit-level 密钥编排与概率 1 switch；对具有非线性 key-core 的 Splight，不能把“活跃模式兼容”当作主密钥四元组存在性的证明。

[Local PDF](<../../../other_docs/LILLIPUT-区分器-相关密钥RK-2026 - Improved search models of boomerang distinguishers and application to LILLIPUT.pdf>)

### P20. Related-Key Boomerang Attacks on Two Larger Variants of HALFLOOP

**标签：** `RK` `D+KR` `非线性密钥编排` `V`

**研究问题。** HALFLOOP 的状态小于主密钥且密钥编排扩散较弱，适合 RK boomerang；但非线性密钥编排会让简单线性关系模型产生大量无效轨迹或退化为弱密钥攻击。

**方法设计。** 论文在 MILP 中加入更多由密码结构和子密钥方程导出的约束，以提前排除无效截断轨迹；同时把 ladder switch 引入相关密钥差分，使主密钥四元组间的关键转移以概率 1 成立，从而避免依赖未说明的弱密钥集合。搜索所得 sandwich 区分器随后被扩展为完整密钥恢复流程。

**主要结果。** 对 HALFLOOP-48，基于 9 轮、概率 $2^{-24}$ 的区分器构造全轮 RK boomerang 攻击，数据约 $2^{35}$、时间约 $2^{88}$ 次全轮加密；对 HALFLOOP-96 给出 8 轮 RK boomerang 和 9 轮 RK rectangle 攻击，并进行了实验验证。论文据此指出低扩散非线性密钥编排仍可能导致严重 RK 弱点。

**对 Splight 研究的意义。** 这是 Splight RK 路线最强的直接方法先例：需要从 key-core 推导额外全局约束、明确主密钥四元组关系，并证明 switch 是在这些相关密钥下成立，而不是把 key-path 成功率混入中间 (r)。与 P18 结合，可形成“MILP 约束强化 + SAT/Z3 精确验真 + 失败约束回灌”的闭环。

[Local PDF](<../../../other_docs/28 - Related-key boomerang attacks on two larger variants of HALFLOOP.pdf>)

### P21. Practical weak-key attack against full-round Loong

**标签：** `SPN` `weak-key` `D` `密钥控制复合 S 盒` `双 S 盒层`

**研究问题。** Loong 的单个 S 盒、MDS 矩阵和轮数都具有常规安全论证，但两个 involutory S 盒层、两个 involutory MDS 矩阵及极简密钥编排组合后，是否会产生只在特定主密钥集合上出现的全轮差分弱点。

**方法设计。** 论文采用等价表示，把相邻轮边界处逐 cell 对齐的两个 S 盒与中间值 $eK_i=RK_{i\bmod 2}\oplus RC_i$ 合并为 4-bit 密钥控制 super S-box

$$
SS_{eK}(x)=S(S(x)\oplus eK).
$$

作者为全部 16 个 $eK$ 建立 DDT。当 $eK=0$ 时，由于 Loong 的 S 盒是 involution，$SS_0$ 退化为恒等映射；其他若干 $eK$ 也具有高于原 S 盒的最大差分概率。论文再结合线性层的活跃模式和实际轮密钥条件，构造弱密钥差分特征并实验验证。

**主要结果。** 论文分别给出 Loong-64、Loong-80 和 Loong-128 的全轮弱密钥差分特征，概率为 $2^{-26.83}$、$2^{-37.42}$ 和 $2^{-46.66}$；对应弱密钥空间大小为 $2^{36}$、$2^{52}$ 和 $2^{96}$。Loong-64 实验使用随机弱密钥和 $2^{28}$ 对明文，观测概率与理论值接近。论文进一步证明，对采用 involutory 轮函数的偶数轮结构，最高多轮差分概率可在输入差分等于输出差分的对角项上取得。

**对 Splight 研究的意义。** 可迁移的是“把实际子密钥纳入复合非线性层的局部表并由主密钥编排约束 weak-key class”，而不是 Loong 的恒等抵消结论。Splight 两层 S 盒之间存在 $M_4$，最小精确单元应是 16-bit

$$
G_k(x)=S^4\bigl(M_4(S^4(x))\oplus k\bigr),
$$

而非 4-bit $SS_k$；Splight 的 S 盒也不是 involution，$G_0$ 不会退化为恒等映射。相邻轮间又有 Feistel 异或与 `SHI2`，所以跨轮组合必须进入因子图。论文 21 因而支持在 RQ2 下增加 `K-bundle` 条件化 DDT/四点表和 weak-key 分流：差分表用于发现异常子密钥类，Boomerang 的正式概率仍由四路径联合计数确定，并由 Splight 非线性密钥编排证明对应主密钥集合。

[Local PDF](<E:/Codex_project/Feistel-Boomerang自动化搜索/Splight_research/docs/papers/21_Practical_weak-key_attack_against_full-round_Loong.pdf>)

## Cross-Paper Synthesis for Splight

### Method evolution

文献演进可以压缩为五步：

1. P02 把长密码拆成上下两条差分；
2. P03–P06 发现中间连接不是独立事件，并建立 BCT/BDT/FBCT；
3. P07–P11 用 MILP/CP 自动搜索结构、实例化差分并扩展到 Feistel 密钥攻击；
4. P12–P15 把目标从“最高概率区分器”改为“最低总复杂度攻击”；
5. P16–P20 进一步解决粗目标漏解、精细中间概率、真实密钥编排依赖和 RK 全局可实现性；
6. P21 把双 S 盒层重写为密钥控制复合 S 盒，提示本项目还要检查局部概率对真实子密钥的依赖，并把异常概率严格分流为一般密钥或弱密钥结果。

### Direct transfer map

| Splight 子任务 | 首要文献 | 应迁移的核心 | 必须避免的误用 |
|---|---|---|---|
| SK 截断搜索 | P10, P16, P17 | Feistel MILP、semi-active 分类、top-k 广搜 | 把最小活跃盒当作最高概率证明 |
| 中间概率 | P04–P07 | 动态 $E_m$、FBCT、多轮联合计数 | 固定单轮 switch、直接乘局部概率 |
| 具体差分实例化 | P07, P08 | MILP→CP/SAT→精确概率 | 只报告活跃模式、不报告具体差分 |
| SK 密钥恢复 | P09, P11, P14, P15 | attack-aware 目标、概率扩展、参数优化 | 先定区分器再手工随意加轮 |
| RK 搜索 | P13, P19, P20 | 联合状态/密钥差分、key-core 约束 | 把轮密钥差分当作相互独立变量 |
| RK 精确验证 | P18, P20 | 完整编排 SAT、有效密钥条件、冲突回灌 | 局部 DDT 可行即宣称全局可实现 |
| 密钥条件化双层 S 盒 | P21, P18 | 复合组件局部表、weak-key class、主密钥条件计数 | 把 Loong 的 4-bit involution 抵消直接套到 Splight |
| 证据与复现 | P10, P18, P20 | 小轮实验、机器可读 trail、SAT witness | 只给 solver objective 或蒙特卡洛均值 |

### Working hypothesis for the next stage

当前最值得检验的假设不是“Splight 是否存在某条 boomerang trail”，而是下面这个更强命题：

> 对 Splight，采用 Feistel 专用、候选池驱动且经过精确可实现性验证的搜索，可在 SK 和 RK 场景分别得到可信区分器；进一步以攻击复杂度而非区分器概率为目标，可以把其中至少一类区分器扩展为优于穷举的轮减密钥恢复攻击。

该命题自然分为四条证据链：

1. **搜索完整性证据**：不同轮数组合、不同 $E_m$ 长度和 top-k 候选池；
2. **概率证据**：局部表、精确枚举/计数与蒙特卡洛互相校验；
3. **可实现性证据**：SK 的具体 trail witness；RK 的主密钥四元组和完整 key schedule witness；
4. **攻击证据**：轮数、成功率、数据、时间、内存和与穷举/随机置换的严格比较。

辅助差分路线只承担两项工作：一是校准 $G_k$ 的 key-conditioned DDT 并定位可能的 weak-key class；二是为 Boomerang 四路径模型提供可复现的低维基线。最终论文的主结果仍按 SK/RK Boomerang 区分器与密钥恢复边界组织，弱密钥差分或弱密钥 Boomerang 作为 Splight 安全性分析下的补充小节。

## Recommended priority

若以最短路径形成可发表的完整结果，建议精读顺序为：P01 → P21 → P06 → P10 → P16 → P17 → P18 → P20 → P09 → P14 → P15。其余论文用于补齐 BCT 演进、SKINNY/CRAFT 案例和密钥猜测细节。
