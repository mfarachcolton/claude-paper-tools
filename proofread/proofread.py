#!/usr/bin/env python3
"""Helper for the proofread skill: numbered red/blue suggestion markup in LaTeX.

  proofread.py setup <main.tex>            add the markup macros to the preamble (idempotent)
  proofread.py number [files/dirs]         number every unnumbered edit, in document order, continuing after the
                                           highest number already used; merges \\PRdel{a}\\PRadd{b} into \\PRrep[n]{a}{b}
  proofread.py list [N...] [files/dirs]    show pending edits (all, or the numbers given): number, file:line, old -> new
  proofread.py status [files/dirs]         count pending edits
  proofread.py accept all|N... [files]     keep the new (blue) text of those edits, drop their old (red) text
  proofread.py reject all|N... [files]     restore the old (red) text of those edits, drop their new (blue) text
  proofread.py selected                    which edit the text selected in Skim belongs to (needs the skim skill)
  proofread.py accept|reject selected      resolve that edit; if it isn't clear which one, list the candidates
      N is a number or a range (3 5-8 12). "all --except 4 9" resolves everything except 4 and 9, which stay
      pending. Notes (\\PRnote, and comment macros declared by "% proofread note macros: zs rob") are removed
      by either. When no markup is left, the macro block is removed too.

With no files, commands act on every .tex file under the current directory (in \\input order from the main file).
Markup: \\PRrep[n]{old}{new}  \\PRdel[n]{old}  \\PRadd[n]{new}  \\PRnote[n]{why}, and \\PRrepC / \\PRdelC (red without
strikeout, for math, \\cite, captions and other command arguments). Unnumbered markup ([n] omitted) also works.
"""
import pathlib
import re
import sys

BEGIN = "% >>> proofread macros (remove with: proofread.py accept|reject all)"
END = "% <<< proofread macros"
MACROS = r"""%s
\makeatletter
\@ifpackageloaded{xcolor}{}{\usepackage{xcolor}}
\@ifpackageloaded{ulem}{}{\usepackage[normalem]{ulem}}
\makeatother
\providecommand{\PRtag}[1]{\if\relax\detokenize{#1}\relax\else\mbox{\textsuperscript{\sffamily\bfseries\color{violet}[#1]}}\fi}
\providecommand{\PRadd}[2][]{\PRtag{#1}{\color{blue}#2}}
\providecommand{\PRdel}[2][]{\PRtag{#1}{\color{red}\sout{#2}}}
\providecommand{\PRdelC}[2][]{\PRtag{#1}{\color{red}#2}}
\providecommand{\PRrep}[3][]{\PRtag{#1}{\color{red}\sout{#2}}\,{\color{blue}#3}}
\providecommand{\PRrepC}[3][]{\PRtag{#1}{\color{red}#2}\,{\color{blue}#3}}
\providecommand{\PRnote}[2][]{\PRtag{#1}{\color{violet}\footnotesize\,[#2]\,}}
%s
""" % (BEGIN, END)

NAMES = ("PRrepC", "PRrep", "PRadd", "PRdelC", "PRdel", "PRnote")
# Co-author comment macros (e.g. \\zs{...}) are numbered and resolved like \\PRnote when the project declares
# them in a comment line:  % proofread note macros: zs rob martin   (each defined as \\newcommand{\\zs}[2][]{...})
NOTES = {"PRnote"}
DECL = re.compile(r"^%\s*proofread note macros:\s*(.*)$", re.M)


def compile_cmd():
    names = sorted(set(NAMES) | NOTES, key=len, reverse=True)
    return re.compile(r"\\(%s)(?![A-Za-z])\s*(?:\[(\d*)\])?\s*\{" % "|".join(names))


CMD = compile_cmd()


def load_note_macros(files):
    global CMD
    for p in files:
        for m in DECL.finditer(p.read_text(errors="replace")):
            NOTES.update(re.findall(r"[A-Za-z]+", m.group(1)))
    CMD = compile_cmd()


def closing_brace(s, i):
    """s[i] is just after an opening '{'; return the index of the matching '}'."""
    depth = 1
    while i < len(s):
        c = s[i]
        if c == "\\":
            i += 2
            continue
        if c == "%":  # skip a comment to end of line
            j = s.find("\n", i)
            i = len(s) if j < 0 else j + 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unbalanced braces")


def parse(s):
    """Top-level markup items: dicts with name, num (int or None), args (list of str), start, end."""
    items, i = [], 0
    while True:
        m = CMD.search(s, i)
        if not m:
            return items
        name, args, k = m.group(1), [], m.end()
        for a in range(2 if name.startswith("PRrep") else 1):
            if a:  # second argument of \PRrep
                while k < len(s) and s[k] in " \t\n":
                    k += 1
                if not s.startswith("{", k):
                    raise ValueError("\\%s needs two arguments" % name)
                k += 1
            j = closing_brace(s, k)
            args.append(s[k:j])
            k = j + 1
        num = int(m.group(2)) if m.group(2) else None
        items.append(dict(name=name, num=num, args=args, start=m.start(), end=k))
        i = k


def strip_inner(t):
    """Text with any (accidentally nested) markup removed, keeping new text."""
    return resolve_all(t, accept=True)


def resolution(item, accept):
    """Replacement text for one resolved item."""
    name, args = item["name"], item["args"]
    if name in NOTES:
        return ""
    if name.startswith("PRrep"):
        return strip_inner(args[1] if accept else args[0])
    if name == "PRadd":
        return strip_inner(args[0]) if accept else ""
    return "" if accept else strip_inner(args[0])  # PRdel, PRdelC


def apply(s, chosen, accept):
    """Resolve the parsed items for which chosen(item) is true."""
    out, i = [], 0
    for it in parse(s):
        if not chosen(it):
            continue
        out.append(s[i:it["start"]])
        rep = resolution(it, accept)
        if not rep and out[-1].endswith(" ") and (it["end"] == len(s) or s[it["end"]] in " .,;:)"):
            out[-1] = out[-1][:-1]  # don't leave a double space or a space before punctuation
        out.append(rep)
        i = it["end"]
    out.append(s[i:])
    return "".join(out)


def resolve_all(s, accept):
    return apply(s, lambda it: True, accept)


def strip_macros(s):
    return re.sub(r"\n?% >>> proofread macros.*?" + re.escape(END) + r"\n?", "\n", s, flags=re.S)


def tex_files(paths):
    """Files to act on. With no paths: the main file and its \\input/\\include tree, then any other .tex files."""
    if paths:
        out = []
        for p in map(pathlib.Path, paths):
            out += sorted(p.rglob("*.tex")) if p.is_dir() else [p]
        return [p for p in out if ".git" not in p.parts]
    every = [p for p in sorted(pathlib.Path(".").rglob("*.tex")) if ".git" not in p.parts]
    mains = [p for p in every if "\\documentclass" in p.read_text(errors="replace")]
    order = []

    def visit(p):
        if p in order or not p.exists():
            return
        order.append(p)
        body = re.sub(r"(?<!\\)%.*", "", p.read_text(errors="replace"))
        for m in re.finditer(r"\\(?:input|include|subfile)\s*\{([^}]+)\}", body):
            q = pathlib.Path(m.group(1).strip())
            visit(q if q.suffix == ".tex" else q.with_suffix(q.suffix + ".tex") if q.suffix else q.with_suffix(".tex"))

    for p in mains:
        visit(p)
    return order + [p for p in every if p not in order]


def parse_numbers(tokens):
    nums = set()
    for t in tokens:
        for part in t.split(","):
            part = part.strip()
            if not part:
                continue
            a, _, b = part.partition("-")
            if not a.isdigit() or (b and not b.isdigit()):
                raise ValueError(part)
            nums.update(range(int(a), int(b or a) + 1))
    return nums


def split_args(args):
    """Separate edit numbers / 'all' / '--except' from file arguments."""
    nums, files, every, excl, mode = [], [], False, [], "nums"
    for a in args:
        if a == "all":
            every = True
        elif a in ("--except", "except", "but"):
            mode = "except"
        elif re.fullmatch(r"[\d,\-]+", a):
            (excl if mode == "except" else nums).append(a)
        else:
            files.append(a)
    return every, parse_numbers(nums), parse_numbers(excl), files


def line_of(s, k):
    return s.count("\n", 0, k) + 1


def short(t, n=70):
    t = " ".join(t.split())
    return t if len(t) <= n else t[: n - 1] + "…"


def describe(it):
    a = it["args"]
    if it["name"].startswith("PRrep"):
        return f"replace  “{short(a[0])}” → “{short(a[1])}”"
    if it["name"] == "PRadd":
        return f"insert   “{short(a[0])}”"
    if it["name"] in NOTES:
        who = "" if it["name"] == "PRnote" else "\\" + it["name"] + " "
        return f"note     {who}[{short(a[0], 100)}]"
    return f"delete   “{short(a[0])}”"


def cmd_number(files):
    texts = {p: p.read_text(errors="replace") for p in files}
    used = [it["num"] for s in texts.values() for it in parse(s) if it["num"] is not None]
    nxt = max(used, default=0) + 1
    count = 0
    for p, s in texts.items():
        items = parse(s)
        if not any(it["num"] is None for it in items):
            continue
        out, i, k = [], 0, 0
        while k < len(items):
            it = items[k]
            out.append(s[i:it["start"]])
            i = it["end"]
            if it["num"] is not None:
                out.append(s[it["start"]:it["end"]])
                k += 1
                continue
            nm, a = it["name"], it["args"]
            nxt_it = items[k + 1] if k + 1 < len(items) else None
            if (nm in ("PRdel", "PRdelC") and nxt_it and nxt_it["name"] == "PRadd" and nxt_it["num"] is None
                    and s[it["end"]:nxt_it["start"]] == ""):
                rep = "PRrepC" if nm == "PRdelC" else "PRrep"
                out.append(f"\\{rep}[{nxt}]{{{a[0]}}}{{{nxt_it['args'][0]}}}")
                i = nxt_it["end"]
                k += 2
            elif nm.startswith("PRrep"):
                out.append(f"\\{nm}[{nxt}]{{{a[0]}}}{{{a[1]}}}")
                k += 1
            else:
                out.append(f"\\{nm}[{nxt}]{{{a[0]}}}")
                k += 1
            nxt += 1
            count += 1
        out.append(s[i:])
        p.write_text("".join(out))
    print(f"Numbered {count} edits." if count else "Every edit already has a number.")
    if used and len(set(used)) != len(used):
        dup = sorted({n for n in used if used.count(n) > 1})
        print("WARNING: these numbers are used more than once: " + ", ".join(map(str, dup)))


# ---- "selected": the edit that the text selected in Skim belongs to -------------------------------------------
SKIM = pathlib.Path.home() / ".claude/skills/skim/skim.py"


def words(t):
    import unicodedata
    t = unicodedata.normalize("NFKC", t).replace("\u00ad", "")
    return [w.lower() for w in re.findall(r"[A-Za-z]{2,}", t)]


def detex(t):
    t = re.sub(r"\\(?:cite|ref|eqref|label|url)\*?(?:\[[^\]]*\])?\{[^}]*\}", " ", t)
    t = re.sub(r"\\[A-Za-z]+\*?", " ", t)
    return t


def bigrams(ws):
    return set(zip(ws, ws[1:])) if len(ws) > 1 else {(w,) for w in ws}


def skim_selection():
    """(pdf dir, selected text, [(path, first line, last line)]) from the skim skill, or exit with its message."""
    import subprocess
    if not SKIM.exists():
        sys.exit("The skim skill isn't installed (~/.claude/skills/skim/skim.py).")
    out = subprocess.run([sys.executable, str(SKIM), "where"], capture_output=True, text=True).stdout
    pdf = re.search(r"^PDF: (.*)$", out, re.M)
    text = re.search(r"^TEXT: (.*)$", out, re.M)
    if not (pdf and text):
        sys.exit(out.strip() or "Couldn't read Skim's selection.")
    base = pathlib.Path(pdf.group(1)).parent
    spans = []
    for m in re.finditer(r"^PAGE \d+: (.*)$", out, re.M):
        for part in m.group(1).split(" to "):
            q = re.fullmatch(r"(.+?):(\d+)(?:-(\d+))?", part.strip())
            if q:
                spans.append((base / q.group(1), int(q.group(2)), int(q.group(3) or q.group(2))))
    return base, text.group(1), spans


def find_selected():
    """Return (number or None, candidate rows, selected text). A row: (score, num, path, line, item)."""
    base, text, spans = skim_selection()
    tags = {int(n) for n in re.findall(r"\[(\d+)\]", text)}
    sel = words(re.sub(r"\[\d+\]", " ", text))
    want = bigrams(sel)
    files = {p.resolve() for p, *_ in spans} or {q.resolve() for q in tex_files([])}
    rows = []
    for f in files:
        s = f.read_text(errors="replace")
        lo = min((a for p, a, _ in spans if p.resolve() == f), default=None)
        hi = max((b for p, _, b in spans if p.resolve() == f), default=None)
        for it in parse(s):
            if it["num"] is None:
                continue
            a, b = line_of(s, it["start"]), line_of(s, it["end"])
            near = lo is not None and a <= hi + 3 and b >= lo - 3
            ws = words(detex(" ".join(it["args"])))
            score = len(want & (bigrams(ws) if len(sel) > 1 else {(w,) for w in ws}))
            rows.append((score + (0.5 if it["num"] in tags else 0), near, it["num"], f, a, it))
    # First test: the selected text, letters only, lies inside exactly one edit's text (this also handles a
    # selection that starts or ends in the middle of a word).
    flat = " ".join(sel)
    if flat:
        inside = [r for r in rows if flat in " ".join(words(detex(" ".join(r[5]["args"]))))]
        near = [r for r in inside if r[1]] or inside
        if len({r[2] for r in near}) == 1:
            sc, _, n, f, ln, it = near[0]
            return n, [(sc, n, f, ln, it)], text
    if not want:  # only a number tag like "[102]" is selected
        hit = [(sc, n, f, ln, it) for sc, _, n, f, ln, it in rows if n in tags]
        nums = {r[1] for r in hit}
        return (nums.pop() if len(nums) == 1 else None), hit[:5], text
    # Prefer edits on the lines SyncTeX names; fall back to the whole file when the source moved since the build.
    pool = [r for r in rows if r[1] and r[0] >= 1] or [r for r in rows if r[0] >= 1]
    pool.sort(key=lambda r: -r[0])
    cands = [(sc, n, f, ln, it) for sc, _, n, f, ln, it in pool[:5]]
    if cands and cands[0][0] >= max(1, len(want) / 2) and (len(cands) == 1 or cands[0][0] > cands[1][0]):
        return cands[0][1], cands, text
    return None, cands, text


def show_selected(num, cands, text):
    print(f"Selected in Skim: “{short(text, 90)}”")
    if num is not None:
        print(f"MATCH {num}")
    else:
        print("NO CLEAR MATCH" + (": candidates" if cands else " (the selection isn't inside a pending edit)"))
    for sc, n, f, ln, it in cands:
        try:
            f = f.relative_to(pathlib.Path.cwd().resolve())
        except ValueError:
            pass
        print(f"{n:>4}  {f}:{ln}  {describe(it)}")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in {"setup", "number", "list", "status", "accept", "reject", "selected"}:
        sys.exit(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "selected" or (cmd in ("accept", "reject") and "selected" in args):
        load_note_macros(tex_files([]))
        num, cands, text = find_selected()
        if cmd == "selected" or num is None:
            show_selected(num, cands, text)
            if num is None and cmd != "selected":
                sys.exit("Nothing changed: say which number.")
            return
        print(f"Selected in Skim: “{short(text, 90)}” → edit {num}")
        args = [str(num) if a == "selected" else a for a in args]
    if cmd == "setup":
        if len(args) != 1:
            sys.exit("usage: proofread.py setup <main.tex>")
        p = pathlib.Path(args[0])
        s = p.read_text()
        if BEGIN in s:
            print(f"{p}: macros already present")
            return
        if "% >>> proofread macros" in s:  # macros from an older version: replace them
            s = re.sub(r"% >>> proofread macros.*?" + re.escape(END) + r"\n?", "", s, flags=re.S)
        k = s.find("\\begin{document}")
        if k < 0:
            sys.exit(f"{p}: no \\begin{{document}}; give the main file")
        p.write_text(s[:k] + MACROS + s[k:])
        print(f"{p}: added proofread macros")
        return
    try:
        every, nums, excl, paths = split_args(args)
    except ValueError as e:
        sys.exit(f"not an edit number or range: {e}")
    files = tex_files(paths)
    load_note_macros(tex_files([]) + [f for f in files if f not in tex_files([])])
    try:
        if cmd == "number":
            return cmd_number(files)
        if cmd in ("list", "status"):
            rows, unnumbered = [], 0
            for p in files:
                s = p.read_text(errors="replace")
                for it in parse(s):
                    if it["num"] is None:
                        unnumbered += 1
                    if not nums or it["num"] in nums:
                        rows.append((it["num"] if it["num"] is not None else 10**9, p, line_of(s, it["start"]), it))
            if not rows:
                print("No proofread markup found." if not nums else "No pending edits with those numbers.")
                return
            if cmd == "status":
                kinds = {}
                for *_, it in rows:
                    k = "note" if it["name"] in NOTES else "edit"
                    kinds[k] = kinds.get(k, 0) + 1
                nn = sorted(r[0] for r in rows if r[0] < 10**9)
                print(f"{kinds.get('edit', 0)} edits and {kinds.get('note', 0)} notes pending"
                      + (f" (numbers {nn[0]}–{nn[-1]})" if nn else "")
                      + (f"; {unnumbered} unnumbered (run: proofread.py number)" if unnumbered else ""))
                return
            for n, p, ln, it in sorted(rows, key=lambda r: (r[0], str(r[1]), r[2])):
                print(f"{'—' if n == 10**9 else n:>4}  {p}:{ln}  {describe(it)}")
            return
        # accept / reject
        if not every and not nums:
            sys.exit(f"Say which edits: proofread.py {cmd} all | {cmd} 3 5-8 | {cmd} all --except 4")
        accept = cmd == "accept"

        def chosen(it):
            if every:
                return it["num"] not in excl
            return it["num"] in nums

        done, found, pending = [], set(), {}
        for p in files:
            s = p.read_text(errors="replace")
            items = parse(s)
            if not items and BEGIN not in s:
                continue
            hit = [it for it in items if chosen(it)]
            found.update(it["num"] for it in hit)
            pending[p] = (s, apply(s, chosen, accept), hit)
        # Remove the macro block only when no markup is left in ANY file: the macros live in the
        # main file, which usually has no markup of its own while \input files still do.
        others = [q for q in tex_files([]) if q not in pending]
        left_anywhere = any(parse(new) for _, new, _ in pending.values()) or any(
            parse(q.read_text(errors="replace")) for q in others)
        for p, (s, new, hit) in pending.items():
            if not left_anywhere:
                new = strip_macros(new)
            if new != s:
                p.write_text(new)
                done += hit
        missing = sorted(nums - found) if not every else []
        if done:
            ids = sorted({it["num"] for it in done if it["num"] is not None})
            label = ", ".join(map(str, ids)) if ids and not every else ("all" if every else "")
            print(f"{cmd.capitalize()}ed {label}"
                  + (f" except {', '.join(map(str, sorted(excl)))}" if every and excl else "")
                  + f" ({len(done)} item{'s' * (len(done) != 1)}).")
        if missing:
            print("Not found (already resolved?): " + ", ".join(map(str, missing)))
        if not done and not missing:
            print("Nothing to " + cmd + ".")
        left = sum(len(parse(p.read_text(errors="replace"))) for p in files)
        print(f"{left} item{'s' * (left != 1)} still pending." if left else "No markup left; macro block removed.")
    except ValueError as e:
        sys.exit(f"Markup error: {e}. Fix it by hand; nothing was changed in the file with the error.")


if __name__ == "__main__":
    main()
