# 发布说明

本文件只描述当前发布；历史版本保留在各自的标签里（例如 `git show v0.7.1:RELEASE_NOTES.md`）。
基于本模板创建的论文维护自己的发布说明，不复制此历史。

## v0.14.1 — 2026-12-11

同步上游 `coding-agent-project-template` `v0.1.49 -> v0.1.50`，并完成模板仓库自身的卫生清理与陈旧引用收尾：

- **同步上游 `coding-agent-project-template` `v0.1.49 -> v0.1.50`**：
  - `diagnose-environment.sh` 新增非阻断的磁盘字节与 Inode 高水位告警（默认 `>=90%` 输出 `warn` 提示，保持诊断退出码契约不变）；`inspect-state.sh` 扩展外置状态指针挂载点空间报告与容器宿主机源路径缺失标注；`product-state-root.md` 与 `asset-lifecycle` 补充重型子目录外置指针与迁移窗口双目录读取约定；
  - `issue-workflow` 补充共享 `dev` 检出下多会话同文件交错改动的零磁盘扰动索引暂存（`git hash-object` + `git update-index --cacheinfo`）与纯暂存快照独立校验规程；
  - `provider-cost-routing` 与 `llm-credentials` 补充跨渠道配额重置账本与维护者禁用凭据硬阻断约定；面向公开网页看板的可选技能 `public-showcase-audit` 在本论文模板中按与 `long-running-supervision` 一致的约定登记为 `status: rejected`（`optional: true`），全部继承脚本与上游 `v0.1.50` 经 `cmp` 逐字节核对一致。
- **模板自身卫生修复**：
  - 修复 `test_template_maintenance.py` 中含 LaTeX 反斜杠的 docstring 在 Python 3.12+ 下的 `SyntaxWarning`；
  - 清理扫描盲区（`.github/workflows/reference-validation.yml` 注释、`paper-run-boundary.md`、`content-registry.yaml` 的 `issue-workflow` 适配摘要）中残留的已退役 `PAPER.md` / `DEV.md` 指向，并将 `ci-tex-install-bounded.md` 与 `v0.13.0` 合并后的单 `check` 缓存作业结构对齐。

### Adoption states

以下状态通过 `make check`；`make release-check` 对尚未填写的论文在表中步骤失败，原因见 v0.4.2。模板中的占位内容不是投稿论文。

| State | `make release-check` fails on |
| --- | --- |
| fresh paper | `identity`, `leftovers`, `pages` |
| existing bibliography, no ledger | `identity`, `leftovers`, `pages`, `references` |
| existing bibliography, migrated ledger | `identity`, `leftovers`, `pages`, `references` |
| venue kit | `identity`, `leftovers`, `pages` |

### Upgrading a paper from v0.14.0

**Command only.** 按目标版本命令规程运行 `v0.14.1` 的 `upgrade-template.sh v0.14.1`（或从 `v0.13.x` / `v0.14.0` 直接运行 `bash .agents/scripts/shared/upgrade-template.sh v0.14.1`），随后运行 `make check`。

## Starting from this template

1. 用 GitHub 的 **Use this template** 创建论文仓库，公开之前建议选 **Private**；需要可复现的起点时，克隆一个发布标签。
2. 运行 `bash .agents/scripts/shared/init-branches.sh`：创建并推送 `dev`，把它设为默认分支。工作分支从 `dev` 开始，发布时合并到 `main`。
3. 每个 worktree 先运行 `bash .agents/scripts/shared/setup-worktree.sh`。
4. 把采用工作交给 agent（`template-adoption`）：删除 registry 标记 `scope: template` 的文件并记为 `omitted`，把 `template` 块改成论文仓库，把本文档换成论文自己的发布说明，重写 README。
5. 让 agent 填写留给论文的槽位：`page-budget-on-blind-build.md` 的 `PAGE_MARGIN`，`post-build-visual-inspection.md` 的 `MIN_FIGURE_TEXT`、`LAST_LINE_FILL` 与 `MAX_WORD_SPACE`，`experiments-argue-for-claims.md` 的 `CLAIM_NAMING`，`writing-exemplar-archive.md` 的 `EXEMPLAR_STORE`。
6. 把论文简报交给 agent（`paper-foundation`）：`brief.md` 中未决定的内容保持 `unresolved`。

模板升级：`bash .agents/scripts/shared/upgrade-template.sh --check <tag>` 输出计划，去掉 `--check` 应用；
标记 **Command only.** 且没有冲突的版本不需要其他操作。
