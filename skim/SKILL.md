---
name: skim
description: Read or set the text selection in the Skim PDF viewer and map it to the LaTeX source with SyncTeX - what the user has selected in Skim and which .tex file and line it comes from, or open the paper's PDF in Skim at a page, a phrase or a source line with that text selected. Use whenever the user refers to text they selected or are looking at in Skim or in "the PDF" ("this sentence", "the selected text", "what I've highlighted", "fix this paragraph" while reading in Skim), asks where something in the PDF is in the source, or asks to open, show or select something in the PDF in Skim.
---

# Skim: selection <-> LaTeX source

Tool: `~/.claude/skills/skim/skim.py` (run it from the paper's folder). Everything acts on Skim's **front document**.

| Command | What it does |
|---|---|
| `skim.py where` | the selected text, its page(s), and the source `file:line` range (via SyncTeX) |
| `skim.py select "phrase"` | select the first occurrence of the phrase in the PDF and scroll to it; `--next` finds the next one after the current selection |
| `skim.py select "from" "to"` | select from the first occurrence of "from" through the next "to" (may cross pages) |
| `skim.py line intro2.tex 8` | forward SyncTeX: show and select what source line 8 of intro2.tex produced |
| `skim.py page 5` | show page 5 |
| `skim.py open [paper.pdf]` | open the PDF in Skim (default: the PDF of the main .tex in the current folder) |
| `skim.py reload` | reload the front document after a rebuild |

`select`, `line` and `page` bring Skim to the front; `select` and `line` then print what `where` prints.

## "What I've selected" / "this sentence"

When the user refers to a passage in the PDF without quoting it, run `skim.py where` first. Use the text it prints to
find the exact spot in the source file and line it names (the SyncTeX line is where that text starts and ends; a line
can hold a whole paragraph). If it says no text is selected, say so: don't guess from the page.

If `where` prints a NOTE that the .tex files changed since the PDF was built, the line numbers can be off: find the
text by searching the named file around that line.

## Navigating: "where is this defined?"

When the user asks where something is (defined, used, proved, first mentioned, cited) about the selection or a
named item ("Theorem 3"), run `skim.py where` if they selected something, then search the source: for notation,
look for its macro or symbol in `\newcommand`/`\def` and in the sentence that introduces it ("let ... denote",
"we write", "define"); for a result, its `\label` and every `\ref`/`\cref` to it. Then show the answer in the PDF
with `skim.py line <file> <line>` (or `select "phrase"`), so Skim scrolls there and selects it, and say in one line
what it is and where (section, page). For several hits ("where is this used?"), list them with page numbers and show
the first; "next" shows the next one. Don't change any file.

## "?": explain or rewrite the selection

A message that is just "?" (or "?" plus a few words, such as "? shorter" or "? is this right") is about the text
selected in Skim. Run `skim.py where`, read the passage in its source and the paragraphs around it, then:
- Explain it briefly: what it says, what its notation means, and why the claim holds or where that is shown.
- If it is unclear, wordy, ambiguous or wrong, propose a rewrite in the chat (old → new). Don't change the file.
  If the user then says "do it" (or similar), put the rewrite in as numbered proofread markup (`\PRdel`/`\PRadd`,
  then `proofread.py number`, as in the proofread skill), so it can be accepted or rejected by number.
- If the selection is a proofread edit or its `[n]` tag, explain why that edit was suggested.
- Words after the "?" steer the answer ("? shorter" wants a rewrite; "? why" wants an explanation).
If nothing is selected, say so.

## SyncTeX

Source lines need a `.synctex.gz` next to the PDF. Build with `latexmk -pdf -synctex=1 ...` whenever the user is
reading in Skim (it costs nothing). In an overleaf-sync folder, `*.synctex.gz` is local-only and never pushed.

After a rebuild, Skim reloads the PDF by itself, keeping the page, if its auto-reload setting is on
(`defaults read -app Skim SKAutoReloadFileUpdate` prints 1); otherwise it asks. `skim.py reload` reloads it either way.

## Notes

- Skim's find doesn't match across line breaks. `select "phrase"` falls back to a span from the phrase's first few
  words to its last few, and says so if the selected text isn't exactly the phrase. Quote the phrase as it reads in
  the PDF (no LaTeX), and keep it short or give a "from" "to" pair.
- Selecting text by hand needs Skim's **Text tool** (Tools > Text Tool). In the Select tool the pointer is an arrow
  that draws a rectangle, and `where` then sees no text. Setting it by script:
  `osascript -e 'tell application "Skim" to set tool of front document to text tool'`.
- Skim's AppleScript `join` command doesn't join selections; the script builds the range from character indices.
- The PDF in Overleaf's web viewer is a different thing: that needs a browser tab Claude can script.
