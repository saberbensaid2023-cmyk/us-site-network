# Sequential batch execution

The new scripts/run_team_batch.py command dispatches every currently planned seat for one task through the existing Groq adapter, or a bounded number with --max-jobs. It reuses stable roster IDs and the SQLite ledger; it never creates simulated agents or synthetic ballots.

The runner orders seats by stable agent ID and invokes one provider execution at a time. The Groq adapter spaces requests by 60 seconds and caps completion output at 2,000 tokens to leave room under the model's published 8K tokens-per-minute base limit. Local request ceilings are 8 per minute and 90 per UTC day. Actual free-plan limits are account-specific and must be checked in the Groq console before dispatch. Each real response and ballot is recorded through the existing immutable intake path. Failures are recorded per seat; processing continues unless --stop-on-error is supplied. The runner stops immediately when the local quota guard is reached, leaving unattempted seats in planned state for a later run.

Example, only after confirming the account is on Groq Free and setting a private API key:

    export GROQ_API_KEY="[your key]"
    export GROQ_FREE_TIER_ACK=YES
    python scripts/run_team_batch.py --task-id example-us-niche-discovery-001

For the approved first pilot, run exactly 20 seats:

    python scripts/run_team_batch.py --task-id us-opportunity-discovery-2026-12-30-01 --max-jobs 20

The expected minimum runtime is about 20 minutes at the current one-request-per-minute throttle, excluding retries and browser-search latency.

The runner cannot authenticate without both environment variables. Never put the key in task JSON, source files, command-line arguments, GitHub commits or logs. Finalize the task separately after every remaining job reaches a terminal state. Tests mock the provider adapter and make no network/API calls.


## Launch the approved 20-seat pilot from GitHub Actions

The repository includes a manually triggered workflow at `.github/workflows/run-20-seat-pilot.yml`. It keeps the API key in GitHub Actions Secrets, creates a fresh run-specific task ID and local SQLite ledger, dispatches no more than 20 seats, and publishes the vote report only after every seat has reached a terminal state. A new manual run uses a new task ID and never mixes votes with an earlier campaign. If the run is interrupted or jobs remain unfinished, the workflow does not publish ballots or a partial leaderboard.

One-time setup:

1. Verify the Groq account is on the Free plan and that paid billing is not enabled. The exact free quota is account-specific; check the Groq Console Limits page first.
2. Create a Groq API key at https://console.groq.com/keys.
3. In this public GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**. Name it `GROQ_API_KEY` and paste the key there. Never put it in a file, commit, issue, or chat message.
4. Open **Actions → Run the 20-seat US opportunity pilot → Run workflow**. Confirm the Free-plan checkbox and start the run.

The workflow uses one request per minute and a 2,000-token completion cap. The run is expected to take at least about 20 minutes. It records only genuine provider executions and validated ballots; failed seats remain failures and do not enter the vote denominator. The artifact and workflow summary are published only after the blind phase is closed. The vote report is provisional: it counts exact project IDs and does not replace semantic deduplication, manual Google-US SERP captures, or human evidence approval.

No workflow is automatically dispatched by a commit. No paid TinyFish wallet calls, Groq Developer billing, or auto-reload are used by this workflow.


**Public-repository visibility warning:** this repository is currently public. Anyone with read access can view workflow logs, the final workflow summary, and the aggregate report artifact. The workflow does not publish the SQLite ledger, individual ballots, or full research notes. The aggregate vote report becomes public only after all 20 seats have reached terminal states and the blind phase has closed. Do not trigger the workflow if even the final aggregate results should remain confidential; use a private repository first.
