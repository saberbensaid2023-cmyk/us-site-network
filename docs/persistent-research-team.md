# Persistent research team and repeatable tasks

## One team, many independent tasks

The configured team is `us-market-research-core`. Its roster uses stable seat IDs (for example, `us-researcher-000001`) that are reused on later tasks. Each task receives a new task ID, a fresh job ID for every seat, a frozen prompt/version, a ballot schema version and its own results archive.

Stable seat IDs are continuity in the orchestration system. They do **not** prove that the same model instance, memory, provider or human-like agent persists between runs. A future provider adapter must record the actual provider/model for each execution. Independence must be measured, not assumed from different IDs.

## Creating a task

1. Copy `schemas/research-task.schema.json` into a new task JSON file.
2. Give it a new unique `task_id`, a clear question in `prompt`, a task version, and the number of seats to invite.
3. Keep `paid_budget_usd: 0` unless paid execution is explicitly approved and the team provider policy is configured.
4. Generate the task's planned jobs:

```bash
python scripts/create_team_task.py tasks/my-question.json --output tasks/my-question.jobs.jsonl
```

The same roster IDs recur on later tasks; task/job IDs change. The generator only prepares a plan. It does not dispatch jobs, call a provider, produce answers or cast votes. The generated state is `planned`, not `running` or `completed`.

## Keep tasks and votes separate

- Every question is a separate task with its own immutable prompt version, ballots, errors and aggregate.
- Never mix votes from different tasks into one denominator or leaderboard.
- Blind voting remains active until the task's ballots are locked.
- A later task may receive summaries of earlier findings if `prior_task_context_policy` is `summaries_only`; it must not receive earlier hidden ballots or interim vote totals.
- Use `none` when the new question must be researched without prior-task summaries.
- A task is complete only after actual execution logs, validated ballots, failures/timeouts and an aggregate report are archived.

## Scale and cost

The roster is configured for a 20-seat pilot and an extensible ceiling of 20,000 seats. That ceiling is a capacity target, not a claim that agents exist or can currently run. Provider access, concurrency, quotas, cost controls and execution infrastructure must be implemented and approved before dispatch. Current provider policy is unconfigured and the default paid budget is zero.
