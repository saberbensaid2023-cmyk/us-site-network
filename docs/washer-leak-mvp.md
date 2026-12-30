# Washer Leak Help — MVP

## Project status

**Started: 30 December 2026.** This is the first content-led consumer problem-solving site in the US Site Network. Working slug: `washer-leak`. Brand and domain are not final. No domain, hosting, analytics, ads, or paid tools have been purchased or configured.

## Audience and job to be done

US homeowners and renters who find water around a washing machine and need to understand likely causes, immediate safety steps, what they can inspect without opening the appliance, and when to stop and call a technician.

The MVP deliberately focuses on leaks only. It is not a general appliance repair encyclopedia and does not diagnose a confirmed failed component.

## Product angle

Organize answers around two observable clues:
1. Where the water first appears: front, rear, underneath, or unknown.
2. When it appears: filling, washing, spinning, draining, while off, or unknown.

The initial interactive guide returns cautious, symptom-specific next steps. It avoids recommending a replacement part based on a symptom alone, opening panels, tipping the appliance, or touching wet electrical equipment.

## First content clusters

The first five manually authored, symptom-specific guides are now in `sites/washer-leak/`:
- `washer-leaking-from-bottom.html`
- `washer-leaking-during-spin-cycle.html`
- `washer-leaking-during-drain-cycle.html`
- `detergent-drawer-leaking.html`
- `washer-leaking-when-not-in-use.html`

The home page links to each guide. Shared article styling is in `article.css`. The two-question diagnostic now returns location- and timing-aware fallback guidance for all 24 valid combinations, rather than collapsing most combinations into one generic answer. Tests cover all 24 combinations.


- Washer leaking from the bottom
- Washer leaking from the front door
- Washer leaking from the detergent dispenser
- Washer leaking from the back / inlet hoses
- Washer leaking during spin cycle
- Washer leaking during drain cycle
- Washer leaking while switched off
- Washer leaking only sometimes
- Front-load vs top-load leak clues
- What to record before calling an appliance technician

Each article must add original value: distinct symptom pattern, model-type caveats, safe observation steps, clear stop conditions, and manufacturer/manual references. Do not publish near-duplicate doorway pages.

## Monetization hypotheses

- Display ads after the site has useful content and meets the ad network's then-current policies.
- Appliance parts affiliate links where a page genuinely helps identify a compatible item. Never recommend a part until compatibility and likely failure are adequately established.
- Repair-service referrals only if a reputable, transparent program is available and the page's intent supports it.

An official AppliancePartsPros affiliate page currently advertises 7–9% commission, $67 average order value, 6% conversion, and 30-day return window. These are merchant-reported program metrics, not our expected conversion or revenue: https://www.appliancepartspros.com/aff/
Highway 61 Parts advertises 7–9%, $47 average order, 9% conversion and 30-day window: https://highway61parts.com/pages/affiliate-program
Do not include affiliate links until accepted and disclosures are in place.

## New source review — 30 December 2026

A fresh manufacturer-source review supports the editorial distinctions but also confirms that broad washer-leak queries are competitive:
- Maytag explicitly separates bottom leaks during fill, spin and drain, and notes imbalance, pump/drain path and seal possibilities: https://www.maytag.com/blog/washers-and-dryers/washing-machine-leaking.html
- LG's US help library distinguishes front-door gasket debris, drain-filter cap seating, inlet hoses and drain-hose/standpipe overflow; several pages were updated in 2026: https://www.lg.com/us/support/help-library/lg-front-load-washing-machine-leakage-the-washing-machine-leaks-water-at-the-front--20155092722340
- Samsung's US guide explains hose connections, door gasket debris, detergent type/amount and dispenser assembly: https://www.samsung.com/us/support/troubleshoot/TSG10001007/
- Sears PartsDirect covers leaks while idle, including supply hoses and inlet valves: https://www.searspartsdirect.com/diy/article/why-is-my-washing-machine-leaking-when-not-in-use/

Search-result review also found broad content from Maytag, Sears PartsDirect, manufacturer support libraries and service businesses. Therefore, the site must not claim the niche is uncontested. The plausible gap is a neutral cross-brand guide that distinguishes the first visible wet spot from where a puddle eventually collects, separates appliance leaks from household drain overflow, and helps users prepare accurate evidence for a technician. This remains a hypothesis, not a proven ranking advantage.


- Maytag's guide provides causes by leak location and cycle phase, including bottom, fill, spin, drain and hose leaks: https://www.maytag.com/blog/washers-and-dryers/washing-machine-leaking.html
- GE Appliances provides symptom-oriented washer troubleshooting and location clues: https://repair.geappliances.com/resources/faq/article/washer-troubleshooting-guide
- Sears PartsDirect covers intermittent leaks and model/part-level explanations: https://www.searspartsdirect.com/diy/article/why-is-my-washing-machine-leaking-when-not-in-use/
- iFixit provides a community-maintained leaking-washer troubleshooting flow: https://www.ifixit.com/Troubleshooting/Washing_Machine/Leaking/484423

The opportunity is not "no competitors." The hypothesis is that a neutral, highly focused, observable-symptom-first experience can be easier to use than manufacturer support pages, service-company lead pages, and broad repair catalogs. This is not yet validated by Google top-10 captures or keyword-volume data.

## Qualitative customer-problem evidence

Public owner discussions show concrete cases worth addressing, but forum posts are anecdotal and cannot establish search volume:
- A December 17, 2026 Reddit thread about a newly installed LG washer leaking from its detergent drawer attracted substantial discussion. Replies raised detergent suds, dispenser insert/assembly, and possible warranty/service paths: https://www.reddit.com/r/Appliances/comments/1ynh03z/new_washing_machine_leaking_from_detergent_drawer/
- Another owner described intermittent water collecting beneath a washer despite visible supply and drain connections appearing dry; replies discussed water tracking along hidden hoses and intermittent leaks: https://www.reddit.com/r/appliancerepair/comments/1jngkds
- A separate owner reported a slow detergent-drawer leak that eventually appeared at a lower cabinet seam, illustrating why the puddle location may not reveal the original source: https://www.reddit.com/r/Appliances/comments/1pzxfuj

Product implication: pages should distinguish where water first escapes from where it eventually pools, and should cover newly installed machines, detergent dosing, dispenser inserts, and warranty-safe next steps. Do not copy forum repair instructions or present unverified user guesses as facts.

## Initial query map (intent hypotheses; volume not yet verified)

| Query cluster | Primary page | Search intent |
|---|---|---|
| washer leaking from bottom / underneath | `washer-leaking-from-bottom.html` | Identify source from puddle and cycle timing |
| washer leaking during spin cycle | `washer-leaking-during-spin-cycle.html` | Diagnose cycle-specific leak |
| washer leaking during drain cycle | `washer-leaking-during-drain-cycle.html` | Separate drain hose from household drain overflow |
| washer detergent drawer leaking | `detergent-drawer-leaking.html` | Resolve dispenser overflow and suds questions |
| washer leaking when not in use | `washer-leaking-when-not-in-use.html` | Understand pressurized supply or inlet valve clues |

These are target phrases, not measured keyword volumes or guaranteed ranking opportunities. Do not create near-duplicate variants such as separate pages for every wording until SERP overlap and demand have been checked.

## Release gates

1. Capture actual US Google top-10 results for 20–30 exact queries, recording query, date, location setting, ranking URL, page type, and weak/strong content evidence. General web search snippets are not a substitute.
2. Obtain reliable query-volume and trend evidence for the priority clusters; label third-party estimates clearly.
3. Review all safety guidance against manufacturer manuals and reputable technical sources; add expert review before production.
4. Add article templates and at least 5 genuinely distinct, fully sourced guides.
5. Test keyboard navigation, mobile layout, form behavior, metadata, canonical URLs, crawlability, and page performance.
6. Add editorial policy, author/reviewer credentials where applicable, citations, update dates, affiliate disclosure, privacy and contact pages.
7. Launch only after the above gates; no ranking, traffic, revenue, or AdSense acceptance claims without measured evidence.

## Current prototype

`sites/washer-leak/` contains a static, no-backend two-question symptom guide. It is a functional prototype, not a production diagnosis or a substitute for professional repair. No canonical URL is published yet. Add canonical tags, sitemap and robots directives only after a production domain and deployment path are chosen.
