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
- `scripts/generate_job_batch.py`: creates deterministic offline JSONL job records from a campaign manifest; it does not dispatch jobs or run agents.
- `tests/`: regression tests for configuration, vote aggregation, and job-batch generation.
- `docs/agent-voting.md`: ballot format, aggregation and Google-ranking opportunity requirements.
- `docs/job-batch-generation.md`: how to prepare a job batch without executing it.
- `admin-prototype/`: static concept only; not connected to production services.

**Selection priority:** choose an exact US website product with a credible, evidence-backed chance to reach Google's top 10 and selected top 3 results. No ranking is guaranteed; demand without rankability is insufficient.

## Start here

1. Read [the architecture](docs/architecture.md).
2. Review [the roadmap and release gates](docs/roadmap.md).
3. Review [the niche decision record](research/niche-selection.md).
4. Treat all configuration as proposed until validated by tests and real market research.

## Security

Never commit API keys, passwords, private customer data, ad-network credentials, or production environment files. See [SECURITY.md](SECURITY.md).
