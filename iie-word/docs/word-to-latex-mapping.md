# Word 模板属性到 LaTeX 实现映射

对应关系以 `word-template-spec.md` 的参数编号为索引。

## 1. 页面、分节与栏布局

| Word 参数 | Word 设定 | LaTeX 实现位置 | LaTeX 实现 | 状态 |
|---|---|---|---|---|
| PAGE-001/002 | 595.35 × 810.80 bp 自定义纸张 | `iie-journal.cls`: `\geometry` | `paperwidth=595.35bp, paperheight=810.8bp` | 精确一致 |
| PAGE-003/004 | 上 22.70 bp、下 42.55 bp | `iie-journal.cls`: `\geometry` | 统一有效正文区 `top=70bp, bottom=78bp` | 原值已记录；为避免页眉页脚重叠的等效布局，见 CONFLICT-07 |
| PAGE-005/006 | 左右各 51.05 bp | `\geometry` | `left=51.05bp, right=51.05bp` | 精确一致 |
| PAGE-007 | 页眉距边界 34.00 bp | `\geometry` 组合（`headheight=34bp, headsep=2bp`） | 首页与后续页均使页眉顶沿位于 `34bp`（`70-34-2=34`）；后续页页码内容用 `\raisebox{24.2bp}` 上移以匹配 Word 页眉位置 | 精确一致 |
| PAGE-008 | 页脚距边界 28.35 bp | 首页 `bottom=78bp, footskip=50bp` 与 `\iieFirstFooter` | 首页页脚底部位于页底约 26.8–28.3 bp 内；后续页无页脚内容 | 近似一致（首页页脚为 4 行需向上让位） |
| PAGE-009 | 装订线 0 | `\geometry` 默认 | 不设装订线 | 精确一致 |
| PAGE-010 | 栏间距 21.25 bp | `\geometry{columnsep=21.25bp}`；`multicols` 继承 | 双栏净间距 21.25 bp | 精确一致 |
| PAGE-011 | 行网格 15.6 bp；段落 `snapToGrid=0` | `iie-journal.cls` 字体基线与段落间距 | 不启用网格吸附；使用显式基线 | 行为一致（无需网格对齐） |
| PAGE-012/013 | 页码从 1，奇偶页不同 | `\maketitle`、`fancyhdr` | `\pagenumbering{arabic}`；奇数页右、偶数页左页码；首页显示刊头，不显示页码 | 行为一致 |
| 分节 1 | 单栏题名区（段 0–19） | `\maketitle` | 中文/英文题名、作者、单位、摘要、关键词依次单栏排版 | 一致 |
| 分节 2 | 双栏正文（段 20–116） | `main.tex` 的 `iietwocolumns` + `multicols{2}` | 含正文、图、表、结论、致谢、参考文献 | 一致 |
| 分节 3/4 | 文末单栏作者简介及空尾节 | `main.tex` 在 `iietwocolumns` 后 `\input{sections/biographies.tex}` | 单栏作者简介；空尾节内容不复现 | 有意省略空表格与编辑提示 |

## 2. 字体与基线

| Word 参数 | Word 设定 | LaTeX 实现位置 | LaTeX 实现 | 状态 |
|---|---|---|---|---|
| FONT-001 / PARA-001 | 中文题目 黑体 21 pt，单倍，前后 18 pt | `iie-journal.cls`: `\maketitle` | `\heiti\iie@size{21}{23.953}`，`\vspace*{18bp}` / `\vspace{18bp}` | 按实测 21 pt；说明冲突已记录 |
| FONT-002 / PARA-002 | 中文作者 仿宋 14 pt，单倍，后 4 pt | `\maketitle` | `\fangsong\iie@size{14}{15.969}`，`\vspace{4bp}` | 一致 |
| FONT-003 / PARA-003 | 中文单位 宋体/TNR 9 pt，单倍，居中悬挂 | `iieaffiliations`、`\iieaff` | `\begin{iieaffiliations}` 居中；`\hangindent=6.3bp`；`\iie@size{9}{10.266}` | 一致（悬挂 6.3 bp 对应 126 twip） |
| FONT-004 / PARA-004–006 | 中文摘要/关键词/CLC 9 pt，单倍 | `\maketitle` | `\iie@size{9}{10.266}`；标签 `\heiti`；标签盒 21/29/63 bp | 一致；关键词间距按模板 2 空格近似 2 bp |
| FONT-005 / PARA-007 | 英文题目 TNR 18 pt 加粗，1.15，左右 19.85 bp，前 20 pt | `\maketitle` | `minipage` 宽 `\textwidth-39.7bp`，`\bfseries\iie@size{18}{23.611}`，前 20 bp | 一致 |
| FONT-006 / PARA-008 | 英文作者 TNR 11 pt，1.15，前后 15/6 pt | `\maketitle` | `\iie@size{11}{14.429}`，`\vspace{15bp}`/`\vspace{6bp}` | 一致 |
| FONT-007 / PARA-009 | 英文单位 TNR 8 pt，单倍，后 7 pt | `\maketitle` + `iieaffiliations` | `\iie@size{8}{9.125}`；`\linebreak` 保持示例原断行 | 一致 |
| FONT-008/009 / PARA-010/011 | 英文摘要/关键词 TNR 10 pt，单倍 | `\maketitle` | `\iie@size{10}{11.406}`；`\textbf{Abstract}` / `\textbf{Key words}` | 一致 |
| FONT-010 / PARA-012 | 一级标题 黑体 13 pt，单倍，前 7.8/后 7.8 bp | `iie-journal.cls`: `\section` 重定义 | `\heiti\iie@size{13}{14.828}`；`\@startsection` 前后 7.8 bp | 一致（首条示例的 before=2.3 bp 为直接覆盖，通用值取样式 7.8 bp） |
| FONT-011 / PARA-013 | 二级标题 黑体 12 pt，1.15 | `\subsection` | `\heiti\iie@size{12}{15.741}`；前后 0 | 一致 |
| FONT-012 / PARA-014 | 三级标题 11 pt，宋体/TNR 加粗，1.15 | `\subsubsection` | `\songti\bfseries\iie@size{11}{14.429}`；前后 0 | 一致 |
| FONT-013 / PARA-015 | 正文 宋体/TNR 10.5 pt，1.15，首行 2 字符 | `iie-journal.cls`: `\normalsize`、`\parindent` | `\fontsize{10.5bp}{13.773bp}`；`\parindent=21bp`；`indentfirst` | 一致 |
| PARA-016 | 列表项 编号 + 悬挂 | `\setlist[enumerate,1]` | `label=\arabic*)`, `leftmargin=42bp`, `labelwidth=21bp`, `labelsep=0pt` | 近似一致（行距取正文 1.15，而非直接 271） |
| FONT-015/016 / PARA-017/018 | 中文题注黑体 10 pt、英文题注 TNR 10 pt，1.15，居中 | `\iieCaptionZh` / `\iieCaptionEn` | `\heiti\iie@size{10}{13.117}`；`\iie@size{10}{13.117}` | 一致 |
| FONT-017/018 / PARA-019–021 | 表格 8 pt，行距 1.5（表1）/1.15（表X），表注 8 pt、1.5 | `iietablefont`、表内局部 `\arraystretch`、`\iieTableNote` | `\iie@size{8}{10.513}`；表1 `\arraystretch=1.302`；表注 `\iie@size{8}{13.688}` | 一致 |
| FONT-020 / PARA-026 | 致谢 10.5 pt，楷体，首行无缩进 | `iieacknowledgements` | `\iie@size{10.5}{13.773}\kaishu`；标题 `\songti\bfseries` | 一致（标题“致 谢”按样例宋体加粗） |
| FONT-021 / PARA-028 | 作者简介 7.5 pt，单倍，邮箱 8 pt | `\iieBio` | 外层两栏 `minipage`；内文 `\iie@size{7.5}{8.555}` | 一致（邮箱统一 7.5 pt，未单独放大到 8 pt，影响很小） |
| FONT-022/023/024 / PARA-027 | 首页页脚 8.5 pt、1.15；页码 9 pt；刊头 9/8.5/9.5 pt | `\iieMasthead`、`\iieFirstFooter`、`fancyhdr` | `\iie@size{8.5}{10.591}`；`\iie@size{9}{10.266}`；刊头对应字号 | 一致 |

## 3. 行距参数换算

LaTeX 中 `\fontsize{size}{leading}\selectfont` 的第二个参数直接控制基线跳距，避免使用会叠加默认 1.2 倍 Computer Modern 度量的 `\linespread{1.15}`。

| Word 行距规则 | 原值 | 计算 | LaTeX 结果 |
|---|---|---|---|
| 单倍 | `line=240, auto` | $s\times292/256$ | 见上表 |
| 1.15 倍 | `line=276, auto` | $s\times292/256\times276/240$ | 见上表 |
| 1.5 倍 | `line=360, auto` | $s\times292/256\times360/240$ | 8 pt 时为 13.688 bp |
| 固定值 | `line=260, exact` | $260/20$ | 13.00 bp |
| 固定值 | `line=300, exact` | $300/20$ | 15.00 bp |

## 4. 图表、公式与算法

| Word 对象 | Word 设定 | LaTeX 实现 | 状态 |
|---|---|---|---|
| 图 1 尺寸 | 236.4 × 86.4 bp | `sections/introduction.tex`：`width=\columnwidth, height=86.3bp` | 栏内满宽（236 bp），与原值差 0.4 bp 源自分栏宽 236.0 bp |
| 图题 | 中文黑体 10 pt / 英文 TNR 10 pt，图下 | `\iieCaptionZh`、`\iieCaptionEn` | 一致 |
| 表 1 | 宽 197 bp；三列 42.55/74.70/79.75 bp；顶底 1.5 pt、内 0.5 pt；居中 | `sections/introduction.tex` 表 1（`booktabs` + 局部竖线） | 列宽按总宽精确换算；竖线为 0.5 bp |
| 表 X | 宽 226.8 bp；两列 127.75/99.05 bp；顶底 1.5 pt、内 0.75 pt；无竖线 | `sections/introduction.tex` 表 X（`booktabs`） | 一致 |
| 表注 | 宋体/TNR 8 pt，1.5 倍，居中 | `\iieTableNote` | 一致 |
| 公式 | 数学字体 Cambria Math；10.5 pt 环境 | `unicode-math` + `\setmathfont{Cambria Math}`；`equation` | 字体与数学斜体一致；样例公式为新增演示 |
| 定理/证明 | 定理标题宋体加粗；证明标签仿宋 | `amsthm` + `\newtheoremstyle{iietheorem}`；`proof` 重定义 | 基本一致（amsthm 默认在“定理”和编号间加空格） |
| 算法/过程 | 10 pt 宋体，关键词大写，变量斜体 | `iiealgorithm` / `iieprocedure` | 按说明文字 10 pt 实现 |

## 5. 参考文献、页眉页脚与作者简介

| Word 对象 | Word 设定 | LaTeX 实现 | 状态 |
|---|---|---|---|
| 参考文献列表 | 8 pt；序号 `[n]`；悬挂缩进 19.85/5.65 bp；段前/段后 7.8 pt | `iieReferences`、`\iieRef` | 左缩进与悬挂按 twip/20 使用；条目段间距以 7.8 bp 实现（Word 可能表现为前+后合计） |
| 中文对照行 | 8 pt 宋体，1.15 倍，无编号 | `\iieRefTranslation` | 一致 |
| 文献期刊名斜体 | 期刊/会议名斜体 | `\textit{...}` | 一致 |
| 首页刊头 | 两行 + 两条 0.25 pt 线 | `\iieMasthead` | 文字字号、三列对齐与细线一致；以 `\makebox[0pt]` 固定左右、中心组真居中 |
| 奇数页页码 | 9 pt，靠右 | `\fancyhead[RO]` | 一致 |
| 偶数页页码 | 9 pt，靠左 | `\fancyhead[LE]` | 一致 |
| 首页页脚 | 8.5 pt，三行信息 + 下划线装饰 | `\iieFirstFooter` | 三行字号与顺序一致；装饰线为 191 bp 实线，替代 51 个下划线空格 |
| 作者简介 | 两列无边框，照片 64.9×90.1 bp，7.5 pt | `iieBiographies`、`\iieBio` | 基本一致；照片使用原模板 `image2.jpeg` 示例图 |
| 脚注 | 左上角圆圈编号 | `\thefootnote` 使用 `pifont` `\ding{171+n}` | 支持 1–10 号；未在示例正文中强制放置脚注以保证双栏无警告 |
| 正文引用标号 | 上标 `[n]`；出现“文献”时不作上标 | 通过 `\textsuperscript{[2]}` 等手工控制 | 与模板说明一致（不自动生成文献编号） |

## 6. 未复制到编译输出的模板内容

- 红色边框、红色文字、黄色高亮和 22 pt 红色“特别提醒”等编辑提示样式：不纳入论文正文视觉复现；提示原文见 `docs/source-instructions.md`。
- 第 4 节空段落与空表格、页眉 `header1.xml` 中错误的“无机材料学报”刊头：不复制到 LaTeX 模板。
- 模板首页五个空白段落和末尾空白段落：由 `\vspace` 参数与自动分页取代，不逐段保留空段落。
