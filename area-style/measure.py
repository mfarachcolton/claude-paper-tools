#!/usr/bin/env python3
"""measure.py main.tex : rough style measurements of a LaTeX paper (abstract, introduction, statements, figures)."""
import re, sys, os
def load(p, root=None, depth=0):
    root = root or os.path.dirname(os.path.abspath(p))
    if not os.path.exists(p) and os.path.exists(p + ".tex"): p += ".tex"
    if not os.path.exists(p) or depth > 8: return ""
    s = open(p, errors="replace").read()
    s = re.sub(r"(?<!\\)%.*", "", s)
    s = re.sub(r"\\IfFileExists\{[^}]*\}\{\\input\{[^}]*\}\}\{(\\input\{[^}]*\})\}", r"\1", s)
    return re.sub(r"\\(?:input|include)\{([^}]*)\}", lambda m: load(os.path.join(root, m.group(1)), root, depth + 1), s)
ENV = "theorem|proposition|corollary|lemma|maintheorem|question|informal"
def words(t):
    t = re.sub(r"\\begin\{(figure|table|tikzpicture|tabular)\*?\}.*?\\end\{\1\*?\}", " ", t, flags=re.S)
    t = re.sub(r"\\\[.*?\\\]|\$\$.*?\$\$|\\begin\{(equation|align|gather)\*?\}.*?\\end\{\1\*?\}", " MATH ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " MATH ", t)
    t = re.sub(r"\\(label|cite\w*|ref|cref|Cref|eqref|begin|end|hyperref)\*?(\[[^\]]*\])*\{[^}]*\}", " ", t)
    t = re.sub(r"\\[A-Za-z]+\*?|[{}~]", " ", t)
    return t
def nw(t): return len(re.findall(r"[A-Za-z][\w'’-]*", words(t)))
def sents(t):
    t = re.sub(r"\be\.g\.|\bi\.e\.|\bet al\.|\bcf\.|\bresp\.", "x", words(t))
    return [x for x in (len(re.findall(r"[A-Za-z][\w'’-]*", s)) for s in re.split(r"(?<=[.?!])\s+", t)) if x > 1]
s = load(sys.argv[1])
m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", s, re.S)
if m: print("abstract: %d words, %d sentences" % (nw(m.group(1)), len(sents(m.group(1)))))
body = s[m.end():] if m else s
sec = [(x.start(), x.group(1)) for x in re.finditer(r"\\section\*?\{((?:[^{}]|\{[^{}]*\})*)\}", body)]
i = next((k for k, (_, t) in enumerate(sec) if "ntroduction" in t), 0)
if sec:
    a = sec[i][0]; b = sec[i + 1][0] if i + 1 < len(sec) else len(body); intro = body[a:b]
    L = sents(re.sub(r"\\begin\{(%s)\}.*?\\end\{\1\}" % ENV, " ", intro, flags=re.S))
    if L: print("introduction: %d words; sentences mean %.1f, median %d, under 10 words %d%%, over 35 words %d%%" % (nw(intro), sum(L) / len(L), sorted(L)[len(L) // 2], 100 * sum(x < 10 for x in L) / len(L), 100 * sum(x > 35 for x in L) / len(L)))
    st = [(e, nw(t)) for e, t in re.findall(r"\\begin\{(%s)\}(.*?)\\end\{\1\}" % ENV, intro, re.S)]
    print("statements in introduction: %d %s" % (len(st), st))
    k = max(nw(intro), 1) / 1000
    print("per 1000 words of introduction: %.1f citations, %.1f pointers" % (len(re.findall(r"\\cite", intro)) / k, len(re.findall(r"\\(?:c|C|eq)?ref\{", intro)) / k))
    print("figures/tables in introduction: %d/%d" % (intro.count("\\begin{figure"), intro.count("\\begin{table")))
print("figures/tables in all: %d/%d" % (s.count("\\begin{figure"), s.count("\\begin{table")))
print("sections: " + " | ".join(t[:45] for _, t in sec))
