# 发布说明

本文件只描述当前发布；历史版本保留在各自的标签里（例如 `git show v0.14.1:RELEASE_NOTES.md`）。
基于本模板创建的论文维护自己的发布说明，不复制此历史。

## v0.14.2 — 2026-12-11

同步上游 `coding-agent-project-template` `v0.1.50 -> v0.1.52`，收敛跨仓协作技能的本地适配段，并对齐单版本发布说明防呆单测与注册表更新日期元数据：

- **同步上游 `coding-agent-project-template` `v0.1.50 -> v0.1.52`**：
  - 吸收上游 `v0.1.51`（闭环上游反馈 [`coding-agent-project-template#229`](https://github.com/a-green-hand-jack/coding-agent-project-template/issues/229)）：`issue-workflow` 在 `Phased work` 下新增 `Optional cross-repository milestone convergence`（规范配套仓库间 `before-<date>` / `after-<date>` 镜像标签、主线单与延后总单双向互链及悬空引用同步清理），`asset-lifecycle` 新增第 7 条准则与 `Consuming external or cross-repository incremental snapshots` 专节（显式锁定目标批次/轮次、按终态过滤隔离 `null` 在跑记录、结构漂移与异常多记录可读诊断）；
  - 收敛本仓库 `issue-workflow` 与 `asset-lifecycle` 的 `## In this repository` 本地适配段，移除已被上游共享正文吸收的通用描述，仅保留论文特有的 `paper/` 内 `\PaperTODO{...}` 与 `.agents/notes/` 引用同步清理及回填 `paper/` 前的主张校准要求；
  - 吸收上游 `v0.1.52`：同步上游共享条目的 `updated` 注册表元数据更新，全部 13 个继承脚本与上游 `v0.1.52` 经 `cmp` 逐字节核对一致。
- **单版本发布说明防呆与注册表元数据对齐**：
  - 在 `.agents/tests/project/test_template_adoption_states.py` 的 `ReleaseNotesTests` 新增 `test_release_notes_retains_only_current_release_section` 回归单测，自动校验 HEAD 的 `RELEASE_NOTES.md` 仅包含当前 `template.version` 版本小节（或准备期的 `Unreleased`）与 `## Starting from this template`；
  - 按非纯目录迁移的真实 Git 内容提交日期对齐本仓库论文自有注册表条目的 `updated` 字段。

### Adoption states

以下状态通过 `make check`；`make release-check` 对尚未填写的论文在表中步骤失败，原因见 v0.4.2。模板中的占位内容不是投稿论文。

| State | `make release-check` fails on |
| --- | --- |
| fresh paper | `identity`, `leftovers`, `pages` |
| existing bibliography, no ledger | `identity`, `leftovers`, `pages`, `references` |
| existing bibliography, migrated ledger | `identity`, `leftovers`, `pages`, `references` |
| venue kit | `identity`, `leftovers`, `pages` |

### Upgrading a paper from v0.14.1

**Command only.** 按目标版本命令规程运行 `v0.14.2` 的 `upgrade-template.sh v0.14.2`（或从 `v0.13.x` / `v0.14.x` 直接运行 `bash .agents/scripts/shared/upgrade-template.sh v0.14.2`），随后运行 `make check`。

## Starting from this template

1. 用 GitHub 的 **Use this template** 创建论文仓库，公开之前建议选 **Private**；需要可复现的起点时，克隆一个发布标签。
2. 运行 `bash .agents/scripts/shared/init-branches.sh`：创建并推送 `dev`，把它设为默认分支。工作分支从 `dev` 开始，发布时合并到 `main`。
3. 每个 worktree 先运行 `bash .agents/scripts/shared/setup-worktree.sh`。
4. 把采用工作交给 agent（`template-adoption`）：删除 registry 标记 `scope: template` 的文件并记为 `omitted`，把 `template` 块改成论文仓库，把本文档换成论文自己的发布说明，重写 README。
5. 让 agent 填写留给论文的槽位：`page-budget-on-blind-build.md` 的 `PAGE_MARGIN`，`post-build-visual-inspection.md` 的 `MIN_FIGURE_TEXT`、`LAST_LINE_FILL` 与 `MAX_WORD_SPACE`，`experiments-argue-for-claims.md` 的 `CLAIM_NAMING`，`writing-exemplar-archive.md` 的 `EXEMPLAR_STORE`。
6. 把论文简报交给 agent（`paper-foundation`）：`brief.md` 中未决定的内容保持 `unresolved`。

模板升级：`bash .agents/scripts/shared/upgrade-template.sh --check <tag>` 输出计划，去掉 `--check` 应用；
标记 **Command only.** 且没有冲突的版本不需要其他操作。
