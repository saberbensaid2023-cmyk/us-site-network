# Sequential batch execution

The new scripts/run_team_batch.py command dispatches every currently planned seat for one task through the existing Groq adapter, or a bounded number with --max-jobs. It reuses stable roster IDs and the SQLite ledger; it never creates simulated agents or synthetic ballots.

The runner orders seats by stable agent ID, invokes one provider execution at a time, and retains the adapter's request spacing and quota checks. Each real response and ballot is recorded through the existing immutable intake path. Failures are recorded per seat; processing continues unless --stop-on-error is supplied. The runner stops immediately when the local quota guard is reached, leaving unattempted seats in planned state for a later run.

Example, only after confirming the account is on Groq Free and setting a private API key:

    export GROQ_API_KEY="[your key]"
    export GROQ_FREE_TIER_ACK=YES
    python scripts/run_team_batch.py --task-id example-us-niche-discovery-001

For a small controlled batch:

    python scripts/run_team_batch.py --task-id example-us-niche-discovery-001 --max-jobs 2

The runner cannot authenticate without both environment variables. Never put the key in task JSON, source files, command-line arguments, GitHub commits or logs. Finalize the task separately after every remaining job reaches a terminal state. Tests mock the provider adapter and make no network/API calls.
