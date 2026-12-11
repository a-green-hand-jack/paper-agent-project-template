---
name: undecided-content-visible-placeholder
date: 2026-12-02
source: ResearchWorld_paper Issue #61 (eight author comments that a submission build erased) and its record `pending-items-outside-the-manuscript`; extended from Issue #274 (unmarked in-progress narration and resolvable TODOs leaking into prose and Limitations); replaces the earlier rule that kept undecided content in author comments
applies_to: paper repositories that build several forms from one source and keep undecided items while they write
---

# An undecided item is a visible placeholder, its detail a note

## Decision

1. **In the manuscript** an item the paper has not decided is `\PaperTODO{...}`
   at the sentence, paragraph or table it concerns. It shows in every build, so
   a reader sees that something is missing, and `make release-check` rejects it,
   so the paper cannot be released while the item is open.
2. **Outside the manuscript** the item's text, its evidence and what it waits
   for live in one working note under `.agents/notes/` and in the Issue that owns
   the work. The manuscript keeps one line about what is missing, not the
   reasoning.
3. **Author comments are a review round, not a parking place.** `\jieke{}` or
   whatever commands `paper/style/author-comments.sty` declares carry the words
   of a reviewer during one round; the comment is removed by the edit that
   answers it. A comment that waits for the experiment side or the final results
   becomes a `\PaperTODO` plus a note entry, not a comment that stays forever.
4. **A comment macro must call `\AuthorComment`** and be declared in
   `paper/style/author-comments.sty`. A box or note command that renders text
   directly is invisible to `make release-check`, which enumerates the author
   commands it can see; such a macro hides open work from the gate.
5. **Unmarked prose and `Limitations` never carry in-progress or pending state.**
   Draw a strict boundary between explicitly marked placeholders/comments and
   unmarked paper text. Everything outside `\PaperTODO{...}` and
   `\AuthorComment` macros—body prose, captions, table cells, appendix
   narratives and `Limitations`—must read at all times as a finished paper
   stating only verified observations and inherent scope boundaries of the
   study design:
   - Do not write progress-report or pending-verification wording into unmarked
     prose (for example, "across the $k$ completed tasks so far", "will be
     added as runs finish", "the exact cause remains undetermined pending
     multi-seed verification", or internal Issue numbers). State the current
     evaluated scope or verified run behavior objectively (without turning
     correlation into unsupported causation), and track follow-up runs or
     root-cause checks in `.agents/`, a GitHub Issue, or an explicit
     `\PaperTODO{...}` / `\AuthorComment`.
   - Never place resolvable development-time TODOs (unfinished ablations,
     uninvestigated anomalies, pending multi-seed re-runs) in `Limitations` or
     `Conclusion`. `Limitations` records inherent boundaries of the method or
     study design, not work the authors have not finished yet.

## Why

Both mechanisms make the release gate fail, but only one leaves the state
visible to a reader. In `ResearchWorld_paper`, eight author comments sat in the
sources the submission build reads: the gate went red on a source grep while the
compiled submission showed nothing, so a co-author reading the PDF could not
tell that a metric set, a per-role score and a completeness table were still
missing. The same file also mixed revision narration ("not rewritten in this
revision") with real pending data, so nobody could count what remained.

`\PaperTODO` keeps the marker where the item is, which is what the earlier rule
was right about, without hiding it in the form a reviewer receives. Moving the
reasoning to a note and the work to an Issue gives the item an owner and a
"waiting on" that a comment in the text cannot carry (see
[`issue-close-out`](../issue-close-out.md) for the work side).

Unmarked process narration and unresolved TODOs placed in `Limitations` bypass
`make release-check` completely because they sit outside `\PaperTODO` and
`\AuthorComment`. When compiled into `blind.pdf` or `submission.pdf`, unmarked
progress wording makes the paper read like an unfinished status report, and
treating unfinished experiments as limitations confuses temporary gaps with
real scientific boundaries.

## Apply

- Add `\PaperTODO{...}` where the item belongs and a line in the working note
  naming what is missing, who provides it and the Issue that tracks it.
- When the item arrives, replace the placeholder with the content in the same
  change that closes it, and update the note. When a companion code or
  experiment repository defers open sub-Issues into a post-deadline umbrella
  Issue and closes the original sub-Issues, update or resolve any
  `\PaperTODO{...}` and `.agents/notes/` references to those closed Issue
  numbers in the same milestone sync so no placeholder points at a closed
  ticket.
- Keep author comments only for words a reviewer wrote in one round. Answering
  one deletes it; converting one to pending work is `\PaperTODO` + note.
- Keep unmarked prose, captions, tables, appendices and `Limitations` free of
  work-in-progress phrasing ("so far", "pending verification", "will be added")
  and resolvable development TODOs; state only currently verified facts and
  inherent design boundaries, and track pending work in `\PaperTODO{...}`,
  `.agents/` notes or Issues.
- Check that every comment command in `paper/style/author-comments.sty` is a
  call of `\AuthorComment`; `make release-check` lists the commands it enumerates,
  so a command missing from that list is a defect, not a quiet exemption.
- A paper may have a stronger local rule (for example author wording that must
  stay verbatim); it records that in its own record and says how a pending item
  is then marked.
