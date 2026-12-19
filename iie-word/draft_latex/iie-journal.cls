%% iie-journal.cls — LaTeX template for Journal of Cyber Security (信息安全学报)
%% Reconstructed from iie-word/《信息安全学报》模板.docx on 2026-12-18.
%% Compile with XeLaTeX or latexmk -xelatex.
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{iie-journal}[2026/12/18 v1.0 Journal of Cyber Security template]
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[10pt,twoside]{article}

% ---------- Fonts and scripts ----------
\RequirePackage{fontspec}
\RequirePackage{xeCJK}
\RequirePackage{unicode-math}
\IfFileExists{config/fonts.tex}{\input{config/fonts.tex}}{%
  \ClassError{iie-journal}{config/fonts.tex was not found}{Keep config/fonts.tex beside main.tex.}%
}
\xeCJKsetup{PunctStyle=quanjiao}

% ---------- Page geometry (Word twips / 20 = bp) ----------
% Original: 11907 x 16216 twips; margins L/R 1021, top 454, bottom 851;
% header 680, footer 567 twips; column gap 425 twips.
% Effective LaTeX body area reserves room for the three-line masthead and
% four-line first-page footer so that no header/footer overlaps body text.
\RequirePackage{geometry}
\geometry{
  paperwidth=595.35bp, paperheight=810.8bp,
  left=51.05bp, right=51.05bp,
  top=70bp, bottom=78bp,
  headheight=34bp, headsep=2bp,
  footskip=50bp,
  columnsep=21.25bp
}

% ---------- General packages ----------
\RequirePackage{graphicx}
\RequirePackage{xcolor}
\RequirePackage{array}
\RequirePackage{booktabs}
\RequirePackage{tabularx}
\RequirePackage{multirow}
\RequirePackage{float}
\RequirePackage{multicol}
\RequirePackage{enumitem}
\RequirePackage{fancyhdr}
\RequirePackage{etoolbox}
\RequirePackage{amsthm}
\RequirePackage{indentfirst}
\RequirePackage{pifont}
\RequirePackage{xurl}
\RequirePackage{needspace}
\RequirePackage{hyperref}
\hypersetup{hidelinks,unicode,pdfencoding=auto}
\urlstyle{same}

% ---------- Shared dimensions and helpers ----------
\makeatletter
\newif\if@iiefrontmatter
\newlength{\iiebodyleading}\setlength{\iiebodyleading}{13.773bp}
\newlength{\iiesingleleading}\setlength{\iiesingleleading}{11.977bp}
\newcommand{\iie@size}[2]{\fontsize{#1bp}{#2bp}\selectfont}
\newcommand{\iieSup}[1]{\textsuperscript{#1}}

\setlength{\parindent}{21bp}
\setlength{\parskip}{0pt}
\setlength{\emergencystretch}{2em}
\setlength{\intextsep}{2bp}
\setlength{\textfloatsep}{4bp}
\setlength{\floatsep}{4bp}
\raggedbottom
\renewcommand{\normalsize}{\fontsize{10.5bp}{13.773bp}\selectfont}
\AtBeginDocument{\normalsize}

% Word widows/orphans are disabled in the source template.
\widowpenalty=0
\clubpenalty=0
\displaywidowpenalty=0

% ---------- Section headings ----------
\renewcommand{\section}{\@startsection{section}{1}{\z@}
  {7.8bp}{7.8bp}{\normalfont\heiti\iie@size{13}{14.828}\raggedright}}
\renewcommand{\subsection}{\@startsection{subsection}{2}{\z@}
  {0bp}{2bp}{\normalfont\heiti\iie@size{12}{15.741}\raggedright}}
\renewcommand{\subsubsection}{\@startsection{subsubsection}{3}{\z@}
  {0bp}{0bp}{\normalfont\songti\bfseries\iie@size{11}{14.429}\raggedright}}
\setcounter{secnumdepth}{3}
\setcounter{tocdepth}{3}

% ---------- Lists ----------
\setlist[enumerate,1]{
  label=\arabic*), leftmargin=42bp, labelwidth=21bp, labelsep=0pt,
  align=left, itemindent=0pt, topsep=0pt, parsep=0pt,
  itemsep=0pt, partopsep=0pt
}
\setlist[enumerate,2]{
  label=\alph*), leftmargin=21bp, leftmargini=21bp, labelwidth=12bp,
  labelsep=0pt, align=left, topsep=0pt, parsep=0pt, itemsep=0pt, partopsep=0pt
}
\setlist[itemize,1]{
  leftmargin=42bp, labelwidth=21bp, labelsep=0pt, align=left,
  topsep=0pt, parsep=0pt, itemsep=0pt, partopsep=0pt
}

% ---------- Front-matter metadata defaults ----------
\providecommand{\iieZhTitle}{题目}
\providecommand{\iieZhAuthors}{作者}
\providecommand{\iieZhAffiliations}{}
\providecommand{\iieAbstractZh}{中文摘要}
\providecommand{\iieKeywordsZh}{关键词}
\providecommand{\iieCLC}{TP309}
\providecommand{\iieEnTitle}{Title}
\providecommand{\iieEnAuthors}{Author}
\providecommand{\iieEnAffiliations}{}
\providecommand{\iieAbstractEn}{Abstract}
\providecommand{\iieKeywordsEn}{keywords}
\providecommand{\iieContactAuthor}{通讯作者：XX}
\providecommand{\iieFunding}{本课题得到XX资助。}
\providecommand{\iieDates}{收稿日期：202X-X-X；修改日期：202X-X-X；定稿日期：202X-X-X}
\providecommand{\iieHeaderVolume}{第X卷 第X期}
\providecommand{\iieHeaderIssueEn}{Vol. X No. X}
\providecommand{\iieHeaderJournalZh}{信 息 安 全 学 报}
\providecommand{\iieHeaderDateZh}{202X年X月}
\providecommand{\iieHeaderJournalEn}{Journal of Cyber Security}
\providecommand{\iieHeaderDateEn}{X, 202X}

% Affiliations: one centered line per institution, continuation lines hang 0.7 em.
\newenvironment{iieaffiliations}
  {\par\begingroup\centering\setlength{\parindent}{0pt}%
   \setlength{\hangindent}{6.3bp}\setlength{\hangafter}{1}%
   \setlength{\parskip}{0pt}}%
  {\par\endgroup}
\newcommand{\iieaff}[2]{\textsuperscript{#1}#2\par}

\renewcommand{\maketitle}{%
  \thispagestyle{iie-first}%
  \pagenumbering{arabic}%
  \begingroup
  \setlength{\parindent}{0pt}%
  % Chinese title: measured run size 21 pt (note text says 22 pt; see docs).
  \vspace*{18bp}%
  {\centering\heiti\iie@size{21}{23.953}\iieZhTitle\par}%
  \vspace{18bp}%
  % Chinese authors: 14 pt FangSong.
  {\centering\fangsong\iie@size{14}{15.969}\iieZhAuthors\par}%
  \vspace{4bp}%
  {\iie@size{9}{10.266}%
   \begin{iieaffiliations}\iieZhAffiliations\end{iieaffiliations}}%
  \vspace{7.8bp}%
  % Chinese abstract, keywords, CLC — 9 pt SongHei/Songti, single spacing.
  {\iie@size{9}{10.266}%
   \noindent\makebox[21bp][l]{\heiti 摘要}\iieAbstractZh\par}%
  \vspace{6bp}%
  {\iie@size{9}{10.266}%
   \noindent\makebox[29bp][l]{\heiti 关键词}\iieKeywordsZh\par}%
  \vspace{0bp}%
  {\iie@size{9}{10.266}%
   \noindent\makebox[63bp][l]{\heiti 中图法分类号}\iieCLC\par}%
  \vspace{20bp}%
  % English title: 18 pt Times New Roman bold, 1.15 line spacing.
  \begin{minipage}{\dimexpr\textwidth-39.7bp\relax}\centering
    \bfseries\iie@size{18}{23.611}\iieEnTitle\par
  \end{minipage}\par
  \vspace{15bp}%
  % English authors: 11 pt Times New Roman, 1.15 spacing.
  {\centering\iie@size{11}{14.429}\iieEnAuthors\par}%
  \vspace{6bp}%
  {\iie@size{8}{9.125}%
   \begin{iieaffiliations}\iieEnAffiliations\end{iieaffiliations}}%
  \vspace{14bp}%
  % English abstract and keywords: 10 pt Times New Roman, single spacing.
  {\iie@size{10}{11.406}%
   \noindent\textbf{Abstract}\hspace{1em}\iieAbstractEn\par}%
  \vspace{10bp}%
  {\iie@size{10}{11.406}%
   \noindent\textbf{Key words}\hspace{1em}\iieKeywordsEn\par}%
  \vspace{18bp}%
  \par\endgroup
}

% ---------- Running heads and first-page footer ----------
\newcommand{\iieMasthead}{%
  \vbox to 29bp{%
    \hbox to \textwidth{%
      \makebox[0pt][l]{\iie@size{9}{10.266}\iieHeaderVolume}\hfil
      {\iie@size{8.5}{9.695}\iieHeaderJournalZh}\hfil
      \makebox[0pt][r]{\iie@size{8.5}{9.695}\iieHeaderIssueEn}}\kern 1.2bp
    \hrule height 0.25bp\kern 1.2bp
    \hbox to \textwidth{%
      \makebox[0pt][l]{\iie@size{9}{10.266}\iieHeaderDateZh}\hfil
      {\iie@size{9.5}{10.836}\iieHeaderJournalEn}\hfil
      \makebox[0pt][r]{\iie@size{9}{10.266}\iieHeaderDateEn}}\kern 1.2bp
    \hrule height 0.25bp\vss}}

\newcommand{\iieFirstFooter}{%
  \vbox{%
    \hbox to \textwidth{\rule{191bp}{0.5bp}\hfill}\kern 2.5bp
    \hbox to \textwidth{%
      {\heiti\iie@size{8.5}{10.591}\iieContactAuthor}\hfill}\kern 0.2bp
    \hbox to \textwidth{%
      {\iie@size{8.5}{10.591}\iieFunding}\hfill}\kern 0.2bp
    \hbox to \textwidth{%
      {\iie@size{8.5}{10.591}\iieDates}\hfill}}}

\fancypagestyle{iie}{%
  \fancyhf{}%
  \fancyhead[RO]{\raisebox{24.2bp}[0pt][0pt]{\iie@size{9}{10.266}\thepage}}%
  \fancyhead[LE]{\raisebox{24.2bp}[0pt][0pt]{\iie@size{9}{10.266}\thepage}}%
  \renewcommand{\headrulewidth}{0pt}%
  \renewcommand{\footrulewidth}{0pt}%
}
\fancypagestyle{plain}{\pagestyle{iie}}
\fancypagestyle{iie-first}{%
  \fancyhf{}%
  \fancyhead[L]{\parbox[t]{\textwidth}{\iieMasthead}}%
  \fancyfoot[L]{\parbox[t]{\textwidth}{\iieFirstFooter}}%
  \renewcommand{\headrulewidth}{0pt}%
  \renewcommand{\footrulewidth}{0pt}%
}
\pagestyle{iie}

% ---------- Two-column body ----------
\newenvironment{iietwocolumns}
  {\begin{multicols}{2}\raggedcolumns\setlength{\parindent}{21bp}}
  {\end{multicols}}

% ---------- Captions, tables, and notes ----------
\setlength{\heavyrulewidth}{1.5bp}
\setlength{\lightrulewidth}{0.75bp}
\setlength{\cmidrulewidth}{0.5bp}

\newcommand{\iieCaptionZh}[1]{%
  \par\begingroup\centering\heiti\iie@size{10}{13.117}#1\par\endgroup}
\newcommand{\iieCaptionEn}[1]{%
  \par\begingroup\centering\iie@size{10}{13.117}#1\par\endgroup}
\newcommand{\iieTableNote}[1]{%
  \par\begingroup\centering\iie@size{8}{13.688}#1\par\endgroup}
\newenvironment{iietablefont}
  {\par\begingroup\iie@size{8}{10.513}\setlength{\tabcolsep}{5.4bp}}
  {\par\endgroup}

% ---------- Theorem, proof, algorithm, and procedure ----------
\newtheoremstyle{iietheorem}
  {0bp}{0bp}{\normalfont}{2em}{\songti\bfseries}{.}{0.5em}{}
\theoremstyle{iietheorem}
\newtheorem{theorem}{定理}
\newtheorem{lemma}{引理}
\newtheorem{definition}{定义}
\newtheorem{assumption}{假设}
\newtheorem{corollary}{推论}

\newcommand{\iieProofName}{证明}
\renewenvironment{proof}[1][\iieProofName]
  {\par\noindent{\fangsong #1.}\hspace{0.5em}\ignorespaces}
  {\unskip\nobreak\hfill$\QED$\par}

\newcounter{iiealg}
\newenvironment{iiealgorithm}[1]{%
  \par\addvspace{7.8bp}%
  \refstepcounter{iiealg}%
  \noindent{\songti\bfseries 算法\theiiealg.}#1.\par\nobreak
  \begingroup\iie@size{10}{11.406}\songti
  \setlength{\parindent}{2em}}%
  {\par\endgroup\addvspace{7.8bp}}
\newenvironment{iieprocedure}[1]{%
  \par\addvspace{7.8bp}%
  \noindent{\songti\bfseries #1}\par\nobreak
  \begingroup\iie@size{10}{11.406}\songti
  \setlength{\parindent}{2em}}%
  {\par\endgroup\addvspace{7.8bp}}

% ---------- Acknowledgements ----------
\newenvironment{iieacknowledgements}
  {\par\addvspace{7.8bp}\begingroup\setlength{\parindent}{0pt}%
   \iie@size{10.5}{13.773}%
   \noindent{\songti\bfseries 致\quad 谢}\quad\kaishu\ignorespaces}%
  {\par\endgroup\addvspace{0bp}}

% ---------- References (GB/T style used by the Word template) ----------
\newcommand{\iieReferencesHeading}{%
  \par\addvspace{7.8bp}%
  \noindent{\heiti\iie@size{12}{13.688}参考文献}\par\nobreak
  \addvspace{7.8bp}%
}
\newenvironment{iieReferences}
  {\iieReferencesHeading\begingroup\iie@size{8}{13bp}}%
  {\par\endgroup}
\newcommand{\iieRef}[2]{%
  \needspace{2.5\baselineskip}%
  \par\noindent\hangindent=19.85bp\hangafter=1
  \makebox[14.2bp][r]{[#1]}\hspace{5.65bp}#2\par
  \vspace{7.8bp}}
\newcommand{\iieRefTranslation}[1]{%
  \par\noindent{\iie@size{8}{10.492}#1}\par\vspace{7.8bp}}

% ---------- Author biographies (single-column back matter) ----------
\newenvironment{iieBiographies}
  {\par\addvspace{12bp}\begingroup\centering\setlength{\parindent}{0pt}}%
  {\par\endgroup}
\newcommand{\iieBio}[3]{%
  \begin{minipage}[t]{0.477\textwidth}\vspace{0pt}%
    \begin{minipage}[t]{64.9bp}\vspace{0pt}%
      \includegraphics[width=64.9bp,height=90.1bp]{#1}%
    \end{minipage}\hspace{4bp}%
    \begin{minipage}[t]{\dimexpr\linewidth-68.9bp\relax}\vspace{0pt}%
      {\sloppy\iie@size{7.5}{8.555}\textbf{#2}\quad #3\par}%
    \end{minipage}%
  \end{minipage}}

% ---------- Circled footnote mark ----------
\renewcommand{\thefootnote}{\protect\ding{\numexpr171+\value{footnote}\relax}}

\makeatother
\endinput
