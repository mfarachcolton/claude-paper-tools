---
name: dblp
description: Get BibTeX entries or search publications on dblp.org, and convert a LaTeX project's citations to cleaned-up dblp entries. Invoked as `/dblp` with no arguments, it converts every citation in the current project to DBLP keys and cleaned dblp BibTeX. dblp blocks WebFetch/curl (Anubis bot check), so use the local `dblp` bridge that fetches through the user's own Safari. Use whenever a dblp entry, dblp BibTeX key, or publication lookup is needed.
model: sonnet
---

Never WebFetch/curl dblp.org directly; it returns a bot-check page. Use `~/ClaudeTools/dblp-bridge/dblp`
(a Python script; it auto-starts a local broker and opens a background Safari tab if needed):

```bash
~/ClaudeTools/dblp-bridge/dblp bib conf/stoc/Naor96 journals/jacm/Foo99   # BibTeX by dblp key (DBLP: prefix or dblp URL also fine)
~/ClaudeTools/dblp-bridge/dblp search "history independent hash table" -n 5          # key, year, venue, authors, title
~/ClaudeTools/dblp-bridge/dblp search "exact title words" -n 2 --bib                 # search + BibTeX of each hit
~/ClaudeTools/dblp-bridge/dblp get "https://dblp.org/search/publ/api?q=...&format=json"   # raw fetch of any dblp.org URL
~/ClaudeTools/dblp-bridge/dblp status
```

- Results are cached in ~/.cache/dblp-bridge; requests are throttled, so batch keys in one `bib` call.
- To find a paper: `search` first, confirm the hit's title/authors/year match, then `bib <key>`.
- Keep the `DBLP:` key unless the project uses another convention; don't invent fields. Always apply the **Cleanup** rules below before an entry goes into a .bib.
- If the bridge says no tab is connected, look before asking the user about Tampermonkey: the usual cause is a background
  dblp tab that hangs in mid-request and blocks the others, and the tool reloads such tabs by itself. The dot at the bottom
  right of a dblp tab shows its state: green = connected, amber = stuck in a request, grey = waiting behind another tab.
- If the bridge fails, retry once; if it fails again, switch to the **Chrome fallback** below for the rest of the task. Never try to get around the bot check any other way (no curl/WebFetch tricks).

## Chrome fallback (when the Safari bridge errors)

Triggers: "no dblp.org tab connected", "returned dblp's bot-check page", broker/connection errors, or timeouts, still failing
after one retry. Tell the user in one line that the Safari bridge failed (quote the error) and that you're using Chrome.

1. Load the Claude in Chrome tools in one ToolSearch call (`tabs_context_mcp`, `tabs_create_mcp`, `navigate`,
   `javascript_tool`, `tabs_close_mcp`). Get context with `tabs_context_mcp` (createIfEmpty), open a new tab and
   navigate it to `https://dblp.org/` (Chrome passes the bot check like any real browser; wait for the page to load).
2. Fetch same-origin from that tab with `javascript_tool`, many requests per call, spaced ~1.5 s apart:
   ```js
   const sleep = ms => new Promise(r => setTimeout(r, ms)), out = {};
   for (const k of ["conf/stoc/Naor96", "journals/jacm/Foo99"]) {          // BibTeX by key
     out[k] = await fetch(`https://dblp.org/rec/${k}.bib`).then(r => r.text()); await sleep(1500); }
   out
   ```
   Search: `https://dblp.org/search/publ/api?q=<urlencoded words>&format=json&h=5`. From each hit's
   `result.hits.hit[].info` keep only key, title, authors, venue, year; don't dump the raw JSON.
   If a response is HTML containing "Making sure you're not a bot", reload the tab, wait, and retry once.
3. Then continue exactly as with the bridge (confirm matches, **Cleanup**, `prune_fields.py`, etc.). Write entries to
   files with the normal file tools; nothing is cached, so fetch each key once.
4. Close your tab when done. Afterwards tell the user how to fix Safari (Tampermonkey enabled in Safari → Settings →
   Extensions, the "dblp bridge" script enabled and allowed on dblp.org, green dot on dblp.org; reinstall with
   `~/ClaudeTools/dblp-bridge/dblp install`; see ~/ClaudeTools/dblp-bridge/README.md).

If Chrome isn't connected either (tools missing, or "Claude in Chrome is not connected"), stop and tell the user both
routes failed: give the Safari fix above and ask them to open Chrome and sign in to the Claude side panel.
Subagents may not have the Chrome tools: if one hits a bridge error, it should report back so the main session does the
Chrome fetches.

## Cleanup — required for every entry imported from dblp

Before adding an entry to a project's .bib, clean it (keep the `DBLP:` key; never invent data):

1. **Conference booktitles:** strip the location and the conference dates, keeping only the venue name and year,
   e.g. `Proceedings of the 2019 International Conference on Management of Data, {SIGMOD} Conference 2019`
   (drop `Amsterdam, The Netherlands, June 30 - July 5, 2019`, `online conference [Portland, OR, USA]`, etc.).
   Do not add a `month` field. The `year` field stays.
1b. **Minimal fields:** keep only what identifies the paper unambiguously. Run
   `~/.claude/skills/dblp/prune_fields.py <file.bib>` (rewrites in place), which keeps
   - article: author, title, journal, volume, number, pages, year, doi
   - inproceedings: author, title, booktitle, year, doi — **no volume, series or pages for conference papers**
     (including LIPIcs-style article numbers like `64:1--64:18`)
   - url only when there is no doi.
   This drops editor, publisher (e.g. `Schloss Dagstuhl ...`), series, address, month, timestamp, biburl, bibsource.
   BibTeX "empty publisher/address" warnings from ACM-Reference-Format afterwards are expected and harmless.
2. **Spelling:** check author names (diacritics such as `G{\ae}de`, `f{\"{u}}r`; hyphenated surnames like `Farach{-}Colton`),
   title words, and publisher names; fix typos and ASCII-ified names. Use `--` for dashes in publisher names.
3. **Math in titles:** typeset math properly in `$...$`, e.g. B$^{\varepsilon}$-trees, $k$-NN, $O(\log n)$, $\epsilon$ —
   not plain-text or Unicode stand-ins (`Bε-tree`, `B^epsilon`, `\textbackslash(\epsilon\textbackslash)`).
4. **Capitalization:** put titles in Title Case (capitalize the words after a colon and hyphenated parts, e.g. `Data-Aware`,
   `Worst-Case`; keep short articles/prepositions/conjunctions lowercase), and protect anything that must keep its case
   with braces: acronyms and system names (`{PGM}`, `{ALEX}`, `{LiBox}`, `{FITing-Tree}`), single capital letters
   (`{B}-Trees`, `{A}` after a colon), proper nouns.
5. Rebuild the paper and check the .blg/.log for new BibTeX errors or undefined citations.

## `/dblp` with no arguments: convert the whole project

Converting a whole project is routine: if the session is on a model larger than Sonnet, give it to one subagent started
with `model: "sonnet"`, told to read this file, and check its result.

When the user runs `/dblp` alone (or asks to "dblp-ify" the citations), do the whole conversion in the current LaTeX project:

1. **Inventory.** Find the main .tex (the one with `\bibliography`/`\addbibresource`) and the .bib file(s) it uses. Collect every
   citation key from all .tex files (`\cite`, `\citep`, `\citet`, `\citeauthor`, `\nocite`, …, including multi-key cites).
   Keys already of the form `DBLP:...` only need the cleanup check.
2. **Look up.** For each non-DBLP key, take title/authors/year from its existing .bib entry (or infer from the key if the entry
   is missing) and `search` dblp. Confirm title, authors and year match. Run searches in the background and batch them; the bridge is slow.
3. **Prefer journal versions.** If a paper has both a conference and a journal version (ignore CoRR/arXiv), use the journal one;
   use the conference version only when no journal version exists. Use a CoRR entry only if nothing else exists.
   Several old keys for the same paper (e.g. arXiv + conference) all map to the one chosen DBLP key.
4. **Download** all chosen entries with a single `bib` call, apply the **Cleanup** rules above to each entry.
5. **Replace keys** in every .tex file (whole-word replacement, including inside multi-key `\cite{a,b}`).
6. **Bib file.** Write `refs.bib` containing only the cited DBLP entries, sorted by key; delete the old .bib file(s) it replaces
   and point `\bibliography{...}` (including commented-out variants) at `refs`. If the user has asked for a different name, use that.
   Keep any entry dblp doesn't have (books, datasets, websites) and report it, but clean it the same way.
7. **Verify.** Rebuild (`latexmk -pdf`), confirm no undefined citations and no new BibTeX errors, and check every cited key resolves.
8. **Report** a table old key(s) → DBLP key, plus anything you couldn't match, any judgment calls (e.g. arXiv mapped to the published
   version), and which entries changed during cleanup.

In an overleaf-sync folder, push right after editing: `~/.overleaf-sync/bin/overleaf-sync sync .`, then check that ~/.overleaf-sync/sync.log says "pushed to Overleaf" (if it's busy or stuck, commit and push with git yourself). Don't wait for the background sync.
