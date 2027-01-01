---
name: area-style
description: Edit a theory paper the way the best-written papers in its own research area are written. Has a guide per area, distilled from 5-10 well-written papers each (so far economics and computation - mechanism design, online allocation, pricing, learning, for EC and similar; and automata - quantitative, history-deterministic, probabilistic automata, games on graphs, for ICALP Track B, LICS, CONCUR), and a method for adding a guide for a new area. Restructures the abstract, introduction, theorem statements, overviews, figures and section openings without changing any claim, applies the edits directly, and has them rechecked. Use when the user runs /area-style, or asks to edit a paper in the style of well-written papers in its area, to make it read like the good EC or ICALP papers, or to learn from exemplary papers how to write one. For proofs and notation use polish; for a copy-edit with edits to accept one by one use proofread; for a PODS or SPAA introduction use pods-intro or spaa-intro.
---

`/area-style [paper...] [--diagnose] [--area NAME]`. With no paper named, use the project's papers. `--diagnose` reports
the measurements and the list of changes without editing.

| Area file | Use it for |
|---|---|
| `econ.md` | mechanism design, online allocation, pricing, learning with incentives (EC, WINE, GEB, theory papers with an economic question) |
| `automata.md` | weighted, quantitative, history-deterministic and probabilistic automata, games on graphs, decidability and hardness classifications (ICALP B, LICS, CONCUR, CSL, FoSSaCS) |

If no file fits, build one first (last section).

**Order of authority:** the truth of every claim; then the venue's rules; then `~/.claude/skills/proofread/style.md`
(house style); then the area file. Each area file names the few places where it and the house style meet and what to do.

## 1. Prepare
- Read the house style, the area file, and the whole paper. Read as three people: a referee who has ten minutes, a
  specialist, and a good student from the neighbouring area.
- Record the starting commit. Build once. Run `python3 -I ~/.claude/skills/area-style/measure.py main.tex` and compare with the
  area's ranges. A number outside the range is a question, not a fault.
- Wait until the mathematics is settled (referee corrections in). Style editing on a moving text is done twice.

## 2. Diagnose, top down
Write the list before editing, most important first, each item with its place, what the reader suffers, and the move that
fixes it. Work from the largest unit to the smallest:
1. **One sentence.** What will a reader repeat to a colleague? If the abstract, the introduction and the summary give
   different answers, settle this first.
2. **The question.** Where is it asked, and does every result answer it?
3. **The spine.** Which two to four results carry the story? The rest go to a table, to one sentence, or to their section.
   Does each result provoke the next?
4. **The example.** Is there one the reader can run by hand, and does it return in the proofs?
5. **Belief.** After the introduction, does the reader believe the main lower bound and the main algorithm? What is the
   obstacle, and which observation removes it?
6. **Pictures and tables.** Which idea is a picture? Which list of bounds is a table?
7. **Section openings, statements, names, sentences.**

## 3. Edit
- One writer per paper. Apply the edits directly, no markup. The old text is in git.
- **Claims never change.** A shortened statement in the introduction must follow from the full one, whose text moves
  unchanged to its section with its label. Give the introduction's version its own label or none, never two proofs. Say
  "informally" when a hypothesis is left out, and name in words any hypothesis a reader would not guess.
- A new example, figure or table is a claim: compute it, by program if possible, before it goes in.
- Prior work added: open the source, get the BibTeX with the dblp skill, say exactly what it proves.
- Leave good text alone. The list of what to keep is as important as the list of changes.
- Cut before adding. Moved text goes to the appendix or the notes folder, never away.
- Paraphrase the exemplars' moves, never their sentences.
- Sentences: join strings of very short sentences where one is the reason for the next (because, so, although, but). Do not
  lengthen sentences that already read well.

## Introductions: a default pattern
When it fits, and it does not always: (1) define the problem, (2) state of the art, (3) why that is not enough, politely,
since its authors may review the paper, (4) results, (5) why they are a step forward. Checks: prior work comes before the
results, not only in a related-work section after them; the gap is a sentence of its own that says what is left open, not
only how our setting differs; the introduction does not end on proof ideas without saying what was gained. A new problem
without a direct predecessor still names the nearest lines of work and what they leave open. An opening example may come
first. A separate second question may have its own state of the art just before its theorem. Name the reason for any
other deviation.

## 4. Check
- Run `measure.py` again and `~/.claude/skills/polish/polish.py diff <commit>:path/P.tex P.tex`. Read every changed or removed
  statement.
- Build: no undefined references, page limits kept. Look at the pages, new figures above all.
- Give the paper to a fresh subagent that did not edit it. It compares every changed claim with the old text and with its
  theorem, checks every new example and figure, and then answers as a new reader, from the first three pages only: what is
  the question, what is the answer, why should I care, what is the main idea. If its answers are not the ones wanted, edit
  again.
- Shorter statements lose conditions. For each sentence of the abstract, introduction, tables and summary, list the
  hypotheses of its theorem (deterministic or randomized, law known or not, one buyer or several, with or without loans,
  finite or arbitrary memory) and check that the sentence keeps each one a reader needs. This is the most common error.
- In an overleaf-sync folder push after each batch.

## 5. Report
What changed in structure, before/after measurements in one table, what was kept on purpose, anything a reader may miss
from the old version and where it now is, and questions for the author (facts about their reading, their motivation).

## Adding an area
Give one subagent per kind of paper this task: choose 8 to 10 papers in the area that are particularly well written (awards,
known expositors, or its own reading, stated as such), different authors, at least three recent, at least two with the same
shape as the paper to edit; read at least five closely, on rendered pages too; drop those that disappoint and say so;
record what they do as checkable moves with places; measure them and the draft in one table; keep moves shared by three or
more; separate what is particular to the area from what holds everywhere; name conflicts with the house style. No
quotations beyond one short one. Then write `<area>.md` in the form of the existing two, and
add a row to the table above and the area's name to the description.
