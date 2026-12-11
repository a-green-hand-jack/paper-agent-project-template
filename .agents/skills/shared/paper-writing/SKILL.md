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
- **Narrow multi-line tables, wide-table summaries and list tails.** Set narrow
  multi-line table text columns with `>{\raggedright\arraybackslash}p{...}` (or
  ragged-right `X`) so justification does not produce hyphenated half-word
  tails, avoid single-word last lines in list items and multi-line table cells,
  and never wrap long summary text in an unbreakable `\multicolumn{k}{@{}l@{}}{...}`
  row inside `tabularx` or wide tables where it silently overflows the right
  margin ([`post-build-visual-inspection`](../../../memory/shared/paper-build/post-build-visual-inspection.md)).
  Keep `table`, `table*` and `longtable` float wrappers, captions and labels
  inline in the section or appendix `.tex` that discusses them, reserving
  separate included fragments (`paper/tables/` or an optional
  `paper/<generated>/` directory) for script-generated data rows, and never
  place unreferenced development manifests or split `.csv` files under `paper/`
  (store them under `.agents/`).
- **Multi-backbone table symmetry, harness separation and attribution prose.**
  When evaluating the same method across multiple backbone models, group rows or
  columns symmetrically by backbone family and state each backbone's matched CLI
  or execution harness once in `Experimental Setup` rather than embedding the
  harness name in the system variant name. Keep multi-backbone main tables free
  of whole-block `--` empty columns by describing single-backbone motivational
  diagnostic probes in Setup prose or moving them to a dedicated single-backbone
  or appendix table. Report headline summary numbers once in the main text and
  dedicate body prose to cross-backbone mechanisms and accurate methodological
  attribution of trade-offs rather than reciting per-criterion tuple strings.
- **External software citations without Git commit SHAs.** Cite external code
  repositories, open-source components and evaluation suites through formal
  `paper/refs.bib` entries; never drop parenthetical commit short-SHAs
  (`(abc1234)`) into body prose, captions or narrative appendices (verbatim
  reproduced external source or task appendices excepted). Record exact commit
  hashes in `.agents/memory/project/paper-foundation/experiments.md` and
  `results-ledger.md`.
- **Pre-backfill claim calibration and incremental snapshot guardrails.** Before
  writing a newly completed experiment batch into `paper/macros.tex` and prose,
  do not substitute numbers mechanically into old phrasing: verify that central
  claims still hold across the full dataset, state unequal arm sample sizes
  explicitly (such as primary arm $n=10$ vs. auxiliary arm $n=2$), present
  recurring cross-task negative or neutral mechanisms faithfully, and check that
  any newly introduced derived metric is free of incomplete pairing-graph or
  condition confounding. Scripts reading external incremental result snapshots
  must filter explicitly by target round and completed status, isolating
  in-flight `null` entries with readable diagnostics
  ([`results-through-interface-macros`](../../../memory/shared/paper-foundation/results-through-interface-macros.md)).
- **Marked placeholders vs. unmarked finished prose.** Keep all work-in-progress
  and pending-verification tracking inside explicit `\PaperTODO{...}` or
  `\AuthorComment` macros (plus `.agents/` notes and Issues), never in unmarked
  body text, captions, tables, appendices or `Limitations`. State partial
  sample sizes or observed run behaviors objectively as verified facts (for
  example, `Across six evaluated tasks...`), without progress wording (`so far`,
  `will be added`, `pending multi-seed verification`), and keep resolvable
  experiments or root-cause checks out of `Limitations`
  ([`undecided-content-visible-placeholder`](../../../memory/shared/paper-writing/undecided-content-visible-placeholder.md)).

## Narrative seams, setup–results symmetry and ending

- **Five-seam transition audit after sentence tightening.** After splitting long
  sentences and trimming redundant clauses, check five high-risk narrative seams
  for varied, explicit logical signposts so adjacent sentences and subsections
  do not jump topics like disconnected slides:
  1. *Paradigm contrasts and parallel shifts* in `Introduction` and
     `Related Work` (for example, `Yet ...`, `At the other extreme, ...`,
     `In parallel, ...`);
  2. *Module handoffs* inside `Method` when moving from static abstractions to
     runtime protocols or from evaluation to closed-loop updates (`Once
     <components> are bound, ...`, `Concretely, ...`);
  3. *Experiment subsection relays* (`4.2 -> 4.3 -> 4.4`, opening with a brief
     anchor to the prior subsection's finding or scope boundary rather than
     cold-starting an isolated report);
  4. *Intra-subsection dimension switches* from task quality/accuracy to
     cost/overhead (`In terms of cost, ...`);
  5. *The `Limitations -> Conclusion` soft-landing transition*.
- **Bidirectional `Experimental Setup <-> Results` symmetry.** Every core
  evaluation or improvement protocol compared in later result subsections must
  be introduced upfront in `Experimental Setup`; conversely, micro-ablation
  controls and internal terms analyzed only in the appendix stay in the appendix
  rather than crowding `Experimental Setup`, main tables or main-text results.
- **Two-step restrained `Limitations -> Conclusion` soft landing.** Do not
  hard-cut from bulleted limitations to a final takeaway sentence:
  1. Bridge out of `Limitations` with restrained boundary framing (such as
     `Overall, these limitations largely reflect our current experimental and
     evaluation setup...`), avoiding defensive absolutes (`only reflect`,
     `require no change to...`) that invite reviewer pushback as over-claiming;
  2. Zoom out (`More broadly, ...`) with the final sentence's grammatical
     subject locked onto the paper's core method or system—never an auxiliary
     external optimizer or harness—echoing the positioning verbs of the title
     and abstract.

For changed paper source, run the project's build checks and inspect affected pages when layout can change.
