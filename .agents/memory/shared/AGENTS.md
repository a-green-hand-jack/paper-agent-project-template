# Shared memory rules and index

This directory contains durable decisions that are neutral enough to reuse
across projects. Every record is a separate Markdown file with the fields in
[`../entry-template.md`](../entry-template.md), registry-owned lifecycle and scope. A record that names parameters for the destination is
registered `shared_with_adaptation`; the destination writes their values in a
trailing `## In this repository` section (see `template-adoption` step 5), and
the record's own text never contains that heading line.

<!-- registry-index:start -->
- [collaborator-content-byte-for-byte.md](collaborator-content-byte-for-byte.md) — Manuscript content a collaborator wrote stays byte for byte; a needed change is proposed and attributed, never applied silently.
- [credential-route-before-weaker-option.md](credential-route-before-weaker-option.md) — Check the device's existing credential route, and test the endpoint, before falling back to a weaker public route.
- [host-files-owned-by-running-user.md](host-files-owned-by-running-user.md) — Keep host artifacts owned by the running user and stop at foreign ownership.
- [issue-close-out.md](issue-close-out.md) — Complete or transfer outstanding duties before migrating and retiring an Issue worktree.
- [issue-dispatch-by-difficulty.md](issue-dispatch-by-difficulty.md) — Confirm each dispatch selection and record provider, model, effort and reason.
- [issue-in-herdr-worktree.md](issue-in-herdr-worktree.md) — Choose direct development or a confirmed Herdr dispatch and keep issue ownership clear.
- [llm-credentials.md](llm-credentials.md) — Keep stable shared credentials and project-owned refreshing logins behind local paths.
- [look-at-the-artifact-before-concluding.md](look-at-the-artifact-before-concluding.md) — Inspect referenced artifacts before concluding from automated metrics.
- [optional-cli-environments.md](optional-cli-environments.md) — Optional CLIs run from the project environment under .project/tools, with no user-level fallback.
- [paper-build/one-source-three-builds.md](paper-build/one-source-three-builds.md) — main, submission and blind from one source in a fixed order, each removing a layer.
- [paper-build/page-budget-on-blind-build.md](paper-build/page-budget-on-blind-build.md) — Set PAGE_BUDGET in the Makefile and fill PAGE_MARGIN in the trailing section; measured on the blind build.
- [paper-build/post-build-visual-inspection.md](paper-build/post-build-visual-inspection.md) — Fill MIN_FIGURE_TEXT, LAST_LINE_FILL and MAX_WORD_SPACE; look at and measure the rendered pages before calling a build done.
- [paper-build/tex-engine-from-texbin.md](paper-build/tex-engine-from-texbin.md) — TeX binaries from an overridable TEXBIN; build leftovers stay out of tracked trees.
- [paper-figures/figure-deck-and-export.md](paper-figures/figure-deck-and-export.md) — Draw conceptual figures as one slide deck in the notes tree, export with a project script, judge at print size.
- [paper-foundation/appendix-as-its-own-tree.md](paper-foundation/appendix-as-its-own-tree.md) — One appendix per file under paper/appendix/, input after \appendix; sections/ holds main text only.
- [paper-foundation/results-through-interface-macros.md](paper-foundation/results-through-interface-macros.md) — Reported numbers only through interface macros with a manifest source; planned results are never observations.
- [paper-publication/official-venue-kit-unmodified.md](paper-publication/official-venue-kit-unmodified.md) — Official kit for the exact venue and year, unmodified with its helper packages; a migration changes typesetting only.
- [paper-publication/overleaf-paper-tree-only.md](paper-publication/overleaf-paper-tree-only.md) — Overleaf receives HEAD:paper as a fast-forward checked by tree; never the root, never force.
- [paper-publication/overleaf-tree-is-authoritative.md](paper-publication/overleaf-tree-is-authoritative.md) — Take Overleaf edits in by tree, byte for byte, never by replaying intermediate commits; never pipe a build into an early-closing command.
- [paper-publication/sync-overleaf-before-editing.md](paper-publication/sync-overleaf-before-editing.md) — Take in Overleaf edits before writing and deliver to both sides together.
- [paper-references/reference-integrity.md](paper-references/reference-integrity.md) — Identity and claim support are separate, occurrence-level obligations.
- [paper-writing/claims-set-expected-results.md](paper-writing/claims-set-expected-results.md) — Each claim fixes its experiment and its expected result before the runs; a planned result is never written as an observation.
- [paper-writing/experiments-argue-for-claims.md](paper-writing/experiments-argue-for-claims.md) — Fill CLAIM_NAMING; organise the evaluation by claim, one exhibit and one conclusion per subsection.
- [paper-writing/non-hedged-claims.md](paper-writing/non-hedged-claims.md) — State the claim at the strength the evidence supports and report a reduced setting once, in the setup, not as hedging.
- [paper-writing/notation-cost.md](paper-writing/notation-cost.md) — Introduce a symbol only where prose cannot be precise; the full formalism belongs in the appendix.
- [paper-writing/undecided-content-visible-placeholder.md](paper-writing/undecided-content-visible-placeholder.md) — Keep undecided/in-progress work in visible PaperTODO, notes and Issues; unmarked prose and Limitations carry only verified facts and inherent boundaries.
- [paper-writing/writing-exemplar-archive.md](paper-writing/writing-exemplar-archive.md) — Fill EXEMPLAR_STORE; exemplars are writing models, and a card in knowledge/ is what the paper uses.
- [product-state-root.md](product-state-root.md) — Resolve worktree-local product state from the project marker.
- [project-positioning-before-layout.md](project-positioning-before-layout.md) — Establish users, deliverables and domain concepts before choosing paths.
- [provider-cost-routing.md](provider-cost-routing.md) — Use the cheapest capable provider/model and record why each real run is needed.
- [resolve-real-paths-before-moving.md](resolve-real-paths-before-moving.md) — Prove source and destination differ before moving or replacing assets.
- [screen-with-scriptable-fakes.md](screen-with-scriptable-fakes.md) — Screen boundary failures with data-driven fakes before applicable real acceptance.
- [skill-frontmatter-validity.md](skill-frontmatter-validity.md) — Every SKILL.md front matter parses; make check re-parses them.
- [speed-and-parallelism-by-measurement.md](speed-and-parallelism-by-measurement.md) — Measure concurrency, remove repeated work and retain every required check.
- [third-party-llm-compat-patches.md](third-party-llm-compat-patches.md) — Fill PATCH_DIR for the project's patches or wrappers of third-party LLM tools; they run on every run and state that metrics, prompts and reasoning effort are unchanged.
<!-- registry-index:end -->
