# RoofScope — first-site MVP

## Product decision

- Working name: RoofScope (temporary; no domain or trademark clearance).
- Audience: US homeowners preparing for a roof replacement and trying to understand a contractor quote.
- Initial product: roof-area/material-quantity planner plus quote arithmetic checker.
- Primary language: en-US.
- Monetization: ads are disabled until the site has useful original content, privacy/consent requirements are reviewed, and the property independently qualifies for an ad network.

## Why this is the first implementation

The initial research identified "roof replacement cost calculator" as a promising query cluster. The reported third-party keyword metrics are estimates, not a guarantee of rankability or revenue. The first release therefore targets a useful, transparent calculation rather than publishing unsupported local prices.

## Current MVP behavior

1. Accepts horizontal roof footprint in square feet.
2. Calculates a pitch multiplier using sqrt(1 + (rise / 12)^2), with pitch selectable from 0/12 to 12/12.
3. Adds a visible, editable material/waste allowance.
4. Converts adjusted surface area into roofing squares (100 sq ft each).
5. Optionally calculates the arithmetic quote total per roofing square.
6. Explains limitations and avoids claiming that a quote is fair or unfair.

All calculations run locally in the browser. No account, analytics, cookies, external API or backend is required.

## Important limitations

- The footprint and pitch method is an approximation for simple roof geometry. Hips, valleys, dormers, overhangs, multiple roof planes and measurement errors require more detailed inputs or professional measurement.
- Waste allowance is a user-editable planning assumption, not a universal recommendation.
- No material/labor price benchmarks are embedded. Do not add them until each region/material/range has credible sources, source dates, methodology and a maintenance owner.
- Quote-per-square is not a quality, code-compliance or price-fairness verdict.

## Next release gates

1. Validate calculator formulas and input boundaries with automated tests.
2. Conduct a manual US Google SERP review for each target query and record actual results separately from third-party keyword estimates.
3. Add a more detailed roof-shape / multi-plane workflow only if user testing shows it is needed.
4. Research defensible, dated US regional price sources before adding any cost ranges.
5. Complete accessibility, mobile, privacy, structured data and content review.
6. Validate the quote-comparison workflow with homeowners; it must distinguish included, excluded, unclear and not-applicable scope without judging contractor fairness.
6. Deploy only to a free preview environment after the repository's build/test path is verified. No paid domain, hosting, ads or API without explicit approval.

## Initial keyword cluster to validate

- roof replacement cost calculator
- calculate roof replacement cost
- replacing roof cost calculator
- roofing replacement cost calculator
- cost of roof replacement calculator
- roof replacement estimate calculator
- roof replacement quote checker

Keyword volumes and difficulty values must be rechecked with source, date, geography and tool methodology recorded. Similar query variants may share one search intent and must not be double-counted.
