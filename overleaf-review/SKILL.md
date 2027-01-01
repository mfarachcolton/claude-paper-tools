---
name: overleaf-review
description: Review the recent edits to an Overleaf project by everyone (co-authors on the Overleaf website, the user, Claude) - put deleted text back in red, show new text in blue, fact-check the new text for hallucinations (citations, bib entries, cross-references, claims about cited work, numbers and results), flag each one prominently in the paper and list them in the session. Use when the user asks to review, check or mark up recent changes/pushes/edits in an Overleaf project, or runs /overleaf-review. Also use to accept or reject that review markup afterwards.
---

Helper: `~/.claude/skills/overleaf-review/review.py` (run it from inside the project folder, e.g. `~/Overleaf/<Project>`).
It reviews everyone's changes (web edits by co-authors and pushes from the user's Macs) since the last review (first
time: the last 7 days). Arguments the user may give: `--since 2026-10-01`, `--base <commit>`, `--mine-only` (only the
pushes from the user's Macs, leaving co-authors' edits unmarked).

## Review (`/overleaf-review`)

1. **Mark up.** `review.py prepare [args]`. It rewrites each changed .tex in place with latexdiff markup
   (deleted = red strikeout `\DIFdel{}`, added = blue wavy underline `\DIFadd{}`) and adds the macros to the main
   preamble. It refuses if earlier review markup is still in the files (ask: accept or reject it first) or if there are
   unpushed edits (run `~/.overleaf-sync/bin/overleaf-sync sync .` and retry). "Nothing to review" → say so and stop.
2. **Fact-check the new text.** Read `.git/overleaf-review/changes.diff` (plain diff; `+` lines are the new text, with
   hunk headers giving line numbers in the current version). Check every added or changed passage for:
   - **Citations:** each `\cite`-family key exists in the project's .bib; each such bib entry is a real paper (dblp skill:
     search by title/authors; for arXiv entries, the arxiv skill). Wrong authors, year or venue count.
   - **Cross-references:** each `\ref`/`\cref`/`\eqref`/`\autoref` label is defined (`\label{...}`) in the project.
   - **Claims about cited work:** what the text says a cited paper does or proves matches that paper (fetch the abstract
     via dblp → DOI/arXiv; arxiv skill for the PDF when needed).
   - **Internal consistency:** numbers, bounds, theorem statements, experimental results, dataset/algorithm names and
     section/figure mentions agree with the rest of the paper (tables, figures, theorems, experiments sections).
   - **Invented specifics:** people, systems, datasets, venues or results that appear nowhere else and can't be verified.
   For more than ~3 changed files or long diffs, split the checking across parallel subagents (one per file or
   chunk). Give each the diff chunk, the project path and these rules, and ask for a list of
   {file, line, quote (exact text), problem, evidence, verdict: definite|likely}. Discard anything you can't support with
   evidence, and don't flag mere style.
3. **Flag each definite or likely hallucination in the paper.** Edit the marked-up .tex so the flag sits *outside* the
   blue text and the suspect words turn magenta: split the `\DIFadd{...}` group around the passage, e.g.
   `\DIFadd{an exponential search corrects it. }\ORflag{17x speedup not supported; fakekey2024 not in bib}\ORbad{GRAPA is 17x faster ...}\DIFadd{rest}`.
   `\ORflag{reason}` prints a bold magenta `[[UNVERIFIED: reason]]` plus "!!! CHECK" in the margin; `\ORbad{text}`
   underlines the text in magenta. Inside floats, captions, footnotes, section titles or math use `\ORflagFL{reason}`
   (no margin note). Keep reasons short (under ~15 words), and don't change any other text.
4. **Compile** with `latexmk -pdf -interaction=nonstopmode main.tex` (PATH needs /Library/TeX/texbin). If the markup
   breaks the build, fix the offending markup locally, e.g. move a `\DIFadd` out of a command argument, or use plain
   `\color{blue}`. If it still fails, re-run `prepare` after `reject`, with an explanation to the user.
5. **`review.py snapshot`** to record the marked-up files (flags included) as the reviewed state. Required before
   accept/reject.
6. **Report in the session:** what was reviewed (pushes, date range, files), then a table of hallucinations:
   # | file:line | quoted text | problem | evidence | definite/likely. Also list anything you couldn't check.
   Tell the user the markup will appear on Overleaf after the sync pushes it (automatic, end of turn). Remind them that
   co-authors will see it until it's accepted or rejected.

In an overleaf-sync folder, push right after editing: `~/.overleaf-sync/bin/overleaf-sync sync .`, then check that ~/.overleaf-sync/sync.log says "pushed to Overleaf" (if it's busy or stuck, commit and push with git yourself). Don't wait for the background sync.

## Accept / reject

When the user says to accept (keep the new text) or reject (restore the old text) the review:
`review.py accept` or `review.py reject`. This removes all markup and flags (and lists the dropped flags). Edits made
since the snapshot, e.g. a co-author's fix elsewhere, are kept. A file edited *inside* the marked-up text is left
unchanged and reported: resolve it by hand (keep or drop each red/blue piece, remove the flags), then run the command again.
To fix flagged passages, accept or reject first, then edit the clean text. To keep some changes and drop others, edit the
markup by hand before accepting.
`review.py status` shows whether a review is pending.
