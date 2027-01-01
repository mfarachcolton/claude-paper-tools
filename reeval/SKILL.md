---
name: reeval
description: Re-evaluate a project's papers after new research. Finds everything new since the last evaluation (results in notes, research-plan targets now proved, other sessions' or ChatGPT's work, newly published papers by others), referees it, works what survives into the papers, gives a new assessment of which papers to merge, split, start or drop, asks before carrying that out, and then gives a new venue assessment and updates the publication plan. Also makes the first evaluation, when there is no publication plan yet. Use when the user runs /reeval, or asks to "integrate the new results", "take stock of the new research", "should we merge or split these papers now", or for a fresh look at venues after new theorems.
---

`/reeval [papers or notes...]`. With no argument, cover the whole current project. If the project has no publication plan
yet, this is the first evaluation: everything counts as new, and step 7 creates `publication-plan.md`. The order is fixed: check, integrate,
assess merging and splitting, **ask**, carry out the answer, assess venues. The run does not end at the question: the
venue assessment comes after the answer, whatever it is.

## 1. What is new

- **Since when.** The last evaluation is the commit recorded at the bottom of the publication plan (step 7), else the
  last commit that changed that plan or `research-plan.md`.
- **Our side.** `git log --since/--name-status` over the project: new or changed notes, drafts, logs of rounds. Match
  each result to a target in `research-plan.md` when there is one. Also take open offers in this conversation.
- **Other people's papers.** Search by topic for papers that appeared since the last evaluation, and for prior work on
  each new result (arxiv and dblp skills, web). General topic words only: never a name, one of our titles, or an
  unpublished statement.
- **Is somebody still writing?** Look at file times, the other sessions, and running tools (Codex in the ChatGPT app
  writes into these folders). Never edit a file another writer has open. Work from a snapshot outside the clone
  (`~/.cache/<project>-reeval/`) and note its commit. Before step 5, look once at what arrived since, and
  take in only what changes the assessment.

Make a table: result, one-line statement, source, the paper it belongs to, the status its source claims. A log's
"audit passed" is a claim by the writer, not a check.

## 2. Referee it

One fresh subagent per cluster of results (at most eight), started with `model: "fable"` if your plan includes Fable (otherwise the session's model), in parallel, read-only on the project. Each gets the
statement, the file, and this instruction: try to refute it. Don't tell it what you hope. It must

- read every proof line by line (polish skill, section 3) and test by computer what can be tested, including small
  cases and constants;
- check that the model is the one a reader would assume, and name each restriction (ideal hashing, oblivious order,
  probes only, fixed constants, insertions only);
- check prior work, opening each source before saying what it proves;
- return for each result: **correct / repairable (with the repair) / wrong / not checked**, **new / known / overlaps
  with X**, and how strong it is, on its own and as an addition to its paper.

Read the decisive argument of the two or three strongest results yourself. Don't pass on an agent's "correct" as your
own check. Only **correct** and **repaired** results go into a paper.

## 3. Integrate

- **The home is clear** (it closes the paper's open question, replaces a weaker theorem, or removes a hypothesis): put
  it in now. Replace what it supersedes; don't stack a new theorem on an old weaker one. Correct every sentence that
  has become false: abstract, introduction, tables, open problems, companion papers that quote the statement.
- **The home is the question** (it could lead a paper of its own, or fits two papers): leave it as its own checked draft
  and decide it in step 4. Don't write it twice.
- One writer per file. Writers follow the polish skill (sections 3 to 7) and `~/.claude/skills/proofread/style.md`.
  Keep page limits. BibTeX only via the dblp skill. Notes that were absorbed stay where they are.
- A fresh subagent (`model: "fable"` if your plan includes Fable (otherwise the session's model)) rechecks each changed paper. Build it: no undefined references or citations. Push after each batch
  (`~/.overleaf-sync/bin/overleaf-sync sync <clone>`, then check sync.log).
- In `research-plan.md`, mark each target reached: proved (where), refuted, or still open.

## 4. Merge, split, start, drop

Judge every paper as it now stands, and be skeptical. For each: can its point be said in one sentence that someone
outside the subarea would repeat? Is there one lead theorem, or a list?

- **Split** when two theorems have different readers or techniques, or when the stronger one is buried.
- **Merge** when two papers share the question or the main lemma, or when neither clears its venue alone. Fewer, stronger
  papers beat many.
- **Start** a new paper for a result that leads better than it follows. **Drop** or set aside what no longer adds anything.
- Count costs: page limits, deadlines, coauthors who would be added or left out, companion citations, per-author limits.

Give a table (paper now → proposal → why → cost), and recommend one arrangement.

## 5. Ask

If the recommendation is to change nothing, say so and go on. Otherwise ask with AskUserQuestion, one question per
independent change (at most four, most important first), the recommended answer first. Each question must stand on its
own: name the papers by title and say what would happen to them. If the user can't be asked, leave the arrangement as it
is, record the proposal in the plan, and go on to step 7.

## 6. Carry it out

Do exactly the approved changes, as in step 3. Superseded drafts move to `notes/merged/`, never deleted. A fresh
subagent checks that no theorem, proof or citation was lost or changed in the move (`polish.py diff`). Update every
companion citation. Changing authors needs the user's word.

## 7. Venues

Only now, for the papers as they are: read each candidate venue's current call for deadline, page limit, scope, rules
on AI-written text, and per-author limits. Respect venues the user has ruled out, and never plan on a conference (first choice or fallback) under a 25% estimated chance. For each paper give

- first choice, fallbacks in order, and the odds **now**, with the old odds next to them and what moved them;
- the strongest objection a referee will raise, and what work remains before the deadline;
- the closest competitor, and whether waiting risks being scooped.

Odds are rough guesses: say so. Unread proofs count against a paper. Don't raise a venue because of the number of new
results, only because the lead theorem got better.

Rewrite the publication plan (at the project root; `publication-plan.md` unless the project already has one) to match,
ending with a line `Last evaluated: <date>, commit <hash>`. If it is a .tex file, rebuild its PDF. Open it for the user. Push.

## 8. Report

Most important first: the new venue table (old → new), what was wrong or already known, what went into which paper,
what was merged or split, what is still unchecked, and what only the user can do (read proofs, talk to coauthors, add
authors). An AI check does not replace the authors' own reading: say so once, plainly.
