"""Each command that writes into data/ keeps a git snapshot of its step: what data/ and out/ held before it (if that
wasn't committed yet: hand edits, a new optimize run) is committed first, then the files the command wrote, with the
command line as the message. `git log` lists the steps, `git show` one step's changes, and `python nsa.py undo` takes
the last step back. Outside a git repository (or with --no-commit) nothing is committed."""
import os, subprocess

PREFIX = 'nsa '                 # the steps' messages: "nsa apply-upgrades 1-5"
BEFORE = 'Before nsa '          # what was there before a step
UNDO = 'nsa undo: '


def git(folder, *args):
    try:
        return subprocess.run(['git', '-C', folder] + list(args), capture_output=True, text=True)
    except FileNotFoundError:
        return None


def root(folder):
    """The repository holding `folder`, or None."""
    r = git(folder, 'rev-parse', '--show-toplevel')
    return r.stdout.strip() if r and r.returncode == 0 else None


def rel(top, path):
    """`path` relative to the repository `top`, None if it isn't inside it. By real paths: git gives the repository's,
    and a path through a link (/tmp is /private/tmp on macOS) would look outside it."""
    real, p = os.path.realpath(top), os.path.realpath(path)
    return os.path.relpath(p, real) if p == real or p.startswith(real + os.sep) else None


def pending(top, paths):
    """Files under `paths` (relative to the repository) with changes not committed, new and deleted files included.
    No paths: none (git status without them would list the whole repository)."""
    if not paths:
        return []
    r = git(top, 'status', '--porcelain', '-z', '--untracked-files=all', '--', *paths)
    if not r or r.returncode != 0:
        return []
    out, parts = [], r.stdout.split('\0')
    i = 0
    while i < len(parts):
        e = parts[i]
        if len(e) > 3:
            out.append(e[3:])
            if e[0] in 'RC':                  # a rename: the old name follows
                i += 1
                out.append(parts[i])
        i += 1
    return out


def commit(top, paths, message):
    """Commit the changes under `paths` (and only those) with `message`. True if a commit was made."""
    files = pending(top, paths)
    if not files:
        return False
    git(top, 'add', '-A', '--', *files)
    r = git(top, 'commit', '-q', '-m', message, '--', *files)
    return bool(r) and r.returncode == 0


class Step:
    """One command's writes as one commit. Make it before the command writes anything; done() after. paths: the
    files and folders it writes (default all of data/ and out/: the commands that ask first). None of them in the
    repository: no commits. done() first writes items.json's spare_hulls list again from ships.json (with --no-commit
    too), so it follows every hull a command moved, levelled, renamed or destroyed."""
    def __init__(self, args, words, paths=None):
        self.data = getattr(args, 'data', None)
        self.top = None if getattr(args, 'no_commit', False) else root(args.data)
        self.words = words
        if not self.top:
            return
        self.paths = sorted({r for r in (rel(self.top, p) for p in (paths or (args.data, args.out))) if r})
        if not self.paths:
            self.top = None
            return
        if commit(self.top, self.paths, BEFORE + words):
            print('(git: the changes in data/ and out/ before this step are kept as their own commit)')

    def done(self, summary=''):
        if self.data:                           # items.json's view of the spare hulls, after ships.json changed
            from .data import sync_spare_hulls
            if sync_spare_hulls(self.data) and self.top:
                self.paths = sorted(set(self.paths) | {r for r in [rel(self.top, os.path.join(self.data, 'items.json'))] if r})
        if self.top and commit(self.top, self.paths, PREFIX + self.words + ('\n\n' + summary if summary else '')):
            print('git: kept as the commit "%s%s" (python nsa.py undo takes it back).' % (PREFIX, self.words))


def last_step(top, paths):
    """(hash, message) of the last commit that changed `paths` (data/ and out/), if a command made it and it isn't
    undone; else None."""
    if not paths:
        return None
    r = git(top, 'log', '-1', '--format=%H%x00%B', '--', *paths)
    if not r or r.returncode != 0 or not r.stdout.strip():
        return None
    h, _, msg = r.stdout.strip().partition('\x00')
    if msg.startswith(PREFIX) and not msg.startswith(UNDO):
        return h, msg
    return None
