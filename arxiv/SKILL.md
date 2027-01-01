---
name: arxiv
description: Download arXiv PDFs and look up arXiv metadata. Use whenever an arXiv paper's PDF or abstract is needed (arxiv.org/abs/... or /pdf/... links, IDs like 2106.09685 or cs/0112017, CoRR entries from dblp).
model: sonnet
---

Get arXiv PDFs in this order; stop at the first that yields a real PDF.

## 1. Direct download (preferred: fastest, no browser)

```bash
curl -sSL -m 60 -A "Mozilla/5.0 (Macintosh)" -o "$dest/2106.09685.pdf" "https://arxiv.org/pdf/2106.09685"   # vN suffix ok
head -c 5 "$dest/2106.09685.pdf"    # must print %PDF- ; anything else (HTML, captcha, error page) = blocked
```
Metadata (title, authors, abstract, versions, DOI): `curl -s "https://export.arxiv.org/api/query?id_list=2106.09685"` (Atom XML).
Space requests at least 3 s apart; for several papers, run them sequentially in one background command.

## 2. Chrome fallback (if the direct download is blocked)

Triggers: the file isn't a PDF (bot check / captcha / "access denied" HTML), HTTP 403, or 429 persisting after a short wait.
Tell the user in one line that arXiv blocked the direct download and you're using Chrome.

1. Load the Claude in Chrome tools in one ToolSearch call (`tabs_context_mcp`, `tabs_create_mcp`, `navigate`,
   `javascript_tool`, `tabs_close_mcp`). Open a new tab in your group and navigate to `https://arxiv.org/abs/<id>`.
2. Save the PDF through Chrome's download (same-origin, so the filename is honoured). Don't pull PDF bytes through
   `javascript_tool`; they're far too large for the context.
   ```js
   for (const id of ["2106.09685"]) {
     const a = Object.assign(document.createElement("a"), {href: `/pdf/${id}`, download: `${id.replace("/", "_")}.pdf`});
     document.body.append(a); a.click(); a.remove(); await new Promise(r => setTimeout(r, 3000));
   }
   ```
3. Wait for the newest `~/Downloads/<id>*.pdf`. arXiv sets the name itself, usually with the version, e.g.
   `2106.09685v2.pdf`; old-style IDs use `_` for `/`; Chrome may add " (1)"; ignore `.crdownload` files. Check it starts with `%PDF-`,
   then move it to the destination. With several files, Chrome may ask once to allow multiple downloads: tell the user.
4. Close your tab when done.

If Chrome isn't connected either, tell the user both routes failed and give them the arxiv.org links.
The Safari dblp bridge is not used for arXiv: it only accepts dblp.org and only carries text.
Never try to solve or bypass a captcha.

## Where to put PDFs

Where the user says; otherwise `~/Downloads/arxiv/`. **Don't save PDFs inside an Overleaf-synced project folder
(`~/Overleaf/...`) unless asked**: the sync would push them to Overleaf. To read one, use the Read tool with `pages`.
