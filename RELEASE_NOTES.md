# 发布说明

本文件只描述当前发布；历史版本保留在各自的标签里（例如 `git show v0.7.1:RELEASE_NOTES.md`）。
基于本模板创建的论文维护自己的发布说明，不复制此历史。

## v0.14.0 — 2026-12-11

同步上游 `coding-agent-project-template` `v0.1.47 -> v0.1.49`（#281），并集中吸收七条下游论文仓库反馈（#267、#268、#276、#277、#278、#279、#280；#282、#283）：支持内部里程碑与外部投稿双档发布门禁、受控登记锁定检查器的已审阅误报、流式输出在线元数据审计进度并独立分层反爬瞬态响应，同时补齐开销图绝对量纲保真、多基座无空值主表、叙事五处接缝巡检、论文目录树卫生与宽表右溢出检测以及双仓冲刺协作规程。

- **分级发布门禁与引文/在线元数据审计增强（#267、#268、#280，PR #282）。**
  - **内部里程碑发布档位（#280）**：`release-check.sh` 与 `Makefile` 支持 `RELEASE_PROFILE=submission|milestone`（及 `--profile` 参数），默认 `submission` 完全保持既有六道外部投稿门禁不变；`RELEASE_PROFILE=milestone` 面向正式投稿前在 `main` 分支创建的内部阶段里程碑标签，依次执行 `blind` / `submission` 构建与日志检查、`identity`、`leftovers`、`pages` 及 `check_reference_integrity.py --profile draft`，通过后输出 `OK make release-check (profile: milestone)` 并提示外部投稿前须运行默认 `submission` 档。`paper-publication` 与 `release-review` 同步明确两类标签契约。
  - **未引用 BibTeX 条目汇总报告（#267）**：当 `paper/` 存在 TeX 源文件时，`check_reference_integrity.py` 将从未被引用的条目与被引用条目分离汇总——未核实/待审的未引用条目在 `release` 下合并为单条移除/引用提示错误（`draft` 下为单条汇总警告），不再逐条要求核实身份；已完全核实仓库保持退出码不变。
  - **受控登记检查器已审阅误报（#268）**：`ledger.json` 的已核实条目支持可选字段 `verification.reviewed_mismatch: {status, fields, rationale, bibtex_fingerprint}`（`hallucinated` 类强制要求 `human-confirmed`，字段分歧允许 `agent-resolved` 或 `human-confirmed`）。仅当当前 BibTeX 指纹、检查器 `status` 与 `mismatched_fields` 完全匹配时在 `check_reference_metadata.py` 中降级为 `WARN` 并在 `--record` 时保留指纹；一旦条目或检查器结论变化即自动恢复失败。
  - **流式进度输出与反爬瞬态响应独立分层（#267、#280）**：`bounded_run.py` 与 `check_reference_metadata.py` 在运行期间以 `flush=True` 流式输出总条目数与增量 `K/N` 进度并向子进程组转发 `SIGTERM`/`SIGINT`；即使同轮存在其他条目的真实元数据错误，受 DBLP `HTTP 202` 反爬挑战或限流影响的条目仍独立归入 `provider_transient` 告警，不与真实字段错误混杂。
- **开销图量纲保真、多基座主表减法、叙事接缝、论文树卫生与宽表右溢出检测（#276–#279，PR #283）。**
  - **开销对比图绝对量纲与多基座写作规范（#279）**：`paper-figures` 要求跨系统资源消耗堆叠条形图在总量差距构成实验事实时主轴采用绝对量纲，禁止 `0–100%` 份额归一化掩盖规模差距；`paper-writing` 明确多基座按模型家族对称分组、底层 CLI 载体不拼入系统变体名、单基座探针移出多基座主表保持零 `--` 空值列，且正文/图注/散文附录禁写括号形式的 Git commit short-SHA。
  - **叙事五处接缝、设置↔结果对称与 `Limitations -> Conclusion` 两步软着陆（#278）**：`paper-writing` 与 `paper-review` 新增短句化后的五处接缝过渡路标检查、`Experimental Setup` 与结果子节的双向呼应，以及 `Limitations -> Conclusion` 克制过渡（禁用 `only reflect` 等绝对化防卫措辞，末句主语锁回论文核心系统/方法）。
  - **论文树卫生、宽表右溢出测量与跨构建栏顶胶水排障（#277、#279）**：`post-build-visual-inspection.md` 补充多构建 `\section` 栏顶胶水吞没排障法、同页 `figure*[t]` + `table[b]` 锚点放置与 `tabularx` 宽表 `\multicolumn` 汇总行防溢出规则；`page_measure.py` 新增 `overflows` 子命令；`check_paper_build.py` 新增非阻塞 `hygiene` 检查（对 `paper/` 下未引用数据/脚本文件及右边距溢出给出 `WARN`），并顺带修复模板自带 `paper/appendix/a-example.tex` 的 `43.2pt` 行尾溢出。`manuscript-consistency-review` 第 7 步新增正文与附录小节结构对齐核验。
  - **双仓冲刺里程碑镜像、增量快照防呆与回填前 Claim 校准（#276）**：在 `results-through-interface-macros.md`、`undecided-content-visible-placeholder.md`、`paper-writing` 及 `issue-workflow` / `asset-lifecycle` 的本地适配节补充双仓 `before-<date>` / `after-<date>` 镜像标签收敛、外部子单关闭时同步清理 `\PaperTODO` 旧单号、增量快照显式轮次/`null` 过滤诊断与完结批次回填前 Claim 四项校准清单（通用继承部分已同步反馈至上游 `coding-agent-project-template#229`）。
- **同步上游 `coding-agent-project-template` `v0.1.47 -> v0.1.49`（PR #281）。** 吸收分支保护 `required_status_checks` 漂移诊断、仓库根 `.venv` 自动探测（论文侧 `paper-check.sh`、`release-check.sh` 与 `Makefile` 已同步支持）、文件系统 Inode 与小文件总数巡检、多会话合并语义耦合检查及宏观研究蓝图 Discussion 规范，全部继承脚本与上游 `v0.1.49` 逐字节一致。

### Adoption states

以下状态通过 `make check`；`make release-check` 对尚未填写的论文在表中步骤失败，原因见 v0.4.2。模板中的占位内容不是投稿论文。

| State | `make release-check` fails on |
| --- | --- |
| fresh paper | `identity`, `leftovers`, `pages` |
| existing bibliography, no ledger | `identity`, `leftovers`, `pages`, `references` |
| existing bibliography, migrated ledger | `identity`, `leftovers`, `pages`, `references` |
| venue kit | `identity`, `leftovers`, `pages` |

### Upgrading a paper from v0.13.1

**Command only.** 按目标版本命令规程运行 `v0.14.0` 的 `upgrade-template.sh v0.14.0`（或从 `v0.13.x` 直接运行 `bash .agents/scripts/shared/upgrade-template.sh v0.14.0`），随后运行 `make check`。`Makefile` 与 `README.md` 为 `upgrade: review`（保留论文自有文件并打印本版 `RELEASE_PROFILE` / `.venv` 参考差异；无需修改本地 `Makefile` 即可直接使用 `RELEASE_PROFILE=milestone make release-check`）；已自定义 `issue-workflow` 或 `asset-lifecycle` 尾部 `## In this repository` 节的仓库可按需参考升级输出合入双仓协作说明。

## Starting from this template

1. 用 GitHub 的 **Use this template** 创建论文仓库，公开之前建议选 **Private**；需要可复现的起点时，克隆一个发布标签。
2. 运行 `bash .agents/scripts/shared/init-branches.sh`：创建并推送 `dev`，把它设为默认分支。工作分支从 `dev` 开始，发布时合并到 `main`。
3. 每个 worktree 先运行 `bash .agents/scripts/shared/setup-worktree.sh`。
4. 把采用工作交给 agent（`template-adoption`）：删除 registry 标记 `scope: template` 的文件并记为 `omitted`，把 `template` 块改成论文仓库，把本文档换成论文自己的发布说明，重写 README。
5. 让 agent 填写留给论文的槽位：`page-budget-on-blind-build.md` 的 `PAGE_MARGIN`，`post-build-visual-inspection.md` 的 `MIN_FIGURE_TEXT`、`LAST_LINE_FILL` 与 `MAX_WORD_SPACE`，`experiments-argue-for-claims.md` 的 `CLAIM_NAMING`，`writing-exemplar-archive.md` 的 `EXEMPLAR_STORE`。
6. 把论文简报交给 agent（`paper-foundation`）：`brief.md` 中未决定的内容保持 `unresolved`。

模板升级：`bash .agents/scripts/shared/upgrade-template.sh --check <tag>` 输出计划，去掉 `--check` 应用；
标记 **Command only.** 且没有冲突的版本不需要其他操作。
