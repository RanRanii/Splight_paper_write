# 构建与验收报告

验收日期：2026-12-18（Asia/Shanghai）  
项目：`iie-word/draft_latex/`  
最终编译命令：`latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex`

## 1. 结论摘要

LaTeX 模板已构建完成并成功编译，生成 `tmp/iie-word-to-latex/build/main.pdf`（3 页）。页面尺寸、左右页边距、页眉位置、栏间距、字号层级、行距、图表题注和主要字体均按 `.docx` 实测值设置，所有核心字体已嵌入 PDF；LaTeX 日志中无 `Overfull/Underfull`、无未定义控制序列、无缺失字体警告。

由于当前非交互运行环境无法启动 Microsoft Word，且按用户要求未使用桌面操纵权限，**没有生成 Word 原生渲染的基准 PDF，也没有做 Word/LaTeX 像素级叠加比对**。本报告以 Word OOXML（以及 `.doc` 分节属性）的实测参数字段值为基准，对 LaTeX 源码参数和编译 PDF 的物理几何进行核验；无法对 Word/WPS 的自动断行、分页、抗锯齿差异作视觉像素结论。

## 2. 环境检查

| 工具 | 结果 |
|---|---|
| XeLaTeX | TeX Live 2024，`D:/texlive/2024/bin/windows/xelatex.exe` |
| latexmk | 4.83，`D:/texlive/2024/bin/windows/latexmk.exe` |
| PDF 检查 | poppler：`pdfinfo`、`pdffonts`、`pdftotext`、`pdftoppm` 可用 |
| Microsoft Word COM | `Word.Application` 启动失败：非交互会话无登录桌面（`0x80070520`）；未修改系统服务/安全配置 |
| LibreOffice (`soffice`) | 未安装，PATH 中不存在 |
| Python | 3.12；使用标准库解析 OOXML 与 CFB/OLE；网络受限未安装第三方包 |
| antiword | 0.37，`D:/Program Files/Git/mingw64/bin/antiword.exe`，用于 `.doc` 文本交叉核对 |
| 字体 | Times New Roman、SimSun、SimHei、FangSong、KaiTi、Cambria Math 均可用（详见 `docs/font-inventory.md`） |

环境检查中途曾尝试通过 Windows 计算机操作接口启动 Word，被用户明确中止；此后所有步骤全部通过命令行与文件解析完成，未使用任何 GUI 操作。

## 3. 源文件完整性与提取验证

- 原始 `iie-word/《信息安全学报》模板.docx` 未修改；工作副本位于 `tmp/iie-word-to-latex/source/template-converted.docx`，SHA-256 校验一致。
- 原始 `.doc` 工作副本位于 `tmp/iie-word-to-latex/source/template-original.doc`，校验值记录于 `source/source-checksum.txt`。
- `.docx` 共解包 24 个条目：正文 XML、样式、编号、设置、7 个页眉页脚 XML、2 张媒体图片等；解析出 125 个正文段落、4 个表格、4 个分节、408 个样式、2 张图片。
- `.doc` OLE 复合文档读取得到 `WordDocument`、`1Table`、`Data` 等流；`Plcfsed` 与 4 个 `SEPX` 给出的页面尺寸 11907×16216 twip、左右边距 1021 twip、上下 454/851 twip、页眉页脚 680/567 twip、栏间距 425 twip，与 `.docx` 四节 `sectPr` **逐项一致**。
- antiword 对 `.doc` 文字提取完整，与 `.docx` 正文一致（用于确认转换未改变文字内容）。

## 4. 编译与版式核验

### 4.1 PDF 基本信息

| 项目 | 目标（Word 原值） | 实际结果 | 结论 |
|---|---:|---:|---|
| 页面宽度 | 595.35 bp | 595.35 pt（PDF 的 pt 即 bp） | 完全一致 |
| 页面高度 | 810.80 bp | 810.80 pt | 完全一致 |
| 页数 | 源 Word 元数据 4 页 | 3 页 | 演示正文精简、省略空尾表及提示文字，页数不同（见第 5 节） |
| 最终 PDF 大小 | — | 266020 bytes | 正常生成 |
| LaTeX 编译状态 | — | 成功，日志无错误/无 Overfull/Underfull | 通过 |

### 4.2 几何测量

下表坐标来自 `pdftotext -bbox`，单位为 bp，原点在页面左上角。原始数据见 `tmp/iie-word-to-latex/comparison/measurements.csv` 与 `latex-bbox.html`。

| 测量项 | 预期/源码设置 | PDF 实测 | 评价 |
|---|---|---|---|
| 页面尺寸 | 595.35 × 810.80 | 595.35 × 810.80 | 精确匹配 |
| 版心左右边界 | $x=51.05$ 至 $544.30$，宽 493.25 | 第 1 页文字边界 51.05 / 544.35；主要右边界 544.30 | 误差 ≤ 0.05 bp（PDF 取整/字形边界） |
| 双栏几何 | 每栏 236.00，栏间距 21.25；右栏起点 308.30 | 右栏起始实测 $x=308.30$（第 1 页）；栏分隔由 `multicols` 按 236.00+21.25 实现 | 精确匹配 |
| 页眉顶沿位置 | 34.00 | 第 1 页刊头字形顶 $y=34.5$；第 2 页页码 $y=33.4$ | 误差 < 1 bp |
| 第 1 页页脚文字 | 位于页面底部，约 8.5 pt 三行 | 字形 $y=747.6$ 至 $784.0$；距页底 $26.8\sim63.2$ bp | 无重叠；底端与 Word 页脚距离 28.35 bp 相差 1.6 bp |
| 第 1 页题名顶 | 由 Word 上边距+段前距推导约 104 附近 | 中文字形 $y=103.9$ | 与版式节奏一致 |
| 第 1 页正文起始 | 英文关键词之后 | 一级标题 $y=432.5$；右上双栏内容 $x=308.30$ 起 | 单栏题名区后连续进入双栏 |
| 正文基线 | 10.5 pt × 1.140625 × 1.15 = 13.773 | 连续段落行顶差约 13.8 bp（如 456.2 → 470.0 → 483.7） | 匹配换算值 |
| 列表项基线 | 模板直接格式 271 auto ≈ 13.52 | 模板类按正文 13.773 基线 | 差值约 0.25 bp/行，属已知近似 |

说明：`measurement.csv` 中原始 `body_xmin/body_xmax` 含中文字符标点悬挂和首行缩进，某些行会超出名义版心数 bp（例如页 2 右边界 551.07 bp 为句末标点伸入右侧页边距的 bbox 范围，不是 `Overfull \hbox`；LaTeX 日志无 overfull 警告）。`column_gap_bp` 因此不是精确栏间距测量值，栏间距以 `geometry/multicol` 设置值 21.25 bp 为准。

### 4.3 字体核验

`pdffonts` 实测所有字体均为 `emb=yes`、`sub=yes`、`uni=yes`（完整输出见 `tmp/iie-word-to-latex/comparison/latex-fonts.txt`）：

| PDF 字体名 | 对应 Word 字体 | 用途 |
|---|---|---|
| SimSun（多个子集/合成样式） | 宋体 | 正文、单位、摘要正文、参考文献、表格、作者简介 |
| SimHei（2 个子集） | 黑体 | 中文题名、刊头刊名、标题、图表题注、标签 |
| FangSong | 仿宋 | 中文作者、证明标签 |
| KaiTi | 楷体 | 致谢 |
| TimesNewRomanPSMT / BoldMT / ItalicMT | Times New Roman | 英文题名/摘要/作者、数字、期刊名、页码 |
| CambriaMath | Cambria Math | 公式 |

未发现 `courier`、`cmr` 等非模板字体进入最终 PDF。中文加粗/斜体采用 `AutoFakeBold=2`/`AutoFakeSlant=0.2` 字形合成，与原 Word 对无粗体字库的 SimSun 字形合成方式对应。

### 4.4 视觉检查

已将 3 页渲染为 120 dpi PNG 并逐页检查关键问题（图文件在 `tmp/iie-word-to-latex/comparison/latex-pages/`）：

- 首页刊头两行与两条细线完整，左/中/右三列对齐；页脚装饰线、通讯作者、基金、日期四行未与正文重叠。
- 中文题目、作者、单位、摘要、关键词、英文题目、作者、单位、摘要、关键词的层级与居中关系正确；中文单位已居中，英文第 3 单位按原模板分行。
- 第 1 页双栏正文、表 1（三列、细线、表注）、表 X（三线表）、图 X 及中英文题注均位于栏内；图题在图下方、表题在表上方。
- 第 2 页双栏内容包含列表、脚注说明、编号公式、定理/证明、算法/过程、结论、致谢和参考文献起页；无重叠、无裁切。
- 第 3 页包含参考文献余项及两列作者简介；作者照片与文字并排，无重叠。
- 页面编号：第 1 页无页码（首页刊头取代），第 2 页在左、第 3 页在右，与奇偶页规则一致。

### 4.5 内容替换复用测试

在 `tmp/iie-word-to-latex/probes/reuse_probe.tex` 中用另一组中文简短题名、长英文题目、不同作者/单位、短摘要、一般长度正文、含公式的段落、紧凑测试表、三级长标题、编号列表和一条参考文献替换模板内容，使用同一 `iie-journal.cls` 编译并二次运行：输出 `probe/reuse_probe.pdf`（1 页），最终日志无 `Overfull/Underfull`、无缺字/字体错误，长三级标题正常两行断行，表格、数学公式、列表和参考文献均位于双栏版心内。该测试确认模板不依赖示例正文的具体长度。

## 5. 已知差异、限制与未完全匹配项

| 编号 | 项目 | 状态/影响 |
|---|---|---|
| D-01 | Word 原生渲染与像素叠加比对 | 当前环境 Word COM 不可用、未使用 GUI；**未执行**像素级比对。不能宣称达到像素级“完全一致” |
| D-02 | 源文档页数 | Word 应用元数据为 4 页；LaTeX 演示稿为 3 页。原因为说明性文字精简、红/黄标注、尾随空表格/空段落未复现，且 LaTeX 自动分页不同 |
| D-03 | 中文题目字号 | 原说明为 22 pt，实测 `.docx` 为 21 pt；模板按 21 pt，一处可改为 22 pt |
| D-04 | 有效正文顶部/底部边距 | Word 原始值 22.7/42.55 bp 与页眉 34 bp、四行首页页脚冲突；LaTeX 采用统一避让值 70/78 bp，页眉位置 34 bp 保持一致；后续页页底留白比 Word 名义下边距多约 35 bp |
| D-05 | 后续页页码垂直位置 | 通过 `\raisebox{24.2bp}` 校正到与页眉 34 bp 区域一致，实测 33.4 bp；如修改 `\headheight/\headsep` 需同步调整 |
| D-06 | 缺失中文字体 | `仿宋_GB2312`、`楷体_GB2312` 未安装，分别映射为 `仿宋`、`楷体`；仅影响个别提示/标签 |
| D-07 | 中文题目/表格首例等模板说明与实际不一致 | 已在 `word-template-spec.md` CONFLICT-01/02/03/05/06 逐项记录并选择采用规则 |
| D-08 | 参考文献条目间距 | Word 每条 before/after 各 7.8 pt；LaTeX 使用条目后 `\vspace{7.8bp}`，不与前项叠加；首行/悬挂缩进按 twip/20 设置，但 Word 可能因标签宽 [n] 产生微小视觉差异 |
| D-09 | 名单、简介邮箱字号 | 简介正文 7.5 bp 准确；邮箱按相同 7.5 bp，未单独放大到 8 bp |
| D-10 | 脚注 | 类提供 1–10 号圆圈编号 `pifont`；示例正文未实际调用脚注以避免 `multicol` 脚注跨栏警告 |
| D-11 | 首页页脚下划线 | 原模板为 51 个下划线空格，LaTeX 近似为 191 bp 细实线 |
| D-12 | 页眉页脚错误遗留 | `header1.xml` 中“无机材料学报”错误刊头未复制；正文奇偶页页码规则按模板可见部分实现 |
| D-13 | 模板示例中的错误/标注 | 红框、红字、黄色高亮、22 pt 红色特别提醒、空尾表未编入演示 PDF；全文要求保留在 `docs/source-instructions.md` |
| D-14 | 原始 `.doc` 与 `.docx` 实质格式 | 分节页面设置已核实一致；正文规模、字体设置一致性以 DOCX 与 antiword 文字结果对照，未逐字符校验 `.doc` 内部 CHPX |

## 6. 产物清单

| 类别 | 位置 |
|---|---|
| 最终 LaTeX 项目 | `iie-word/draft_latex/` |
| 模板类与配置 | `iie-journal.cls`、`latexmkrc`、`config/fonts.tex`、`config/metadata.tex` |
| 正文与参考文献 | `sections/*.tex`、`references/references.tex` |
| 插图与作者照片 | `figures/example-figure.jpeg`、`figures/author-photo.jpg` |
| Word 设定主记录 | `iie-word/word-template-spec.md` |
| 说明文字、字体、映射、验收报告 | `iie-word/docs/source-instructions.md`、`font-inventory.md`、`word-to-latex-mapping.md`、`validation-report.md` |
| 最终 PDF | `tmp/iie-word-to-latex/build/main.pdf` |
| 编译日志 | `tmp/iie-word-to-latex/logs/compilation.log`、`tmp/iie-word-to-latex/build/main.log` |
| 逐页渲染图 | `tmp/iie-word-to-latex/comparison/latex-pages/page-1.png` 至 `page-3.png` |
| bbox 测量与字体/信息 | `tmp/iie-word-to-latex/comparison/latex-bbox.html`、`measurements.csv`、`latex-info.txt`、`latex-fonts.txt` |
| 原始提取数据 | `tmp/iie-word-to-latex/extraction/`、`tmp/iie-word-to-latex/source/` |
| 脚本 | `tmp/iie-word-to-latex/scripts/` |
| Word 渲染基准文件 | 无（环境受限，见 D-01）；未伪造空文件 |

## 7. 如何复现

```powershell
Set-Location iie-word/draft_latex
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

再运行由项目提供的检查脚本（位于临时目录）：

```powershell
Set-Location ../..
pdftotext -bbox tmp/iie-word-to-latex/build/main.pdf tmp/iie-word-to-latex/comparison/latex-bbox.html
pdffonts tmp/iie-word-to-latex/build/main.pdf
python tmp/iie-word-to-latex/scripts/measure_pdf.py
```
