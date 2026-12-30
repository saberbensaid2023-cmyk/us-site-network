# Agent ballot aggregation

This is the deterministic, auditable vote-counting layer for the US project-discovery process.

## Run locally

Requires Python 3.10+ and no third-party packages.

```bash
# First build, manually review, and finalize the evidence queue as described below.
python scripts/aggregate_votes.py research/agent-ballots.example.json --evidence-review build/evidence-approved.json --output build/agent-vote-report.json
python -m unittest discover -s tests -v
```

## Ballot contract

Each independent agent submits one locked ballot with a unique `agent_id`, up to ten ranked exact project proposals, nine scores from 0–10, a confidence label, and at least one structured evidence record per nomination (URL, access date, claim, source type, and evidence kind). See `research/agent-ballot.schema.json` and the example ballot file.

The aggregator rejects duplicate agent IDs, missing dimensions, invalid evidence URLs, malformed nominations, and impossible probability pairs. It also refuses to produce a final ranking unless every ballot evidence claim has an exact matching human-approved source/claim record in the finalized evidence review; a review of a different agent, project, URL, or claim cannot satisfy the gate. It also reports how many agents placed a project anywhere in their top ten. It reports first-choice share, top-three share, median weighted score, median agent rank, median estimated Google top-10/top-3 probabilities and their low/high ranges, confidence counts, and unique evidence URLs.

## Important limits

- This code does not launch agents or call an AI provider.
- It does not establish that agents are statistically independent. It does not automatically verify cited pages or their claims.
- Vote share is not a probability of success.
- The example ballot is synthetic test data and must never be reported as market research.
- Real execution needs a provider adapter, rate-limit and budget controls, durable job storage, and source/evidence review.


## Google ranking is a first-class decision criterion

Each nomination must score realistic rankability separately from raw search demand. Agents must inspect real US top-10 organic results for target queries, record ranking URLs and result types, identify small/new domains and weak pages, and explain a credible route to top 10/top 3. No first-place guarantee is allowed. The score weights rankability at 25/100 and SERP opportunity at 15/100.


## Top-10 ranked project list and Google probability estimates

Each agent ranks up to ten specific projects and supplies two evidence-backed forecasts: the estimated chance of reaching Google top 10 within 12 months and top 3 within 18 months for a defined query cluster. Both are percentages from 0–100; top-3 cannot exceed top-10. The aggregator reports medians, not false precision. These forecasts are not guarantees and must be calibrated later against actual Search Console/rank-tracking outcomes. Do not pad the list with weak ideas just to reach ten.


Every forecast must identify 3–15 exact target queries and explain the SERP evidence. Low/high bounds are mandatory; the base estimate must fall inside its range. The report aggregates the medians of these bounds as well as the base estimates.


## Cross-agent evidence overlap audit

For each project, the aggregator now tracks normalized evidence URLs per agent and reports exact URLs cited by multiple agents, the agents sharing each URL, and the maximum share of ballots relying on one exact URL. It also retains shared-domain concentration metrics. URL normalization removes fragments and common tracking parameters, but keeps meaningful query parameters.

These are audit flags, not automatic penalties: a shared source can be authoritative, while different URLs or domains do not prove independent research. Review the underlying sources and the agents' reasoning before interpreting agreement. Never subtract votes merely because agents cite the same source; report the overlap alongside the vote shares.


The report also exposes scalable source-diversity indicators: total evidence citations, the percentage of citations that repeat an already-seen normalized URL, and how many agents supplied at least one URL not cited by another agent for that project. These describe citation overlap only. An exclusive URL is not automatically independent or reliable, and a repeated URL is not automatically weak. The indicators are designed to remain linear in the number of evidence citations rather than requiring an all-pairs comparison between thousands of agents.


## Evidence register quality gate

A ballot evidence item is no longer a bare URL. Each record must include:
- the source URL;
- the access date in ISO format;
- the precise claim the source is being used to support;
- whether the source is primary or secondary;
- whether the claim is observed, an estimate, or a hypothesis.

This makes unsupported links and blurred fact/estimate claims easier to audit. It does not yet verify that a page is reachable, that its contents support the stated claim, or that its data genuinely refers to the US. Those require a separate source-review stage. Never present schema validation as factual verification.


## Build the human evidence-review queue

After ballots have been locked, create a review queue:

```bash
python scripts/build_evidence_review.py ballots.json --output build/evidence-review.json
```

The queue groups normalized URLs to reduce duplicate review work, but preserves every agent/project/claim citation separately. It flags old or future access dates and creates explicit pending checks for page reachability, claim support, publication/data dates, US-market relevance, source classification, and any claimed Google SERP observation.

This command does not fetch websites and does not mark evidence verified. A reviewer must inspect the source and each linked claim, then record a decision. A stale access date is a review prompt, not proof that the underlying data is stale. Never use a pending queue as verified evidence.


Only after a reviewer edits the queue should it be finalized:

```bash
python scripts/finalize_evidence_review.py build/evidence-review-reviewed.json --output build/evidence-approved.json
```

The finalizer fails closed unless each source has an identified reviewer, review date and rationale; required source checks pass; every linked claim is approved individually; US relevance is confirmed; and any claimed Google SERP observation is either verified or explicitly marked not applicable. A pending or rejected item blocks finalization. This gate records human review decisions; it does not automate or guarantee their correctness.


## Evidence strength and diversity in project reports

The final report exposes a separate evidence profile for each project:
- primary-source citation share and count of distinct primary-source domains;
- observed, estimate, and hypothesis citation counts/shares;
- distinct domains supporting observed claims;
- existing URL/domain overlap and concentration indicators.

These fields are diagnostics, not automatic truth scores. A primary source can still be irrelevant or misread; an observed claim can still be weakly measured; multiple domains can repeat the same underlying dataset. The mandatory human gate checks that the cited page supports each exact claim and that the source is relevant to the US market.

**Do not silently blend these evidence-profile percentages into agent votes or Google ranking forecasts.** The current ranking order remains based on the agents' forecast and ballot signals; evidence diagnostics are shown alongside it so reviewers can spot projects whose apparent consensus rests mostly on estimates, hypotheses, or concentrated sources. A future evidence-adjusted ranking would need a separately documented, calibrated method and historical outcome data before it can affect the winner.


## Distinguish observed Google rankings from SEO estimates

Evidence records now require an `evidence_role` and `collection_method`. A ranking result can be labeled `google_serp` only with `observed` evidence collected by `manual_google_check`, including exact query, ranking URL, organic position 1–10, US country, en-US language, and observation date. Search-volume, CPC, keyword difficulty, and estimated traffic are estimates from an `seo_tool`; they are not Google ranking observations.

The human review queue preserves these fields. If any citation for a source claims a Google SERP observation, the reviewer must explicitly pass the Google SERP check; the finalizer and ranking gate reject a not-applicable or pending decision for that source. Sources with no SERP claims must use not_applicable. These controls validate metadata and record human decisions; they do not automatically query Google or prove a reviewer was correct. The research adapter's Exa/browser search is not a Google SERP measurement and must never be represented as one.


### Private, auditable Google SERP captures

The standard Groq research adapter uses Exa search and cannot capture Google SERPs. Agents must not emit `google_serp` evidence; they supply query and competitor leads in research notes. After ballots are locked, a human operator manually opens Google with US/en-US settings, captures the actual results page, and registers the screenshot in a private local archive with `scripts/register_serp_capture.py`.

The registration tool returns the ballot-compatible SERP fields plus a nested `serp_capture` manifest containing a SHA-256 digest, relative file path, capture timestamp, capture method, and media type. The screenshot stays local and must not be committed to this public repository. The evidence record's `url` is the ranking page; the manifest proves which private screenshot the reviewer inspected. See [the capture workflow](google-serp-capture-workflow.md).

The finalizer now requires `--capture-root` for any review containing Google SERP claims and verifies that each referenced file exists and matches its SHA-256 digest. A capture proves which file was reviewed, not that every US user saw identical rankings or that the rank persists.
