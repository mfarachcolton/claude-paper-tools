---
name: pods-intro
description: Rewrite a theoretical algorithms or data-structures paper's introduction so it suits PODS (ACM Symposium on Principles of Database Systems), or diagnose how well an introduction fits PODS. Adds an honest bridge to data management without inventing motivation. Changes appear as red/blue suggestions the user can accept or reject. Use when the user asks to adapt, retarget, convert or reframe an intro or paper for PODS, asks whether an intro will work at PODS, or runs /pods-intro. Algorithmic papers only; not for logic-side database theory.
---

Turn an algorithms introduction (SODA/FOCS/STOC style) into a PODS introduction by changing as little as possible.
The gap is framing, not vocabulary or length: the reader must see, usually on the first page, why data systems care
about this exact problem or cost measure.

Arguments: a file or section. `--diagnose` reports without editing. With nothing named, use the paper's introduction.

## Evidence and its limits

Rules below come from a November 2026 reading of 21 PODS papers (2022-2026, algorithmic slice) and 9 FOCS/SODA
controls on similar problems. Counts are PODS vs controls.

- One reader coded them from the first pages, and only accepted papers were seen. **Every claim about what gets
  rejected is inference.**
- 13 of the 21 come from three author circles (Farach-Colton, Woodruff, Tao), so conclusions about data-structure
  papers lean on a few authors.
- Treat the rules as strong tendencies, not requirements. One best paper (Nelson-Yu, PODS 2022) has an algorithms
  opening and a theorem on page 1.

| What PODS intros do | PODS | Controls |
|---|---|---|
| Avoid resting the motivation on open-problem status | 21/21 | 5/9 |
| Show a data-management use or object by the end of intro page 1 | 18/21 | 2/9 |
| Mention databases in paragraph 1 | 12/21 | 1/9 |
| Give a worked data-management example (schema, query, B-tree) | 11/21 | 0/9 |
| Place the problem in a database research tradition | 10/21 | 0/9 |
| Derive the model or cost from what a system needs | 10/21 | 3/9 |

**No signal found:** naming a specific system (4/21 vs 1/9; only 1/21 in paragraph 1), a formal theorem in the intro,
length, and running experiments (1/21 reports its own simulations in the intro). Don't add these to look like PODS.

## Workflow

1. **Prepare.**
   - Read `~/.claude/skills/proofread/style.md`. It is still the house style, and most of it carries over.
   - Read the whole paper, not just the introduction. You must know exactly what is proved, in what model, and
     whether any section supports a data-management claim.
   - Run `~/.claude/skills/proofread/proofread.py status`. If proofread markup is pending, or the files contain
     overleaf-review markup (`\DIFadd`/`\DIFdel`), ask the user to accept or reject it first.
     `status` sees only proofread markup, so grep for `\DIFadd` separately.
   - In an overleaf-sync folder with unpushed edits, run `~/.overleaf-sync/bin/overleaf-sync sync .` first.
   - Build the unedited paper from scratch, in its anonymous form if it has a switch, and note where the references
     start and any existing undefined references. Don't trust an existing PDF, and check that a missing abstract isn't
     being hidden.
2. **Diagnose.** Judge the tier by the paper's **main theorem**, and say which result any bridge attaches to. Say which
   tier the introduction is in now and which it can honestly reach:
   - **T1, data-management object:** the paper proves something about an index, a query class, or a join. Calling a
     data structure an "index" doesn't make it T1. Its use must be something people actually look up.
   - **T2, primitive with an argued use:** the paper solves a primitive, and the intro argues from documented use in a
     data system or published index design (call a research prototype a prototype), or derives the model from a system
     constraint.
   - **T3, field sentence plus citations:** accepted PODS papers at this tier were all streaming, sketching, graph or
     geometry papers, whose intros read like their FOCS siblings. None of the six data-structure and index papers read
     was T3, so don't rely on T3 for a data-structures paper (small sample; inference).
   - **T0, open-problem status only:** 0/21 at PODS, 4/9 in the controls. This is the main thing to fix.
3. **Find the bridge, strongest available form first.**
   1. Prove the data-management object, or state a corollary the paper really implies.
   2. Cite documented use of the primitive in data systems.
   3. Derive the model or cost from a stated system constraint.
   4. Give an explicit translation remark. The honest pattern: "we work in graph language; in join language, this is …".
   5. Hedge plainly when the connection is only plausible.
   6. Raise the objection and answer it ("does this matter in practice?").
   7. Weakest: illustrative uses with a citation cluster.

   **Test every bridge before writing it.** Answer these in the report:
   - **Does the result reach the application?** A citation showing that indexes use a primitive doesn't show that
     *this* theorem's version can serve them. Check the operations, inputs and guarantees it would need. If unknown,
     write only what is known, and ask the author in a `\PRnote`.
   - **Is the cost really derived, or only similar?** If the paper studies a cost for its own reasons, don't write as
     if a system forced it. Label an analogy as one, and say which model the paper's bound is in.
   - **Does the paper still read as what it is?** If the bridge attaches to a secondary result, it may come after the
     main theorem, even past page 1. That is better than opening so that a treap paper reads as an index paper.

   **If nothing above is honestly available, stop and tell the user.** Say the paper may not fit PODS and what result
   would make it fit, such as a corollary worth proving. Don't paper over it. The user knows the application better
   than you. For a judgment call, draft the strongest candidate, name the alternatives in the report, and ask there.
4. **Rewrite in place, minimally.** Run `proofread.py setup <main.tex>` and use its markup, following the rules in the
   proofread skill: `\PRdel{old}\PRadd{new}`, `\PRdelC` for deletions containing math or `\cite`, `\PRnote{...}` for
   questions to the author. When the edits are done, run `proofread.py number` so each edit gets a number. Then:
   - Keep the opening claim if it is good, plus the adversary, cost measure, theorems, overview and named obstacles.
     Model pair: Layered List Labeling (PODS 2024, arXiv 2404.16623) keeps the structure of Online List Labeling (FOCS
     2022, arXiv 2203.02763) and adds about 3-5 sentences plus one reframing: the database-indexing origin, the
     packed-memory-array alias, and the research directions re-read as database performance criteria.
   - Move the bridge to the first page, and connect it to the model or cost. A practice citation that never touches
     the model does little.
   - Replace a motivation that rests on open-problem status alone. Keep the history and the tension, as a second reason.
   - Use a specific database fact in place of a generic opener, rather than putting it in front of one. Don't add a
     generic database opener.
   - Add a worked example only if a real one fits in a few lines.
   - If it helps, add a sentence on simplicity, tail guarantees or update cost, but only if the paper delivers them.
   - Otherwise follow `style.md`, including its explicit question and clear results. PODS doesn't require a theorem in
     the intro, so don't add or remove one for the venue.
   - **Scope:** edit the introduction. Don't touch math, theorem statements, bounds or names, or rewrite related work.
     Raise the title, keywords, abstract and CCS concepts as notes. Leave typos to `/proofread`. List anything that
     looks wrong in the body in the report, and don't change it.
5. **Audit claims and citations.**
   - **Existing claims:** the new framing makes readers lean on the old sentences too. Note any intro claim about
     practice or external memory that the paper doesn't support. You may delete a leftover motivation sentence, marked
     in red with a reason. A bound or result that looks wrong gets a `\PRnote` and stays.
   - **New claims:** each one about a system, a database technique or a history needs a source whose relevant passage
     you read. Get bib entries through the dblp skill. If you read only a thesis, preprint, or machine extraction, say
     so in the report. Say whether the source is deployed, measured, simulated or only proposed, and word the sentence
     to match.
   - **`prune_fields.py` rewrites its file in place:** run it on a temporary file holding only the new entries, then
     append them.
   - If you can't source a claim, don't write it as fact: use `\PRnote{citation needed: <what>}`. Mark each sentence
     that makes a new claim about practice with a short `\PRnote` asking the author to confirm it. Longer questions go
     in the report.
6. **Check.** Re-read every blue sentence against the honesty rules and the requirements below. Compile with
   `latexmk -pdf -interaction=nonstopmode <main>.tex`, with `/Library/TeX/texbin` on PATH, and confirm there are no new
   undefined references or citations. Count pages on a temporary copy with the markup accepted (`proofread.py accept all` in the copy) and compare with the
   baseline, since markup inflates the length. If the paper is over the limit, even before your edits, propose what
   should move to the appendix; don't restructure the body.
7. **Report in the session:** the tier before and after, the bridge chosen and the answers to its three tests, each new
   claim with its source and how you read it, other candidates, questions for the author, requirement problems (with
   baseline and final page counts), possible errors noticed, and bib entries added. Edits are numbered in the PDF,
   so the user can say "accept 3", "reject 2 5-7" or "accept all except 4". This works as in proofread: run
   `proofread.py accept|reject <numbers>|all [--except <numbers>]`, then recompile.

In an overleaf-sync folder, push right after editing: `~/.overleaf-sync/bin/overleaf-sync sync .`, then check that ~/.overleaf-sync/sync.log says "pushed to Overleaf" (if it's busy or stuck, commit and push with git yourself). Don't wait for the background sync. Co-authors see the markup until it's resolved.
With `--diagnose`, stop after step 3 and also report: where data management first appears, unsupported claims, and the
smallest change that would help. If the text was only pasted into the chat, return it as the proofread skill's "Pasted
text" section describes.

## Terminology

Most vocabulary stays. The five data-structure papers with vocabulary counts had no `join` hits and only incidental
`relation` or `tuple` hits. Adversary, query, rank, cost and insertion stay as they are.

**Genuine correspondences, when the condition holds:**
- list labeling = packed-memory array
- a data structure answering queries = index
- k-cycle count in a layered graph = cyclic join size (vertex, edge, layer = attribute value, tuple, attribute)
- maintaining a count = incremental view maintenance, when the count is the view
- star or chain matrix multiplication = star or line query
- input and output size = IN and OUT
- constant query size = data complexity, only if the query size is stated as constant
- dynamic Θ(B) partition = B-tree split and merge
- non-adversarial input class = workload

**Never do these (inference, but they misdescribe the result):**
- element → tuple, or set → relation, with no schema
- tree navigation described as a database query
- "workload" for an oblivious sequence
- "I/O" for a RAM bound
- "B-tree" for a binary search tree
- "index" for something nobody looks up
- "data complexity" without fixing a query
- "production", "scalable" or "optimizer" for theoretical properties
- a speedup in a real system that the paper did not measure (no paper read claims one from its own result)

## Likely failure modes (inference)

1. Motivation rests only on the problem being open.
2. Data management first appears late, as an afterthought to a proof of concept. The fix is to make the connection
   real, not just to move it to page 1.
3. A generic field sentence on a data-structures paper.
4. Practice is cited but never connected to the model or cost.
5. External-memory or systems claims that the paper doesn't prove, including ones left over after a section was cut.
6. Cosmetic term swaps.
7. A bridge that overclaims: cited use of a primitive, implying that this paper's version serves it.

## PODS 2027 requirements (checked against the call, November 2026)

Check [the current call](https://2027.sigmodconf.hosting.acm.org/calls_papers_pods_research.shtml), since these change
by year.

- `\documentclass[acmsmall,review,anonymous]{acmart}`; papers appear in PACMMOD.
- At most 15 pages excluding references. Appendix unlimited, read at the PC's discretion. Over-length or misformatted
  papers risk rejection without review, so count pages after the rewrite.
- Double-anonymous: no names or institutions, self-citations in the third person, no acknowledgements, grant numbers or
  public links to the paper. Watch for these in anything you add.
- Cycle 2: abstract Dec 3, 2026; paper Dec 10; rebuttal Jan 26-29, 2027; initial notification Feb 8; revision Feb 22;
  final notification Mar 1.
- Scope includes data structures and access methods, data streams, privacy and security, and connections to other
  disciplines. The call states no evaluation criteria, and no sentence makes data-management relevance a formal test.
