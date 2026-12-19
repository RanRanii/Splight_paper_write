# 字体清单与匹配状态

本清单记录模板所需字体、本机字体文件、XeLaTeX 使用方式与缺失字体处理。依据：`word/document.xml`、`word/styles.xml`、`word/fontTable.xml`、`word/theme/theme1.xml`、`config/fonts.tex`，以及 `tmp/iie-word-to-latex/probes/` 中的实际编译测试。

## 1. 核心字体与本机匹配

| Word 字体名 | 用途 | 本机状态 | 字体文件（Windows） | 文件大小（bytes） | 版本（fontRevision） | XeLaTeX 配置 |
|---|---|---|---|---:|---:|---|
| Times New Roman | 全部英文、数字、西文变量；英文题名/摘要/参考文献 | 已安装 | `C:/Windows/Fonts/times.ttf`（粗体 `timesbd.ttf`、斜体 `timesi.ttf`、粗斜体 `timesbi.ttf`） | 1195688 | 7.0 | `\setmainfont{Times New Roman}` |
| 宋体（SimSun） | 正文中文、中文单位、摘要正文、参考文献中文、表注、页眉页脚、作者简介 | 已安装 | `C:/Windows/Fonts/simsun.ttc` | 18070492 | 5.23 | `\setCJKmainfont[AutoFakeBold=2,AutoFakeSlant=0.2]{SimSun}`；`\songti` |
| 黑体（SimHei） | 中文题目、一级/二级标题、图表中文题注、摘要/关键词标签、首页页脚“通讯作者”标签 | 已安装 | `C:/Windows/Fonts/simhei.ttf` | 9753388 | 5.03 | `\newCJKfontfamily\heiti[AutoFakeBold=2]{SimHei}` |
| 仿宋（FangSong） | 中文作者名、证明标签 | 已安装 | `C:/Windows/Fonts/simfang.ttf` | 10578152 | 5.01 | `\newCJKfontfamily\fangsong[AutoFakeBold=2]{FangSong}` |
| 楷体（KaiTi） | 致谢内容 | 已安装 | `C:/Windows/Fonts/simkai.ttf` | 11787328 | 5.01 | `\newCJKfontfamily\kaishu[AutoFakeBold=2]{KaiTi}` |
| Cambria Math | 数学公式、数学变量与运算符 | 已安装 | `C:/Windows/Fonts/cambria.ttc`（TTC 内 Cambria Math 字体） | — | — | `\setmathfont{Cambria Math}` |

本机 `C:/Windows/Fonts/` 未找到 SimHei/SimSun 的拉丁 alias 文件；系统 `System.Drawing.Text.InstalledFontCollection` 返回的中文字体族名为 `黑体`、`宋体`、`仿宋`、`楷体`，而 XeLaTeX/fontspec 可通过 PostScript/ASCII 字体名 `SimSun`、`SimHei`、`FangSong`、`KaiTi` 正确识别并嵌入（已通过 `font_test.tex` 与 `pdffonts` 验证）。

## 2. 缺失或未直接使用的模板字体

| 模板中字体名 | 出现位置 | 本机状态 | 处理方式 | 影响 |
|---|---|---|---|---|
| 仿宋_GB2312 | `BT2` 样式的东亚回退、段落 67“证明”标签等少数直接格式 | 未安装 | 映射为已安装的 **仿宋（FangSong）** | 标点外形与字面宽可能略有差别；正文作者名实际直接指定“仿宋”，不受影响 |
| 楷体_GB2312 | 段落 80 末尾单个提示字 | 未安装 | 映射为已安装的 **楷体（KaiTi）** | 仅影响模板说明文字中的一个提示词 |
| 华文仿宋 / STFangsong | 内置 `heading 2` 样式链，实际段落被直接格式覆盖为仿宋 | 已安装 `华文仿宋` | 未启用；主用于作者名仿宋 | 无可见影响 |
| 方正黑体简体 / 方正书宋简体 | 字体表及部分历史样式残留 | 未安装 | 未使用；标题/正文使用黑体/宋体 | 未见正文使用记录 |
| Calibri | `aff` 样式的西文字体继承（列表说明段落） | 本机存在但未启用 | 统一使用 Times New Roman，以符合模板的实际正文要求 | 数值/英文外观更接近模板明确要求 |
| Arial、Tahoma、Verdana、Garamond、Franklin Gothic Medium、MS Gothic、DFKai-SB、Batang、MS PMincho、等线/等线 Light、Wingdings、Courier New、AdvP7C2E、Times-Roman | `fontTable.xml` 声明或边缘样式的字体回退 | 部分安装/未用 | 不用于模板核心版式；未列为必需依赖 | 若用户粘贴带这些字体的外部内容，由 XeLaTeX 提示缺字/替代 |

## 3. 字形合成与度量

- SimSun 等 Windows 中文字体只有常规字重。模板中的“宋体加粗”（如三级标题、定理标签、作者姓名加粗）在 LaTeX 中通过 `AutoFakeBold=2` 合成粗体；中文斜体（个别参考文献刊名）通过 `AutoFakeSlant=0.2` 合成倾斜，对应 Word 的模拟加粗/倾斜。
- SimSun/SimHei/FangSong/KaiTi 的 hhea 度量为 `ascent=220`、`descent=-36`、`lineGap=36`、`unitsPerEm=256`，单倍行高系数为 $292/256=1.140625$。本模板据此设置不同字号下的固定基线：
  - 单倍：`字号 × 1.140625`
  - 1.15 倍：`字号 × 1.140625 × 1.15`
  - 1.5 倍：`字号 × 1.140625 × 1.5`
- Times New Roman 的 hhea 度量不同（约 1.15 倍字号），但混合行由中文字体/设定行高主导；模板按 Word 的 OOXML 行距参数与中文字体度量确定基线。

## 4. 编译后嵌入字体检查

`pdffonts tmp/iie-word-to-latex/build/main.pdf` 应显示嵌入的字体子集至少包括：

- `SimSun`（含正体、合成粗体/倾斜变体）
- `SimHei`
- `FangSong`
- `KaiTi`
- `TimesNewRomanPSMT`、`TimesNewRomanPS-BoldMT`、`TimesNewRomanPS-ItalicMT`
- `CambriaMath`

最终编译的完整 `pdffonts` 输出见 `tmp/iie-word-to-latex/comparison/latex-fonts.txt` 与 `docs/validation-report.md`。

## 5. 复现与替换说明

- 目标环境需安装上表六项核心字体；缺字体会在 XeLaTeX 中触发字体文件缺失错误或回退警告。
- 若要完全按字体文件名复现，可在 `config/fonts.tex` 中把字体切换为 `[Path=C:/Windows/Fonts/]` + 显式 `simsun.ttc` 等写法；当前使用字体族名，便于跨机器调用系统已安装版本。
- 不得在编译时静默替换字体；`config/fonts.tex` 对必需字体使用 `\IfFontExistsTF` 检查。若在非 Windows 环境编译，请先安装这些字体并更新本文件。
