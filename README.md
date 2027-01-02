# Claude Code tools for writing papers

Tools for writing LaTeX papers with [Claude Code](https://claude.com/claude-code). They are designed to minimize
the amount of direct typing and to drive all writing through Claude: you read the PDF, point at what you want
changed, and tell Claude what to do. You edit your Overleaf projects locally and they stay synchronized with Overleaf.

- **Skim.** Select text in the PDF in [Skim](https://skim-app.sourceforge.io) and say "fix this sentence": Claude
  finds the .tex file and line through SyncTeX.
- **?** Select text and type just `?` to get it explained, or rewritten if it reads badly.
- **Proofreading with numbered edits.** `/proofread` marks suggestions in the paper: deletions in red, insertions in
  blue, each numbered. Accept or reject them in the chat with `a 32`, `r 47`, `a 3-7`, `accept all except 4`.
- **dblp.** `/dblp` replaces a paper's citations with cleaned-up dblp BibTeX (dblp blocks scripts, so lookups go
  through your browser).
- **Polish.** `/polish` takes a theory paper from draft to submission quality: it checks and shortens every proof,
  removes extra notation, searches the literature, and proofreads. It reports every statement that changed.
- **What to prove next.** `/updo` writes `research-plan.md`: for each paper, the theorems that would move it to a
  stronger venue, how to attack them, and what to try first.
- **Taking stock.** `/reeval` referees new results, puts the ones that survive into the papers, proposes merging or
  splitting papers (it asks first), and reassesses venues in a publication plan.
- **Area style.** `/area-style` restructures a paper the way the best-written papers in its area are written (guides for
  economics and computation, and for automata and games), without changing any claim.
- **PODS and SPAA introductions.** `/pods-intro` and `/spaa-intro` adapt an algorithms introduction to those
  conferences without inventing motivation, as numbered edits you accept or reject.
- **Review co-authors' changes.** `/overleaf-review` marks what changed on Overleaf in red and blue and fact-checks the
  new text for made-up citations and claims.
- **Run a task on API credits.** `/api <task>` gathers the context, sends the task to a separate Claude that is
  billed to your own Claude API key, with a spending cap, and reports back. Your project is left unchanged unless you
  ask otherwise.
- **Console** (macOS). A small local page at http://localhost:8790/: weather, this Mac's CPU load and memory
  pressure, your Claude plan usage and API credit, and the first table of your publication plan. Install it by
  itself: `curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-console.sh | sh`
- **Overleaf sync.** Your Overleaf projects live as git clones in `~/Overleaf` and stay synchronized with Overleaf
  both ways, so you work locally and co-authors see the changes on Overleaf seconds later.

## Install

Paste this into Claude Code:

> Install the paper-writing tools from https://github.com/mfarachcolton/claude-paper-tools and follow INSTALL.md there.

Claude clones this repository and walks you through the rest. Or run this in Terminal (it also updates):

```
curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install.sh | sh
```
 Linux works too, after Claude adapts the Mac-only parts (see
[INSTALL.md](INSTALL.md)). Overleaf sync needs an Overleaf plan with
[Git integration](https://www.overleaf.com/learn/how-to/Git_integration).

For only the dblp skill, paste *"Install only the dblp skill from https://github.com/mfarachcolton/claude-paper-tools, following Only dblp in INSTALL.md there"* into Claude Code, or run:

```
curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-dblp.sh | sh
```

For only the api skill, paste *"Install only the api skill from https://github.com/mfarachcolton/claude-paper-tools, following Only api in INSTALL.md there"* into Claude Code, or run:

```
curl -fsSL https://raw.githubusercontent.com/mfarachcolton/claude-paper-tools/main/install-api.sh | sh
```

To update later, tell Claude: *"Update the paper tools in ~/ClaudePaperTools."*

## Workflow for a research project

1. **Research:** work on a problem with Claude in the project's folder, keeping results in notes there.
2. **Evaluate:** `/reeval` checks the results, writes them into papers, and makes a publication plan.
3. **Upgrade:** `/updo` says what to try to prove next. Work on it (step 1), then `/reeval` again. Repeat.
4. **Polish:** `/polish` when the results have settled, then read the proofs yourself.

## Notes

- The proofreading style in `proofread/style.md` was distilled from Martín Farach-Colton's best-written papers.
  Edit it to make it your own, then run the installer again.
- Your Overleaf token and cookie are kept only in `~/.overleaf-sync/secrets.env` (and in iCloud Drive >
  OverleafSync if you use iCloud). Nothing here sends them anywhere but Overleaf.
- The dblp bridge listens only on 127.0.0.1 and fetches only from dblp.org.

## License

MIT. See [LICENSE](LICENSE).
