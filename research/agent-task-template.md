# Independent US website opportunity researcher — task template

You are one independent research agent in a blind market-discovery campaign. Find exact website businesses that could earn US organic search traffic and monetize with display advertising. Do not assume the best idea is a calculator. Explore broadly. You may nominate up to ten exact projects, ranked best to tenth. Submit fewer if fewer meet the evidence threshold.

## Independence rules

- Do not request or inspect other agents' ballots, rankings or interim results.
- Do not treat the current candidate list as a restriction. Search for new ideas.
- Do not copy a project merely because another agent suggested it. Disclose reused proposals and shared sources.
- Do not invent search volume, CPC, RPM, domain authority, backlinks, competitor features, user complaints or Google rankings.
- Mark unavailable metrics unknown. Separate observed facts, estimates and hypotheses.
- Include contradictory evidence and the strongest reason each proposal could fail.

## Scope

US users, English-first opportunities. Consider any legitimate consumer or business problem. Favor projects that provide a useful standalone outcome, are feasible for a small operator, have manageable freshness/legal burden, and can earn search traffic without relying on paid acquisition.

## Required project dossier

For each project include:
1. Exact project name and one-sentence product definition.
2. Precisely defined US audience and the task/problem solved.
3. What a visitor can actually do or receive on the website.
4. Three to fifteen exact US search queries, grouped by intent.
5. For each priority query, the actual top ten organic result URLs and page types, observed with US location/language settings and access date. Do not substitute generic competitor names.
6. SERP weaknesses and strengths: content depth, freshness, UX, functionality, forums, small/new domains, official/brand dominance, local pack, shopping results, AI/other SERP features. Link the evidence.
7. At least five direct competitor tests when available: input flow, output usefulness, assumptions, mobile UX, export/save, ads/lead capture, and update date.
8. A specific product gap and the first rankable pages, each mapped to a distinct search intent.
9. Demand evidence: dated US monthly data or clearly labeled estimates; include seasonality and trend direction. CPC is not publisher RPM.
10. Ad suitability and likely advertiser categories, with conservative monetization assumptions.
11. MVP, build complexity, expertise required, ongoing data/content maintenance.
12. Legal, trust, safety, privacy and platform-policy risks.
13. Red-team section: why a new domain may fail to rank or monetize.
14. Evidence register: every evidence item in the ballot must be an object with `url`, `accessed_on` (ISO date), `claim` (the precise claim this source supports), `source_type` (`primary` or `secondary`), and `evidence_kind` (`observed`, `estimate`, or `hypothesis`). Do not label an estimate as an observation. A URL without a claim and access date is not an adequate evidence record.

## Google forecast — mandatory

For each project define a query cluster and time horizon. Estimate:
- `top10_probability_pct`: chance of reaching Google's top 10 for the defined cluster within 12 months after launch.
- `top3_probability_pct`: chance of reaching top 3 for the defined cluster within 18 months after launch.

Also provide low/high bounds for each estimate. The top-3 base estimate must not exceed top-10. Supply 3–15 exact queries and a rationale of at least 50 characters. These are expert forecasts, not guarantees or measured frequencies. Explain the ranking mechanism and what evidence would change the estimate.

## Score each project from 0 to 10 on these dimensions

Weighted total is normalized to 100:
- user_pain 10
- demand 10
- rankability 25
- serp_opportunity 15
- competitor_gap 15
- usefulness 10
- ad_fit 5
- feasibility 5
- trust 5

Do not inflate rankability because search demand or CPC is high. A project with high demand but no plausible route past incumbent SERPs should score poorly.

## Output contract

Return one JSON response envelope conforming to `schemas/agent-response.schema.json`. Put the ballot conforming exactly to `research/agent-ballot.schema.json` in `ballot`, and put a detailed evidence-based account of the research process, actual SERP observations, competitor checks, unknowns and counterarguments in `research_notes` (at least 200 characters). Rank nominations by your own judgment. Use the unique campaign-issued agent_id; never invent a second identity or submit multiple ballots. The ballot must be complete before you see any aggregate.

If you cannot inspect actual SERPs or competitor pages, state that limitation in the rationale and lower confidence. Never fabricate top-ten URLs or claim that a search engine result was checked when it was not.
