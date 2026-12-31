**Status update — 31 December 2026:** The brand is now **Washer Leak Help** and the custom domain `washerleakhelp.com` has been purchased for two years. The GitHub Pages build publishes the contents of `sites/washer-leak/` as the site root. The custom-domain rollout adds a root-level `CNAME` file as repository metadata and updates canonical, Open Graph, structured-data, sitemap and robots URLs to `https://washerleakhelp.com/`. Because this site deploys through a custom GitHub Actions workflow, the CNAME file alone does not set the Pages custom domain: the repository's **Settings → Pages → Custom domain** field must also be set to `washerleakhelp.com`. DNS must still be configured at the registrar and HTTPS must be verified after propagation. This purchase supersedes earlier pre-purchase notes below; it does **not** supersede the separate SEO-demand, competitor, safety, editorial or commercial validation gates.

# Washer Leak Help — MVP

## Project status

**Started: 30 December 2026.** This is the first content-led consumer problem-solving site in the US Site Network. Working slug: `washer-leak`; public brand: **Washer Leak Help**; purchased custom domain: `washerleakhelp.com`. The site remains an MVP. No paid hosting, analytics, ads, or other paid tools have been configured.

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

`sites/washer-leak/` contains a static, no-backend two-question symptom guide. It is a functional prototype, not a production diagnosis or a substitute for professional repair. The canonical URLs, sitemap and robots directives are configured for `https://washerleakhelp.com/`. The custom domain is not considered live until registrar DNS, GitHub Pages domain recognition, certificate provisioning and live URL checks all pass.


## Pay-per-call partner research — 30 December 2026

Purpose: identify real networks that can attribute calls from this SEO site and pay for qualifying inbound appliance-repair calls. This is a research shortlist, not evidence that any network has approved this site. No application has been submitted, no agreement accepted, and no tracking number has been issued.

### Priority candidates

1. **Lead Smart — first application candidate.** Its official publisher page accepts Website/SEO traffic without the Loom walkthrough required for Paid Ads, describes tracking numbers and real-time call/revenue reporting, and states monthly Net 10 payments on its registration page. Its publisher FAQ says minimum payout is $10 and describes monthly payments, but the campaign's actual appliance-repair payout, duration, geography, rejection rules and any buyer/appointment conditions must be confirmed in the account before implementation. Offer listings show a nationwide Appliance Service campaign for appliance repair/install calls, but OfferVault is a directory, not the contract. Official pages: https://www.leadsmartinc.com/affiliate-program and https://leadsmartinc.com/affiliates. Supporting listing: https://www.offervault.com/offer/09f5aa97d10f02dca49bad3d879ce8f3/appliance-service-nationwide-pay-per-call

2. **Lead Hole — strong product fit, verify commercial risk before applying.** Its official Appliance Repair campaign explicitly includes washer/dryer faults and dishwasher leaks; it accepts owned-site SEO traffic, issues Ringba tracking numbers, and publishes qualification rules around genuine repair intent, accepted geography and minimum connected duration. Its terms state Net 15 monthly, but critically, publisher payment is conditional on the advertiser first paying Lead Hole; a call appearing in reports is not a payment guarantee, and payouts can later be adjusted or withheld. No fixed minimum duration or payout amount was visible on the campaign page; get both in writing. Official campaign: https://leadhole.com/campaigns/appliance-repair-pay-per-call/ ; terms: https://leadhole.com/terms/

3. **Service Direct — established category fit, but quality bar and variable payout.** Its official affiliate page explicitly lists Appliance Repair, offers Static DID tracking without complex integration, and describes a large US buyer marketplace. Payouts are dynamic by geography and buyer inventory, not a fixed rate. It scores calls for caller need and booked-appointment rate, so a long call alone may not be billable. Apply only after asking whether a small new SEO site can qualify and whether the washer-repair subcategory has live buyers in enough ZIP codes. https://servicedirect.com/pay-per-lead-affiliate-program/ and https://servicedirect.com/easy-earn/

### Secondary / later-stage candidates

4. **eLocal — legitimate tracking infrastructure, poor first fit for a new site.** It welcomes affiliates located in any country but accepts US traffic only. Its official page says it is highly selective and expects experienced affiliates; weekly payments depend on meeting an agreed minimum monthly call volume. It assigns unique tracking numbers by vertical. Keep as a later option after the site has real organic traffic and call history. https://www.elocal.com/affiliate-contact/

5. **Inquirly — offer-directory lead only.** An OfferVault listing describes a nationwide Appliance Repair offer with variable revenue-share payouts up to a stated $65 per call, but explicitly says experience is required. Do not treat the advertised maximum as an expected payout; verify the network's own current offer page, SEO acceptance and written terms before considering it. https://www.offervault.com/offer/91c3f929b346013f6f4ef762b95f2def/appliance-repair-nationwide-24-7-experience-required

6. **Exclusive Live Calls — high-intent, probably too strict for launch.** An OfferVault listing advertises a $54 CPA for appliance-repair calls, but requires live transfers, at least 90 seconds, the decision-maker, genuine appointment/service intent, ZIP validation and manual approval. It is not a simple pay-for-any-qualified-duration call. Verify directly with the network; listing alone is insufficient. https://newui.offervault.com/offer/17995510c30dd2b6c538b84a0de96c4d/appliance-repair-pay-per-call-fix-static-payment-campaign

7. **DOPPCALL — low-priority backup.** An OfferVault listing describes a $15 appliance-repair call offer with a 120-second post-IVR buffer, monthly Net 45 terms and a $100 minimum threshold. Those terms may delay cash flow and must be confirmed with the network. https://www.offervault.com/offer/de2345f885bde83bd15a26b7492e3002/appliance-repair-or-pay-per-call-or-120-seconds-after-ivr

### Rejected for the current stage

- **Arix Network:** its SEO application asks for Google Search Console and analytics screenshots, estimated daily call volume, call-tracking platform, and ID/passport images; it shows a $50 threshold, 120-second post-IVR buffer and English-only calls. This is too demanding and asks for sensitive identity material before we have proven traffic. Do not submit it now. https://arixnetworkinc.com/apply/seo-website/

### Mandatory questions before any network is integrated

- Does the specific campaign accept a new content/SEO website with no established call volume?
- Is the washer leak / washer repair need actually covered, not merely generic appliance repair?
- Which ZIP codes have active buyers today, and what happens when no buyer is available?
- What exact call duration, IVR time, caller intent, service area, repeat-caller and appointment rules make a call billable?
- Is payment due for an otherwise valid call even if the caller declines the quote or does not complete the repair? If appointment booking is a factor, what exact threshold applies?
- Can the publisher see call recordings or review reasons for rejected calls and dispute them?
- What is the payout per ZIP/service, minimum threshold, payment schedule, reversals/clawbacks, and who bears non-payment risk?
- Are calls routed through a unique tracking DID that the network supplies and maintains?

### Current decision

Start by requesting campaign details from Lead Smart and Lead Hole, then compare Service Direct. Do not place any phone number or affiliate CTA on the live site until one partner confirms in writing: SEO acceptance, washer-repair buyer coverage, tracking, qualification rules, payout and payment responsibility. Never tell visitors that a call is free or guaranteed unless the partner confirms it. Clearly disclose the commercial referral relationship near the call CTA. Keep the editorial diagnosis independent of the commission.



### Follow-up verification — official pages checked 30 December 2026

- Lead Smart's publisher registration page confirms Website/SEO applications do not need a Loom ad-account walkthrough and lists monthly Net 10 payments. Its affiliate FAQ says joining is free, no contract is required, the minimum payout is $10, and approved publishers receive tracking numbers and ZIP/service reporting. This makes it the first network to contact, not an approved partner. Sources: https://leadsmartinc.com/affiliates and https://leadsmartinc.com/news/press-faq
- Important distinction: Lead Smart's separate contractor/buyer page advertises a $1 setup fee and $30 appliance-repair price per call. That is what a contractor pays to buy calls, not the publisher's commission. Do not treat $30 as our payout or sign up through the buyer checkout: https://www.leadsmartinc.com/pay-per-call
- Lead Hole's official campaign page explicitly lists washer/dryer faults and dishwasher leaks, accepts owned-site SEO traffic, and provides Ringba tracking after approval. Its terms make payment conditional on the advertiser paying Lead Hole first; reported calls can still be rejected after validation. Campaign duration floor and exact payout must be confirmed in writing: https://leadhole.com/campaigns/appliance-repair-pay-per-call/ and https://leadhole.com/terms/
- Service Direct officially lists Appliance Repair, but says pricing is dynamic according to active advertiser inventory and ZIP code. It scores calls for caller need and booked-appointment rate. Therefore, a connected call of sufficient duration may still fail monetization; do not promise a flat payout: https://servicedirect.com/pay-per-lead-affiliate-program/
- FTC disclosure requirement: a paid or commission-based material connection should be disclosed clearly and conspicuously close to the relevant recommendation/call CTA. Proposed plain-language disclosure for the site, once a partner is approved: "We may earn a commission if you call a service provider through this page. This does not affect our troubleshooting guidance." Review final wording and placement against the FTC guidance before launch: https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking and https://www.govinfo.gov/content/pkg/CFR-2026-title16-vol1/xhtml/CFR-2026-title16-vol1-sec255-5.html

### Next partner-contact decision

Lead Smart is first contact because its publisher materials are the clearest about SEO onboarding, free publisher registration, tracking and monthly Net 10. Before sending traffic, obtain written confirmation that the Appliance Repair offer is open to a brand-new SEO site, covers washer leaks, specifies the publisher payout (not buyer price), lists exact billable-call rules and geographic coverage, and pays for a valid call even when the caller declines the repair quote. If the answer ties payment to a booked appointment or completed repair, rank it below a true qualified-call offer. Lead Hole is second because washer repair is explicitly included but buyer non-payment risk is passed through to the publisher. No application, agreement, checkout or traffic integration has been initiated.


### Follow-up network comparison — 30 December 2026

This comparison adds campaign-level evidence and removes several misleading headline payout assumptions. Public offer-directory listings are leads for verification, not binding publisher agreements.

#### Lead Smart — retain as first contact

- Its official publisher FAQ says a qualified call is a genuine consumer with a real service need, in the buyer's service area, lasting at least 90 seconds. Wrong-number, out-of-area, solicitation and sub-threshold calls are not paid.
- The same FAQ says publisher commissions vary by service and geography, minimum payout is $10, and payments are monthly. It distinguishes its Ringba-powered platform (per-service offers with SEO and paid-ad traffic restrictions) from its separate in-house platform.
- OfferVault lists a specific **Washing Machine Repair — Pay Per Call — Revenue Share** campaign with variable payout shown as $2–$30 per lead. The listing says payouts are not duration-based and depend on what the call can be sold for; treat this as an unverified directory listing and a variable range, not a promised minimum or fixed rate.
- Lead Smart's own Q3 2026 call index reports 19,795 connected appliance-repair calls and a $7.36 median publisher payout per qualified call. This is a useful sector benchmark from the network's own data, not a washer-leak-specific forecast and not independent audited evidence.
- The official FAQ does not conclusively answer whether a valid 90-second call remains payable when the caller declines the quote or no appointment is booked. Ask for written confirmation and the exact washer campaign rules before implementation.

Sources: https://leadsmartinc.com/news/press-faq ; https://www.offervault.com/offer/32cd8fb9371993ff21d0bcfbb7b270a6/washing-machine-repair-pay-per-call-revenue-share ; https://leadsmartinc.com/news/press-home-services-inbound-call-index-q3-2026

#### Ray Advertising — secondary candidate, request campaign-level terms

- Its official publisher information advertises real-time tracking and weekly payment options, with approval based on traffic source and experience. Its services page says it pays for calls that meet agreed duration and quality, but public generic terms defer call pricing, returns and payment specifics to separate agreements.
- An OfferVault listing describes an appliance-repair revenue-share offer up to $50, ZIP-targeted, with dynamic payout and a homeowner requirement. This is not a guaranteed publisher rate; the exact campaign duration, accepted organic SEO traffic, available ZIPs, payment threshold and dispute rules remain to be confirmed.
- A separate Ray-hosted payment-instructions page lists a $300 minimum payment threshold and invoice process. Because this may not apply to every publisher agreement, confirm the applicable threshold in writing before relying on weekly-payment marketing claims.

Sources: https://www.rayadvertising.com/publisher ; https://www.rayadvertising.com/services ; https://www.rayadvertising.com/terms ; https://www.offervault.com/offer/914df0e18d1cd8aa3c6ba2ad7b759747/appliance-repair-revshare-upto-dollar50 ; https://sites.google.com/rayadvertising.com/payment-instructions/home

#### MarketCall — do not prioritize for this SEO content site

- The appliance-repair offer includes washer repair, but its published accepted sources are Google Business Profile, Yelp, Bing Places, Apple Maps Connect, Yellow Pages and Foursquare. Ordinary editorial-site SEO is not listed as an accepted source for this particular offer.
- The public OfferVault campaign record lists a $27 fixed Tier 1 call after 60 seconds only in CA, FL, IL, NY and TX, limited to 20 calls/day initially and two concurrent calls; Tier 2 is nationwide but only on real-time buyer response. These are campaign listing details and must be reconfirmed.
- MarketCall's current affiliate agreement sets the first withdrawal threshold at 10 approved calls and $300; later withdrawals have a $100 minimum. This is a material cash-flow constraint for a small pilot.

Sources: https://www.marketcall.com/affiliates ; https://www.marketcall.com/affiliate-agreement ; https://www.offervault.com/offer/f65e3a6cc179768918afdd55508a444a/appliance-repair-bundle-or-inbounds-or-gmb-or-rtb-only-or-dynamic

#### Do not onboard without further identity checks

CallBridge USA and CallSphere USA publish appliance-repair/washer-repair campaign pages and claim SEO acceptance, Ringba tracking and biweekly payouts. However, the public terms leave payout amounts and key qualification details to onboarding; both use generic Gmail contact addresses and similarly structured publisher-network copy, and we have not independently verified their legal entities, buyer relationships or payment history. This is not proof of wrongdoing, but it is insufficient for trusting them with visitor calls. Do not send traffic, share identity documents or rely on their headline payout claims without independent verification and a written agreement.

Sources: https://callbridgeusa.com/terms-and-conditions ; https://callbridgeusa.com/services/appliance-repair-leads ; https://callbridgeusa.com/publisher-agreement ; https://callsphereusa.com/terms-and-conditions

#### Updated partner decision

1. Ask Lead Smart first for the exact Washing Machine Repair campaign's live ZIP coverage, SEO eligibility for a new low-traffic editorial site, publisher payout formula, billable-call rules, payment timing, rejection evidence and whether no-booking calls are still paid.
2. Ask Ray Advertising second for the exact appliance-repair campaign and its SEO source approval, homeowner definition, per-ZIP payout, threshold, and call review/dispute terms.
3. Keep Lead Hole as the washer-specific alternative, but its advertiser-payment dependency remains a meaningful publisher risk.
4. Do not build revenue forecasts using $30, $50 or any other advertised maximum. Until partner terms and actual call data exist, use the Lead Smart $7.36 appliance-repair median only as a rough scenario benchmark, with an explicit caveat that our own traffic, buyer ZIP coverage and approval may produce zero revenue.
5. No applications, agreements, paid services, phone numbers or affiliate CTAs have been activated. No partner has approved this site.


### Additional publisher-network screening — 30 December 2026

#### Polyares — new high-priority candidate to qualify

- Its official publisher page explicitly lists Appliance Repair among 20 high-competition home-service categories and says it supports content sites, directories and other publisher traffic. It offers a tracked number per campaign/placement/page, live billable status, call duration/disposition, recording and activity logs, plus a dispute process.
- A call is billable when it connects beyond the category duration threshold and the caller is a homeowner or decision-maker with a real service need in a covered category and area. Wrong category, out-of-area, duplicate, early hang-up and existing-customer calls are not billable.
- The actual rates are dynamic by category, state/metro, ZIP, competition and timing. Polyares says category rates are provided in writing after publisher review; payment frequency, net terms, methods and minimum threshold are in the publisher agreement before signing.
- This is a strong structural fit for an editorial SEO site, but it does not publicly establish washer-specific rates, whether a new site with no traffic is accepted, or whether payment is unaffected by a caller declining a quote/no appointment. Ask for the appliance-repair rate card and written qualification/payment terms before any integration.
- Official page: https://www.polyares.com/pay-per-call-affiliate-program

#### Advertising Results, Inc. — new candidate, but payout claim needs verification

- Its official site confirms a publisher/affiliate program, cost-per-call model and unique trackable phone numbers. It invites publishers to apply.
- OfferVault lists an Appliance Repair inbound-call revenue-share offer categorized as SEO with an advertised 80% payout. This is a directory listing, not an official publisher rate card or signed agreement. The 80% basis (80% of what amount, after which deductions, and for which call dispositions) is not explained publicly; do not model it as 80% of a customer's repair bill or 80% of a fixed call price.
- The offer is broad appliance repair; explicit washer leak coverage, accepted new-site SEO traffic, duration/intent/geography rules, call recordings, payment schedule and treatment of unbooked calls remain unverified.
- Official site: https://advertisingresults.com/ ; offer listing: https://www.offervault.com/offer/971596594d46b14540b4c5c2716974e9/appliance-repair-or-inbound-calls-or-revshare

#### ResultCalls — exclude from the initial shortlist despite attractive publisher headline

- Its official page lists Appliance Repair as a vertical and promotes free signup, call tracking and rapid payment. However, its FAQ defines its publisher program primarily for agencies and call networks selling overflow/excess call inventory, distinguishing that from affiliates who promote campaigns to generate calls.
- The official page therefore does not establish that a small editorial SEO site can join as a campaign-promoting affiliate. The public directory offer record also contains a mismatch: appliance-repair offer title, but plumbing-only qualification text. Do not rely on the $20–$45 directory payout or integrate this network unless it confirms the correct campaign and accepts our exact model in writing.
- Official publisher page: https://resultcalls.com/publishers ; example directory listing with conflicting qualification copy: https://offervault.com/offer/4d09b7d62266717d75e747f8e206f667/appliance-repair-calls-nationwide-24-7-dollar15-dollar35

#### Updated order for written pre-approval questions

1. Lead Smart: specific Washing Machine Repair revenue-share campaign; verify the variable payout calculation, SEO eligibility for a new low-traffic content site, ZIP coverage, and whether a valid call pays without a booking or completed repair.
2. Polyares: appliance-repair category rates in writing, content-site acceptance, new-publisher eligibility, call duration and intent rules, dispute access, payment threshold/net terms, and no-booking treatment.
3. Advertising Results: clarify the 80% revenue-share denominator and deductions; confirm washer coverage, SEO eligibility, qualification rules and publisher payment schedule.
4. Lead Hole: retain as explicit washer/dryer campaign alternative, but disclose the advertiser-payment dependency as a material risk.
5. Ray Advertising and Service Direct: retain as secondary comparisons pending campaign-level details.
6. ResultCalls: exclude for now because its publisher model appears designed for existing call inventory/overflow rather than an early-stage content publisher.

No applications have been submitted, no accounts created, no terms accepted, and no tracking numbers or CTAs activated. These are research findings only.


### Official publisher-page verification — Inquirly, Polyares and Advertising Results — 30 December 2026

#### Inquirly — promote to the active shortlist

- Inquirly's official affiliate page explicitly recruits publishers generating high-quality inbound phone or form leads, offers a custom tracking/lead platform, real-time analytics and multiple payout structures. This is stronger evidence of a genuine publisher program than its OfferVault listing alone.
- Its official affiliate category-coverage page lists Appliance Repair at a payout range of $10–$46 and 9,933 ZIP codes of coverage. These are network-published category-level figures, not a quote for washer repair, not proof that all ZIP codes have active buyers, and not a guaranteed rate for this site.
- A separate OfferVault campaign advertises up to $65 for appliance repair but requires experience; do not use that maximum in projections. Prefer the official category range as the better evidence, while still requesting the actual campaign rate card.
- Ask whether the exact campaign accepts a new low-traffic SEO content site, whether washer leak/washer repair is covered, what exact billable-call rules apply, and whether a valid call is paid if no appointment or completed repair results. Public pages do not settle these questions.
- Official sources: https://inquirly.com/affiliates/ and https://inquirly.com/affiliate-category-coverage/

#### Polyares — strong publisher fit, but validate audience qualification

- Its official publisher page explicitly accepts owned directory and content inventory, lists Appliance Repair among its competitive categories, and says applying/running is free. It provides a tracked number per campaign/placement/page, real-time call duration/disposition/billable status and call-recording-based disputes.
- It defines billable calls as connected beyond the category threshold, from a homeowner or decision-maker with genuine service need in a covered geography. Appliance repair has a relatively short threshold, but the exact duration is shown only in the approved account. It excludes wrong category, out-of-area, duplicates, existing scheduled-work customers, misdials and solicitations.
- Payout is dynamic by category, state/metro, ZIP, competition and timing; category rates are provided in writing after approval. Payment frequency, net terms, payment methods and minimum threshold are in the agreement before signing.
- Important audience-fit issue: this site serves both homeowners and renters. Confirm that renters who are authorized to arrange repairs qualify as decision-makers, rather than assuming all renter calls qualify.
- Public page does not confirm whether a qualified call is paid when the caller declines the quote or does not book. Ask for explicit written treatment of no-booking calls.
- Official source: https://www.polyares.com/pay-per-call-affiliate-program

#### Advertising Results, Inc. — verified publisher program, economics still opaque

- Its official site has a distinct publisher signup, says publishers earn commissions on inbound calls through unique trackable phone numbers, and describes cost-per-call campaigns. Its contact page invites new publishers.
- The 80% revenue-share figure remains visible only in an OfferVault campaign listing. No official public rate card explains the denominator, deductions, or washer-repair applicability. Treat the 80% as unverified until the company supplies a written calculation example.
- Ask for exact appliance-repair/washer coverage, SEO approval, duration/intent/geography rules, rejected-call evidence, payment timing and the 80% calculation basis.
- Official sources: https://advertisingresults.com/ and https://advertisingresults.com/contact-us/ ; third-party offer listing: https://www.offervault.com/offer/971596594d46b14540b4c5c2716974e9/appliance-repair-or-inbound-calls-or-revshare

#### Revised priority

1. Lead Smart — exact washer-repair campaign and explicit SEO publisher onboarding.
2. Inquirly — official appliance category range ($10–$46) and broad publisher platform; verify new-site acceptance and actual washer campaign rate.
3. Polyares — strongest transparency/owned-content fit; verify renter-as-decision-maker qualification and agreement payment terms.
4. Advertising Results — genuine publisher program, but 80% claim and campaign economics need written clarification.
5. Lead Hole — explicit washer/dryer campaign, but advertiser-payment dependency remains a concern.
6. Ray Advertising / Service Direct — keep as secondary comparisons.

No publisher application has been submitted, no account has been opened, no agreement accepted and no tracking number or call CTA activated. No income forecast is justified until written rates, approval, traffic and billable-call data exist.


### Preliminary organic-search competition review — 30 December 2026

This is a directional public search review, not a captured Google US top-10 dataset. Search-engine results vary by location, personalization and device; no exact rank positions, keyword-volume exports or paid SEO-tool metrics have been verified. Do not treat this section as proof of ranking difficulty or search demand.

#### Observed competing page types

- Manufacturer education: Maytag publishes a broad washer-leak guide that already separates bottom leaks by spin and drain phase. This directly overlaps the MVP's timing dimension: https://www.maytag.com/blog/washers-and-dryers/washing-machine-leaking.html
- Large repair-service lead pages: Sears Home Services has dedicated symptom pages for bottom leaks and brand-specific pages for LG, Samsung and Maytag. Its content covers supply hoses, drain hoses, standpipe overflow, door boots, dispensers and internal components, then directs readers to book repair. Examples: https://www.searshomeservices.com/symptom/washer-leaking-from-bottom and https://www.searshomeservices.com/symptom/lg-washer-leaking-from-bottom
- Parts/DIY publishers: Sears PartsDirect covers leaks while the machine is off and intermittent leaks, with a parts/repair orientation: https://www.searspartsdirect.com/diy/article/why-is-my-washing-machine-leaking-when-not-in-use/
- Appliance service businesses: local repair companies publish brand-specific leak pages and direct visitors to their own repair service. Example: https://www.assinc.com/blog/bosch-front-load-washer-leaking-water/

#### What this means for our five existing pages

1. **Bottom leak** is not an open niche. Strong incumbents already cover it comprehensively. Our only plausible editorial distinction is to explain that the puddle's final location may differ from the first escape point, and to separate an appliance leak from household standpipe overflow without telling readers to open or tip the machine.
2. **Spin-cycle leak** overlaps Maytag's explicit section. A page that merely lists pump/seal/imbalance causes is not enough; it must help distinguish splashing/oversudsing, load imbalance and water escaping only during high-speed operation through safe observations.
3. **Drain-cycle leak** can be differentiated by helping the reader tell a leaking appliance drain hose/pump from a backed-up household standpipe. This is a meaningful handoff between appliance repair and plumbing, and avoids sending every visitor to the wrong service.
4. **Detergent drawer leak** has manufacturer and service-business coverage. The most useful distinct angle is newly installed machines, drawer insert/softener compartment seating, detergent type/dose, and warranty-safe checks—not generic cleaning advice alone.
5. **Leak while off** already has a strong Sears PartsDirect page. The practical distinction worth emphasizing is whether the tub water level changes while the machine is disconnected from power, versus water appearing only after a prior cycle; do not advise unsafe electrical testing.

#### Search-demand and SERP gate — still not passed

- No reliable exact US monthly search volume has been retrieved for the five primary query clusters. Public search snippets and broad category estimates are not substitutes for query-level volume.
- No reproducible Google US top-10 capture has been saved for 20–30 exact queries. General web search results in this review are useful competitor discovery, not a Google rank audit.
- Semrush and Ahrefs describe keyword volume, intent, KD and top-ranking page data as the appropriate metrics, but their public checker pages do not expose the requested query-level data without submitting each keyword through their tools: https://www.semrush.com/analytics/keywordoverview/ and https://ahrefs.com/keyword-difficulty/
- Therefore, do not add more near-duplicate articles, buy a domain, launch, or forecast traffic based on this evidence alone.

#### Decision

Freeze expansion of the article count. The current site has 11 topic-specific guides plus supporting pages and a two-question diagnostic; this larger page count is not evidence of search demand. A technician-ready evidence record was considered as a possible improvement, but the later product-differentiation review below found that a summary alone is not a defensible moat. Do not build it or add more content until query-level demand, a reproducible US SERP review, and a specific unmet user need are demonstrated.


### Additional live query-pattern review — 30 December 2026

A fresh public web search reviewed 15 US-oriented query formulations around washer leaks. This is query/competitor discovery, not a Google Ads Keyword Planner export and not a reproducible Google US top-10 rank capture. Search snippets and returned pages cannot establish monthly volume, KD or ranking positions.

#### Query formulations reviewed

- washer leaking from bottom
- washing machine leaking from underneath
- washer leaking underneath
- washing machine leaking during spin cycle
- washer leaks during spin
- washing machine leaking during drain cycle
- washer leaking when draining
- washer detergent drawer leaking
- washing machine leaking from soap dispenser
- washing machine leaking when not in use
- washer leaking while off
- new washing machine leaking from detergent drawer
- washer leaking only sometimes
- washing machine leaking from front door
- washing machine leaking from back / hose

#### Strong competitor evidence found

- **LG US Support (updated September 10, 2026):** a broad interactive front-load washer leak guide lets users choose dispenser, door, pump-filter, vent, inlet hose, drain hose, underneath or unknown; it includes detailed hose and household-drain guidance. This is a strong incumbent directly overlapping the MVP's two-question diagnostic concept: https://www.lg.com/us/support/help-library/leaking-front-load-washer-CT00000305-1431986512448
- **LG Top Load Support (May 29, 2026):** a separate interactive guide covers valves, inlet connections, hoses, home drain, dispenser, lid and underneath. It explicitly distinguishes a household standpipe overflow from an appliance leak: https://www.lg.com/us/support/help-library/leaking-top-load-washer-CT10000012-1435251372507
- **Maytag:** its article explicitly covers bottom leaks during fill, spin and drain, including possible tub seal, pump, hose and balance issues: https://www.maytag.com/blog/washers-and-dryers/washing-machine-leaking.html
- **Whirlpool:** a broad manufacturer article covers bottom leaks, hoses, pump/filter, tub seal and common causes: https://homedelivery.whirlpoolcorp.com/blog/washers-and-dryers/leaking-washing-machine.html
- **Sears PartsDirect:** the idle/intermittent leak article explains supply hose leaks, inlet valves, water appearing in the tub while off, and delayed puddles after a cycle: https://www.searspartsdirect.com/diy/article/why-is-my-washing-machine-leaking-when-not-in-use/
- **Sears Home Services:** dedicated bottom-leak pages and brand-specific pages connect diagnosis directly to repair booking: https://www.searshomeservices.com/symptom/washer-leaking-from-bottom
- **DIY Repair Clinic:** front-load leakage content covers internal hose paths and door boot failures: https://diy.repairclinic.com/why-is-my-front-load-washer-leaking/

#### Revised competitive judgment by current page

| Existing page | Competitive pressure | Remaining differentiation to prove |
|---|---|---|
| Bottom leak | Very high | Distinguish first escape point from puddle location; do not infer a failed internal part |
| Spin cycle | High | Safe external observations of vibration, timing and water trail; avoid generic part lists |
| Drain cycle | High | Clear appliance drain-hose vs household standpipe overflow handoff |
| Detergent drawer | Medium-high | Newly installed washer, drawer insert/softener compartment, dosage and warranty-safe next steps |
| Leaking while off | Very high | Explain external pressurized leak vs water entering idle tub, without unsafe tests |

These pressure labels are qualitative editorial judgments from the observed competing pages, not measured SEO difficulty scores.

#### Important product implication

LG's guides already ask users to choose where water appears and show interactive troubleshooting. Our two-question form alone is therefore not a defensible moat. We should not claim a unique diagnostic experience merely because we ask location and cycle timing.

The stronger possible value is a **technician-ready leak record** that captures:
- the first visible wet spot, not just where the puddle collects;
- cycle stage at the time the leak was naturally observed;
- front-load or top-load washer;
- whether water was seen inside the drum while idle;
- whether the household standpipe/drain overflowed;
- whether the washer is newly installed or recently serviced;
- safe photos/model information the visitor can share with a technician.

The tool must not instruct users to run another cycle, move/tip the washer, open panels, or touch wet electrical equipment. A renter should be able to create the record and identify whether landlord/property maintenance needs to be contacted, without assuming the renter is authorized to order a repair.

#### Current gate status

- 15 query formulations reviewed: yes.
- Manufacturer/service/DIY competitor examples recorded: yes.
- Exact monthly search volumes: not obtained.
- Reproducible Google US top-10 captures for 20–30 queries: not obtained.
- Measured keyword difficulty: not obtained.
- SEO opportunity validated: no.

Decision remains: no additional articles, no paid SEO subscriptions, no launch claim, and no traffic/revenue forecast until query-level demand and a proper SERP audit are available. The domain has since been purchased; that purchase does not validate demand or mean the custom domain is live. Next research should focus on a free, reproducible Google US SERP sample and actual Search Console/Keyword Planner evidence when available; do not represent general web search results as Google rankings.


### Product differentiation re-check — 30 December 2026

A further review tested whether the proposed technician-ready leak record is itself a defensible differentiator. It is not established as one.

#### Existing adjacent products and competing experiences

- **iFixit — Washing Machine Is Leaking:** an established interactive troubleshooting guide asks where and when the leak occurs, distinguishes supply-pressure leaks from running-cycle leaks, and discusses drain/household plumbing paths. This overlaps the MVP's core diagnostic logic: https://www.ifixit.com/Troubleshooting/Washing_Machine/Leaking/484423
- **PartSelect — How to Fix a Leaking Washer:** symptom-to-part navigation, repair stories and step-by-step videos create a strong repair-intent experience: https://www.partselect.com/Repair/Washer/Leaking-Water/
- **FieldLoom — Appliance Repair:** offers washer/dryer diagnostic checklists, model/serial capture, photos, findings, and customer-facing PDF reports. This directly overlaps the proposed technician-ready record: https://fieldloom.io/trades/appliance-repair/
- **FieldLoom free appliance repair checklist:** offers a no-signup printable appliance checklist including washer/dryer service: https://fieldloom.io/checklists/appliance-repair-checklist/
- **MAi Home Report — Diagnostic Triage Builder:** captures symptom, timing, leaks and other observations and generates a customer summary plus diagnostic plan: https://maihomereport.com/service-expert-tools/diagnostic-triage
- **FixClue:** accepts appliance photos, brand/model and symptom descriptions and offers paid photo-based diagnosis guidance: https://fixclue.com/diagnose

These are competitor/product discovery findings, not traffic, revenue, adoption or market-share evidence.

#### Revised product judgment

The original two-question diagnosis is not a moat. A technician-ready summary alone is also not a moat: adjacent products already provide interactive troubleshooting, structured intake, printable checklists, customer summaries or service reports.

A narrower renter/landlord evidence workflow could still solve a different job: document the first observed leak, protect against unsafe troubleshooting, timestamp communications, and create a neutral incident report for a landlord/property manager or insurer. However, that idea is only a hypothesis. It has not yet been validated for US search demand, willingness to use, willingness to pay, legal/privacy requirements, or acquisition cost. Do not build it or claim differentiation before user/problem evidence.

#### Decision gate

- Keep the current static MVP and its regression tests intact.
- Keep new articles, diagnostic features, affiliate CTAs, and paid launch frozen. The domain has already been purchased; do not incur further paid services or treat the purchase as market validation.
- Do not treat the technician-ready record as the next committed feature.
- Before any further product build, validate a specific underserved user and task using independent evidence: exact US query demand, real user complaints that existing manufacturer/repair resources fail to resolve, and a credible monetization route.
- If no distinct gap and viable acquisition route can be demonstrated cheaply, stop the Washer Leak experiment and choose a different niche rather than forcing this one to work.



## Renter incident-report hypothesis review — 30 December 2026

A focused review of US tenant-maintenance products does **not** support building a generic renter leak-reporting or landlord evidence tool as a differentiated product at this stage.

Existing tenant-facing systems already cover the core proposed workflow:
- Avail lets renters submit maintenance requests, attach photos, message landlords, and track request history: https://www.avail.com/tenants/maintenance-portal
- TenantCloud supports photo/video requests, issue categories, priority, property location, preferred visit time, and downloadable request PDFs: https://www.tenantcloud.com/tenant
- Apartments.com supports online maintenance requests, messages, notes, receipts, and request history: https://www.apartments.com/rental-manager/maintenance
- TurboTenant describes an AI intake flow that gathers photos, location, and a clear issue description before presenting an organized maintenance request: https://www.turbotenant.com/rental-property-maintenance/
- Apartmatic markets a renter-first maintenance record, including photo documentation and status tracking, without requiring the landlord to use the platform: https://www.apartmatic.com/tenants/

This means a generic “document the washer leak and send it to the landlord” workflow would duplicate existing products. A washer-specific incident record might still be useful as a free utility, but there is currently no evidence that renters would seek it independently, switch from their existing portal, pay for it, or generate enough search traffic to support a €2,000/month business.

One public Reddit discussion about a landlord refusing a washer repair shows that appliance responsibility disputes can occur, but it is anecdotal and does not establish market size or willingness to pay: https://www.reddit.com/r/Renters/comments/1opst7m/landlord_refused_to_fix_washing_machine_tells_us/

### Decision after this review

- Do not build a standalone renter/landlord incident-report product.
- Do not add a generic report generator to the current site and call it a competitive advantage.
- Preserve the existing five guides and diagnostic prototype.
- The current site's biggest unresolved commercial blocker remains proven US search demand and a reproducible Google US SERP review, not a lack of features.
- Google's official Keyword Planner documentation says basic keyword-idea access requires completing account setup with billing information; no ad spend is required once access is available, but this user has not authorized entering billing details: https://support.google.com/google-ads/answer/7337243
- Semrush's free volume checker describes its numbers as estimates based on its own data, not official Google counts; any such figures must be labeled estimates and should not be mistaken for Google Keyword Planner data: https://www.semrush.com/free-tools/keyword-search-volume-checker/

**Conclusion:** the renter-reporting wedge is not validated and is rejected as a standalone product. No new feature or article should be built from this hypothesis. The next valid step is to obtain a no-cost, evidence-backed query and SERP dataset without entering payment details or claiming unverified search volume.
