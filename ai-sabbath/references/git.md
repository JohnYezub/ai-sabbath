# Local Git checks

Use a trusted local worktree with ordinary Git configuration. The helper requires Git and Python 3.9+. Run from the project with the installed skill path substituted for `<skill>`. Omit all flags for a read-only summary. Use a new file in an existing user-approved private directory for a snapshot.

```sh
python3 "<skill>/scripts/state.py" --save "/private/path/project-before.json"
python3 "<skill>/scripts/state.py" --compare "/private/path/project-before.json"
```

Use `--repo PATH` for a different worktree. Exit 0 means the operation succeeded. Read `changed_fields` even on success. Exit 1 means verification failed. Do not retry with another project's baseline.

The snapshot contains branch name, commit, a hash of the worktree path, counts and a hash of Git status records. Branch names can be sensitive. Review before saving. A move changes worktree identity. A null branch indicates detached HEAD and a null commit normally means an unborn branch.

**Matching metadata cannot prove unchanged file contents.** Edits to an already modified file may leave the same status. Manually inspect relevant diffs and untracked files within scope. Ignored files, remote-only changes, jobs and other sessions require separate evidence. No snapshot contains source content or provides a backup. If Git or Python is unavailable, record only observed facts in the handoff.
