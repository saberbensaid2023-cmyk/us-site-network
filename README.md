# US Site Network

An extensible network of independent, useful websites for the US market, operated through shared infrastructure and a future central control plane.

## Current status

The first prototype, **RoofScope**, is retained but paused pending commercial and SEO validation. **Washer Leak Help** is a safety-first washer-leak diagnostic MVP with 17 published HTML pages (11 topic-specific guides plus the homepage, FAQ, About, and policy/disclosure pages) and the purchased custom domain `washerleakhelp.com`. Its GitHub Pages deployment is being prepared for the custom domain; domain registration does not mean search demand or commercial viability has been validated. The public-web competitor review found substantial overlap with existing roof-cost calculators and contractor-quote comparison tools. No paid hosting, analytics, advertising, affiliate account or commercial partner has been activated. See [the competitive review](docs/roofscope-competitive-review-2026-12-30.md).

**Current decision:** the domain purchase is complete. Finish the low-cost technical domain connection, but do not add paid services, advertising, affiliate CTAs or commercial claims until an actual US Google SERP review identifies a specific underserved homeowner task and a defensible product advantage. The existing calculator code and tests are preserved for reuse.

## Principles

- Every site has its own brand, domain, audience, content, information architecture, analytics property, and SEO strategy.
- Shared code is used for common capabilities, not to mass-produce near-identical pages.
- The network has no fixed site or locale ceiling.
- A site only enables languages supported by real audience demand and high-quality localized content.
- Rollouts are staged, tested, observable, and reversible.
- Secrets and personal data never belong in Git.

## Repository map

- `config/`: network-wide defaults and locale catalogue.
- `sites/`: registry of independently managed sites; `sites/roofscope/` contains the preserved static prototype.
- `schemas/`: machine-readable configuration contracts.
- `docs/`: architecture, roadmap, release gates, competitive reviews and MVP specifications.
- `research/`: niche validation, independent-agent task template, execution plan, ballot protocol and synthetic-only example.
- `scripts/aggregate_votes.py`: validates and aggregates ballots; it does not call an AI provider.
- `scripts/register_serp_capture.py`: registers manually captured Google results in a private local archive and returns a SHA-256 manifest; it does not scrape or upload screenshots.
- `scripts/build_serp_capture_queue.py`: deduplicates candidate query clusters from locked ballots into a limited manual Google SERP pilot worklist; it does not collect rankings.
- `config/research-team.json`: persistent logical research roster with a 20-seat pilot default.
- `schemas/research-task.schema.json`, `schemas/research-team.schema.json` and `schemas/agent-response.schema.json`: contracts for repeatable questions, the persistent team, and each agent's research-notes-plus-ballot response.
- `scripts/create_team_task.py`: prepares a fresh task batch using the same stable agent-seat IDs; it does not dispatch jobs or run agents.
- `scripts/team_runner.py`: stores tasks, jobs, full responses, lifecycle events and locked ballot hashes in a persistent SQLite ledger.
- `scripts/groq_agent.py`: optional, explicitly gated Groq Free-plan adapter; requires a user-supplied environment key and explicit free-tier acknowledgement.
- `scripts/generate_job_batch.py`: creates deterministic offline JSONL job records; it does not dispatch jobs or run agents.
- `tests/`: regression tests for network configuration, vote aggregation, job batches, the RoofScope calculation engine and Washer Leak Help diagnostic logic.
- `docs/roofscope-mvp.md`: prototype scope, calculation assumptions and release gates.
- `sites/washer-leak/`: static symptom-first washer-leak diagnostic MVP with 17 published HTML pages: 11 topic-specific guides plus the homepage, FAQ, About, Privacy, Terms, and Disclosure pages. The original five guides cover bottom, spin-cycle, drain-cycle, detergent-drawer, and idle leaks.
- `docs/washer-leak-mvp.md`: project scope, competitor baseline, monetization hypotheses and release gates.

**Selection priority:** choose an exact US website product with a credible, evidence-backed chance to reach Google's top 10 and selected top 3 results. No ranking is guaranteed; demand without rankability is insufficient.

## Preserved prototype: RoofScope

RoofScope contains roof-surface and roofing-square calculations plus a side-by-side contractor quote comparison. It deliberately does not publish unsupported local price benchmarks. The code is retained, not approved for commercial launch. Resume only if new evidence supports a distinct product and query opportunity.

## Reusable research team

The same logical research roster can receive a new versioned question repeatedly. Each task has separate job IDs, ballots, errors and results; prior ballots stay blind and are never mixed into a later task. Stable roster IDs are orchestration seats, not proof of persistent model instances or independent agents. Provider execution remains subject to a verified free provider path and user-supplied credentials.

## Security

Never commit API keys, passwords, private customer data, ad-network credentials, or production environment files. See `SECURITY.md`.
