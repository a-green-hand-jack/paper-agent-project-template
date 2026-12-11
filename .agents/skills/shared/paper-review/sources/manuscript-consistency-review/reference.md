---
name: manuscript-consistency-review
description: Use when the Human identifies a completed manuscript version as ready and requests a findings-only consistency review.
---

# Manuscript Consistency Review

## Trigger

Use only after the Human identifies a manuscript version as ready for review.
Do not invoke this workflow while any section of that version is being drafted,
after completing an individual section, or merely because a file was edited or
built.

This is a consistency review, not an anonymous peer-review simulation, novelty
score, accept/reject recommendation or mandatory gate between writing steps.

## Minimum context

Read in this order:

1. the paper's brief record;
2. `.agents/memory/project/paper-foundation/experiments.md` for experimental claims,
   conditions, results and maximum interpretations;
3. `.agents/memory/project/paper-foundation/paper-interfaces.md` and `paper/macros.tex` for
   recurring semantic surfaces;
4. the complete source graph of that manuscript version (the files the `main`
   build reads, from `paper/main.tex`);
5. relevant figures, tables, captions, bibliography entries and reference
   ledger records consumed by that scope;
6. only the decision records needed to resolve an apparent conflict.

The `submission` and `blind` builds differ from `main` only by what they
remove (author notes; identity and acknowledgements). Review them only when the
Human includes them in the scope.

## Procedure

1. Record the reviewed version (commit) and identify incomplete or unavailable
   surfaces that limit the review. Explicit placeholders (`\PaperTODO{}`) are
   coverage limits, not invented content and not automatically
   inconsistencies.
2. Compare section previews, enumerations and promises with the content and
   order that the manuscript actually delivers.
3. Check recurring names, technical terms, acronyms, capitalization and
   definitions for stable meaning and use.
4. Check notation for definition before use, symbol reuse, indices, dimensions,
   and agreement between prose, equations, algorithms and implementation
   descriptions present in the paper.
5. Compare thesis, contribution identity, claim strength, scope and key insight
   across the title, abstract, introduction, method, experiments, limitations
   and conclusion.
6. Compare every recurring number, unit, metric, dataset or split, aggregation,
   uncertainty statement, experimental condition and stated improvement.
7. Run a main-text–to–appendix one-to-one verification whenever the main text
   was revised: check item by item that every sample size `n`, summary tuple
   (such as `W–T–L`), cost unit, and generic component/role capitalization in
   the main text matches the corresponding appendix summary tables, per-task
   breakdowns, captions, and each appendix's opening back-reference to its
   main-text section, and verify structural alignment (topic count, subsection
   grouping and order) between main-text sections (such as `Related Work`,
   `Method` and `Experiments`) and their companion appendix sections after any
   main-text merge or reordering.
8. Compare figures and tables with their captions, body references, values,
   terminology, visual positions and stated takeaways. Check that main-text
   float numbers increase monotonically and that the main text cites appendix
   sections rather than appendix float numbers directly. Report orphaned or
   contradictory artifacts.
9. Check citation keys, named entities, citation locations and claim-use
   records for inconsistency. Do not infer that bibliographic identity proves
   claim support.
10. Identify logical contradictions, unsupported cross-section transitions,
    repeated explanations that disagree, conclusions that exceed reported
    evidence, and negative evidence hidden by stronger later wording. Explicitly
    check that: (a) consecutive experiment subsections open with clear narrative
    relays rather than disconnected cold starts; (b) `Experimental Setup` and
    result subsections match bidirectionally (every evaluated protocol is
    introduced in Setup, and appendix-only micro-controls or internal terms do
    not leak into main tables or prose); (c) `Limitations` transitions into
    `Conclusion` with restrained framing rather than a hard cut or defensive
    absolutes such as `only reflect`; and (d) the manuscript's closing sentence
    centers on the paper's core contribution and echoes the title and abstract
    rather than shifting focus to an auxiliary external component.
11. Scan all unmarked prose (body text, captions, table cells, appendices and
    `Limitations` / `Conclusion`) outside `\PaperTODO{}` and `\AuthorComment`
    for leaked work-in-progress or process-narration wording (such as `so far`,
    `completed tasks`/`runs`, `pending verification`, `remains under
    investigation`, `will be added`, internal Issue numbers, or parenthetical
    Git commit short-SHAs outside verbatim reproduced source appendices) and for
    resolvable development-time TODOs (unfinished ablations, uninvestigated
    anomalies, pending re-runs) mistakenly framed as `Limitations`
    ([`undecided-content-visible-placeholder`](../../../../../memory/shared/paper-writing/undecided-content-visible-placeholder.md)).
12. Report findings only. Do not edit the manuscript or silently choose which
    conflicting statement, number or interpretation is correct.

## Output contract

Order findings by severity:

- **High**: conflicts with a central claim, approved experiment
  interpretation, locked condition, stable interface or consequential
  limitation.
- **Medium**: may materially confuse scientific meaning, reproducibility,
  comparison fairness or evidence supporting a contribution.
- **Low**: a local mismatch with limited scientific impact, such as a secondary
  term, cross-reference, caption or notation-presentation inconsistency.

Each finding must include:

- an enumeration of every conflicting or affected surface found, with exact
  file and line references;
- short quotations or values that demonstrate the conflict;
- the governing contract or interface when one exists;
- why the inconsistency matters;
- whether resolution requires a Human scientific decision.

Lead with findings. If no findings are identified, say so and list any review
coverage limits. Do not manufacture findings, provide replacement prose, edit
files or begin remediation unless the Human separately requests a fix.

## Human decision

When the governing contracts do not identify which conflicting surface is
correct, preserve the uncertainty. The Human decides scientific meaning, claim
strength, experiment interpretation, consequential limitations and stable
interface meaning before remediation.
