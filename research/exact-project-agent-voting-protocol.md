# Exact-project discovery and agent voting protocol

## Objective

Select one precisely defined US-focused website business, not a broad industry. The winning proposal must identify a user, a recurring problem, a concrete website product, a search acquisition path, and a plausible ad-supported business model.

## What counts as one project proposal

Every nomination must use this exact structure:

1. **Project name (working title)**
2. **Target user** — a specific US audience, not "everyone".
3. **Problem/job-to-be-done** — one recurring task or pain point.
4. **Exact website product** — what the visitor can do or get on the site.
5. **Primary search intents** — 5–15 exact US queries, grouped by intent.
6. **Google ranking opportunity** — for each query, inspect the actual top 10 organic results, identify weak/outdated/thin results, forums, small/new domains, content formats, SERP features, and the authority gap. Estimate a realistic path to top 10 and top 3; never promise #1.
7. **Competitor strength** — record ranking domain, page URL, page type, approximate domain/page authority where independently available, backlinks if verified, freshness, content depth and unique functionality. Mark unavailable metrics as unknown.
8. **Specific rankable pages** — map each proposed page to one distinct intent and explain why it deserves to outrank current results.
9. **Why existing results fail** — evidence from actual competing pages, reviews, forums or product tests.
10. **Differentiator** — a feature, workflow, dataset or explanation that is meaningfully better.
11. **Traffic strategy** — how non-branded organic visits can realistically be earned.
12. **Ad fit** — likely advertiser categories and page formats; do not equate CPC with publisher RPM.
13. **Content/data burden** — what must be researched and updated, and how often.
14. **MVP** — the smallest genuinely useful version.
15. **Risks and disproof** — strongest reasons the idea may fail.
16. **Evidence links and collection dates**.

Proposals that only say "build a calculator site", "finance niche", or "home improvement" are invalid.

## Independent voting design

Each research agent should:
- Explore independently and may nominate a project outside the current shortlist.
- Submit and rank up to ten complete project proposals, from rank 1 (best) to rank 10. If evidence supports fewer than ten, submit fewer; never pad the list.
- Score each proposal from 0 to 10 on the dimensions below. Also estimate two separate Google ranking probabilities as percentages from 0–100: (a) probability the proposed site/page set can reach Google's top 10 for its target query cluster within 12 months after launch, and (b) probability it can reach the top 3 within 18 months. Define the query cluster and time horizon; top-3 probability must not exceed top-10 probability. Supply 3–15 exact queries, a rationale of at least 50 characters, and low/high bounds for both forecasts; the base percentage must lie inside its range. Use the fields `query_cluster`, `forecast_rationale`, `top10_probability_low_pct`, `top10_probability_high_pct`, `top3_probability_low_pct`, and `top3_probability_high_pct`. These are forecasts, not guarantees.
- State confidence (low/medium/high) and cite evidence for every non-obvious claim.
- Explicitly list unknowns; never fill missing evidence with invented estimates.
- Avoid seeing aggregate votes until its ballot is locked, reducing herding.
- Disclose if it relied on another agent's proposal or source set.

## Weighted score (100 points)

- User pain and frequency: 10
- Search demand quality and durability: 10
- Realistic ability to reach Google top 10/top 3 for target queries: 25
- Organic SERP weakness and competitor gap: 15
- Proven competitor weakness / product gap: 15
- Clear usefulness and repeat/return potential: 10
- Ad suitability and monetization plausibility: 5
- Feasibility, cost and maintenance: 5
- Trust, safety and legal/policy manageability: 5

The agent's overall score is weighted, not a simple average. An agent must also give a separate confidence score. Low confidence cannot be hidden by a high numerical score.

## Aggregation

Report all of the following:
- Share of agents that nominated the exact project.
- Share ranking it in their top three.
- Median estimated top-10 and top-3 Google ranking probabilities, plus low/base/high ranges.
- Median rank position (1–10) across ballots.
- Median weighted score and score distribution.
- Evidence confidence distribution.
- Number of independent source sets.
- Main objections and contradictory evidence.

Do not interpret the vote share as the probability of commercial success. Agents can share model biases, sources and blind spots.

## Final selection gates

A project cannot win on votes alone. It must pass:
1. Manual review of the actual top 10 Google results for at least 15–20 target queries, using US location/language settings.
2. A documented ranking-opportunity matrix: query, intent, top-10 URLs, domain/page strength evidence, result type, weakness, proposed page, and reason a new site could outperform them.
3. Evidence that at least some priority queries are realistically contestable by a new domain; do not choose a niche where every valuable query is dominated by entrenched authorities unless a credible wedge exists.
4. Hands-on testing of at least five direct competitors where available.
5. Demand verification using dated US data and historical trend comparisons.
6. A defensible product gap demonstrated by evidence.
7. An MVP scope that can be built and maintained without unapproved paid services.
8. A conservative traffic and ad-revenue scenario with assumptions clearly stated.

## Candidate status

No exact project has been selected yet. Roofing, deck, asphalt and seller calculators remain research candidates only. New nominations are welcome from any category.

## Integrity statement

A large number of agents is not automatically equivalent to independent research. The system should deduplicate sources and near-identical proposals, track evidence lineage, use blind voting, and include a red-team stage. Do not claim that 10,000 or 20,000 agents ran unless execution logs prove the actual count.


## Non-negotiable Google ranking objective

The goal is not merely to enter a market with search demand. We must choose an exact product and initial page set where a new independent site has a defensible, evidence-based chance to earn top-10 rankings and, for selected long-tail queries, top-3 rankings. No agent may state that first place is guaranteed. Penalize SERPs dominated by official authorities, major brands, strong marketplaces, local packs, or highly developed specialist tools unless a narrow underserved query cluster exists. Separate ranking probability from business value: high demand with near-zero rankability is not a good first project.


## Mandatory top-10 ranked shortlist and percentage forecasts

Every agent must return a ranked list of up to ten exact projects. For each, provide `top10_probability_pct` and `top3_probability_pct`, with explicit query cluster and time horizon. Report the top ten projects in the final aggregate ranked primarily by the median top-10 probability, then first-choice share and weighted score. Never label an agent forecast as a real-world probability until calibrated against observed ranking outcomes. If fewer than ten projects meet the evidence threshold, return fewer and explain why.


The scoring weights above total exactly 100 points. The rankability estimate is also reported separately as a probability forecast; do not confuse that forecast with the weighted score.


## Google SERP evidence provenance (mandatory)

Do not mix observed Google rankings with third-party SEO estimates. Each evidence record must classify its role and collection method. A cited ranking result must be `evidence_role=google_serp`, `evidence_kind=observed`, and `collection_method=manual_google_check`, with exact query, ranking URL, organic position 1–10, US country, en-US language, and observation date. Keyword volume, CPC, difficulty, and estimated traffic from SEO platforms are estimates, not observed SERP facts.

The ballot validator rejects incomplete or mislabeled manual SERP records. The review queue requires explicit human verification of cited SERP claims; a project with no SERP claims must mark that check not applicable. A tool-generated metric cannot satisfy a manual Google SERP requirement. If Google could not be inspected directly, record the limitation and lower confidence rather than fabricate a result.
