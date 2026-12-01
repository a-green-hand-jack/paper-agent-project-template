# 发布说明

本文件只描述当前发布；历史版本保留在各自的标签里（例如 `git show v0.7.1:RELEASE_NOTES.md`）。
基于本模板创建的论文维护自己的发布说明，不复制此历史。

## v0.12.0 — 2026-12-02

同步上游 `coding-agent-project-template` `v0.1.39` → `v0.1.47`，更新共享脚本、共享工作流技能与 CI 工作流，保留论文模板自己的表单、README 与写作配置。

- **分支与 worktree 脚本增强（上游 v0.1.40–v0.1.47）。** `init-branches.sh` 与 `diagnose-environment.sh` 支持
  `BRANCH_MODEL_REMOTE` / `BRANCH_MODEL_BRANCH` 自定义目标；`teardown-worktree.sh` 支持可选的
  `.agents/scripts/project/teardown-project.sh` 退场前置钩子；`new-agent-prompt.sh` 支持 `--worktree`；
  `upgrade-template.sh` 与 `setup-worktree.sh` 同步至 v0.1.47。
- **写作草稿工具与技能更新。** 新增共享脚本 `.agents/scripts/shared/writing.py`；同步
  `development-writing`、`engineering-change`、`issue-workflow`、`release-doc-audit`、`template-adoption`、
  `template-feedback`、`template-upgrade` 与 `worktree-lifecycle` 尾节以上的共享正文，以及
  `.github/workflows/template-check.yml`。
- **路径检查与自测同步。** `.agents/scripts/project/check-development-paths.allow` 为可选的
  `teardown-project.sh` 钩子补充豁免；`.agents/tests/shared/test_agent_content.py` 适配参数化后的分支检查文案。
- **有意保留的本地决定。** 沿用本模板现有的 `README.md`、`.github/ISSUE_TEMPLATE/{bug,feature}.yml` 与
  `.github/PULL_REQUEST_TEMPLATE.md`；未启用 Discussions 表单与 `writing:` 块，可选写作模板留待具体项目按需采纳。

### Adoption states

以下状态通过 `make check`；`make release-check` 对尚未填写的论文在表中步骤失败，原因见 v0.4.2。模板中的占位内容不是投稿论文。

| State | `make release-check` fails on |
| --- | --- |
| fresh paper | `identity`, `leftovers`, `pages` |
| existing bibliography, no ledger | `identity`, `leftovers`, `pages`, `references` |
| existing bibliography, migrated ledger | `identity`, `leftovers`, `pages`, `references` |
| venue kit | `identity`, `leftovers`, `pages` |

### Upgrading a paper from v0.11.0

1. 按 `template-upgrade` 规程取得 `v0.12.0` 的完整命令目录并执行升级（或先加 `--check` 预览）：
   `bash .agents/scripts/shared/upgrade-template.sh v0.12.0`。
2. 如 `.agents/scripts/project/check-development-paths.allow` 有本地改动并发生冲突，保留本地条目并补入三行
   `.agents/scripts/project/teardown-project.sh` 豁免（若本项目未创建该可选钩子）。
3. 运行 `bash .agents/scripts/shared/check-development.sh`、`bash .agents/scripts/shared/check-shells.sh`
   与 `make check`。

## Starting from this template

1. 用 GitHub 的 **Use this template** 创建论文仓库，公开之前建议选 **Private**；需要可复现的起点时，克隆一个发布标签。
2. 运行 `bash .agents/scripts/shared/init-branches.sh`：创建并推送 `dev`，把它设为默认分支。工作分支从 `dev` 开始，发布时合并到 `main`。
3. 每个 worktree 先运行 `bash .agents/scripts/shared/setup-worktree.sh`。
4. 把采用工作交给 agent（`template-adoption`）：删除 registry 标记 `scope: template` 的文件并记为 `omitted`，把 `template` 块改成论文仓库，把本文档换成论文自己的发布说明，重写 README。
5. 让 agent 填写留给论文的槽位：`page-budget-on-blind-build.md` 的 `PAGE_MARGIN`，`post-build-visual-inspection.md` 的 `MIN_FIGURE_TEXT`、`LAST_LINE_FILL` 与 `MAX_WORD_SPACE`，`experiments-argue-for-claims.md` 的 `CLAIM_NAMING`，`writing-exemplar-archive.md` 的 `EXEMPLAR_STORE`。
6. 把论文简报交给 agent（`paper-foundation`）：`brief.md` 中未决定的内容保持 `unresolved`。

模板升级：`bash .agents/scripts/shared/upgrade-template.sh --check <tag>` 输出计划，去掉 `--check` 应用；
标记 **Command only.** 且没有冲突的版本不需要其他操作。
