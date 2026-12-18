"""Capture or compare local Git metadata. Never stage files or print their names."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys


def digest(value):
    return hashlib.sha256(value).hexdigest()


def capture(repo):
    def git(*args, optional=False):
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
             "-c", "core.untrackedCache=false", *args],
            cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=15,
        )
        if optional and result.returncode == 1:
            return None
        result.check_returncode()
        return result.stdout

    root = git("rev-parse", "--show-toplevel").rstrip(b"\n")
    ref = git("symbolic-ref", "-q", "--short", "HEAD", optional=True)
    head = git("rev-parse", "--verify", "--quiet", "HEAD", optional=True)
    status = git("status", "--porcelain=v1", "-z", "--no-renames",
                 "--untracked-files=all", "--ignore-submodules=none")
    entries = [item[:2] for item in status.split(b"\0") if item]
    return {
        "version": 1,
        "worktree": digest(root),
        "branch": os.fsdecode(ref.rstrip(b"\n")) if ref else None,
        "head": head.strip().decode("ascii") if head else None,
        "status_digest": digest(status),
        "staged": sum(code[:1] not in (b" ", b"?") for code in entries),
        "unstaged": sum(code[1:] not in (b" ", b"?") for code in entries),
        "untracked": entries.count(b"??"),
        "conflicts": sum(code in (b"DD", b"AU", b"UD", b"UA", b"DU", b"AA", b"UU")
                         for code in entries),
    }


def compare(before, current):
    if not isinstance(before, dict) or before.keys() != current.keys() or before["version"] != 1:
        raise ValueError("Unrecognized snapshot")
    if before["worktree"] != current["worktree"]:
        raise ValueError("Different worktree or moved repository")
    return [field for field in current if before[field] != current[field]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--save", type=Path)
    mode.add_argument("--compare", type=Path)
    args = parser.parse_args()
    try:
        if args.compare:
            with args.compare.open(encoding="utf-8") as stream:
                before = json.loads(stream.read(65536))
        current = capture(args.repo)
        report = {"current": current}
        if args.compare:
            report["changed_fields"] = compare(before, current)
        if args.save:
            fd = os.open(args.save, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(current, stream, indent=2)
                stream.write("\n")
        print(json.dumps(report, indent=2))
        return 0
    except FileExistsError:
        print("Snapshot exists. Choose a new path.", file=sys.stderr)
    except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
        print("Cannot verify Git state. Check the repository, snapshot and worktree identity.",
              file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
