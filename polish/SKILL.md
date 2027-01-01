---
name: polish
description: Take a theory paper (or a set of companion papers) from draft to submission quality in one pass - check every proof, shorten every proof (reorganizing into a different proof when that is shorter), remove extraneous notation, do a literature search, run /dblp on the citations, and proofread in the user's house style with all edits accepted. Ends with an independent recheck of every new proof and a report of any theorem that changed. Use when the user runs /polish, or asks to polish a paper, "do a careful rewrite", "check and shorten the proofs", or "get rid of extra notation". For a light copy-edit with edits to accept or reject one by one, use the proofread skill instead.
---

`/polish [files] [--no-lit] [--no-shorten]`. With no file named, polish the main .tex of the current project; if the
project holds several papers (e.g. `papers/1-*.tex` ...), polish all of them.

The user wants a finished paper, not a list of suggestions: **apply every edit directly, with no red/blue markup**.
The old version is in git, and the report says what changed. The one thing that never changes silently is a claim.

Helper (read-only): `~/.claude/skills/polish/polish.py`
- `stats P.tex` every statement in order, with its label and the length of its proof
- `unused P.tex` labels, equation numbers and macros nothing uses
- `symbols P.tex` symbols used at most three times (candidates to remove), and the most used ones
- `diff OLD NEW` statements added, removed or changed; OLD may be `<commit>:path/P.tex`

## 1. Prepare

- Record the starting commit and save `stats` for each paper. These are the "before" numbers in the report.
- Build the paper once, so that later errors are yours.
- Read the whole paper before editing. Write down, for each result, what it uses and what uses it.
- **Companion papers.** List every statement that one paper quotes from another. The proof lives in one paper only.
  Whoever changes a quoted statement reports it, and the main session updates the quoting papers in the same pass.
- For several papers or a long one, use one subagent per paper, in parallel, each told to read this file. Give each the
  list of quoted statements it must keep, and the files it may write. Only one writer per file. The shared .bib belongs
  to the main session: subagents put new entries in a file of their own.

## 2. /dblp first

Run the dblp skill's whole-project conversion before the rewrite, so that keys don't change under the writers.

## 3. Check every proof

Go line by line, as a hostile referee. For each proof decide: correct, gap, or wrong.

- Check quantifiers, the order in which constants are chosen, boundary and small cases, independence and conditioning
  claims, union bounds, the direction of each inequality, uniformity ("for all n" against "for large n"), and that each
  cited lemma's hypotheses hold where it is used.
- **Compute.** Wherever a statement can be tested on small cases, test it: brute force, exact fractions, or simulation
  with a stated margin. Test every explicit constant and formula. Keep scripts outside the paper's folder.
- Check that the abstract, introduction, tables and figures claim exactly what the theorems prove.
- A gap gets filled in the text. "Clearly" is not a fix.
- **A wrong statement** gets the smallest repair that is provable: a corrected constant, an extra hypothesis, a weaker
  bound. Repair everything that relied on it, in the introduction and abstract too. If no repair is found, keep the
  statement, mark it `\textbf{[Unproved: reason]}` in the text, and put it at the top of the report. Never hide it.

## 4. Shorten every proof

Look for a different proof before trimming the old one. In order of value:

1. A one-line reduction to a known theorem, with a citation whose hypotheses you have checked.
2. A better idea: another potential function, coupling, induction hypothesis, or a union bound in place of a case
   analysis. Prove a slightly stronger statement if that makes the induction close.
3. Merge: lemmas used once go into the proof that uses them, unless they carry an idea of their own. Two parallel
   arguments become one lemma with a parameter. "Symmetric" cases are done once.
4. Remove: steps that prove more than is used, constants tracked but never needed (use O-notation), restated
   definitions, commentary inside a proof, corollaries nobody uses.

Limits: a shorter proof must still be complete, and a referee must be able to check it without guessing. Never shorten by
deleting a justification. If a proof is already the right one, leave it. If a long proof can't be shortened, start it
with two or three sentences that give the idea. Long routine verifications go to an appendix.

## 5. Remove notation

- Introduce a symbol only if it is used in several places. Replace a symbol used once or twice by its meaning.
- One symbol, one meaning, in the whole paper (and across companion papers for shared concepts).
- Drop needless indices, hats, bars and primes, nested subscripts, and parameters that never vary.
- No display and no equation number without a reason. Number only equations that are referenced.
- Delete unused labels, macros and packages. Define each symbol where it is first used, once.
- Prefer words for anything a reader has to look up: "the number of rotations" beats $R_i^*$ in a sentence.

## 6. Literature search

For each main result, ask whether it is known, and what the closest results are. Search by topic, by technique, and by
following the citations of the closest papers forwards and backwards (WebSearch, the arxiv skill, dblp).

- Use general topic words in search queries. Never put the user's name, the title, or an unpublished theorem in one.
- Open the source before saying what it proves. Never cite from memory or from a search snippet alone.
- **A result that is already known** goes to the top of the report. Credit it in the text, cite it, and restate the
  contribution honestly. Replace the proof by the citation if that is shorter.
- Rewrite "Related work" so that it compares: what the closest papers prove, and how this one differs. No citation lists.
- Get BibTeX only through the dblp skill, with its cleanup rules. Papers that dblp lacks are entered by hand from the
  publisher's page and listed in the report.

## 7. Proofread

Read `~/.claude/skills/proofread/style.md` in full and apply it, including the introduction's arc, "Explaining
technique", the Pinker section, and "Fix on sight". Apply the edits directly. Its "Don't fix these" list is binding.
State results early and precisely, put intuition before formalism, and keep each figure only if it earns its space.

## 8. Independent recheck

Proofs that you rewrote are new proofs. Before finishing:

- Give each paper to a fresh subagent that did not write it, started with `model: "fable"` if your plan includes Fable (otherwise the session's model). Don't tell it what you believe. Ask it to refute each new or
  changed proof, to check that each cited result says what is claimed, and to run `diff` against the starting commit.
- Fix what it finds, and have the fixes rechecked. Stop when a round finds no error. Report anything still open.
- Run `unused` and `diff` yourself, and read every CHANGED and REMOVED statement.

## 9. Build, save, report

- Build all papers: no undefined references or citations, no overfull boxes above a few points. Look at the pages.
- In an overleaf-sync folder, push right away (`~/.overleaf-sync/bin/overleaf-sync sync <folder>`; check sync.log). Never
  leave a paper that doesn't compile. Update plans or notes that quote page counts, theorem numbers or titles.
- Report, most important first: errors found and how they were repaired; anything unproved; results found to be known;
  statements that changed (old and new); then a table with pages and proof words before and after; references added.
  Say what was checked by computation and what only by reading. An AI check does not replace the authors' own.
