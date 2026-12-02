---
name: paper-writing
description: Draft, revise or proofread scientific prose while preserving claims, evidence and the author's decisions.
---

# Paper writing

Identify whether the task concerns argument and section structure, narrative and style, sentence-level language, or final proofreading. Read the paper's brief record under `.agents/memory/project/paper-foundation/`, the active section and only the evidence and interfaces the task needs. Preserve the strength and meaning of claims; report uncertain scientific changes rather than silently making them. Draft structure before polishing language. Use exemplars to study expression, never as automatic claim support or bibliography entries.

- [Finding and recording exemplars](sources/writing-reference-finder/reference.md)
  ([`writing-exemplar-archive`](../../../memory/shared/paper-writing/writing-exemplar-archive.md))
- [Running one review round](sources/revision-rounds/reference.md): a marked place
  is a sample of a habit, so count it, plan before and after, wait for approval,
  then edit, measure and report the counts

When the task is the argument rather than the prose, read the matching record
under [`.agents/memory/shared/paper-writing/`](../../../memory/shared/paper-writing/):
claims fix their experiment and expected result, claims are stated without
hedging, the evaluation is organised by claim (whether each subsection names
its claim is the project's `CLAIM_NAMING`), notation is a cost, and an
undecided item is a visible `\PaperTODO{...}` whose detail sits in a note and an
Issue—never unmarked progress/pending prose or a resolvable TODO parked in
`Limitations` ([`undecided-content-visible-placeholder`](../../../memory/shared/paper-writing/undecided-content-visible-placeholder.md)).
Collaborator text stays byte for
byte ([`collaborator-content-byte-for-byte`](../../../memory/shared/collaborator-content-byte-for-byte.md)).

## Evaluation, cross-reference and table conventions

- **Methodological literature anchoring.** When a paper introduces a custom
  evaluator (judge or verifier) or a trajectory/prompt/skill optimization
  pipeline, anchor its design choices in prior methodological literature
  (rubric-anchored scoring, sandboxed verification, order-swapping for position
  bias, reflective trajectory evolution, skill induction) rather than presenting
  engineering steps without precedent.
- **Hardware- and pricing-neutral cost metrics.** Report model- and
  hardware-neutral cost units in main-text tables and figures (such as millions
  of tokens, request counts, or effective compute/model time). Keep vendor
  currency conversions (USD) as reference columns in the appendix.
- **Monotonic float numbering and section-level appendix citations.** Place
  comparison tables in the section where they are first discussed so main-text
  figure and table numbers increase strictly monotonically. Do not cite
  appendix float numbers directly from the main text; cite the appendix section
  (`\Cref{app:...}`) and let that appendix introduce its own figures and tables.
- **Self-explanatory summary notation and generic CV terminology.** Spell out
  compact comparison notation on first use in the main text (for example,
  `wins–ties–losses (W–T–L)`) and explain how discrete score margins quantify
  effect magnitude. Describe cross-validation in standard methodological terms
  (such as stratified two-fold cross-validation) in the main text and move
  internal split labels (such as Fold 1 / Fold 2 per-task tables) to the
  appendix.
- **Narrow multi-line tables and list tails.** Set narrow multi-line table text
  columns with `>{\raggedright\arraybackslash}p{...}` (or ragged-right `X`) so
  justification does not produce hyphenated half-word tails, and avoid
  single-word last lines in list items and multi-line table cells
  ([`post-build-visual-inspection`](../../../memory/shared/paper-build/post-build-visual-inspection.md)).
- **Marked placeholders vs. unmarked finished prose.** Keep all work-in-progress
  and pending-verification tracking inside explicit `\PaperTODO{...}` or
  `\AuthorComment` macros (plus `.agents/` notes and Issues), never in unmarked
  body text, captions, tables, appendices or `Limitations`. State partial
  sample sizes or observed run behaviors objectively as verified facts (for
  example, `Across six evaluated tasks...`), without progress wording (`so far`,
  `will be added`, `pending multi-seed verification`), and keep resolvable
  experiments or root-cause checks out of `Limitations`
  ([`undecided-content-visible-placeholder`](../../../memory/shared/paper-writing/undecided-content-visible-placeholder.md)).

For changed paper source, run the project's build checks and inspect affected pages when layout can change.
