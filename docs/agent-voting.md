# Agent ballot aggregation

This is the deterministic, auditable vote-counting layer for the US project-discovery process.

## Run locally

Requires Python 3.10+ and no third-party packages.

```bash
python scripts/aggregate_votes.py research/agent-ballots.example.json --output build/agent-vote-report.json
python -m unittest discover -s tests -v
```

## Ballot contract

Each independent agent submits one locked ballot with a unique `agent_id`, one to three exact project proposals, eight scores from 0–10, a confidence label, and at least one valid evidence URL per nomination. See `research/agent-ballot.schema.json` and the example ballot file.

The aggregator rejects duplicate agent IDs, missing dimensions, invalid evidence URLs, and malformed nominations. It reports first-choice share, top-three share, median weighted score, confidence counts, and unique evidence URLs.

## Important limits

- This code does not launch agents or call an AI provider.
- It does not establish that agents are statistically independent.
- Vote share is not a probability of success.
- The example ballot is synthetic test data and must never be reported as market research.
- Real execution needs a provider adapter, rate-limit and budget controls, durable job storage, and source/evidence review.


## Google ranking is a first-class decision criterion

Each nomination must score realistic rankability separately from raw search demand. Agents must inspect real US top-10 organic results for target queries, record ranking URLs and result types, identify small/new domains and weak pages, and explain a credible route to top 10/top 3. No first-place guarantee is allowed. The score weights rankability at 25/100 and SERP opportunity at 15/100.
