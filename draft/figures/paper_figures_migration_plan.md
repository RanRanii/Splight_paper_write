# 论文双语自包含插图包迁移计划与日志 (`paper_figures_migration_plan.md`)

> **文档职责**：规划并持续记录面向论文终稿的**中英双语自包含插图包 `Splight_paper_write/paper_figures/`** 的迁移方案与每次图片修改历史。**外部 `Splight算法绘图` 原有英文版绘图目录与源文件一律完整保留，不做覆盖或删除。**

- **创建日期**：2026-12-25（Asia/Shanghai）
- **目标归档位置（已建成并验收）**：`Splight_paper_write/paper_figures/`
- **当前阶段**：图 1–图 5 已全部迁入 `Splight_paper_write/paper_figures/`，支持 TeX 内部 `ch`/`en` 双语开关切换，已通过独立全量编译（`build.ps1 -Lang all`，10 份 PDF）、`tools/wire_audit.py`（8/8 `PASS`）与高分辨率目视质检；`draft/figures/` 下中文无后缀 PDF 已与 `paper_figures/pdf/` 逐字节同步。

---

## 一、自包含双语插图包结构（已落地）

落地于 `Splight_paper_write/paper_figures/` 的插图包完全脱离外部 `Splight算法绘图` 工程独立编译：

```text
Splight_paper_write/paper_figures/
├── README.md                              # 编译说明、TeX 语言切换方法、SHA-256 校验表
├── build.ps1                              # 一键编译脚本（-Lang all | ch | en + wire_audit）
├── config_lang.tex                        # 全局默认语言开关（\providecommand{\figLang}{ch}）
├── common/                                # 全部底层 TikZ 依赖、样式与双语覆写（零外部路径）
├── data/                                  # 冻结路径与掩码数据（纯数据，语言无关）
├── src/                                   # 6 份唯一入口 .tex 源文件（ch02_splight_*、ch03_*、ch04_*）
├── tools/wire_audit.py                    # 自动化导线与桥接审计脚本
├── qa_render/                             # wire_audit.py 审计 JSON 报告
└── pdf/                                   # 最新定稿 PDF（中英文分子目录，图 1 无后缀通用）
    ├── ch02_splight_round.pdf             # 图 1(a) 通用版
    ├── ch02_splight_ks.pdf                # 图 1(b) 通用版
    ├── ch/                                # 中文版 PDF（*_ch.pdf）
    └── en/                                # 英文版 PDF（*_en.pdf）
```

---

## 二、迁移与版本管理规则

1. **外部原版绝对只读**：`Splight_FIG_tex/test_splight/splight_bd/` 下的 `xrright_trial/`、`rk18r_copt_20261221/`、`rk22r_copt_20261221/`、`sk13r_1-10-2_20261222/`、`splight_structure_20261224/` 及 `paper_zh_figures_20261225/` 全部原样保留，不覆写原有文件。
2. **单一源码双语维护**：每张双语图仅在 `paper_figures/src/` 维护唯一一份 `.tex`，通过 `config_lang.tex` 或 `\def\figLang{ch|en}` 切换中英文，禁止维护两份重复坐标文件。
3. **单一最新终稿**：每次修改图片均在本文件第 三 节追加记录，`pdf/`、`pdf/ch/`、`pdf/en/` 内始终只保留对应论文最新定稿的一套 PDF，避免新旧混杂。
4. **独立编译验收**：每次变更后，须在 `Splight_paper_write/paper_figures/` 目录内独立执行 `build.ps1 -Lang all`，确认零错误生成全部 PDF（不依赖外部绝对路径）。

---

## 三、图片版本与修改日志

| 日期 | 图号 | 文件名 | 版本 / 改动说明 | 源任务目录 | 迁移状态 |
| :--- | :---: | :--- | :--- | :--- | :---: |
| 2026-12-24 | 图 1(a)(b) | `ch02_splight_round.pdf`<br>`ch02_splight_ks.pdf` | 初版定稿：竖向纯黑白线框，等高 `174.064 pt`，符号对齐 $Xl_i,Xr_i,\mathcal{L},RK_i,S_{\{3,7\}},c_i$ | `splight_structure_20261224/` | ⏳ 已入库 `draft/figures/`，待随终稿迁入自包含目录 |
| 2026-12-25 | 图 1–图 5 | `ch02_splight_*.pdf`<br>`ch/*_ch.pdf`<br>`en/*_en.pdf` | 正式迁入自包含双语插图包 `paper_figures/`：单一 `.tex` 支持 `ch`/`en` 切换，分 `pdf/ch/` 与 `pdf/en/` 子目录，图 1 无后缀通用放 `pdf/`；英文黑盒采用标题体 `10-round Boomerang Distinguisher` / `18-round Boomerang Distinguisher`；全量 10 份 PDF 独立编译成功，`wire_audit.py` 8/8 `PASS`，已逐字节同步 `draft/figures/` | `paper_figures/` | ✅ 已迁入并通过双语独立编译验收 |
