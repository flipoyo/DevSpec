#!/usr/bin/env python3
"""Tree integrity guard: no stray repository may enter a commit.

AgentConduct.md section 4.5 states the rule; this script is its gate, shared by
every project that mounts DevSpec at .agent/.distant/dev-sync.

What it refuses, in the repository it is run from:

1. A gitlink (mode 160000) in the index that .gitmodules does not declare.
   This is what an agent's working copy becomes when ``git add --all`` meets
   it: a pointer to a commit that usually exists on no remote.
2. An untracked, not-ignored directory holding a ``.git`` (an embedded
   repository): the next ``git add --all`` turns it into case 1.
3. A linked worktree whose path lies inside this working tree: a parallel
   worker's copy left behind after its lane was merged.
With ``--rev REV`` it checks only that commit instead: a gitlink in its tree
that its own .gitmodules does not declare (to audit a branch tip, in CI for
example, where there is no working tree to look at).

Usage, from the root of the repository to check:

    python .agent/.distant/dev-sync/scripts/tree_integrity.py
    python .agent/.distant/dev-sync/scripts/tree_integrity.py --rev HEAD
    python .agent/.distant/dev-sync/scripts/tree_integrity.py --install-hook

``--install-hook`` writes a ``pre-commit`` hook into this repository that runs
the check before every ``git commit`` (and so before any tool that calls it).
It never overwrites an existing hook; it prints the line to add instead.

Exit status: 0 clean, 1 a finding, 2 a usage or Git error. Standard library
only, so it runs before a project's environment is installed.
"""

from __future__ import annotations

import argparse
import os
import stat
import subprocess
import sys
from pathlib import Path

GITLINK_MODE = "160000"
HOOK_MARK = "dev-sync tree_integrity"


def git(repo: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def declared_submodules(repo: Path, rev: str | None = None) -> set[str]:
    """Paths .gitmodules declares, in the working tree or in commit *rev*."""
    if rev is None:
        if not (repo / ".gitmodules").is_file():
            return set()
        source = ["--file", ".gitmodules"]
    else:
        if not git(repo, "ls-tree", rev, ".gitmodules").strip():
            return set()
        source = ["--blob", f"{rev}:.gitmodules"]
    out = git(repo, "config", *source, "--get-regexp", r"^submodule\..*\.path$", check=False)
    return {line.split(" ", 1)[1] for line in out.splitlines() if " " in line}


def gitlinks_in_index(repo: Path) -> list[str]:
    paths = []
    for line in git(repo, "ls-files", "--stage", "-z").split("\0"):
        if line.startswith(GITLINK_MODE + " "):
            paths.append(line.split("\t", 1)[1])
    return paths


def gitlinks_in_rev(repo: Path, rev: str) -> list[str]:
    paths = []
    for line in git(repo, "ls-tree", "-r", "-z", rev).split("\0"):
        if line.startswith(GITLINK_MODE + " "):
            paths.append(line.split("\t", 1)[1])
    return paths


def embedded_repositories(repo: Path) -> list[str]:
    out = git(repo, "ls-files", "--others", "--exclude-standard", "--directory", "-z")
    found = []
    for entry in out.split("\0"):
        if entry.endswith("/") and (repo / entry / ".git").exists():
            found.append(entry.rstrip("/"))
    return found


def worktrees_inside(repo: Path) -> list[str]:
    root = repo.resolve()
    inside = []
    for line in git(repo, "worktree", "list", "--porcelain").splitlines():
        if not line.startswith("worktree "):
            continue
        path = Path(line[len("worktree "):]).resolve()
        if path != root and root in path.parents:
            inside.append(str(path.relative_to(root)))
    return inside


def check_rev(repo: Path, rev: str) -> list[str]:
    declared = declared_submodules(repo, rev)
    return [
        f"{rev}: holds the gitlink {path}, which its .gitmodules does not declare."
        for path in gitlinks_in_rev(repo, rev)
        if path not in declared
    ]


def check(repo: Path) -> list[str]:
    findings = []
    declared = declared_submodules(repo)
    for path in gitlinks_in_index(repo):
        if path not in declared:
            findings.append(
                f"{path}: a repository is staged as a gitlink and .gitmodules does not declare it. "
                f"Unstage it with: git rm --cached {path}"
            )
    for path in embedded_repositories(repo):
        if path not in declared:
            findings.append(
                f"{path}: an untracked repository inside the tree, not ignored; "
                "git add --all would record it as a gitlink. Remove it or ignore it."
            )
    for path in worktrees_inside(repo):
        findings.append(
            f"{path}: a linked worktree inside the tree, left by a worker. "
            f"Once its lane is merged: git worktree remove {path}"
        )
    return findings


def install_hook(repo: Path) -> int:
    hooks = Path(git(repo, "rev-parse", "--git-path", "hooks").strip())
    if not hooks.is_absolute():
        hooks = repo / hooks
    hook = hooks / "pre-commit"
    script = Path(__file__).resolve()
    try:
        relative = script.relative_to(repo.resolve()).as_posix()
        target = f'"$(git rev-parse --show-toplevel)/{relative}"'
    except ValueError:
        target = f'"{script.as_posix()}"'
    line = f"python3 {target} || exit 1  # {HOOK_MARK}"
    if hook.exists():
        if HOOK_MARK in hook.read_text(encoding="utf-8", errors="replace"):
            print(f"{hook}: the check is already installed.")
            return 0
        print(f"{hook} already exists and is left as it is. Add this line to it:\n  {line}")
        return 1
    hooks.mkdir(parents=True, exist_ok=True)
    hook.write_text(f"#!/bin/sh\n{line}\n", encoding="utf-8")
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"{hook}: installed. Every git commit in this repository now runs the check first.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--repo", default=os.getcwd(), help="Repository to check (default: the current directory).")
    parser.add_argument("--rev", help="Check only the tree of this commit, for example HEAD or origin/main.")
    parser.add_argument("--install-hook", action="store_true", help="Install the check as a pre-commit hook.")
    args = parser.parse_args(argv)
    try:
        repo = Path(git(Path(args.repo), "rev-parse", "--show-toplevel").strip())
        if args.install_hook:
            return install_hook(repo)
        findings = check_rev(repo, args.rev) if args.rev else check(repo)
    except RuntimeError as error:
        print(f"tree_integrity: {error}", file=sys.stderr)
        return 2
    if findings:
        print("tree_integrity: refused (AgentConduct.md section 4.5).")
        for finding in findings:
            print(f"  - {finding}")
        return 1
    print("tree_integrity: clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
