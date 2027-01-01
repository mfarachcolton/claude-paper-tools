---
name: updo
description: Write research-plan.md, a plan of what to try to prove (and how) to move each paper in the current project to a stronger venue. For every paper it names the venue it is aimed at now, the venue an upgrade would reach, the target theorems that would earn that upgrade, concrete approaches to each with first steps, the known barriers, and a ranked list of what to try first. Use when the user runs /updo, or asks for a research plan, "what would it take to get this into FOCS/STOC", "how do we upgrade the venue", or which results to try to prove next.
---

`/updo [papers...]`. With no argument, cover every paper in the current project: the main .tex at the root and any
paper folders below it (e.g. `Pattern Matching/*/main.tex`). Output: `research-plan.md` at the project root. If it
already exists, rewrite it, keeping (and marking as such) any section the user wrote by hand.

The goal is a plan the authors can work from, not a list of wishes. Every target must be a precise statement, and every
approach must say what the first week of work on it would be.

## 1. Read

For each paper, read the title, abstract, the introduction's theorem statements, the open-problems section, `notes.md`,
`cut.tex` (material set aside may be the start of an upgrade), and the venue and odds in the project's publication
plan (`publication-plan.md` or `.tex` at the project root, or the README; if there is none, make a rough guess and say so).
Record for each paper: current target venue and odds, the headline theorem, what a referee will see as its weakness
(gap between bounds, conditional hypothesis, special model, log factors, only a special case).

Give the research planning to subagents started with `model: "fable"` if your plan includes Fable (otherwise the session's model): one per paper (also when there is only one paper), in parallel, each told to read this file. Each returns its paper's
section (step 3 format); the main session writes the file.

## 2. Find the upgrades

For each paper ask: what single additional theorem would move it up one venue tier (CPM/SPAA/ESA → SODA/ICALP →
FOCS/STOC; CCC counts with SODA, but a CCC paper upgrades to FOCS/STOC)? Typical upgrades:

- closing a gap (matching upper and lower bounds; removing a log factor only when that log is the open question);
- removing a hypothesis or a promise, or replacing a conditional lower bound by a weaker or more standard assumption;
- going from a special case to the general problem (all alphabets, all thresholds, all k, worst case instead of random);
- a new model or consequence that people outside the subarea care about (a circuit, proof-complexity, data-structure
  or streaming corollary);
- a technique that clearly transfers: state the second application.

Check each candidate: is it already known (literature search with general topic words only; never put a title, author,
or the exact statement of an unpublished theorem in a query), is it plausibly true (test small cases by computer when
possible; look for a counterexample first), and does it hit a known barrier (relativization/natural proofs/algebrization
for lower bounds, rigidity, fine-grained hypotheses: an unconditional bound past a conjectured one would refute it).
Drop targets that are known, false, or blocked; say why in one line.

## 3. Write research-plan.md

Start with a summary table: paper, current venue (odds), upgrade venue, best target, estimated chance of proving it,
effort. Then one section per paper:

```markdown
## <n>. <Paper title> — now <venue> (<odds>); with an upgrade, <venue>

**Weakness a referee will see.** ...

### Target <n>.1: <one-line name>  (upgrade to <venue>; chance <low/medium/high>; effort <weeks>)
**Statement.** Precise theorem, with quantifiers and parameters.
**Why it upgrades.** What question it closes; who cares.
**Evidence.** Small cases checked, heuristics, analogous known results (cited).
**Approaches.**
1. <approach>: the idea, why it might work, where it breaks. *First step:* ...
2. ...
**Barriers / where it could fail.** ...
**Fallback.** A weaker statement that is still worth having, and what venue it supports.
```

Order targets in each section by expected value (chance × gain). End with "What to try first": the three to five
targets across all papers with the best expected value, and any target whose answer changes several papers at once.

Rules: every cited result must be checked at its source (dblp skill for keys; arxiv skill for preprints). Mark
estimates as estimates. Don't overstate: a target that would need a breakthrough (e.g. a superlinear circuit lower
bound) is listed only with that said. The plan is a separate file; it never edits the papers.

## 4. Finish

In an Overleaf clone (overleaf-sync), push right away (`~/.overleaf-sync/bin/overleaf-sync sync <clone>`; check sync.log says "pushed to
Overleaf"). Open the file for the user, and report the summary table and the "What to try first" list in the reply.
