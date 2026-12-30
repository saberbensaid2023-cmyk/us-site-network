# Architecture

## Target shape

The network is a portfolio of independent websites backed by a shared platform layer.

```text
Central control plane
  |-- site registry and configuration
  |-- release approvals, staged rollout and rollback
  |-- health, error and deployment overview
  |-- per-site analytics/ad configuration references
  |
Shared platform packages
  |-- accessible UI primitives
  |-- localization and locale routing
  |-- SEO metadata and structured-data helpers
  |-- consent/privacy components
  |-- content and calculation utilities
  |
Independent sites
  |-- unique brand, domain and audience
  |-- unique content and information architecture
  |-- per-site SEO and analytics
  |-- per-site ad-network approval/configuration
```

## Important separation

The central control plane manages configuration and operations. It must not turn independent sites into doorway pages or duplicate-content clones. Each site must solve a distinct audience problem and demonstrate original value.

## Proposed implementation sequence

1. Validate the first niche and the user problem.
2. Build one site as a standalone product with reusable shared packages.
3. Add automated checks, preview deployments, monitoring and rollback.
4. Add a secured control plane only after the first site's deployment workflow is understood.
5. Onboard further sites through validated templates and explicit per-site configuration.

## Security model

- Keep credentials in the hosting provider's secret manager, never in the repository.
- Require authentication, role-based authorization and audit logs for the future control plane.
- Separate preview and production environments.
- Use least-privilege tokens and rotate credentials.
- Do not expose ad-network or analytics secrets to public client-side code.
- A public repository must contain only source, documentation and non-sensitive sample configuration.

## Ads and compliance

Ad integration remains disabled in the foundation. Ad-network acceptance is reviewed separately for every website; approval of one property must never be treated as approval of the whole network. Privacy, consent, disclosures, tax and business obligations must be reviewed before monetization.
