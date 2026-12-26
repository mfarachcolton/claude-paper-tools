---
name: proofread
description: Proofread and copy-edit the user's writing (a LaTeX paper, a section, a .tex file, or pasted text) in the style of the user's own best-written papers. Each suggested deletion appears in red and each suggested insertion in blue, directly in the document, and every edit is numbered so the user can accept or reject edits one at a time ("accept 3", "reject 5-7", "accept all except 4") or all at once. New citations are found and added via the dblp skill. Use when the user asks to proofread, copy-edit, polish, tighten, edit for style, or "fix the writing" of a paper or passage, or runs /proofread. Also use when the user says to accept or reject numbered edits ("a 3", "r 5-7", or a bare "a"/"r" meaning the edit their selection in Skim is part of), or all of them, afterwards (including edits made by /pods-intro or /spaa-intro).
---

Files in `~/.claude/skills/proofread/`:
- `style.md` is the house style, distilled from the user's ten best-written papers. **Read it in full before
  editing anything.** It is the standard every suggestion must serve.
- `proofread.py` manages the markup: `setup <main.tex>`, `number`, `list`, `status`, `accept`, `reject`.
  Each edit gets a number that shows in the PDF as a small violet `[n]`, so the user can accept or reject
  edits one at a time from the chat.

Arguments the user may give: a file, a section ("the intro", `\section{Related Work}`), or a line range. With
nothing named, proofread the main .tex and every file it `\input`s/`\include`s. `--light` means correctness only:
typos, grammar, wrong words, terminology consistency, and broken references. `--deep` also allows restructuring
suggestions, made as notes (see step 3). The default is a full copy-edit at sentence and paragraph level.

## Proofread (`/proofread`)

1. **Prepare.**
   - Find the main .tex (the one with `\documentclass`).
   - If the user's text was only pasted into the chat, use the "Pasted text" section below instead.
   - Run `~/.claude/skills/proofread/proofread.py status`.
     - If proofread markup is still pending, ask whether to accept or reject it first. Don't stack a second round on
       top of it.
     - If the files contain overleaf-review markup (`\DIFadd`/`\DIFdel`), ask the user to accept or reject that review
       first.
   - In an overleaf-sync folder, if there are unpushed edits, run `~/.overleaf-sync/bin/overleaf-sync sync .` first.
   - Run `proofread.py setup <main.tex>` to add the macros to the preamble.
2. **Read before editing.** Read `style.md`. Then read the whole target text once to learn its terms, notation,
   claims and structure. Consistency is judged across the paper, not sentence by sentence.
3. **Edit in place with markup.** Mark every change, however small. Use these macros:
   - Replacement: `\PRdel{old words}\PRadd{new words}`, deletion first and with no space between the two.
   - Pure deletion: `\PRdel{...}`. Pure insertion: `\PRadd{...}`.
   - Keep each change minimal and local. Mark only the words that change, not the whole sentence, unless most of the
     sentence changes.
   - Use `\PRdelC{...}` (red, no strikeout) instead of `\PRdel` when the deleted text contains math, `\cite`, `\ref`,
     `\footnote`, `\url`, or anything inside a command argument (captions, section titles, theorem names). `\sout`
     breaks on those. Inside math mode, use `\PRdelC`/`\PRadd` on whole math subexpressions.
   - Markup must not span a paragraph break, an environment boundary (`\begin`/`\end`), `&`, or `\\`. Split it into
     several pieces instead. Never nest markup.
   - Write the markup without numbers. Step 7 numbers it. Never type `[n]` yourself.
   - `\PRnote{reason}` (small violet bracket) holds a short reason or a question for the author. Use it only where the
     change is not self-explanatory, or for a suggestion you shouldn't make silently. Examples: restructuring ideas,
     a claim that seems inconsistent with Table 2, or "abstract repeated verbatim as first paragraph; rewrite?".
     Keep each note under ~15 words.
4. **What to change.** Apply `style.md`: precise, economical sentences; intuition before formalism; a crisp question
   and early results; comparative related work; terms used consistently; and the "Fix on sight" list.
   - Also apply the Pinker section of `style.md`: cut metadiscourse, hedges, intensifiers, metaconcepts and zombie
     nouns; put heavy and new material last; make the link between sentences explicit; read as an outsider to catch
     undefined abbreviations and jargon.
   - Its "Don't fix these" list is binding. Never "correct" a split infinitive, a final preposition, a sentence that
     starts with And or But, singular they, or a restrictive "which". Those changes are noise.
   - **Preserve the author's voice and the technical content.** Never change math, theorem statements, bounds,
     numbers, algorithm names or experimental results. If one looks wrong, add a `\PRnote` instead.
   - Don't rewrite text that is already good. A well-written paragraph should come back with few or no marks.
   - Larger structural problems become notes, not rewrites. Examples: a missing technical overview, a conclusion that
     only restates the intro, a missing conclusion in an applied paper (not in a theory paper; see `style.md`), or an
     abstract duplicated in the intro. With `--deep`, you may draft the missing paragraph in blue.
   - Don't touch the preamble (except the macro block), `\label` keys, `\cite` keys, `\ref` targets, comments,
     or `verbatim`/`lstlisting`/`tikzpicture`/`algorithm` bodies (except their plain-English text).
5. **Citations: dblp only.** Where a claim needs a citation, or a "[citation needed]" or `\cite{?}` appears, find the
   paper with the **dblp skill**. Load it with the Skill tool and follow its rules: search, confirm the
   title/authors/year match, prefer journal over conference over CoRR versions, run `bib` for the key, apply the
   Cleanup rules, and run `prune_fields.py`.
   - Append the cleaned entry to the project's .bib, unless that key is already there.
   - Add the citation as `\PRadd{~\cite{DBLP:...}}`.
   - List every bib entry you added in the report.
   - Never write a bib entry by hand and never cite from memory. If dblp has no good match, use
     `\PRnote{citation needed: <what>}` instead.
   - Check that existing citations you touch resolve in the .bib, and that the bib entry's authors match.
6. **Long papers.** For more than ~4 pages of target text, split the work across parallel subagents, one per section.
   - Give each one: the file path and line range, the path to `style.md` (tell it to read it), the macro rules from
     step 3, the "what to change" rules from step 4, and the paper's key terms and notation list that you built in
     step 2.
   - Have each return its edits as exact old→new replacements for its section. Subagents don't edit files.
   - Subagents don't add citations. They return `\PRnote{citation needed: …}` and you resolve those with dblp.
   - Apply all edits yourself and check that terminology is consistent across sections.
7. **Number, then compile.** Run `proofread.py number`. It numbers every edit in document order, following the
   `\input` tree, and continues after the highest number already in use. It also merges each adjacent
   `\PRdel{a}\PRadd{b}` into one numbered replacement, `\PRrep[n]{a}{b}` (or `\PRrepC`), so a replacement is accepted
   or rejected as a unit. A note gets its own number.
   - Then compile with `latexmk -pdf -interaction=nonstopmode <main>.tex`, with `/Library/TeX/texbin` on PATH.
   - If the markup breaks the build, the usual fix is to switch a `\PRdel` to `\PRdelC`, or to move markup out of a
     fragile argument.
   - Fix it until the paper compiles, and check that there are no new undefined references or citations.
8. **Report in the session.**
   - Give counts by kind: typos/grammar, wording/concision, terminology, structure notes, citations.
   - Give a short table of the most significant suggestions, by edit number (#, file:line, before → after, why).
     `proofread.py list` prints every edit with its number.
   - List bib entries added and every `\PRnote` question for the author.
   - In an overleaf-sync project, say that the markup is on Overleaf now. Co-authors will see it until the user accepts
     or rejects it.

In an overleaf-sync folder, push right after editing: `~/.overleaf-sync/bin/overleaf-sync sync .`, then check that ~/.overleaf-sync/sync.log says "pushed to Overleaf" (if it's busy or stuck, commit and push with git yourself). Don't wait for the background sync.

## Pasted text (no .tex file)

Return the edited passage in the chat. Also write an HTML file next to the user's work, or in the session folder,
with deletions as `<del style="color:#c00">…</del>` and insertions as `<ins style="color:#00c">…</ins>`, and send it
with SendUserFile (display: render). The terminal can't show colors. If the text is LaTeX, also give the clean
accepted version in a code block.

## Accept / reject

The user can resolve edits from the chat by number. Map what they say onto the helper. Run it in the project
folder: `~/.claude/skills/proofread/proofread.py <accept|reject> ...`.

| User says | Run |
|---|---|
| "accept 3", "accept 3 and 7", "take 5-9" | `accept 3`, `accept 3 7`, `accept 5-9` |
| "reject 4", "undo 2, 6 and 11" | `reject 4`, `reject 2 6 11` |
| "accept all" / "reject all" (or "accept the proofreading") | `accept all` / `reject all` |
| "accept all except 4 and 9" | `accept all --except 4 9` (4 and 9 stay pending) |
| "accept everything but reject 4" | `reject 4`, then `accept all` |
| "what's left?", "show me 12" | `list`, `list 12` |
| "a" or "r" with no number (also "accept", "reject this") | `accept selected` / `reject selected`: the edit that the text selected in Skim is part of |

- A bare "a" or "r" (no number) means the edit the user's selection in Skim is part of: run `accept selected` or
  `reject selected`. It reads the selection with the skim skill, finds the edit by SyncTeX line and by the selected
  words (or by the `[n]` tag, if that's what is selected), and names the number it resolved. If no single edit
  matches, it changes nothing and lists the candidates: ask which number. Build with `latexmk -pdf -synctex=1` so
  the lines are right.
- Accepting a note or rejecting it both just remove the note.
- The macro block is removed automatically when no markup is left.
- After each command, report what changed in one line and how many edits are still pending. Recompile when the
  user wants to see the PDF. In an overleaf-sync folder, push the change right away (as above).
- Edit numbers never change after numbering. Resolving 3 leaves 4 as 4, so the numbers in the PDF the user is
  reading stay valid.
- If a number isn't found, the edit has already been resolved. Say so.
- To accept part of an edit or change its wording, edit that one spot by hand. Keep the macro, so its number still
  works.
- Co-author comment macros (e.g. `\zs{...}`, `\rob{...}`) are numbered and resolved like notes when the preamble
  declares them in a comment line `% proofread note macros: zs rob martin` and defines each with an optional number,
  `\newcommand{\zs}[2][]{\PRtag{#1}{...#2...}}` (plus a `\providecommand{\PRtag}` copy so they survive the macro
  block's removal). Co-author `\add`/`\del` edits can be renamed to `\PRadd`/`\PRdel` to number them. Markup nested
  inside another item (a comment inside a deletion) is not numbered; it goes with its outer item.
- Markup from before numbering existed has no numbers. Run `proofread.py number` (after `setup <main.tex>` to update
  the macros) and tell the user the numbers are new.
