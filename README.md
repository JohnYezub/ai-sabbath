# AI Sabbath

![AI Sabbath banner](assets/banner.png)

Leave a clear record before a break from AI-assisted work. On return, check what changed before continuing. Start in Codex and resume in Claude Code, or use either client throughout.

**Prepare** captures unfinished work, validation evidence, active jobs and a first safe action per project. **Resume** compares the handoff with current state and flags stale assumptions. Both run only on explicit request. Neither runs on a timer.

## Install

From the repository root on macOS or Linux, run the command for each client you use.

| Client | Personal install | Invoke |
|---|---|---|
| Codex | `sh install.sh codex` | `$ai-sabbath prepare` |
| Claude Code | `sh install.sh claude` | `/ai-sabbath prepare` |

The installer creates `~/.agents/skills/ai-sabbath/` or `~/.claude/skills/ai-sabbath/` with the appropriate manual invocation policy. Existing installations are preserved. Start a new session after installation.

For project-only use, run `sh /path/to/ai-sabbath/install.sh claude --project` from the target repository root. Use `codex` for Codex. No client settings or global instructions are changed. To uninstall, remove only the installed skill directory after checking for local edits.

## Prepare for a break

```text
$ai-sabbath prepare
I'm leaving now until Monday at 09:00 UTC+8.
Review this repository and the API worktree I named earlier.
Keep the handoffs in chat. Flag any migration without a verified supervisor.
```

The skill freezes new work and preserves uncommitted changes. It drafts a [handoff](ai-sabbath/HANDOFF.md) per project and a [return order](ai-sabbath/references/portfolio.md) for multiple projects. A job with unknown supervision needs attention before you leave.

For a durable record, specify a private destination outside the repositories. Use a new filename per project and break. Chat-only results may be unavailable in another session. Share the approved notes explicitly when switching clients.

## Resume in either client

```text
/ai-sabbath resume
Use the handoff I attached. Compare the current worktree with the saved
baseline. Tell me what changed and which checks to repeat. Do not edit files.
```

A changed branch, a new commit or a pending deployment can invalidate yesterday's plan. The skill checks what it can observe, calls out missing evidence and proposes the first safe action. It leaves the decision to continue with you.

## Optional Git snapshot

With Git and Python 3.9+, run these commands from a trusted project. The example uses a personal Codex installation. For Claude Code, replace `.agents` with `.claude`. Use a fresh filename for each snapshot.

```sh
HELPER="$HOME/.agents/skills/ai-sabbath/scripts/state.py"
mkdir -p -m 700 "$HOME/.ai-sabbath"
python3 "$HELPER" --save "$HOME/.ai-sabbath/project-before.json"
```

After the break, run from the same worktree.

```sh
python3 "$HOME/.agents/skills/ai-sabbath/scripts/state.py" --compare "$HOME/.ai-sabbath/project-before.json"
```

The helper reports metadata and changed fields. It saves no source text, file names or remote URLs. Branch names are visible. The comparison can miss further edits to an already modified file. Review relevant diffs before relying on the result. See [snapshot fields and limitations](ai-sabbath/references/git.md).

## Boundaries

AI Sabbath cannot see every session, enforce a break, supervise jobs, or guarantee recovery. A handoff cannot restore lost work. The skill never automatically commits, pushes, deploys, schedules work or enables a lock.

The other AI Detox Toolkit projects are optional. [Quota Guard](https://github.com/JohnYezub/quota-guard) supplies quota guidance and checkpoints. [Productive Burn](https://github.com/JohnYezub/productive-burn) prioritizes bounded tasks before a break. [Hard Lock](https://github.com/JohnYezub/hard-lock) can gate wrapped CLI launches after separate confirmation.

## Verification

Run `python3 -m unittest discover -s tests -v` for offline installation and Git checks in temporary directories. The checks cover both client layouts, preservation of local edits, private snapshots, worktree mismatch and detached HEAD. They do not exercise live AI sessions.

See [contributing](CONTRIBUTING.md). Independent community project. No affiliation with OpenAI or Anthropic.
