#!/usr/bin/env python3
"""Mark up the recent edits to an Overleaf project by everyone (red = deleted, blue = added).

Run inside an Overleaf project folder (a git clone made by overleaf-sync):
  review.py prepare [--since DATE | --base COMMIT] [--mine-only]
      Collect the commits since the last review (first time: last 7 days) -- everyone's, from Overleaf's
      web editor and from the Macs; with --mine-only just the "Synced from <Mac>" pushes, computed on top
      of the current text so co-authors' web edits stay unmarked -- and
      rewrite the changed .tex files in place with latexdiff markup. Writes .git/overleaf-review/changes.diff
      (the plain diff, for fact-checking) and pending.json.
  review.py snapshot
      Run after adding \\ORflag/\\ORbad marks: records the marked-up files as reviewed.
  review.py accept | reject
      Remove the markup: accept keeps the new text, reject restores the old. Edits made to the files since
      the snapshot (e.g. by co-authors) are carried over; flags are printed and dropped. The next review
      starts after this point.
  review.py status
"""
import argparse, json, os, re, shutil, subprocess as sp, sys, tempfile, datetime

os.environ['PATH'] = '/Library/TeX/texbin:/opt/homebrew/bin:/usr/local/bin:' + os.environ.get('PATH', '')
LOCAL_PREFIX = 'Synced from '
DIFMARK = '%DIF PREAMBLE'
FLAG_DEFS = [   # added to the main preamble with the latexdiff macros
    r'\providecommand{\ORflagFL}[1]{{\protect\color{magenta}\bfseries [[UNVERIFIED: #1]]}}',
    r'\providecommand{\ORflag}[1]{\ORflagFL{#1}\marginpar{\protect\color{magenta}\bfseries\large !!! CHECK}}',
    r'\providecommand{\ORbad}[1]{{\protect\color{magenta}\uwave{#1}}}',
]


def run(cmd, cwd=None, check=True):
    r = sp.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"{' '.join(cmd)} failed:\n{r.stderr.strip()}")
    return r


def git(*a, cwd=None, check=True):
    r = run(['git', *a], cwd=cwd, check=check)
    return r.stdout.strip() if check else r


ROOT = git('rev-parse', '--show-toplevel')
STATE = os.path.join(ROOT, '.git', 'overleaf-review')
os.makedirs(STATE, exist_ok=True)
P = lambda name: os.path.join(STATE, name)


def tex_files():
    return [f for f in git('ls-files', '*.tex', cwd=ROOT).splitlines() if f]


def read(path):
    with open(path, encoding='utf-8', errors='surrogateescape') as fh:
        return fh.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', errors='surrogateescape') as fh:
        fh.write(text)


def find_main():
    cands = [f for f in tex_files()
             if re.search(r'^\s*\\documentclass', read(os.path.join(ROOT, f)), re.M)
             and '\\begin{document}' in read(os.path.join(ROOT, f))]
    if not cands:
        sys.exit('No main .tex file (with \\documentclass and \\begin{document}) found.')
    for pref in ('main.tex',):
        if pref in cands:
            return pref
    cands.sort(key=lambda f: ('\\bibliography' not in read(os.path.join(ROOT, f)) and
                              '\\printbibliography' not in read(os.path.join(ROOT, f)), f.count('/'), f))
    return cands[0]


def marked_files():
    return [f for f in tex_files()
            if re.search(r'\\DIF(add|del)(begin|end)?\b|%DIF PREAMBLE|\\OR(flag|bad)\b', read(os.path.join(ROOT, f)))]


def has_mark(commit):
    return git('grep', '-q', '-F', DIFMARK, commit, '--', '*.tex', cwd=ROOT, check=False).returncode == 0


def commits_between(base, head='HEAD'):
    rng = f'{base}..{head}' if base else head
    out = git('log', '--reverse', '--format=%H%x09%s', rng, cwd=ROOT)
    return [tuple(l.split('\t', 1)) for l in out.splitlines() if l]


def pick_base(args):
    if args.base:
        return git('rev-parse', args.base, cwd=ROOT), 'given commit'
    if args.since:
        return git('rev-list', '-1', f'--before={args.since}', 'HEAD', cwd=ROOT) or None, f'since {args.since}'
    if os.path.exists(P('base')):
        base = read(P('base')).strip()
        cs = commits_between(base)
        # Skip the markup + accept/reject commits of the previous review: start after the last marked-up commit.
        last = max((i for i, (c, _) in enumerate(cs) if has_mark(c)), default=None)
        if last is not None and last + 1 < len(cs):
            base = cs[last + 1][0]
        return base, 'since the last review'
    return git('rev-list', '-1', '--before=7 days ago', 'HEAD', cwd=ROOT) or None, 'last 7 days (first review)'


def latexdiff(old, new):
    r = run(['latexdiff', '--type=UNDERLINE', '--encoding=utf8', old, new], check=False)
    if r.returncode:
        sys.exit(f'latexdiff failed on {new}:\n{r.stderr.strip()[-2000:]}')
    return r.stdout


def add_flag_defs(text):
    if '\\providecommand{\\ORflag}' in text:
        return text
    lines = text.split('\n')
    last = max(i for i, l in enumerate(lines) if DIFMARK in l)
    lines[last + 1:last + 1] = [d + ' ' + DIFMARK for d in FLAG_DEFS]
    return '\n'.join(lines)


def cmd_prepare(args):
    if marked_files():
        sys.exit('Review markup is still in: ' + ', '.join(marked_files()) +
                 '\nAccept or reject the previous review first (review.py accept|reject).')
    if git('status', '--porcelain', '--untracked-files=no', cwd=ROOT):
        sys.exit('There are uncommitted edits. Let the sync push them first: ~/.overleaf-sync/bin/overleaf-sync sync .')
    head = git('rev-parse', 'HEAD', cwd=ROOT)
    base, why = pick_base(args)
    commits = commits_between(base)
    local = [c for c in commits if c[1].startswith(LOCAL_PREFIX)] if args.mine_only else commits
    if not local:
        print(f'Nothing to review ({why}): no {"local " if args.mine_only else ""}changes.')
        return
    tmp = tempfile.mkdtemp(prefix='overleaf-review-')
    wt = os.path.join(tmp, 'before')
    warn = []
    git('worktree', 'add', '-q', '--detach', wt, 'HEAD', cwd=ROOT)
    try:
        exact = len(local) == len(commits)
        if not exact:   # take out only our commits, keeping co-authors' later edits
            for c, subj in reversed(local):
                r = git('revert', '--no-commit', '--no-edit', c, cwd=wt, check=False)
                if r.returncode:
                    git('revert', '--abort', cwd=wt, check=False)
                    git('reset', '-q', '--hard', 'HEAD', cwd=wt)
                    warn.append(f'co-author edits overlap commit {c[:7]}, so their edits in this range are marked too')
                    exact = True
                    break
        if exact:       # every commit in range is ours (or overlap): compare with the base itself
            if base:
                git('checkout', '-q', base, '--', '.', cwd=wt)
                for f in git('diff', '--name-only', '--diff-filter=A', base, 'HEAD', cwd=ROOT).splitlines():
                    git('rm', '-q', '-f', '--', f, cwd=wt, check=False)
            else:
                git('rm', '-q', '-r', '-f', '--', '.', cwd=wt, check=False)
        status = [l.split('\t') for l in git('diff', '--name-status', '--no-renames', 'HEAD', cwd=wt).splitlines() if l]
        main = find_main()
        changed, deleted = [], []
        for st, f in status:
            if not f.endswith('.tex'):
                continue
            if st == 'A':           # present before, gone now: our pushes deleted the file
                deleted.append(f); continue
            old = os.path.join(wt, f) if st != 'D' else os.path.join(tmp, 'empty.tex')
            if st == 'D':
                write(old, '')
            keep_copy(f, 'old', read(old)); keep_copy(f, 'new', read(os.path.join(ROOT, f)))
            write(os.path.join(ROOT, f), latexdiff(old, os.path.join(ROOT, f)))
            changed.append(f)
        if not changed:
            print('The local pushes changed no .tex text' + (f' (deleted: {", ".join(deleted)})' if deleted else '') + '.')
            return
        mp = os.path.join(ROOT, main)
        if main not in changed:     # the markup macros live in the main preamble
            keep_copy(main, 'old', read(mp)); keep_copy(main, 'new', read(mp))
            write(mp, latexdiff(mp, mp))
        write(mp, add_flag_defs(read(mp)))
        for f in set(changed) | {main}:
            keep_copy(f, 'snap', read(os.path.join(ROOT, f)))
        diff = git('diff', '-R', '--no-color', '--no-renames', '-U2', 'HEAD', '--', '*.tex', cwd=wt)
        write(P('changes.diff'), diff + '\n')
        json.dump({'head': head, 'base': base, 'main': main, 'files': changed, 'all': sorted(set(changed) | {main}), 'deleted': deleted,
                   'commits': [c for c, _ in local], 'warnings': warn,
                   'date': datetime.datetime.now().isoformat(timespec='seconds')}, open(P('pending.json'), 'w'), indent=1)
    finally:
        git('worktree', 'remove', '--force', wt, cwd=ROOT, check=False)
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'Reviewing {len(local)} commit(s) ({why}), base {base[:7] if base else "(start)"} -> {head[:7]}.')
    print('Marked up: ' + ', '.join(changed) + (f' (main: {main})' if main not in changed else ''))
    if deleted:
        print('Deleted by these pushes (not shown): ' + ', '.join(deleted))
    for w in warn:
        print('Warning: ' + w)
    print(f'Plain diff for fact-checking: {P("changes.diff")}')


def keep_copy(f, kind, text):
    path = os.path.join(STATE, 'files', f + '.' + kind)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write(path, text)


def copy_path(f, kind):
    return os.path.join(STATE, 'files', f + '.' + kind)


def load_pending():
    if not os.path.exists(P('pending.json')):
        sys.exit('No review pending (nothing to accept or reject). Markup still in: ' + ', '.join(marked_files())
                 if marked_files() else 'No review pending.')
    return json.load(open(P('pending.json')))


def cmd_snapshot(_):
    pend = load_pending()
    for f in pend['all']:
        keep_copy(f, 'snap', read(os.path.join(ROOT, f)))
    print('Snapshot taken of ' + ', '.join(pend['all']))


def cmd_revise(mode):
    pend = load_pending()
    kind = 'new' if mode == 'accept' else 'old'
    flags, conflicts, files = [], [], list(pend['all'])
    for f in files:
        p = os.path.join(ROOT, f)
        flags += [(f, m) for m in re.findall(r'\\ORflag(?:FL)?\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', read(p)) if m != '#1']
        # 3-way merge: edits made since the snapshot (ours) carried onto the clean version (theirs)
        r = run(['git', 'merge-file', '-p', '--quiet', p, copy_path(f, 'snap'), copy_path(f, kind)], check=False)
        if r.returncode != 0:
            conflicts.append(f); continue
        write(p, r.stdout)
    if conflicts:
        print('Not changed (edited inside the marked-up text since the review): ' + ', '.join(conflicts))
        print('Fix those files by hand or ask Claude to; the other files were done. Run this again afterwards.')
        pend['all'] = conflicts
        json.dump(pend, open(P('pending.json'), 'w'), indent=1)
    else:
        write(P('base'), pend['head'] + '\n')
        os.replace(P('pending.json'), P('last.json'))
        shutil.rmtree(os.path.join(STATE, 'files'), ignore_errors=True)
    done = [x for x in files if x not in conflicts]
    if done:
        print(f'{"Accepted" if mode == "accept" else "Rejected"}: ' + ', '.join(done))
    for f, g in flags:
        print(f'  flag dropped in {f}: {g}')
    left = [f for f in marked_files() if f not in conflicts]
    if left:
        print('Warning: review markup remains in ' + ', '.join(left) + '; fix by hand.')


def cmd_status(_):
    if os.path.exists(P('pending.json')):
        p = json.load(open(P('pending.json')))
        print(f'Review pending since {p["date"]}: {", ".join(p["files"])}')
    else:
        print('No review pending.')
    if os.path.exists(P('base')):
        print('Last reviewed up to ' + read(P('base')).strip()[:7])
    if marked_files():
        print('Files with markup: ' + ', '.join(marked_files()))


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest='cmd', required=True)
pp = sub.add_parser('prepare')
pp.add_argument('--since'); pp.add_argument('--base'); pp.add_argument('--mine-only', action='store_true')
sub.add_parser('snapshot'); sub.add_parser('accept'); sub.add_parser('reject'); sub.add_parser('status')
a = ap.parse_args()
{'prepare': cmd_prepare, 'accept': lambda a: cmd_revise('accept'), 'reject': lambda a: cmd_revise('reject'),
 'status': cmd_status, 'snapshot': cmd_snapshot}[a.cmd](a)
