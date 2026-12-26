#!/usr/bin/env python3
"""Helper for the polish skill. Read-only: it never edits a paper.

  polish.py stats  PAPER.tex            statements in order, with label and proof length in words
  polish.py unused PAPER.tex            labels, equation numbers and macros that nothing uses
  polish.py symbols PAPER.tex           symbols introduced in the text and how often each is used
  polish.py diff   OLD.tex NEW.tex      statements added, removed or changed (matched by label)

OLD.tex may be a git object such as abc123:papers/x.tex (run inside the repository).
Multi-file papers: \\input and \\include are followed, relative to the paper's folder.
"""
import difflib, os, re, subprocess, sys

KINDS = r"theorem|lemma|corollary|proposition|claim|observation|fact|definition|result|question|conjecture"


def read(path):
    if ":" in path and not os.path.exists(path):
        text = subprocess.run(["git", "show", path], capture_output=True, text=True, check=True).stdout
        return re.sub(r"(?<!\\)%.*", "", text)
    folder = os.path.dirname(os.path.abspath(path))

    def load(p):
        t = re.sub(r"(?<!\\)%.*", "", open(p, encoding="utf-8").read())

        def sub(m):
            q = os.path.join(folder, m.group(1))
            q = q if os.path.exists(q) else q + ".tex"
            return load(q) if os.path.exists(q) else m.group(0)

        return re.sub(r"\\(?:input|include)\{([^}]*)\}", sub, t)

    return load(path)


def split(t):
    i = t.find(r"\begin{document}")
    return (t[:i], t[i:]) if i >= 0 else ("", t)


def words(t):
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", t, flags=re.S)
    return len(t.split())


def statements(body):
    """[(kind, title, label, statement text, words in the proof that follows)]"""
    out = []
    pat = re.compile(r"\\begin\{(" + KINDS + r")\*?\}(\[(?:[^\[\]]|\[[^\]]*\])*\])?(.*?)\\end\{\1\*?\}", re.S)
    ms = list(pat.finditer(body))
    for n, m in enumerate(ms):
        text = m.group(3)
        lab = re.search(r"\\label\{([^}]*)\}", text)
        end = ms[n + 1].start() if n + 1 < len(ms) else len(body)
        pf = re.search(r"\\begin\{proof\}(.*?)\\end\{proof\}", body[m.end():end], re.S)
        out.append((m.group(1), (m.group(2) or "")[1:-1], lab.group(1) if lab else "", text, words(pf.group(1)) if pf else 0))
    return out


def refs(body):
    used = set()
    for m in re.finditer(r"\\(?:[cC]?ref|eqref|autoref|pageref|nameref|[cC]pageref|hyperref)\*?(?:\{([^}]*)\}|\[([^\]]*)\])", body):
        used |= {x.strip() for x in (m.group(1) or m.group(2)).split(",")}
    return used


def stats(path):
    _, body = split(read(path))
    st = statements(body)
    for k, title, lab, _, w in st:
        print(f"{k:12} {lab:24} proof {w:5} words   {title}")
    allp = re.findall(r"\\begin\{proof\}(.*?)\\end\{proof\}", body, re.S)
    print(f"-- {len(st)} statements, {len(allp)} proofs, {sum(map(words, allp))} words in proofs, {words(body)} words in all")


def unused(path):
    pre, body = split(read(path))
    used = refs(body)
    labels = re.findall(r"\\label\{([^}]*)\}", body)
    print("labels never referenced:", ", ".join(l for l in labels if l not in used) or "none")
    eqs = []
    for m in re.finditer(r"\\begin\{(equation|align|gather|multline)\}(.*?)\\end\{\1\}", body, re.S):
        ls = re.findall(r"\\label\{([^}]*)\}", m.group(2))
        if not any(l in used for l in ls):
            eqs.append((ls or [re.sub(r"\s+", " ", m.group(2)).strip()[:50]])[0])
    print("numbered equations never referenced:", " | ".join(eqs) or "none")
    macros = re.findall(r"\\(?:re)?newcommand\*?\{?\\([A-Za-z]+)\}?|\\DeclareMathOperator\*?\{\\([A-Za-z]+)\}|\\def\\([A-Za-z]+)", pre)
    names = [a or b or c for a, b, c in macros]
    print("macros never used:", ", ".join("\\" + n for n in names if not re.search(r"\\" + n + r"(?![A-Za-z])", body)) or "none")
    dup = {l for l in labels if labels.count(l) > 1}
    print("labels defined twice:", ", ".join(dup) or "none")
    missing = sorted(u for u in used if u and u not in labels)
    print("references without a label:", ", ".join(missing) or "none")


def symbols(path):
    _, body = split(read(path))
    body = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", "", body, flags=re.S)
    math = re.findall(r"\$([^$]+)\$|\\\[(.*?)\\\]|\\begin\{(?:equation|align|gather|multline)\*?\}(.*?)\\end\{(?:equation|align|gather|multline)\*?\}", body, re.S)
    text = " ".join(a or b or c for a, b, c in math)
    text = re.sub(r"\\(?:label|ref|eqref|cite|text|mathrm|operatorname|mbox)\{[^}]*\}", " ", text)
    tok = re.compile(r"(?:\\(?:mathcal|mathbb|mathbf|bar|hat|tilde|overline|widetilde|widehat)\s*\{?\s*(?:\\?[A-Za-z]+)\}?|\\[A-Za-z]+|[A-Za-z])(?:_(?:\{[^{}]*\}|\\?[A-Za-z]+|[0-9*+]))?")
    skip = set(r"\frac \sum \prod \int \log \exp \le \ge \leq \geq \ldots \cdots \dots \min \max \sup \inf \left \right \bigl \bigr \Bigl \Bigr \big \Big \in \notin \subset \subseteq \cup \cap \to \infty \cdot \times \quad \qquad \mid \lceil \rceil \lfloor \rfloor \begin \end \sqrt \binom \lim \limsup \liminf \ln \ne \neq \approx \sim \equiv \pm \dfrac \tfrac \displaystyle \middle \ell \{ \} \, \; \: \! \E \Prb \Pr \forall \exists \setminus \emptyset \mapsto \iff \Longleftrightarrow \implies \Rightarrow \rho \nonumber \notag \substack \mathbf \lvert \rvert \lVert \rVert \langle \rangle \prec \succ \asymp \ll \gg \bigm \biggl \biggr \Biggl \Biggr \mathord \colon \limits \choose".split())
    count = {}
    for m in tok.finditer(text):
        s = re.sub(r"\s+", "", m.group(0))
        if s.split("_")[0] not in skip and s.split("_")[0] not in (r"\log", r"\Omega", r"\Theta", r"\bf"):
            count[s] = count.get(s, 0) + 1
    rare = sorted((c, s) for s, c in count.items() if c <= 3 and ("_" in s or s.startswith("\\")))
    print(len(count), "distinct symbols. Decorated symbols used at most 3 times (candidates to remove):")
    print("  " + "  ".join(f"{s}({c})" for c, s in rare))
    print("Most used:", "  ".join(f"{s}({c})" for s, c in sorted(count.items(), key=lambda x: -x[1])[:40]))


def diff(old, new):
    norm = lambda t: re.sub(r"\s+", " ", re.sub(r"\\label\{[^}]*\}", "", t)).strip()
    key = lambda s: s[2] or norm(s[3])[:60]
    a = {key(s): s for s in statements(split(read(old))[1])}
    b = {key(s): s for s in statements(split(read(new))[1])}
    for k in a:
        if k not in b:
            print(f"REMOVED {a[k][0]} {k}: {a[k][1]}")
    for k in b:
        if k not in a:
            print(f"ADDED   {b[k][0]} {k}: {b[k][1]}")
    for k in a:
        if k in b and norm(a[k][3]) != norm(b[k][3]):
            print(f"CHANGED {b[k][0]} {k}: {b[k][1]}")
            x, y = norm(a[k][3]).split(), norm(b[k][3]).split()
            for op, i, j, p, q in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
                if op != "equal":
                    print("     -", " ".join(x[i:j]) or "(nothing)", "\n     +", " ".join(y[p:q]) or "(nothing)")
    pa, pb = sum(s[4] for s in a.values()), sum(s[4] for s in b.values())
    print(f"-- {len(a)} -> {len(b)} statements; proof words {pa} -> {pb}")


if __name__ == "__main__":
    cmds = {"stats": (stats, 1), "unused": (unused, 1), "symbols": (symbols, 1), "diff": (diff, 2)}
    if len(sys.argv) < 3 or sys.argv[1] not in cmds or len(sys.argv) != 2 + cmds[sys.argv[1]][1]:
        sys.exit(__doc__)
    cmds[sys.argv[1]][0](*sys.argv[2:])
