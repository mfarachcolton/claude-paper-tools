#!/usr/bin/env python3
"""Read or set the text selection in Skim and map it to the LaTeX source with SyncTeX.

  skim.py where                       selected text, its page(s), and the source file:line range
  skim.py select "phrase"             select the first occurrence of phrase (--next: the next one after the selection)
  skim.py select "from" "to"          select from the first occurrence of "from" through the next "to"
  skim.py line FILE.tex N             forward SyncTeX: show and select what source line N of FILE.tex produced
  skim.py page N                      show page N
  skim.py open [PDF]                  open PDF in Skim (default: the PDF of the main .tex in the current folder)
  skim.py reload                      reload the front document after a rebuild

Everything acts on Skim's front document. Source lines need a .synctex.gz next to the PDF
(build with `latexmk -pdf -synctex=1`).
"""
import os, pathlib, re, subprocess, sys

TEX = "/Library/TeX/texbin"
ENV = dict(os.environ, PATH=TEX + ":" + os.environ.get("PATH", ""))


def osa(script, *args):
    r = subprocess.run(["osascript", "-", *args], input=script, capture_output=True, text=True, timeout=60)
    if r.returncode:
        sys.exit("Skim: " + (r.stderr.strip() or "AppleScript failed"))
    return r.stdout.strip()


FRONT = '''
tell application "Skim"
	if (count of documents) = 0 then return "NODOC"
	set d to front document
	return POSIX path of (file of d as alias)
end tell'''


def front_pdf():
    p = osa(FRONT)
    if p == "NODOC":
        sys.exit("Skim has no document open.")
    return p


# Per page of the selection: page index, page height, and the rectangles of its first and last characters.
WHERE = '''
on rectText(r)
	return (item 1 of r as text) & "," & (item 2 of r as text) & "," & (item 3 of r as text) & "," & (item 4 of r as text)
end rectText
tell application "Skim"
	set d to front document
	set s to selection of d
	if s is {} or s is missing value then return "NONE"
	set out to ""
	set ps to obtain page for s
	if class of ps is not list then set ps to {ps}
	repeat with p in ps
		set ix to obtain integer for s on p
		if class of ix is not list then set ix to {ix}
		if (count of ix) > 0 then
			set r1 to obtain rectangle for (a reference to character (item 1 of ix) of text of p)
			set r2 to obtain rectangle for (a reference to character (item -1 of ix) of text of p)
			set out to out & "PAGE " & (index of p) & " " & (item 2 of (get bounds of p)) & " " & my rectText(r1) & " " & my rectText(r2) & linefeed
		end if
	end repeat
	return out & "TEXT" & linefeed & (obtain text for s)
end tell'''


def synctex_line(pdf, page, x, y):
    r = subprocess.run(["synctex", "edit", "-o", f"{page}:{x:.1f}:{y:.1f}:{pdf}"], capture_output=True, text=True, env=ENV)
    f = re.search(r"^Input:(.*)$", r.stdout, re.M)
    ln = re.search(r"^Line:(\d+)$", r.stdout, re.M)
    if not (f and ln):
        return None
    return os.path.relpath(os.path.normpath(f.group(1)), os.path.dirname(pdf)), int(ln.group(1))


def stale_warning(pdf):
    base = pathlib.Path(pdf).with_suffix("")
    sync = next((q for q in (base.with_suffix(".synctex.gz"), base.with_suffix(".synctex")) if q.exists()), None)
    if not sync:
        return "no SyncTeX file next to the PDF; build with `latexmk -pdf -synctex=1` to get source lines"
    pdf_t = os.path.getmtime(pdf)
    if os.path.getmtime(sync) < pdf_t - 5:
        return "the SyncTeX file is older than the PDF; line numbers may be off (rebuild with -synctex=1)"
    newer = [t.name for t in pathlib.Path(pdf).parent.glob("*.tex") if os.path.getmtime(t) > pdf_t + 1]
    if newer:
        return "edited since the PDF was built: " + ", ".join(sorted(newer)) + " (line numbers may be off)"
    return None


def where():
    pdf = front_pdf()
    out = osa(WHERE)
    if out == "NONE":
        print("No text selected in", pdf)
        return
    head, _, text = out.partition("TEXT\n")
    print("PDF:", pdf)
    print("TEXT:", " ".join(text.split()))
    for line in head.splitlines():
        _, page, height, r1, r2 = line.split()
        h = float(height)
        locs = []
        for r in (r1, r2):
            l, t, rr, b = map(float, r.split(","))
            loc = synctex_line(pdf, int(page), (l + rr) / 2, h - (t + b) / 2)
            if loc:
                locs.append(loc)
        if not locs:
            src = "unknown"
        elif locs[0][0] == locs[-1][0]:
            a, z = locs[0][1], locs[-1][1]
            src = f"{locs[0][0]}:{a}" + (f"-{z}" if z != a else "")
        else:
            src = f"{locs[0][0]}:{locs[0][1]} to {locs[-1][0]}:{locs[-1][1]}"
        print(f"PAGE {page}: {src}")
    w = stale_warning(pdf)
    if w:
        print("NOTE:", w)


SELECT = '''
on run argv
	set a to item 1 of argv
	set z to item 2 of argv
	set nxt to (item 3 of argv) is "next"
	tell application "Skim"
		activate
		set d to front document
		if nxt and (selection of d) is not {} then
			set s1 to find d text a from (selection of d)
		else
			set s1 to find d text a
		end if
		if s1 is missing value or s1 is {} then return "NOTFOUND " & a
		if z is "" then
			set s to s1
		else
			set s2 to find d text z from s1
			if s2 is missing value or s2 is {} then return "NOTFOUND " & z
			set p1 to obtain page for s1
			set p2 to obtain page for s2
			if class of p1 is list then set p1 to item 1 of p1
			if class of p2 is list then set p2 to item -1 of p2
			set i1 to item 1 of (obtain integer for s1 on p1)
			set i2 to item -1 of (obtain integer for s2 on p2)
			set k1 to index of p1
			set k2 to index of p2
			if k1 = k2 then
				set s to {a reference to characters i1 thru i2 of text of p1}
			else
				set s to {a reference to characters i1 thru -1 of text of p1}
				repeat with k from k1 + 1 to k2 - 1
					set end of s to a reference to characters 1 thru -1 of text of page k of d
				end repeat
				set end of s to a reference to characters 1 thru i2 of text of p2
			end if
		end if
		set selection of d to s
		go d to s
		-- leave a quarter of a page visible above the selection
		set pp to obtain page for (item 1 of s)
		if class of pp is list then set pp to item 1 of pp
		set r to obtain rectangle for (item 1 of s)
		set H to item 2 of (get bounds of pp)
		set t to (item 2 of r) + H / 4
		if t > H then set t to H
		go d to pp at {0, t}
		return "OK"
	end tell
end run'''


def norm(t):
    return re.sub(r"\s+", " ", t.replace("­", "")).strip()


def select(a, z="", nxt=False):
    front_pdf()
    r = osa(SELECT, a, z, "next" if nxt else "")
    if r.startswith("NOTFOUND") and not z:
        # Skim's find doesn't match across line breaks: retry as a span from the first to the last few words.
        w = a.split()
        if len(w) >= 4:
            k = min(3, len(w) // 2)
            r = osa(SELECT, " ".join(w[:k]), " ".join(w[-k:]), "next" if nxt else "")
            if r == "OK":
                got = osa('tell application "Skim" to return (obtain text for (selection of front document))')
                if norm(got) != norm(a):
                    print("Selected a span that is not exactly the phrase:", norm(got))
    if r.startswith("NOTFOUND"):
        sys.exit("Not found in the PDF: " + r[9:])
    where()


def line(tex, n):
    pdf = front_pdf()
    tex = os.path.abspath(tex)
    osa('''on run argv
	tell application "Skim"
		activate
		go front document to TeX line ((item 2 of argv) as integer) from (POSIX file (item 1 of argv)) with selecting
	end tell
end run''', tex, str(n))
    where()


def page(n):
    front_pdf()
    osa('''on run argv
	tell application "Skim"
		activate
		go front document to page ((item 1 of argv) as integer) of front document
	end tell
end run''', str(n))
    print("Showing page", n)


def open_pdf(pdf=None):
    if not pdf:
        mains = [p for p in sorted(pathlib.Path(".").glob("*.tex")) if "\\documentclass" in p.read_text(errors="replace")]
        if not mains:
            sys.exit("No main .tex here; give the PDF path.")
        pdf = str(mains[0].with_suffix(".pdf"))
    if not os.path.exists(pdf):
        sys.exit(f"{pdf} doesn't exist; build it first (latexmk -pdf -synctex=1).")
    subprocess.run(["open", "-a", "Skim", pdf], check=True)
    print("Opened", os.path.abspath(pdf), "in Skim")


def reload():
    front_pdf()
    osa('tell application "Skim" to revert front document')
    print("Reloaded", front_pdf())


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = argv[0], argv[1:]
    nxt = "--next" in rest
    rest = [x for x in rest if x != "--next"]
    if cmd == "where":
        where()
    elif cmd == "select" and 1 <= len(rest) <= 2:
        select(rest[0], rest[1] if len(rest) == 2 else "", nxt)
    elif cmd == "line" and len(rest) == 2:
        line(rest[0], int(rest[1]))
    elif cmd == "page" and len(rest) == 1:
        page(int(rest[0]))
    elif cmd == "open":
        open_pdf(rest[0] if rest else None)
    elif cmd == "reload":
        reload()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
