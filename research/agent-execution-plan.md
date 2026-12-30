# Agent research execution plan

## Current truth

The repository currently contains a ballot contract and deterministic aggregation code. It does **not** contain a live agent runner, queue, provider credentials, or completed independent agent executions. Synthetic ballots are test fixtures only. No agent count or vote result may be claimed without immutable run logs and validated ballots.

## Persistent team and recurring tasks

The team registry is long-lived; tasks are short-lived, versioned assignments. Stable logical seat IDs recur across task runs, while job IDs, prompts, ballots, outcomes and aggregates are unique to each task. Earlier ballot contents and interim vote totals remain hidden from later tasks. A task may receive prior-task summaries only when explicitly configured. Stable seat IDs are not evidence of persistent model memory or provider-level independence.

## Execution architecture

Use a provider-neutral control plane with these components:

1. **Campaign manager** creates a versioned campaign with the frozen task prompt, ballot schema version, allowed market, deadline, and explicit budget/concurrency ceilings.
2. **Candidate-space sampler** assigns research lanes, not predetermined winning niches. Lanes cover broad US consumer, household, work, education, local-information, hobby, small-business, and practical decision tasks. Agents may leave their lane and nominate any exact project.
3. **Queue** stores one immutable job per agent assignment. Job states: queued, leased, running, submitted, validated, rejected, timed_out, failed. Each job has a lease expiry and bounded retry count.
4. **Provider adapter** implements one interface: submit task, poll/read response, report provider/model metadata, usage and cost. Provider credentials are injected at runtime and never committed.
5. **Evidence verifier** checks URL syntax, reachable source metadata when permitted, query/SERP snapshots and timestamps, duplicate URLs, and copied-source overlap. A syntactically valid URL is not proof that the claim is true.
6. **Blind ballot vault** locks each agent's ballot before aggregate results are exposed. Agents cannot read other ballots or interim leaderboards.
7. **Deduplication and independence audit** clusters near-identical project descriptions and shared sources; records model/provider family and evidence lineage. Correlated agents are not counted as independent evidence.
8. **Aggregator** validates the locked ballots and calculates vote shares, ranks, weighted scores, median top-10/top-3 forecasts and uncertainty bounds.
9. **Red team** receives the shortlist only after the independent phase and must produce disconfirming evidence.
10. **Human gate** approves any final niche, paid provider, domain purchase, paid data source, production launch, or ad activation.

## Safe scale-up

Do not jump directly to 10,000–20,000 calls. Run staged cohorts:

- **Pilot: 12–20 jobs** across unrelated research lanes. Validate the prompt, schema, source quality, duplicate detection and actual cost.
- **Calibration: 50–100 jobs**. Measure failure rates, source overlap, forecast spread and useful novel nominations.
- **Expansion: 250–500 jobs**, only if pilot quality passes and a free/approved provider path exists.
- **Large campaign: 1,000+ jobs**, only after measured cost, latency, quality and queue stability are acceptable.
- **10,000–20,000 jobs** only when budget, provider quotas, independent source diversity, and evidence-review capacity are explicitly approved.

The number of jobs is not the number of independent agents. Report both, with provider/model diversity and source-overlap statistics.

## Budget and privacy controls

- Default maximum paid spend is zero; paid services are disabled until explicit approval.
- Every job has a maximum token/usage budget, timeout and retry cap.
- Campaign manager stops dispatch when the approved cap is reached.
- No personal data is needed; research concerns public US market information.
- Never put API keys, cookies, or provider secrets in Git, ballots, logs or prompts.
- Do not scrape in ways that violate site terms or bypass access controls. Prefer public SERP datasets, official APIs or manually captured results where allowed.
- Keep source URL, access date, query, market/language settings and a short claim supported by the source.

## Ranking forecast calibration

An agent's top-10/top-3 percentage is a subjective forecast, not an observed probability. Preserve the query cluster, time horizon, base estimate, low/high bounds and rationale. After launch, compare predictions with actual Google Search Console and rank-tracking outcomes at fixed intervals. Calculate calibration error only after enough comparable observations exist.

## Completion criteria

A campaign is complete only when:
- every dispatched job has a terminal state;
- submitted ballots are immutable and schema-valid;
- failed/rejected/time-out jobs are counted;
- agent and source overlap are measured;
- the aggregate is reproducible from archived ballots;
- the shortlist has a red-team report and manual SERP review.

Never publish a percentage without its denominator, cohort size, forecast definition and uncertainty context.
