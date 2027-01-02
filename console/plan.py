"""The first table of a publication plan (a LaTeX file), as plain text for the console."""
import glob, os, re


def text(s):
    """LaTeX fragment -> plain text. Enough for the tables in a publication plan."""
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = s.replace("\\\\", " ").replace("~", " ").replace("``", "\u201c").replace("''", "\u201d")
    s = s.replace("---", "\u2014").replace("--", "\u2013")
    s = re.sub(r"\\\"\{?([aouAOU])\}?", lambda m: dict(zip("aouAOU", "\u00e4\u00f6\u00fc\u00c4\u00d6\u00dc"))[m.group(1)], s)
    s = re.sub(r"\\(addlinespace|midrule|toprule|bottomrule|smallskip|medskip|noindent|centering|newline|small)\b", " ", s)
    s = re.sub(r"\\(log|ln|max|min)(?![a-zA-Z])", r" \1 ", s)
    s = re.sub(r"\\(?:cdot|times)\b", "\u00b7", s)
    s = re.sub(r"\\(?:ge|geq)\b", "\u2265", s)
    s = re.sub(r"\\(?:le|leq)\b", "\u2264", s)
    for _ in range(3):
        s = re.sub(r"\\(?:emph|textbf|textit|texttt|mathrm|text)\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\([%&$#_])", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+\*?", "", s)
    s = s.replace("\\ ", " ").replace("\\,", " ").replace("$", "").replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", s).strip()


def find(path):
    if path:
        return os.path.expanduser(path)
    found = glob.glob(os.path.expanduser("~/Overleaf/*/publication-plan*.tex"))
    return max(found, key=os.path.getmtime) if found else None


def first_table(path=None):
    path = find(path)
    if not path or not os.path.exists(path):
        return {"error": "No publication plan found yet. It is read from publication-plan.tex in your Overleaf folder (~/Overleaf)."}
    with open(path, encoding="utf-8") as f:
        src = re.sub(r"(?<!\\)%.*", "", f.read())
    begin = re.search(r"\\begin\{(tabularx?|longtable)\}", src)
    if not begin:
        return {"error": "The publication plan has no table."}
    end = src.index("\\end{%s}" % begin.group(1), begin.end())
    body = src[begin.end():end]
    body = body[body.index("\\toprule"):] if "\\toprule" in body else body.split("}", 1)[1]
    rows = []
    for raw in re.split(r"\\\\(?:\[[^\]]*\])?", body):
        cells = [text(c) for c in re.split(r"(?<!\\)&", raw)]
        if any(cells):
            rows.append(cells)
    before = src[:begin.start()]
    heads = list(re.finditer(r"\\(?:section|subsection|paragraph)\*?\{([^{}]*)\}", before))
    title, intro = "Publication plan", ""
    if heads:
        title = text(heads[-1].group(1))
        intro = text(re.split(r"\\begin\{", before[heads[-1].end():])[0])
    after = re.match(r"\s*\\end\{center\}(.*?)(\n\s*\n|\\textbf|\\begin)", src[end + len("\\end{%s}" % begin.group(1)):], re.S)
    return {"title": title, "intro": intro, "header": rows[0], "rows": rows[1:], "note": text(after.group(1)) if after else ""}


if __name__ == "__main__":
    import json, sys
    print(json.dumps(first_table(sys.argv[1] if len(sys.argv) > 1 else None), indent=1, ensure_ascii=False))
