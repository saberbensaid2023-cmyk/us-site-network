# US Site Network

An extensible network of independent, useful websites for the US market, operated through shared infrastructure and a future central control plane.

## Current status

This repository is the foundation, not a production platform. The first niche is **not yet approved**; roofing calculators and seller-profit calculators remain research candidates. No domain, paid service, ad account, or production deployment has been purchased or configured.

## Principles

- Every site has its own brand, domain, audience, content, information architecture, analytics property, and SEO strategy.
- Shared code is used for common capabilities, not to mass-produce near-identical pages.
- The network has no fixed site or locale ceiling.
- A site only enables languages supported by real audience demand and high-quality localized content.
- Rollouts are staged, tested, observable, and reversible.
- Secrets and personal data never belong in Git.

## Repository map

- `config/`: network-wide defaults and locale catalogue.
- `sites/`: registry of independently managed sites.
- `schemas/`: machine-readable configuration contracts.
- `docs/`: architecture, roadmap, release gates, and job-batch guidance.
- `research/`: niche validation, independent-agent task template, execution plan, ballot protocol and synthetic-only example.
- `schemas/agent-job.schema.json` and `schemas/campaign-manifest.schema.json`: contracts for auditable queued research jobs and campaigns.
- `scripts/aggregate_votes.py`: validates and aggregates ballots; it does not call an AI provider.
- `scripts/register_serp_capture.py`: registers manually captured Google results in a private local archive and returns a SHA-256 manifest; it does not scrape or upload screenshots.
- `scripts/build_serp_capture_queue.py`: deduplicates candidate query clusters from locked ballots into a limited manual Google SERP pilot worklist; it does not collect rankings.
- `config/research-team.json`: persistent logical research roster with stable seat IDs and a 20-seat pilot default.
- `schemas/research-task.schema.json`, `schemas/research-team.schema.json` and `schemas/agent-response.schema.json`: contracts for repeatable questions, the persistent team, and each agent's research-notes-plus-ballot response.
- `scripts/create_team_task.py`: prepares a fresh task batch using the same stable agent-seat IDs; it does not dispatch jobs or run agents.
- `scripts/team_runner.py`: stores tasks, jobs, full responses, lifecycle events and locked ballot hashes in a persistent SQLite ledger; it enforces legal job-state transitions, validates/locks ballot imports, finalizes tasks and produces per-task reports.
- `scripts/groq_agent.py`: optional, explicitly gated Groq Free-plan adapter using GPT-OSS-120B and built-in browser search; requires a user-supplied environment key and explicit free-tier acknowledgement, and does not run unless invoked.
- `scripts/generate_job_batch.py`: creates deterministic offline JSONL job records from a campaign manifest; it does not dispatch jobs or run agents.
- `tests/`: regression tests for configuration, vote aggregation, and job-batch generation.
- `docs/agent-voting.md`: ballot format, aggregation and Google-ranking opportunity requirements.
- `docs/google-serp-capture-workflow.md`: human-operated Google SERP capture, private storage, and hash-verification procedure.
- `docs/job-batch-generation.md`: how to prepare a one-off job batch without executing it.
- `docs/persistent-research-team.md`: how one reusable team receives many separate tasks and records results in the local ledger.
- `research/reusable-task.example.json`: example task definition; it is not an executed campaign.
- `admin-prototype/`: static concept only; not connected to production services.

**Selection priority:** choose an exact US website product with a credible, evidence-backed chance to reach Google's top 10 and selected top 3 results. No ranking is guaranteed; demand without rankability is insufficient.

## Reusable research team

The same logical research roster can receive a new versioned question repeatedly. Each task has separate job IDs, ballots, errors and results; prior ballots stay blind and are never mixed into a later task. Stable roster IDs are orchestration seats, not proof of persistent model instances or independent agents. Provider execution is not configured yet; generated jobs remain planned.

## Start here

1. Read [the architecture](docs/architecture.md).
2. Review [the roadmap and release gates](docs/roadmap.md).
3. Review [the niche decision record](research/niche-selection.md).
4. Treat all configuration as proposed until validated by tests and real market research.

## Security

Never commit API keys, passwords, private customer data, ad-network credentials, or production environment files. See [SECURITY.md](SECURITY.md).


## Optional free-tier agent adapter

The Groq adapter is opt-in and is not active by default. It requires a Groq API key stored only in the `GROQ_API_KEY` environment variable and `GROQ_FREE_TIER_ACK=YES` after the account owner verifies that the account is still on the Free plan. It applies conservative local limits of 8 requests/minute and 90 requests/UTC day. Never upgrade or add billing to bypass those caps without separate approval. Groq browser search is Exa-powered; it does not establish Google's exact organic top-ten results. Final Google SERP checks remain a separate evidence gate. See [the provider and ledger guide](docs/persistent-research-team.md).
