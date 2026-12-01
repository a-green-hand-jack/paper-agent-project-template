# 发布说明

本文件只描述当前发布；历史版本保留在各自的标签里（例如 `git show v0.7.1:RELEASE_NOTES.md`）。
基于本模板创建的论文维护自己的发布说明，不复制此历史。

## v0.13.0 — 2026-12-02

吸收下游 `ResearchWorld_paper` 的三条反馈（#269、#270、#271）：补齐多面板数据图等盒共线与图例自包含规范、扩展渲染页版面测量脚本与多构建栏底检查、补充实验章节写作与正文—附录一一对应审查规则。

- **多面板数据图几何与视觉检查（#269）。** `paper-figures` 与 `scientific-figure-workflow` 增加多面板数据图规范：同行/同列兄弟子图等盒且标题与坐标轴基线共线（禁止单侧混用 `xaxis.tick_top()` 顶升标题）、窄高判定矩阵转置（长任务名放横轴、短准则放纵轴、行汇总放右侧 `twinx`）、内部面板类别轴用标准简写并在图注写明全称、三层字号梯度与通用角色名词小写、图内图例与图注自包含。`post-build-visual-inspection` 第 2 条补充整页检查多面板等盒、共线与零碰撞。
- **渲染页版面测量扩展与多构建检查（#270）。** `.agents/scripts/shared/paper-build/page_measure.py`：
  - `last-lines` 默认同时检查双栏正文与通栏跨越块（`span`，如 `figure*`/`table*` 图注）；新增 `--blocks` 选项检查缩进列表项末行（低于阈值或单字成行）及小字号（5.5–7.75 pt）多行表格单元格的单字/连字符碎片/`< 0.30` 末行，并豁免原样复现的源码/提示词框；
  - `column-gaps` 新增 `--pair-limit` 选项报告正文非末页左右栏底高度差超限的页码；
  - `post-build-visual-inspection` 与 `paper-writing` 补充窄多行表格列统一使用 `>{\raggedright\arraybackslash}p{...}`（或 `X`）、禁止列表项与多行表元单字末行，以及 `column-gaps` 需同时在 `blind.pdf` 与 `main.pdf`（或 `submission.pdf`）上运行。
- **实验章节写作与正文—附录一一对应核验（#271）。** `paper-writing` 补充四条实验与交叉引用规范（自定义评测器/优化器方法学文献锚定、主文硬件与价格中立开销口径且美元折算入附录、主文图表编号严格单调且仅按章节号引用附录、紧凑汇总符号首次拼写全称与交叉验证主文通用化表述）；`paper-review` / `manuscript-consistency-review` 增加正文修订后的正文—附录一一对应核验项。
- **CI TeX Live 缓存与单次安装优化。** `.github/workflows/paper-check.yml` 通过 `actions/cache@v4` 缓存 `~/.cache/apt-archives` 的 TeX Live `.deb` 包，并将 `paper-only` 自包含构建检查并入 `check` job，避免双份重复下载安装。

### Adoption states

以下状态通过 `make check`；`make release-check` 对尚未填写的论文在表中步骤失败，原因见 v0.4.2。模板中的占位内容不是投稿论文。

| State | `make release-check` fails on |
| --- | --- |
| fresh paper | `identity`, `leftovers`, `pages` |
| existing bibliography, no ledger | `identity`, `leftovers`, `pages`, `references` |
| existing bibliography, migrated ledger | `identity`, `leftovers`, `pages`, `references` |
| venue kit | `identity`, `leftovers`, `pages` |

### Upgrading a paper from v0.12.0

**Command only.** 运行 `bash .agents/scripts/shared/upgrade-template.sh v0.13.0` 即可同步全部共享技能、记录与 `page_measure.py` 扩展（新增 `--blocks` 与 `--pair-limit` 向后兼容）；随后运行 `make check`。

## Starting from this template

1. 用 GitHub 的 **Use this template** 创建论文仓库，公开之前建议选 **Private**；需要可复现的起点时，克隆一个发布标签。
2. 运行 `bash .agents/scripts/shared/init-branches.sh`：创建并推送 `dev`，把它设为默认分支。工作分支从 `dev` 开始，发布时合并到 `main`。
3. 每个 worktree 先运行 `bash .agents/scripts/shared/setup-worktree.sh`。
4. 把采用工作交给 agent（`template-adoption`）：删除 registry 标记 `scope: template` 的文件并记为 `omitted`，把 `template` 块改成论文仓库，把本文档换成论文自己的发布说明，重写 README。
5. 让 agent 填写留给论文的槽位：`page-budget-on-blind-build.md` 的 `PAGE_MARGIN`，`post-build-visual-inspection.md` 的 `MIN_FIGURE_TEXT`、`LAST_LINE_FILL` 与 `MAX_WORD_SPACE`，`experiments-argue-for-claims.md` 的 `CLAIM_NAMING`，`writing-exemplar-archive.md` 的 `EXEMPLAR_STORE`。
6. 把论文简报交给 agent（`paper-foundation`）：`brief.md` 中未决定的内容保持 `unresolved`。

模板升级：`bash .agents/scripts/shared/upgrade-template.sh --check <tag>` 输出计划，去掉 `--check` 应用；
标记 **Command only.** 且没有冲突的版本不需要其他操作。
