# Roadmap and release gates

## Phase 0 — Foundation (current)

- [x] Create independent GitHub repository.
- [x] Define expandable network and locale configuration.
- [x] Define site registry contract.
- [ ] Validate configuration with automated tests.
- [ ] Complete first-niche evidence review.

## Phase 1 — Niche selection

A niche cannot be approved from keyword-volume estimates alone. Review:
- US demand history over 3–4 years where reliable data exists.
- Search-result composition and the actual top 10 results for priority queries.
- Competitor tool quality, depth, trust signals and content coverage.
- Search intent, seasonality, commercial value and likely page RPM (as a scenario, not a promise).
- A defensible product gap and realistic ability to produce expert-reviewed content.
- Whether a new site can offer substantially better utility rather than another generic calculator.

**Gate:** approve one niche only when evidence, differentiation, and build scope are documented.

## Phase 2 — First website

- Build one useful, fast, mobile-first product.
- Publish original explanations, assumptions, sources and limitations.
- Add technical SEO, indexability checks, structured data only where appropriate, and accessible navigation.
- Add tests for calculations and localization.
- Launch initially without paid services or advertising unless separately approved.

**Gate:** no launch until functionality, content quality, privacy, security and SEO checks pass.

## Phase 3 — Operations

- Establish preview and production deployment.
- Add monitoring, error reporting, backup/export and rollback.
- Document repeatable release procedure.

## Phase 4 — Central control plane

- Authentication and role-based permissions.
- Site registry and per-site settings.
- Deployment status, logs/health summaries and controlled rollout.
- Audit trail and rollback workflow.
- Central ad configuration references, without assuming shared approval.

**Gate:** security review before connecting production credentials.

## Phase 5 — Expansion

Add sites and languages only when each has evidence of demand, unique purpose, original content and a measurable reason to exist. There is no fixed network size limit.

## Non-negotiable release rules

- No destructive change without a backup or rollback path.
- No network-wide rollout without staging and regression tests.
- No paid service, domain purchase or subscription without explicit user approval.
- Never claim ranking, traffic, revenue, deployment or ad approval without measured evidence.
