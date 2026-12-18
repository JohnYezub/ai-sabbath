# Several projects

Use one handoff per worktree. Distinguish similarly named repositories with short aliases. Record dependencies and shared jobs only once, referring to the supervising project. A blocked repository must not prevent recording others.

Order recovery and unattended operations first, then changed baselines and dependencies, then ordinary work. An example summary follows.

| Order | Project | State | First action |
|---|---|---|---|
| 1 | API | Needs attention | Confirm the migration job's outcome with its operator before any retry |
| 2 | Mobile | Changed baseline | Recheck the client against the updated API after step 1 |
| 3 | Docs | Paused | Review the uncommitted quickstart changes |

Do not combine a mixed portfolio into one blanket safety claim.
