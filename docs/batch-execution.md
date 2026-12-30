# Sequential batch execution

The new scripts/run_team_batch.py command dispatches every currently planned seat for one task through the existing Groq adapter, or a bounded number with --max-jobs. It reuses stable roster IDs and the SQLite ledger; it never creates simulated agents or synthetic ballots.

The runner orders seats by stable agent ID and invokes one provider execution at a time. The Groq adapter spaces requests by 60 seconds and caps completion output at 2,500 tokens to leave room under the model's published 8K tokens-per-minute base limit. Local request ceilings are 8 per minute and 90 per UTC day. Actual free-plan limits are account-specific and must be checked in the Groq console before dispatch. Each real response and ballot is recorded through the existing immutable intake path. Failures are recorded per seat; processing continues unless --stop-on-error is supplied. The runner stops immediately when the local quota guard is reached, leaving unattempted seats in planned state for a later run.

Example, only after confirming the account is on Groq Free and setting a private API key:

    export GROQ_API_KEY="[your key]"
    export GROQ_FREE_TIER_ACK=YES
    python scripts/run_team_batch.py --task-id example-us-niche-discovery-001

For the approved first pilot, run exactly 20 seats:

    python scripts/run_team_batch.py --task-id us-opportunity-discovery-2026-12-30-01 --max-jobs 20

The expected minimum runtime is about 20 minutes at the current one-request-per-minute throttle, excluding retries and browser-search latency.

The runner cannot authenticate without both environment variables. Never put the key in task JSON, source files, command-line arguments, GitHub commits or logs. Finalize the task separately after every remaining job reaches a terminal state. Tests mock the provider adapter and make no network/API calls.
