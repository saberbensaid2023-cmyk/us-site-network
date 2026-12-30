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
- A later task may receive summaries of earlier findings if `prior_task_context_policy` is `summaries_only`. The Groq adapter now restricts this context to research notes written by the **same persistent agent ID**; it never shares another seat's notes, ballots or interim vote totals. Use `none` for a clean-slate task.
- Use `none` when the new question must be researched without prior-task summaries.
- A task is complete only after actual execution logs, validated ballots, failures/timeouts and an aggregate report are archived.

## Scale and cost

The roster is configured for a 20-seat pilot and an extensible ceiling of 20,000 seats. That ceiling is a capacity target, not a claim that agents exist or can currently run. Provider access, concurrency, quotas, cost controls and execution infrastructure must be implemented and approved before dispatch. Current provider policy is unconfigured and the default paid budget is zero.

## Persistent ledger and ballot intake

The SQLite ledger is created on the machine that runs the command. Keep the database outside Git and back it up; do not commit it because it contains research records and may contain provider metadata.

Create a task and persist its roster jobs:

```bash
python scripts/team_runner.py create-task research/reusable-task.example.json
```

Check progress:

```bash
python scripts/team_runner.py status example-us-niche-discovery-001
```

After an external provider has actually run a job, record its lifecycle using the allowed transitions (planned → queued → leased → running → submitted). Then validate and lock the returned ballot:

```bash
python scripts/team_runner.py transition example-us-niche-discovery-001--us-researcher-000001 queued
python scripts/team_runner.py transition example-us-niche-discovery-001--us-researcher-000001 leased
python scripts/team_runner.py transition example-us-niche-discovery-001--us-researcher-000001 running
python scripts/team_runner.py transition example-us-niche-discovery-001--us-researcher-000001 submitted
python scripts/team_runner.py lock-ballot example-us-niche-discovery-001 ballots/us-researcher-000001.json
```

Locking validates the ballot, stores a SHA-256 digest, rejects duplicate ballots, and advances the job to validated. Once every job is terminal (validated, rejected, timed_out, failed or cancelled), finalize the task and produce its aggregate:

```bash
python scripts/team_runner.py finalize example-us-niche-discovery-001
python scripts/team_runner.py report example-us-niche-discovery-001
```

These ledger commands manage records. The optional `scripts/groq_agent.py` adapter performs one real provider execution when explicitly configured. `scripts/run_team_batch.py` dispatches a bounded or complete set of planned seats sequentially through that adapter. Never describe a planned job as executed; use the recorded execution IDs and response hashes as evidence.


## Optional Groq free-tier provider

The repository includes `scripts/groq_agent.py`, an optional single-seat adapter using Groq's GPT-OSS-120B endpoint and built-in browser search. The model's browser-search tool is powered by Exa, not Google Search, so its results must never be reported as Google's exact organic SERP. The task template requires agents to disclose this limitation and lower confidence when they cannot inspect Google results directly.

The adapter and batch runner are not enabled by default. They require:

- A Groq API key held locally as `GROQ_API_KEY` (never commit it).
- `GROQ_FREE_TIER_ACK=YES` only after verifying the account remains on Groq's Free plan and has no paid billing enabled.
- A task already created in the SQLite ledger.

Run one seat at a time, or use the sequential batch runner after creating the task:

```bash
export GROQ_API_KEY="[your key]"
export GROQ_FREE_TIER_ACK=YES
python scripts/groq_agent.py --task-id example-us-niche-discovery-001 --agent-id us-researcher-000001

# Or run a small sequential batch
python scripts/run_team_batch.py --task-id example-us-niche-discovery-001 --max-jobs 2
```

The adapter uses one model/provider family for this pilot. Separate API executions have isolated task prompts and each seat sees only its own prior notes, but twenty executions are not twenty statistically independent model families; correlated judgments must be reported. Stable agent IDs are roster identifiers, not proof of persistent model memory. It applies local safety ceilings of 8 requests per minute and 90 per UTC day, below the published Free-plan base limits. Exact limits can vary by account and must be checked in the provider console. The provider may temporarily retain limited request data for reliability/abuse investigations unless Zero Data Retention is enabled; review provider data controls before sending research prompts.

No provider call has been made by the repository changes themselves. No API key, account, paid plan or provider connection has been configured.
