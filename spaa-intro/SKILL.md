---
name: spaa-intro
description: Rewrite a theoretical algorithms or data-structures paper's introduction so it suits SPAA (ACM Symposium on Parallelism in Algorithms and Architectures), or diagnose how well an introduction fits SPAA. Adds an honest link to machines, systems or parallelism without claiming unproved speedups. Changes appear as red/blue suggestions the user can accept or reject. Use when the user asks to adapt, retarget, convert or reframe an intro or paper for SPAA, asks whether an intro will work at SPAA, or runs /spaa-intro.
---

Turn an algorithms introduction (SODA/FOCS/STOC style) into a SPAA introduction by changing as little as possible. A
good SPAA intro has the same core as a good algorithms intro. It usually adds one or two sentences on why current
machines or systems make the problem matter, and it often defends the model. **Parallelism itself is not required.**

Arguments: a file or section. `--diagnose` reports without editing. With nothing named, use the paper's introduction.

## Evidence and its limits

Rules below come from a November 2026 reading of 22 SPAA papers (2022-2026) and 7 FOCS/STOC/SODA controls. Counts are
SPAA vs controls.

- One reader coded them from the first pages, and only accepted papers were seen. **Every claim about what gets
  rejected or looks out of scope is inference.** Trust the direction more than the numbers.
- Award papers are oversampled (11/22), and author overlap is high (Bender, Kuszmaul, Agrawal).
- The largest threat: SPAA papers may mention machines simply because their problems involve machines.

| What SPAA intros do | SPAA | Controls |
|---|---|---|
| Name a concrete machine object early | 16/22 | 2/7 |
| Say why current hardware or systems make the problem or regime matter | 13/22 | 1/7 |
| Open with a system, workload or application rather than the abstract problem | 11/22 | 1/7 |
| Treat the model as a contribution, or defend it | 9/22 | 1/7 |
| Have experiments | 7/22 | 0/7 |
| Give a numeric empirical figure in the intro or abstract | 5/22 | 0/7 |

- **Opening optional:** problem-first SPAA papers have won awards, so don't rewrite a strong opening just to name a
  machine.
- **Experiments optional:** only 3 of the 11 award papers read have them.
- **Theorem optional:** a formal theorem in the intro is common and not penalized (about 6-9/22 vs 4-5/7), and prose
  results with section pointers are also fine.

## Workflow

1. **Prepare.**
   - Read `~/.claude/skills/proofread/style.md`. It is still the house style, and its arc holds at SPAA.
   - Read the whole paper, not just the introduction. You must know exactly what is proved, in what model, and whether
     any result is really parallel.
   - Run `~/.claude/skills/proofread/proofread.py status`. If proofread markup is pending, or the files contain
     overleaf-review markup (`\DIFadd`/`\DIFdel`), ask the user to accept or reject it first.
     `status` sees only proofread markup, so grep for `\DIFadd` separately.
   - In an overleaf-sync folder with unpushed edits, run `~/.overleaf-sync/bin/overleaf-sync sync .` first.
   - Build the unedited paper from scratch, and note any existing undefined references. Count the intro's words with
     `texcount`, including its footnotes and captions.
2. **Classify the paper; this sets how much to change.**
   - **Genuinely parallel or concurrent:** the content already fits. Check conventions (see Vocabulary), define the
     cost measure before the results, compare to the sequential baseline, and state work-efficiency as the goal where
     it applies. Work-span papers usually translate cost to processors (5/6, thin evidence), but one award paper
     didn't, so this is optional when work and depth are the content.
   - **Sequential-looking, with a machine or resource connection:** add the hook below. Most of the 10 such papers read
     did this, and only one had an actual parallel result. The relevant call topics include memory or I/O-efficient
     algorithms, scheduling for parallel machines, energy-efficient computing, massive data sets, routing and
     computational models.
   - **Machine setting already central:** the hook exists, so don't add another. The work is defending the model and
     saying where it departs from real machines.
   - **No machine, memory, network or resource anywhere:** none of the 22 papers was fully in this class. Tell the user
     it may not fit and what would change that. Don't paper over it.
3. **Find the hook, strongest available form first.** Combine forms when each adds something. A setting that first
   appears a few paragraphs in still counts, so don't rewrite a strong opening to move it.
   1. A real parallel, concurrent or distributed result, stated in its model.
   2. A machine setting that the model actually captures, in the opening paragraphs.
   3. A cited hardware or systems fact that makes the regime matter. Practicality belongs to the citation, not to you.
   4. A defence of the model: why this assumption, what it doesn't capture. Separate correctness assumptions from
      performance assumptions.
   5. A precise link to a SPAA problem, such as parallel task scheduling.
   6. Weakest: an application list. The same lists appear at STOC and FOCS, so a list alone signals nothing.

   **Test every hook before writing it.** Answer these in the report:
   - **Do real numbers fall in the theorem's regime?** Plug typical machine values into the theorem's thresholds, and
     write down the result. If they fall outside, or asymptotics make the comparison unclear, say so. "Arguably" must
     not hide this gap. A paging lower bound that needs d = o(log n / log log n) gives about 4 for a 16 MB cache with
     64-byte lines, while real caches use 8-32 ways.
   - **Does the result apply to the cited design?** If the design hashes per way and the model hashes over the whole
     cache, the bound doesn't transfer. State the difference.
   - **Deployed, measured, simulated or only proposed?** Word the sentence to match, such as "has been proposed".

   If the choice is a judgment call, draft the strongest candidate, name the alternatives in the report, and ask there.
   The user knows these communities better than you.
4. **Rewrite in place, minimally.** Run `proofread.py setup <main.tex>` and use its markup, following the rules in the
   proofread skill: `\PRdel{old}\PRadd{new}`, `\PRdelC` for deletions containing math or `\cite`, `\PRnote{...}` for
   questions to the author. When the edits are done, run `proofread.py number` so each edit gets a number. Then choose how far to go:
   - **Light touch (the default for a strong paper).** Model: "Don't Melt Your Cache" (SPAA 2025 Distinguished Paper).
     From STOC draft to SPAA, its live intro changes were one new sentence citing hardware work, that citation added to
     a list on folklore practice, small wording changes, and a new title. No parallelism vocabulary was added. It is
     one paper, its cache-hardware hook predates SPAA, and author reputation may have mattered, so this doesn't show
     that a citation rescues any sequential paper. Its format also allowed 20 pages, so it had no need to cut. Don't
     copy its recipe: add a citation to a list only if the cited work really belongs in that list.
   - **Full reframing, when the setting is the real motivation.** Example: reinsertion dependencies opens at FOCS 2022
     with balls and bins as an abstraction, while a SPAA 2024 paper with a shared author, on a different problem, opens
     with distributed databases, servers, queues and throughput, then translates to balls and bins in a subsection.
   - **Don't inflate.** Parallel paging went from SODA 2021 to SPAA 2022 with no added systems talk at all.
   - Keep the history and tension, explicit questions, named barriers, naive-idea-then-fix, precise bounds and
     tightness, comparative related work, and the core of the technique overview.
   - **Budget the length.** SPAA 2027's ten sigconf pages are tight: the sigconf intros read ran about 1.3-2.5 pages,
     and 3200 words is roughly three (a rough rate: treat estimates as ±0.3 pages). This range is what was observed,
     not a target. Shrink the intro only when the whole paper needs it: cut first what repeats
     elsewhere (a results preview, related-work detail, a long footnote), then overview detail, then history, keeping
     the tension. Deleting a preview of a bound stated elsewhere is fine; list such cuts in the report. Don't convert
     the paper to sigconf unless asked. Estimate the whole paper's length as well, and say if proofs must move to an
     appendix.
   - **Scope:** edit the introduction. Don't change math, theorem statements or bounds, and don't retype them while
     rewriting. Raise the title, abstract and CCS concepts as notes. Leave typos to `/proofread`, and don't revive
     commented-out text without saying so. List anything that looks wrong in the body in the report, and don't change it.
5. **Audit claims and citations.**
   - **Existing claims:** the new framing makes readers lean on the old sentences too. Note any intro claim about
     practice ("gold standard", "almost all real-world") that the paper doesn't support. A bound or result that looks
     wrong gets a `\PRnote` and stays.
   - **New claims:** each one about hardware or systems needs a source whose relevant passage you read. Use dblp for
     papers. Reuse an existing bib key if it is correct. If the best source isn't in dblp, such as a vendor manual, ask
     the author in a `\PRnote` rather than writing the entry by hand. If you read only a machine extraction or a
     secondhand account, say so in the report. Don't cite a paper you couldn't open as if you had read it.
   - **`prune_fields.py` rewrites its file in place:** run it on a temporary file holding only the new entries, then
     append them.
   - If you can't source a claim, don't write it as fact: use `\PRnote{citation needed: <what>}`. Mark each sentence
     that makes a new claim about machines or practice with a short `\PRnote` asking the author to confirm it. Longer
     questions go in the report.
6. **Check.** Re-read every blue sentence against the honesty rules and the requirements below. Compile with
   `latexmk -pdf -interaction=nonstopmode <main>.tex`, with `/Library/TeX/texbin` on PATH, and confirm there are no new
   undefined references or citations. Measure length with the markup accepted (`proofread.py accept all`), on a temporary copy.
7. **Report in the session:** the class, the hook chosen and the answers to its three tests, each new claim with its
   source and how you read it, other candidates, questions for the author, requirement problems (with intro length
   before and after, and estimated pages), possible errors noticed, and bib entries added. Edits are numbered in the PDF,
   so the user can say "accept 3", "reject 2 5-7" or "accept all except 4". This works as in proofread: run
   `proofread.py accept|reject <numbers>|all [--except <numbers>]`, then recompile.

In an overleaf-sync folder, push right after editing: `~/.overleaf-sync/bin/overleaf-sync sync .`, then check that ~/.overleaf-sync/sync.log says "pushed to Overleaf" (if it's busy or stuck, commit and push with git yourself). Don't wait for the background sync. Co-authors see the markup until it's resolved.
With `--diagnose`, stop after step 3 and also report: where machines or systems first appear, unsupported claims,
intro length against the budget, and the smallest change that would help. If the text was only pasted into the chat,
return it as the proofread skill's "Pasted text" section describes.

## Vocabulary and honesty

Use these terms only when they are true of the paper:
- **Work-span:** work, depth or span, (nearly) work-efficient, W/P + O(S), binary-forking, PRAM variant, batch-dynamic.
- **Concurrency:** linearizable, lock-free, wait-free, CAS, LL/SC, contention, adaptive adversary.
- **Scheduling and systems:** makespan, throughput, latency, oblivious adversary, resource augmentation, BSP, NUMA.
- **Memory:** I/O cost, pebbling, fast and slow memory, associativity.
- **Distributed:** rounds, CONGEST, LOCAL, MPC memory regimes.

Honest hedges seen in accepted papers: "arguably" for regime claims, "proofs of concept", "may therefore be useful",
practicality attributed to a citation, experiments left to future work, "we conjecture".

**Never write these unless proved or measured in the paper:**
- parallel speedup, or work, span or processor bounds
- "practical", "scalable", or percentage improvements
- hardware feasibility without a citation
- linearizable, lock-free or wait-free labels
- a sequential result presented as parallel because it runs on a shared machine

Also don't choose the Theory and Experiments category for a theory paper.

## Likely failure modes (inference)

1. No machine, memory, network or resource anywhere.
2. An application list as the only signal of fit.
3. Parallel framing that the theorems don't use.
4. A strong machine assumption with no defence.
5. An intro too long for ten sigconf pages.
6. Using an old format, or first-person self-citation (the latter breaks a stated rule).
7. A hardware hook whose numbers fall outside the theorem's regime, or whose design the result doesn't cover.

## SPAA 2027 requirements (checked against the call, November 2026)

Check [the current call](https://spaa.acm.org/?p=1424), since limits change by year. **Don't use spaa.acm.org/cfp/**: it
has a 2027 banner over SPAA 2023 rules.

- Regular papers: at most ten pages in ACM `sigconf`, excluding the title page, bibliography and appendix. All details
  supporting the main claims go in those ten pages or a clearly marked appendix.
- Brief Announcements: at most three `sigconf` pages excluding the bibliography, with a title beginning "Brief
  Announcement:". A rejected regular paper is considered as a Brief Announcement unless its title ends "(full paper
  only)". Mention this to the user if it matters.
- Lightweight double-blind: omit names, affiliations and contact details; self-citations in the third person; anonymize
  supplements. arXiv and talks are allowed. (The page's sentence on this still says "SPAA 2026".)
- Choose a category: Theory, Experiments, or Theory and Experiments.
- Cycle 2: abstract Jan 22, 2027; paper Jan 29; rebuttal Mar 22-24; notification Apr 10. A paper rejected in Cycle 1
  can't go to Cycle 2 without a "Resubmission" decision.
