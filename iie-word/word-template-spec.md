# 《信息安全学报》Word 模板版式规格记录

本文件记录 `iie-word/《信息安全学报》模板.docx`（主依据）及 `iie-word/《信息安全学报》模板.doc`（原始对照）中可直接核实的版式设定。单位换算统一采用 $1\,\mathrm{twip}=1/20\,\mathrm{bp}$，其中 $1\,\mathrm{bp}=1/72\,\mathrm{in}$。Word/LibreOffice 的“磅”在物理长度上等同 TeX 的 `bp`，区别于 TeX 的 `pt`（$1/72.27\,\mathrm{in}$）。

## SRC-001 输入文件与核验

| 项目 | `.docx` 主依据 | `.doc` 原始对照 |
|---|---|---|
| 文件名 | `iie-word/《信息安全学报》模板.docx` | `iie-word/《信息安全学报》模板.doc` |
| 大小 | 105168 bytes | 183808 bytes |
| SHA-256 | `113ADC08A123D1AFBE78548DF0BD9EF8332D67C8304FC0E6950CE110B7988348` | 见 `tmp/iie-word-to-latex/source/source-checksum.txt` |
| 读取方式 | OOXML 解包 + `document.xml` / `styles.xml` / `settings.xml` / 页眉页脚 XML | 直接读取 OLE 复合文档；`WordDocument` 中的 SEPX 与 `1Table` 中的分节表 |
| 应用元数据 | `Application=Microsoft Office Word`, `Pages=4`, `Words=786`, `Characters=4484` | `antiword 0.37` 提取正文与表格文字 |

核验结果：从 `.doc` 的 `Plcfsed` 与四个 `SEPX` 读出的纸张、页边距、页眉页脚距、栏数和栏间距，与 `.docx` 中四个 `w:sectPr` 完全一致（见 `tmp/iie-word-to-latex/extraction/page-settings.json` 与 `source/ole-streams/WordDocument`）。因此以 `.docx` 为主依据进行细粒度格式提取。

**2026-12-26 新版官网模板对照核验**：

| 项目 | 新版官网模板 | 原 `.doc` 对照版 |
|---|---|---|
| 路径 | `submission_workbench/official_docs/《信息安全学报》模板-新.doc` | `iie-word/《信息安全学报》模板.doc` |
| 大小 | 183808 bytes | 183808 bytes |
| SHA-256 | `57FB6EF7E1734DCCFAFF5E3BDCB81BFCC95562BBBCA61E840F43202A1F5B1160` | `A0EDEEFCDBFBDE0F9992F345BF490FC7D93FA356E72C0822A6F303A5B116E058` |

比对结论：新版官网模板 4 个分节的纸张尺寸、页边距、页眉/页脚距、栏数、栏间距、全部正文文字、21 条作者注意事项、表格样式与核心字体字号设定均与原参考模板**完全一致**；**唯一实质性文字修正**是将偶数页页眉中遗留的错刊名“无 机 材 料 学 报”修正为“信 息 安 全 学 报”（其余 CONFLICT-01、02、04–07 仍保持原样）。建议制作最终提交 Word 稿时直接以新版模板为底板。

## PAGE-001 页面与分节

| 参数编号 | 属性 | 原值（twip） | 换算值（bp） | 说明 |
|---|---|---:|---:|---|
| PAGE-001 | 纸张宽度 `w:pgSz/@w` | 11907 | 595.35 | 约 210.03 mm；模板自定义页面，不是标准 A4 的 16838 twip 高度 |
| PAGE-002 | 纸张高度 `w:pgSz/@h` | 16216 | 810.80 | 约 286.04 mm |
| PAGE-003 | 上边距 `w:pgMar/@top` | 454 | 22.70 | Word 页面设置值 |
| PAGE-004 | 下边距 `w:pgMar/@bottom` | 851 | 42.55 | Word 页面设置值 |
| PAGE-005 | 左边距 `w:pgMar/@left` | 1021 | 51.05 | 约 18.01 mm |
| PAGE-006 | 右边距 `w:pgMar/@right` | 1021 | 51.05 | 约 18.01 mm |
| PAGE-007 | 页眉距边界 `w:pgMar/@header` | 680 | 34.00 | 约 12.00 mm |
| PAGE-008 | 页脚距边界 `w:pgMar/@footer` | 567 | 28.35 | 约 10.00 mm |
| PAGE-009 | 装订线 `w:pgMar/@gutter` | 0 | 0 | 无装订线 |
| PAGE-010 | 栏间距 `w:cols/@space` | 425 | 21.25 | 约 7.50 mm |
| PAGE-011 | 文档网格 `w:docGrid/@linePitch` | 312 | 15.60 | `type=lines`；多数段落设置 `snapToGrid=0`，不吸附网格 |
| PAGE-012 | 页码起始 | — | — | `w:pgNumType/@start=1` |
| PAGE-013 | 奇偶页页眉 | — | — | `settings.xml` 开启 `evenAndOddHeaders`；首节启用 `titlePg` |

分节结构（`w:sectPr` 位于前一段落末尾或正文末尾）：

| 节 | 段落序号（0 起） | 类型 | 栏数 | 说明 |
|---|---|---|---|---|
| 第 1 节 | 0–19 | `continuous` | 1 | 中文题名、作者、单位、中英文摘要及关键词；首页独立页眉/页脚 |
| 第 2 节 | 20–116 | `continuous` | 2 | 正文、图、表、结论、致谢、参考文献；`cols/@num=2`、`space=425` |
| 第 3 节 | 117–120 | `continuous` | 1 | 作者照片提示、作者简介表及特别提醒 |
| 第 4 节 | 121–124 | `continuous` | 1 | 末尾空段落与空表格，无文字内容 |

正文版心宽度为 $595.35-2\times 51.05=493.25\,\mathrm{bp}$；双栏时每栏理论宽度为 $(493.25-21.25)/2=236.00\,\mathrm{bp}$。

**分页解析注意**：Word 页面设置中的上边距 `22.70 bp` 小于页眉距边界 `34.00 bp`，下边距 `42.55 bp` 小于首页四行页脚所需高度。Word 渲染时会为页眉和首页页脚让出空间；LaTeX 模板统一采用避让后的有效正文区：`top=70 bp`（`headheight=34bp, headsep=2bp`，页眉顶沿仍为 `34bp`）、`bottom=78 bp`，避免页眉页脚和正文重叠。原始设置值仍完整记录于 PAGE-001 至 PAGE-013，未更改；后续页因沿用统一有效正文区，页底留白略大于 Word。

## FONT-001 字体清单与字号

| 参数编号 | 对象 | 中文/东亚字体 | 西文字体 | 字号（Word 半磅值） | 实际字号 | 字重/字形 |
|---|---|---|---|---:|---:|---|
| FONT-001 | 中文题目 | 黑体 | 黑体/Times New Roman | 42 | 21 pt | 字重关闭；说明文字标为“22 点”，实测 run 为 21 pt（见 CONFLICT-01） |
| FONT-002 | 中文作者 | 仿宋 | 仿宋（西文继承 Times New Roman 回退前为仿宋） | 28 | 14 pt | 常规；单位编号为上标 |
| FONT-003 | 中文单位 | 宋体 | Times New Roman | 18 | 9 pt | 常规；单位编号为上标 |
| FONT-004 | 中文摘要、关键词、中图法分类号 | 标签黑体；正文宋体 | Times New Roman | 18 | 9 pt | 标签 黑体；正文宋体 |
| FONT-005 | 英文题目 | 黑体（东亚回退） | Times New Roman | 36 | 18 pt | 加粗 |
| FONT-006 | 英文作者 | 宋体（东亚回退） | Times New Roman | 22 | 11 pt | 常规；编号上标 |
| FONT-007 | 英文单位 | 宋体 | Times New Roman | 16 | 8 pt | 常规；编号上标 |
| FONT-008 | 英文摘要 | 宋体（东亚回退） | Times New Roman | 20 | 10 pt | `Abstract` 加粗，正文常规 |
| FONT-009 | 英文关键词 | 宋体（东亚回退） | Times New Roman | 20 | 10 pt | `Key words` 加粗，正文常规 |
| FONT-010 | 一级标题 | 黑体 | Times New Roman | 26 | 13 pt | 常规黑体（部分直接格式 b=on，不影响黑体外观） |
| FONT-011 | 二级标题 | 黑体 | Times New Roman | 24 | 12 pt | 常规黑体 |
| FONT-012 | 三级标题 | 宋体 | Times New Roman | 22 | 11 pt | 中文宋体加粗，英文 Times New Roman 加粗 |
| FONT-013 | 正文 | 宋体 | Times New Roman | 21 | 10.5 pt | 常规；变量、函数名斜体 |
| FONT-014 | 定理、证明、算法、过程 | 宋体/仿宋（正文宋体） | Times New Roman | 21（说明文字算法为 10 pt） | 模板样例实际 10.5 pt | 定理标题加粗；“证明”标签为仿宋；算法/过程说明要求 10 pt（见 CONFLICT-05） |
| FONT-015 | 图表中文题注 | 黑体 | Times New Roman | 20 | 10 pt | 常规黑体；“表 1 / 图 X”等标签同字号 |
| FONT-016 | 图表英文题注 | 宋体（东亚回退） | Times New Roman | 20 | 10 pt | 常规 |
| FONT-017 | 表格正文 | 宋体 | Times New Roman | 16 | 8 pt | 常规；变量斜体 |
| FONT-018 | 表注 | 宋体 | Times New Roman | 16 | 8 pt | 常规；变量斜体 |
| FONT-019 | 参考文献条目、中文对照 | 宋体 | Times New Roman | 16 | 8 pt | 期刊、会议名斜体；英文文献 TNR，中文文献宋体 |
| FONT-020 | 致谢内容 | 楷体 | Times New Roman | 21 | 10.5 pt | 说明要求楷体；标题“致 谢”样例加粗 |
| FONT-021 | 作者简介正文 | 宋体 | Times New Roman | 15（电子邮箱 16） | 7.5 pt（邮箱 8 pt） | 作者姓名加粗；邮箱为超链接样式 |
| FONT-022 | 首页页脚（通讯作者、基金、日期） | 宋体/标签黑体 | Times New Roman | 17 | 8.5 pt | 通讯作者标签为黑体；冒号加粗 |
| FONT-023 | 页码 | 宋体 | Times New Roman | 18 | 9 pt | 常规 |
| FONT-024 | 首页刊头 | 宋体/黑体 | Times New Roman | 18 / 17 / 19 | 9 / 8.5 / 9.5 pt | 刊名中文 8.5 pt，英文刊名 9.5 pt，其余 9 pt |

东亚字体列表（`word/fontTable.xml` 及实际 run）：Wingdings、Times New Roman、Arial、宋体、黑体、华文仿宋、方正黑体简体、Tahoma、Verdana、仿宋_GB2312、楷体_GB2312、Times、Calibri、Cambria、Garamond、Franklin Gothic Medium、Courier New、MS Gothic、DFKai-SB、方正书宋简体、楷体、Batang、仿宋、Cambria Math、MS PMincho、等线 Light、等线。正文及题名实际用到的核心字体为：宋体（SimSun）、黑体（SimHei）、仿宋（FangSong）、楷体（KaiTi）、Times New Roman、Cambria Math。`仿宋_GB2312`、`楷体_GB2312` 及公司定制字体在本机缺失，仅出现在模板说明/个别直接格式中，按 `docs/font-inventory.md` 处理。

## PARA-001 段落与行距

| 参数编号 | 对象 | 对齐 | 首行/左右缩进 | 段前/段后 | 行距（OOXML） | 换算基线 |
|---|---|---|---|---|---|---|
| PARA-001 | 中文题目 | 居中 | 0 | 18 pt / 18 pt（360/360 twip） | 单倍（`line=240 auto`） | 21 × 292/256 = 23.953 bp |
| PARA-002 | 中文作者 | 居中 | 0 | 0 / 4 pt（80 twip） | 单倍（240 auto） | 14 × 292/256 = 15.969 bp |
| PARA-003 | 中文单位 | 居中 | 左 126、悬挂 126（首两行直接格式）；第三行左 83、悬挂 83 | 最后一行后 7.8 pt（`afterLines=50`） | 未指定（默认单倍） | 9 × 292/256 = 10.266 bp |
| PARA-004 | 中文摘要 | 两端对齐 | 左右 0 | 0 / 0 | 单倍（240 auto） | 10.266 bp |
| PARA-005 | 中文关键词 | 两端对齐 | 左右 0 | 6 pt（120 twip） / 0 | 单倍（240 auto） | 10.266 bp |
| PARA-006 | 中图法分类号 | 两端对齐 | 左右 0 | 0 / 0 | 单倍（240 auto） | 10.266 bp |
| PARA-007 | 英文题目 | 居中 | 左右各 397 twip（19.85 bp） | 20 pt（400 twip） / 0 | 1.15（276 auto） | 18 × 292/256 × 1.15 = 23.611 bp |
| PARA-008 | 英文作者 | 居中 | 0 | 15 pt（300 twip） / 6 pt（120 twip） | 1.15（276 auto） | 11 × 292/256 × 1.15 = 14.429 bp |
| PARA-009 | 英文单位 | 居中 | 左右 0 | 0 / 7 pt（140 twip） | 未指定（默认单倍） | 8 × 292/256 = 9.125 bp |
| PARA-010 | 英文摘要 | 两端对齐 | 左右 0；关闭中英自动间距 | 0 / 0 | 单倍（240 auto） | 10 × 292/256 = 11.406 bp |
| PARA-011 | 英文关键词 | 两端对齐 | 0 | 6 pt（120 twip） / 0 | 单倍（240 auto） | 11.406 bp |
| PARA-012 | 一级标题 | 左对齐 | 0 | `beforeLines=15`（示例首条，约 2.3 pt）/ `after=156 twip`（7.8 pt）；样式 BT4 默认 `before/afterLines=50`（各 0.5 行 = 7.8 bp） | 未指定（默认单倍） | 13 × 292/256 = 14.828 bp |
| PARA-013 | 二级标题 | 两端对齐/左起 | 0 | 0 / 0 | 1.15（276 auto） | 12 × 292/256 × 1.15 = 15.741 bp |
| PARA-014 | 三级标题 | 两端对齐/左起 | 0 | 0 / 0 | 1.15（276 auto） | 11 × 292/256 × 1.15 = 14.429 bp |
| PARA-015 | 正文（Normal/a2） | 两端对齐 | `firstLineChars=200`、`firstLine=420 twip`（2 字符 = 21 bp），左右 0 | 0 / 0 | 1.15（276 auto） | 10.5 × 292/256 × 1.15 = 13.773 bp |
| PARA-016 | 正文（Body Text/ae，样例列表） | 两端对齐 | 2 字符首行缩进；编号列表项整体左缩进 21 bp、文本在 42 bp | 0 / 0 | 约 1.13（271 auto，直接格式） | 10.5 × 292/256 × 271/240 = 13.523 bp |
| PARA-017 | 图表中文题注 | 居中 | 0 | 0 / 0 | 1.15（276 auto；核心示例为 10 pt 黑体） | 10 × 292/256 × 1.15 = 13.117 bp |
| PARA-018 | 图表英文题注 | 居中 | 0 / 0 | 0 / 0 | 1.15（276 auto） | 13.117 bp |
| PARA-019 | 表格正文（表 1） | 居中 | 0 | 0 / 0 | 1.5（360 auto） | 8 × 292/256 × 1.5 = 13.688 bp |
| PARA-020 | 表格正文（三线表示例） | 居中 | 0 | 0 / 0 | 1.15（276 auto） | 8 × 292/256 × 1.15 = 10.513 bp |
| PARA-021 | 表注 | 居中 | 0 | 0 / 0 | 1.5（360 auto） | 13.688 bp |
| PARA-022 | 参考文献正文（`a0`） | 两端对齐 | 列表 `left=397 twip`（19.85 bp），`hanging=113 twip`（5.65 bp） | `before=156` / `after=156`（各 7.8 pt，见 PARA-025） | 固定 260 twip = 13 bp（`lineRule=exact`） | 13.000 bp |
| PARA-023 | 参考文献正文（`afffffc`） | 两端对齐 | 同一编号列表 | 样例前段 156/156 twip | 固定 300 twip = 15 bp（`lineRule=exact`） | 15.000 bp |
| PARA-024 | 参考文献中文对照行 | 左对齐 | 无首行缩进；宋体/TNR 8 pt | 0 / 0 | 1.15（276 auto） | 8 × 292/256 × 1.15 = 10.492 bp |
| PARA-025 | 参考文献条目间距 | — | — | 条目段前 7.8 pt、段后 7.8 pt（OOXML 分别记录） | — | LaTeX 作为段间约 7.8 bp 处理 |
| PARA-026 | 致谢 | 首行 0 缩进，两端对齐 | 0 | 0 / 0 | 1.15（276 auto） | 13.773 bp |
| PARA-027 | 首页页脚 | 左对齐 | 首行缩进按模板从 0 起 | 0 / 0（装饰行后 6 pt） | 1.15（276 auto） | 8.5 × 292/256 × 1.15 = 10.591 bp |
| PARA-028 | 作者简介 | 单元格内两端对齐 | 第二作者单元格左悬挂 20.7 bp（直接格式） | 0 / 0 | 单倍（240 auto） | 7.5 × 292/256 = 8.555 bp |

行距换算说明：Word 的 `lineRule=auto` 以 240 为单倍基准；中文 Windows 核心字体 hhea 的 `ascent=220, descent=-36, lineGap=36, unitsPerEm=256`，单倍行高系数为 $(220+36+36)/256=292/256=1.140625$。模板的“1.15 倍”对应约 $1.15\times292/256$ 倍字号；LaTeX 模板依据此设置固定 `\baselineskip`，而不是直接用默认 Computer Modern 的 1.2 倍行高。若目标系统采用不同字体替代，实际字面度量可能略有偏差。

## META-001 题名、摘要与页脚字段

- 中文摘要：`摘要` 标签后跟制表符；Word 默认制表位 `w:defaultTabStop=420 twip=21 bp`，正文用 9 pt 宋体，单倍行距。
- 关键词：`关键词` 标签黑体 9 pt，正文宋体 9 pt，中文分号 `；` 分隔。
- 中图法分类号：`中图法分类号` 标签黑体 9 pt，后接制表符与分类号；模板默认为空白/提示文字。
- 英文摘要：`Abstract` 加粗 10 pt Times New Roman，后接正文；单倍行距，两端对齐，关闭 `autoSpaceDE/DN`。
- 英文关键词：`Key words` 加粗 10 pt；关键词小写（专有名词除外），分号 `;` 分隔。
- 首页页脚：包含通讯作者、基金资助、收稿/修改/定稿日期三行 8.5 pt 信息；模板首页还含一条 7.5 pt 下划线空白装饰行（51 个空格）。
- 作者简介区：单栏区含两列作者信息，照片显示尺寸 824230 × 1144270 EMU，即 64.9 × 90.1 bp；行高最小 1864 twip（93.2 bp）；作者简介正文 7.5 pt（邮箱 8 pt）。

## OBJ-001 图、表、公式、定理与算法

| 参数编号 | 对象 | 设定 |
|---|---|---|
| OBJ-001 | 图题位置 | 图下方居中；中文题注（黑体 10 pt）+ 英文题注（TNR 10 pt） |
| OBJ-002 | 图题行距 | 1.15 倍；未单独设置图题段前/段后 |
| OBJ-003 | 示例图尺寸 | 文档内嵌图 1：`wp:extent cx=3002280, cy=1097280` EMU，即 236.4 × 86.4 bp（约 83.4 × 30.5 mm）；原图 829×302 px，位于双栏正文中 |
| OBJ-004 | 表题位置 | 表上方居中；中文题注（黑体 10 pt）+ 英文题注（TNR 10 pt） |
| OBJ-005 | 三线表示例（表 X） | `tblW=4536 twip`（226.8 bp）；两列宽 2555 / 1981 twip；顶/底线 `sz=12`（1.5 pt），内部横线 `sz=6`（0.75 pt）；无竖线；`tblLayout=fixed`；居中 |
| OBJ-006 | 示例表 1 | `tblW=auto`；三列宽 851 / 1494 / 1595 twip（42.55 / 74.70 / 79.75 bp）；顶/底线 1.5 pt，内部横/竖线 `sz=4`（0.5 pt）；行内文字居中，8 pt 宋体/TNR，行距 1.5 倍 |
| OBJ-007 | 表格单元格边距 | 表格样式默认左右各约 108 twip（5.4 bp）；表 X 未覆写 |
| OBJ-008 | 表注 | 表下方居中；宋体/TNR 8 pt，1.5 倍行距；变量斜体 |
| OBJ-009 | 公式 | 样例文字要求 MathType 编辑、字号 10.5 pt；正文变量、函数名斜体；展示公式居中/编号靠右（模板无实际完整公式，只有 O(L)、O(n²M²) 行内记号） |
| OBJ-010 | 定理/定义/引理 | 样例：`定理1.******. 定理内容.`；中文标签宋体加粗，内容用正文字体；证明以 `证明.` 起头，标签为仿宋 |
| OBJ-011 | 算法/过程 | `算法X.算法名称.`、`过程 X.过程名称`；输入/输出行；说明要求算法描述 10 pt 宋体、`IF`/`THEN` 等关键词大写、变量斜体 |
| OBJ-012 | 段内/跨栏布局 | 正文双栏；首页题名区单栏；文末作者简介区单栏；Word 中无实际跨栏浮动图表示例 |

## REF-001 引用与参考文献

| 参数编号 | 项目 | 设定 |
|---|---|---|
| REF-001 | 正文引用 | 引用标号放在引文之后并作上标（如 `Jim等人[2]`）；若前文明确出现“文献”二字，则标号不用上标（如 `文献[7]`） |
| REF-002 | 文献顺序 | 按正文出现顺序编号 `[1]`、`[2]`…… |
| REF-003 | 压缩格式 | 连续两篇用连接号（`[5-6]`）；连续三篇及以上仍用连接号（`[5-7]`）；非连续用逗号（`[3,30]`）；混合用逗号+连接号（`[2,7-9]`） |
| REF-004 | 条目编号 | Word 自动编号格式 `[%1]`，`w:ind left=397 hanging=113` twip，即文本左缩进 19.85 bp、首行悬挂 5.65 bp；标签格式 `[n]` |
| REF-005 | 作者数量 | 三位以上作者只写前三位，其后用 `et al.` |
| REF-006 | 期刊/会议名 | 斜体 |
| REF-007 | 页码 | 统一使用连字符，如 `52-60` |
| REF-008 | 中英文对照 | 中文参考文献先写英文格式，下一行（另起一行）写中文格式，用中文括号包裹或独立段落 |
| REF-009 | 文献类型标识 | 期刊 `[J]`、会议 `[C]`、图书 `[M]`、学位论文 `[D]`、电子文献 `[EB/OL]`；样例中技术报告未加类型标识，按样例原样处理 |
| REF-010 | 字号与字体 | 英文 8 pt Times New Roman；中文 8 pt 宋体；条目行距样例为固定 13 pt 或 15 pt，段前/段后 7.8 pt |

## HEAD-001 页眉、页脚与页码

| 参数编号 | 区域 | 原模板设定 | LaTeX 实现 |
|---|---|---|---|
| HEAD-001 | 首页页眉（`header3.xml`） | 两行内容 + 每条行下 0.25 pt 黑色细线；行 1 为“第X卷 第X期 / 信 息 安 全 学 报 / Vol. X No.X”；行 2 为“202X年X月 / Journal of Cyber Security / X, 202X”；首行 9/8.5/8.5 pt，第二行 9/9.5/9 pt | `\iieMasthead`；页眉顶距 34 bp，文字/规则宽 `\textwidth`，两条 0.25 bp 细线 |
| HEAD-002 | 正文奇数页页眉（`header2.xml`） | 制表位 `pos=9799 twip`，页码居中于该制表位（靠近右侧版心边缘）；9 pt TNR；末页/空白页无内容 | `\fancyhead[RO]`，9 bp 页码，右对齐 |
| HEAD-003 | 正文偶数页页眉（旧 `header1.xml`/`header4.xml`，新 `header2.xml`） | 旧参考模板偶数页页眉在第 2、4 页实际继承显示 `页码 + 无 机 材 料 学 报 + 第27卷`（对应 `header1.xml`，仅无刊名页码在 `header4.xml`）；**2026-12-26 新版官网模板已修正为 `页码 + 信 息 安 全 学 报 + 第27卷`**（左页码 9 pt TNR + 居中刊名 + 右侧占位卷号） | `\fancyhead[LE]`，9 bp 页码，左对齐 |
| HEAD-004 | 首页页脚（`footer3.xml`） | 7.5 pt 下划线空白装饰行（后 6 pt）+ 通讯作者 / 基金 / 日期三行 8.5 pt，行距 1.15；位于页面底部 | `\iieFirstFooter`，`191 bp` 上划线 + 三行（8.5 bp / 10.591 bp） |
| HEAD-005 | 后续页页脚（`footer1/2.xml`） | 无页脚内容（空段落） | 无页脚 |
| HEAD-006 | 页眉/页脚横线 | 页眉页脚样式默认 `pBdr` 在模板中被清除/替代；首页仅两条 0.25 pt 细线 | `\headrulewidth=0pt`、`\footrulewidth=0pt`；首页单独绘制细线 |

## AUTHOR-001 作者简介与附属信息

- 作者简介表：`tblW=9106 twip`（455.3 bp），两列宽 4481 / 4625 twip（224.05 / 231.25 bp），无边框，固定列宽，最小行高 1864 twip（93.2 bp）。
- 每个作者单元格包含一张照片（显示尺寸 64.9 × 90.1 bp）和一段简介文字；正文以 7.5 pt 为主，邮箱 8 pt，链接为蓝色下划线（印刷稿可设为黑色）。
- 作者简介之前有照片要求提示；模板中另有 22 pt 红色加粗的“特别提醒”和若干黄色高亮文字，属于编辑提示性标注。

## CONFLICT-001 原模板不一致与空缺项

| 编号 | 现象 | 处理 |
|---|---|---|
| CONFLICT-01 | 中文题目说明写“黑体22点”，而 `.docx` 中题目 run 的 `w:sz=42`（21 pt）；原 `.doc` 段落说明同样写“22点” | Word 规格记录保留两者；LaTeX 采用实际文档值 **21 pt** 并通过 `\iie@size{21}{23.953}` 集中可改；若按说明文字改为 22 pt，只需改该处 |
| CONFLICT-02 | 表 1 示例中文题注实际为宋体 10.5 pt，而“文中所有图、表标题，字号10点，黑体”的说明及表 X 示例为黑体 10 pt | LaTeX 统一采用说明和表 X 示例的 **10 pt 黑体**；实际异常记录于本表 |
| CONFLICT-03 | 旧参考模板（`iie-word/《信息安全学报》模板.doc` / `.docx`）的 `header1.xml` 含“无 机 材 料 学 报 第27卷”字样，属于从其他期刊模板遗留的文本，实际分页后的第 2、4 偶数页均继承显示该错误页眉；**2026-12-26 新版官网模板（`submission_workbench/official_docs/《信息安全学报》模板-新.doc`）已将此处修正为“信 息 安 全 学 报 第27卷”**，其余冲突项（CONFLICT-01、02、04–07）在新版模板中未改变 | LaTeX 未复制此错误页眉；奇偶页使用可见的页码页眉，详见 `docs/validation-report.md`；正式 Word 稿建议直接以新版模板为底板 |
| CONFLICT-04 | 首页页脚 `footer3.xml` 第一段为 51 个带下划线的空格；结尾几节含空表格和提示文字 | LaTeX 以 `191 bp` 细线近似该装饰线；不编译空表格与提醒文字，完整原文保存在 `docs/source-instructions.md` |
| CONFLICT-05 | 说明写“算法描述字体为10点宋体”，样例算法段落实际为 10.5 pt（`w:sz=21`），且列表段落行距直接覆盖为 271 auto（约 1.13 倍） | LaTeX 的算法/过程环境按说明采用 **10 pt 宋体**；普通正文遵循 10.5 pt、1.15 倍 |
| CONFLICT-06 | 模板 `fontTable` 含 `仿宋_GB2312`、`楷体_GB2312` 等未在本机安装的字体；正文核心仿宋/楷体段落实际直接指定了 `仿宋`、`楷体` | 主字体链使用已安装的 `仿宋`/`楷体`；未安装名称仅作为原模板记录保留 |
| CONFLICT-07 | 页面顶部/底部边距（22.7 / 42.55 bp）小于页眉（34 bp）和首页四行页脚所需空间 | LaTeX 采用“有效正文区避让”几何：`top=70 bp, bottom=78 bp, headheight=34 bp, headsep=2 bp`，页眉、页脚、正文互不重叠；原始 twip 值仍在 `iie-journal.cls` 顶部注释完整记录 |

## 读取数据与中间文件

| 产物 | 路径 |
|---|---|
| 原始提取、有效格式、表格、页眉页脚 JSON | `tmp/iie-word-to-latex/extraction/` |
| `.doc` OLE 流与 FIB 解析 | `tmp/iie-word-to-latex/source/ole-streams/`、`extraction/fib.json`、`extraction/ole-directory.json` |
| antiword 文本提取 | `tmp/iie-word-to-latex/extraction/document-text.txt` |
| 分析摘要 | `tmp/iie-word-to-latex/extraction/analysis-summary.txt`、`selected-paragraphs.txt`、`tables-detail.txt` |
| 校验值 | `tmp/iie-word-to-latex/source/source-checksum.txt` |
