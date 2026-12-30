# dblp-bridge

dblp.org serves an Anubis proof-of-work page to anything that isn't a real browser, so curl/WebFetch get
"Making sure you're not a bot!". Your Safari passes it automatically. This lets Claude borrow that tab.

```
claude --(shell)--> ~/ClaudeTools/dblp-bridge/dblp --HTTP--> broker on 127.0.0.1:8765 <--long-poll-- Tampermonkey script in a dblp.org tab
                                                                                          (fetch() same-origin, posts text back)
```

## One-time setup
1. Run `~/ClaudeTools/dblp-bridge/dblp install` (opens the script in Safari; Tampermonkey offers to install it).
   If it only shows text: Tampermonkey > Create new script > paste `dblp-bridge.user.js`.
2. First time it runs, Tampermonkey asks to allow connecting to `127.0.0.1`: choose "Always allow".
3. Safari > Settings > Extensions: make sure Tampermonkey has "Always allow on dblp.org" (Safari's per-site permission).

## Day to day
Nothing. Claude runs `~/ClaudeTools/dblp-bridge/dblp bib <key>` (via the `dblp` skill in `~/.claude/skills/dblp`).
The tool auto-starts the broker and, if no dblp tab is connected, opens one in the background. A small dot at the
bottom-right of dblp pages shows state (green = connected, amber = fetching, red = broker down).

## `/dblp`: convert a whole LaTeX project
Type `/dblp` (no arguments) in Claude Code inside a LaTeX project. Claude finds every cited key, matches each paper on
dblp (preferring the journal version over the conference one, and either over CoRR), rewrites the `\cite` keys to
`DBLP:...` keys, writes a sorted `refs.bib` with only the cited entries (replacing the old .bib), rebuilds with
`latexmk`, and reports an old-key → DBLP-key table plus anything it couldn't match.

Every entry imported from dblp, whether via `/dblp` or a one-off lookup, is cleaned up first:
- booktitles lose the location and dates; no `month` field;
- fields are pruned by `prune_fields.py` (installed in `~/.claude/skills/dblp/`): articles keep
  author/title/journal/volume/number/pages/year/doi, conference papers keep author/title/booktitle/year/doi
  (no pages/volume/series), and `url` stays only when there's no doi;
- author names, math in titles (`$...$`), Title Case and `{}`-protected acronyms are fixed by hand.

The rules live in `SKILL.md`; edit them there and re-run the setup `.command`.

## Notes
- Only `https://dblp.org/` URLs are accepted by both the broker and the userscript; the broker rejects other Host headers.
- Requests are spaced 1.5 s apart; 429s are retried using Retry-After. Cache: `~/.cache/dblp-bridge` (bib 30 d, search 1 d).
- Safari throttles background tabs, which only adds latency. Keep the tab in a window of its own if it feels slow.
- A background tab can hang in mid-request (amber dot). It holds the one-tab-at-a-time lock, so new dblp tabs wait behind it
  (grey dot). The tool reloads such a tab by itself; it touches only `https://dblp.org/` home-page tabs.
- Broker exits after 4 h idle; log at `~/.cache/dblp-bridge/server.log`. Env: `DBLP_BRIDGE_PORT`, `DBLP_BROWSER`.
- Automatic fallback: if the bridge errors twice, the skill tells Claude to switch to Claude in Chrome (open a dblp.org tab
  in Chrome, fetch `/rec/<key>.bib` and the search API from it). Slower and uncached, but needs no userscript. It only
  works while Chrome is open with the Claude extension signed in.
