# 《信息安全学报》LaTeX 模板项目

本目录是根据 `iie-word/《信息安全学报》模板.docx`（并对照同名 `.doc`）构建的 XeLaTeX 模板。页面尺寸、页边距、分栏、字体、字号、行距、段距、图表题注、书眉与参考文献格式均按原模板实测值设置。

## 编译

在 `iie-word/draft_latex/` 目录内运行：

```powershell
latexmk -xelatex main.tex
```

`latexmkrc` 会把所有编译产物输出到 `../../tmp/iie-word-to-latex/build/`。最终 PDF 路径为：

```text
tmp/iie-word-to-latex/build/main.pdf
```

清除本次构建缓存：

```powershell
latexmk -C main.tex
```

## 必需的字体

本机需安装以下 Windows 字体，否则 `config/fonts.tex` 会报错中止：

- 宋体（SimSun，`simsun.ttc`）
- 黑体（SimHei，`simhei.ttf`）
- 仿宋（FangSong，`simfang.ttf`）
- 楷体（KaiTi，`simkai.ttf`）
- Times New Roman（`times.ttf` 等）
- Cambria Math（`cambria.ttc` 中的 Cambria Math）

完整字体对应关系及本机验证记录见 `../docs/font-inventory.md`。

## 目录与填写位置

```text
draft_latex/
├── main.tex                 主编译入口
├── iie-journal.cls          版式定义文件
├── latexmkrc                编译输出路径配置
├── README.md                本文件
├── config/
│   ├── fonts.tex            字体配置（一般无需修改）
│   └── metadata.tex         题目、作者、单位、页脚、刊头字段
├── sections/
│   ├── abstract_zh.tex      中文摘要与关键词
│   ├── abstract_en.tex      英文摘要与关键词
│   ├── 01_introduction.tex  第 1 章 引言
│   ├── 02_preliminaries.tex 第 2 章 预备知识
│   ├── 03_boomerang_search.tex 第 3 章 飞去来器区分器搜索与结果分析
│   ├── 04_rectangle_attack.tex 第 4 章 Rectangle 攻击
│   ├── 05_conclusion.tex    第 5 章 结论与展望
│   ├── acknowledgements.tex 致谢
│   └── biographies.tex      作者简介（单栏部分）
├── references/
│   └── references.tex       参考文献示例
└── figures/
    ├── example-figure.jpeg  示例图（来自模板 image1）
    ├── author-photo.jpg     作者照片占位（来自模板 image2）
    └── README.md            插图说明
```

日常写作只需编辑 `config/metadata.tex`、`sections/*.tex`、`references/references.tex`，并把论文图片替换到 `figures/` 中。

## 常用命令与结构

### 标题与摘要

- `config/metadata.tex` 中 `\iieZhTitle`、`\iieZhAuthors`、`\iieZhAffiliations` 控制中文题名区；英文对应 `\iieEnTitle`、`\iieEnAuthors`、`\iieEnAffiliations`。
- 作者单位上标用 `\iieSup{1}`；单位行用 `\iieaff{1}{...}`。
- 中文摘要与关键词写在 `sections/abstract_zh.tex`（`\iieAbstractZh`、`\iieKeywordsZh`）；中图法分类号在 `config/metadata.tex` 的 `\iieCLC`。
- 英文摘要与关键词写在 `sections/abstract_en.tex`（`\iieAbstractEn`、`\iieKeywordsEn`）。
- 首页页脚的通讯作者、基金、日期及刊头卷期信息也在 `config/metadata.tex`。

### 标题与正文

- 一级标题：`\section{...}`（黑体 13 bp）
- 二级标题：`\subsection{...}`（黑体 12 bp）
- 三级标题：`\subsubsection{...}`（宋体/Times New Roman 加粗 11 bp）
- 正文段落自动首行缩进 2 字符、1.15 倍行距；使用标准 `enumerate` 生成 `1)`、`2)` 编号列表。

### 图表与公式

- 中文题注：`\iieCaptionZh{表1\quad 标题}`；英文题注：`\iieCaptionEn{Table 1\quad Caption}`。表题置于表上方，图题置于图下方。
- 表格正文环境：`\begin{iietablefont} ... \end{iietablefont}`，配合 `booktabs` 的 `\toprule`、`\midrule`、`\bottomrule`。
- 表注：`\iieTableNote{...}`（8 bp、1.5 倍行距、居中）。
- 插图：`\includegraphics[...]{figures/文件名}`；单栏图宽建议 `\columnwidth`。
- 公式直接使用 `equation` 环境，数学字体为 Cambria Math；变量用数学模式。

### 定理、证明、算法与过程

```latex
\begin{theorem} ... \end{theorem}
\begin{proof} ... \end{proof}
\begin{iiealgorithm}{算法名称}
  输入：... \\
  输出：...
\end{iiealgorithm}
\begin{iieprocedure}{过程 X. 过程名称}
  ...
\end{iieprocedure}
```

### 参考文献

模板采用人工维护的编号参考文献环境，便于逐项控制中英文对照和格式：

```latex
\begin{iieReferences}
  \iieRef{1}{作者. 题名[J]. \textit{期刊名}, 年, 卷(期): 页码.}
  \iieRef{2}{English entry ...}
  \iieRefTranslation{（中文对照条目 ...）}
\end{iieReferences}
```

`\iieRef` 生成 `[n]` 标签及悬挂缩进；`\iieRefTranslation` 生成另起一行的中文对照。正文引用按模板要求手工写为上标 `\textsuperscript{[2]}`，或在“文献”后直接写 `[7]`。

### 致谢和作者简介

- 致谢使用 `iieacknowledgements` 环境，正文为楷体 10.5 bp。
- 作者简介位于双栏正文后的单栏区域：

```latex
\begin{iieBiographies}
  \iieBio{figures/author-photo.jpg}{作者姓名}{作者简介正文。}
  \hfill
  \iieBio{figures/author-photo.jpg}{作者姓名}{作者简介正文。}
\end{iieBiographies}
```

## 版式与源模板的已知差异

1. 中文题目：模板说明写“22 点”，实测 Word run 为 21 pt；当前按实测 21 pt 设置（`iie-journal.cls` 中 `\iie@size{21}{23.953}`），如需按说明可改为 `22`/`25.094`。
2. Word 上/下边距值与页眉/首页页脚高度冲突；LaTeX 使用避让后的统一有效正文区（`top=70bp,bottom=78bp`，页眉顶沿仍为 `34bp`），避免重叠；因此后续页页底留白略大。完整原值见 `../word-template-spec.md`。
3. 模板中的红色提示文字、黄色高亮、空尾表以及 `header1.xml` 中遗留的“无机材料学报”页眉未复制到编译示例；已整理在 `../docs/source-instructions.md`。
4. 源文档元数据给出 4 页（含空尾表、提示语与冗余空白）；本模板演示正文为 3 页。替换为正式论文内容后页数随正文自动变化。
5. 参考文献采用人工编号。增删条目时请同步修改 `\iieRef{编号}` 和正文引用序号。

完整规格、映射与验收记录见：

- `../word-template-spec.md`
- `../docs/source-instructions.md`
- `../docs/font-inventory.md`
- `../docs/word-to-latex-mapping.md`
- `../docs/validation-report.md`
