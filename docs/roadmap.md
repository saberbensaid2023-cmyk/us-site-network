# Roadmap and release gates

## Phase 0 — Foundation (current)

- [x] Create independent GitHub repository.
- [x] Define expandable network and locale configuration.
- [x] Define site registry contract.
- [x] Validate configuration with automated tests.
- [ ] Complete first-niche evidence review.

## Phase 1 — Independent research campaign setup\n\n- [x] Define a blind ranked ballot for up to ten exact projects per agent.\n- [x] Require top-10 and top-3 Google ranking forecasts, query clusters, rationale and low/high uncertainty bounds.\n- [x] Add provider-neutral queue/job and campaign manifest contracts.\n- [x] Document staged scaling, source lineage, budget caps and the rule against claiming unrun agents.\n- [x] Define one reusable research team with stable roster IDs across tasks.
- [x] Define separate versioned task manifests and blind ballot boundaries.
- [x] Prepare task batches that reuse the same roster IDs without reusing job IDs or prior votes.
- [ ] Select and approve a no-cost pilot execution method; do not connect paid providers without explicit approval.\n- [ ] Run a small pilot, inspect evidence quality and calibrate the task before scaling.\n\n## Phase 2 — Niche selection

A niche cannot be approved from keyword-volume estimates alone. Review:
- US demand history over 3–4 years where reliable data exists.
- Search-result composition and the actual top 10 results for priority queries.
- Competitor tool quality, depth, trust signals and content coverage.
- Search intent, seasonality, commercial value and likely page RPM (as a scenario, not a promise).
- A defensible product gap and realistic ability to produce expert-reviewed content.
- Whether a new site can offer substantially better utility rather than another generic calculator.

**Gate:** approve one niche only when evidence, differentiation, and build scope are documented.

## Phase 3 — First website

- Build one useful, fast, mobile-first product.
- Publish original explanations, assumptions, sources and limitations.
- Add technical SEO, indexability checks, structured data only where appropriate, and accessible navigation.
- Add tests for calculations and localization.
- Launch initially without paid services or advertising unless separately approved.

**Gate:** no launch until functionality, content quality, privacy, security and SEO checks pass.

## Phase 4 — Operations

- Establish preview and production deployment.
- Add monitoring, error reporting, backup/export and rollback.
- Document repeatable release procedure.

## Phase 5 — Central control plane

- Authentication and role-based permissions.
- Site registry and per-site settings.
- Deployment status, logs/health summaries and controlled rollout.
- Audit trail and rollback workflow.
- Central ad configuration references, without assuming shared approval.

**Gate:** security review before connecting production credentials.

## Phase 6 — Expansion

Add sites and languages only when each has evidence of demand, unique purpose, original content and a measurable reason to exist. There is no fixed network size limit.

## Non-negotiable release rules

- No destructive change without a backup or rollback path.
- No network-wide rollout without staging and regression tests.
- No paid service, domain purchase or subscription without explicit user approval.
- Never claim ranking, traffic, revenue, deployment or ad approval without measured evidence.
