# StreamScout development ledger

Baseline: December 26, 2026. Production: https://streamscout-c56u.onrender.com/

| Build | Status | Evidence / next action |
|---|---|---|
| SS-01 / SS-08 | Implemented, browser QA pending | c7c5a8a: retain historical records, service-aware sync |
| SS-02 / SS-03 | Research pending | 501 source records, 194 undated, 150 dated 2027 |
| SS-04 | Existing build enrichment | Verify deployed poster coverage; repository has no stored posters |
| SS-05 | Audited | 24 of 35 supported services have records; research remaining 11 |
| SS-07 | Validation workflow added; release research separate | Daily read-only quality check; preserve external weekly research task |
| SS-09–SS-11 | Existing partial features | Calendar, watchlist, preferences and grid/list exist; regression testing needed |
| SS-12–SS-15 | Partial / pending | Basic SEO metadata and sitemap; pricing, title pages and secure owner dashboard pending |
| SS-16 | Pending full audit | Do not activate monetization until data and artwork licenses verified |
| SS-17–SS-21 | Pending / partial | PWA exists; offline feed parity fixed; bilingual, performance and production QA remain |
| SS-22 | Initialized | Update this ledger with actual commit and deployment evidence |

No release dates changed in this batch. No paid services added.

## December 26 — official schedule reconciliation
- Added 24 platform-specific January availability records, refreshed 11 existing records using official provider schedules.
- Preserved existing IDs and date-change history. No deletes. 0 potentially matching entries deferred.
- Previous CI run 52044417313 passed. New production deployment and CI pending.

## Source recheck and catalog expansion
- Reopened five official calendars. Added 64 availability records; updated 2. Conflicting Baywatch dates flagged; existing candidates preserved.
- Improved artwork matching using original release year, larger backdrops, and independent fallback when TMDB unavailable.
- Previous validation run 52044742835 passed. New CI and deployment pending.

## SS-23 platform aliases
- Migrated 26 Apple TV+ records to Apple TV; retained legacy names and IDs. Apple official naming: https://www.apple.com/tv-pr/about/.
- Legacy cached data, imports and saved service preferences normalize Apple TV+ and Max. No release dates or confidence statuses changed.
- Strengthened validation to compare full embedded and source feed contents. CI and deployment pending.

## SS-24 / SS-31 — January coverage and research queue
- Prior SS-23 deployment live; CI 52046221498 passed.
- Added 9 records and refreshed 1 using AMC's December 17 official calendar. 0 identity conflicts deferred.
- Added research queue for undated titles and empty services. BET+ retirement candidate documented, not automatically merged.
- Live artwork report inaccessible via public browsing; no coverage claim. New CI/deployment pending.

## SS-26 / SS-29 / SS-30 — discovery maintenance
- CI 52047944923 passed for prior build; deployment was building at inspection.
- Added 30-day recently released view and licensed catalog filter, removed duplicate date history, corrected research prompt to preserve cross-platform and historical entries.
- Improved TVmaze alias matching and seven-day lookup cache (including negative results). Added WebSite structured data and social canonical metadata.
- No release records changed; production browser verification pending.

## SS-27 / SS-31 — subscription calculator and weekly research priorities
- Previous discovery build live on Render; CI 52048258530 passed.
- Added optional local-only subscription calculator with monthly/annual billing, favorite-service loading, alternative total comparison and incomplete-price warnings. No provider prices asserted.
- Added weekly read-only research report workflow with downloadable artifact. No automatic release modifications.
- New browser tests and deployment pending.

## SS-28 / SS-29 / SS-34 — localization foundation and accessibility
- Prior calculator CI 52049416451 passed; Render build still in progress when inspected.
- Added English/Spanish interface toggle, localized release dates, persisted preferences, light theme, focus indicators, search skip link, accessible filter labels and mobile layout refinements.
- Spanish translation is partial: dynamic messages, source text and synopses remain English. Browser QA pending.
- Corrected budget comparison sign and wording. No release data changed.

## SS-34 — automated browser acceptance
- Bilingual build deployed live; data CI 52049670452 passed.
- Added Chromium and WebKit browser test matrix covering search, language/theme persistence, calculator arithmetic, watchlist and viewport widths. External artwork requests blocked in deterministic test environment.
- Browser workflow execution pending; local static-server checks do not substitute for production or physical iOS testing.

## SS-34 — browser runner repair
- Browser QA 52050828837 failed before executing tests: Ubuntu 26.04 unsupported by pinned Playwright 1.51.0. Both Chromium and WebKit dependency setup failed.
- Pinned runner to Ubuntu 24.04; browser assertions remain unchanged. New run pending.
- Render confirmed bd493e1 live. No release data changed.

## SS-25 — complete build-time artwork coverage reporting
- Added exhaustive missing-poster inventory including non-series and TMDB-unavailable cases, per-service counts, provider breakdown, backdrop counts and reconciliation assertion.
- Build logs now include a concise coverage summary; counts represent assigned URLs, not HTTP or resolution validation.
- Browser runner repair in progress (52051686123). New artwork build pending.

## SS-30 — static SEO landing pages
- Browser acceptance run 52051686123 passed Chromium and WebKit. Render 73703ce live; build logs confirm 472/598 assigned posters, 126 missing, 411 backdrops, 119 season-specific. HTTP validation remains outstanding.
- Added static generator for per-record title pages, populated service directories and sitemap; runs after artwork enrichment. Source links, confidence and date precision preserved. No current availability guarantees or new release data.
- Added SEO route QA; deployment, indexing and test execution pending.

## SS-33 — initial browser security and privacy hardening
- SEO, data and browser QA passed for 39509ae; deploy building at inspection.
- Added restrictive meta CSP for network/image origins (inline scripts/styles still required by legacy application), no-referrer policy, artwork URL allowlist, source URL parsing, prototype-safe watchlist and import field filtering, import size limit, and privacy disclosure.
- Meta CSP cannot enforce frame-ancestors; server HTTP headers and full security audit remain outstanding. New QA/deploy pending.

## Premiere-only scope
- Initial US streaming premieres and new seasons only. Archived 60 licensed catalog entries and 6 duplicate candidates; 532 remain. No archive data destroyed. Consolidation is provisional, not independent source verification.
- Updated public copy, research prompt, browser filtering and validation, SEO disclosure. QA and deployment pending.

## Premiere policy regression protection
- Premiere-only data and SEO CI passed; browser/deployment pending at inspection.
- Base release identity takes precedence over stale cross-platform cache; saved duplicate watchlist IDs migrate to consolidated records. Same-date platform notes shown in details.
- Added browser regression test for stale catalog data, cross-platform duplicate cache and watchlist migration. New tests pending.

## Original premiere evidence review
- Prior premiere regression build b14200b live; data and browser QA passed (52054880672, 52054880662).
- Added explicit optional premiereEvidence contract and non-mutating prioritized review artifact. Confirmed release date is not evidence of first streaming debut. Added unit tests and workflow integration.
- No release records or confidence labels changed. Actual source verification remains outstanding; new workflow execution pending.

## Premiere source review — first batch
- Official Disney, ABC and National Geographic sources checked. Five schedule-evidence records added; three receive structured first-premiere evidence based on explicit original/season debut announcements. Night Tales Club platform discrepancy retained for review. No dates changed or records removed. Future actual availability not verified.
- New data/browser/SEO QA and deployment pending.

## Apple TV primary-source premiere review
- 6 scheduled original premieres corroborated via Apple TV Press; 3 confidence upgrades. Recorded structured evidence and episode counts; preserved dates and records. Future availability and deployment remain unverified.

## Uploaded patch reconciliation — interface subset
- Integrated forgiving search, accent folding, word-order independence, typo tolerance, recorded cast and alternate title search, evidence links and a bilingual evidence-recorded indicator. Indicator does not independently certify source authenticity.
- Added two browser regression tests; cache version 4.8. All 532 source records unchanged; uploaded data additions and evidence claims remain pending source validation.
- CI and Render deployment pending.

## Patch research integration — primary-source batch
- Official Netflix Tudum, Peacock and AMC Global Media announcements checked. Three existing records updated with structured evidence; The Traitors corrected from Season 6/year-only to Season 5/January 14, 2027. No new rows or deletions.
- Prior interface build 7369b4e live; data QA 52063321407 and browser QA 52063321409 passed. New build tests and deployment pending.

## Uploaded research — Kennedy
- Added Kennedy season 1, March 25, 2027, eight episodes, after checking Netflix Tudum directly. The proposed Traitors S5 addition overlaps the existing record and was not imported. Other proposed dates not independently established in this batch. CI/deployment pending.

## Artwork recovery — matching improvements
- Production baseline 533 records, 420 assigned posters, 113 missing, 117 season-specific and 356 backdrops (Render build log 2026-12-27 06:18 UTC).
- Expanded exact recorded alternative-title searches, removed early alias exit, improved fallback selection for valid image paths and added platform disambiguation for matching TV titles. Missing-poster inventory now emitted in build logs for review.
- No newly recovered images claimed until production build verification. Direct public artwork report retrieval was unavailable in browsing tool. No release data changed.

## Master completion — artwork health and identity
- Added original production years for five previously identified ambiguous series: One Piece live action, The Rookie, Industry, The White Lotus and the US Masked Singer. No premiere dates changed. Require matching original year when present.
- Added read-only weekly production artwork HTTP/content-type audit; bounded feed, restricted image hosts, no redirects, four workers. Does not delete images or establish dimensions/licensing.
- 533 records preserved, 13 structured evidence records. New CI/deployment and recovery counts pending.

## Premium placeholder artwork (approved design)
- Responsive genre gradients and icons, full title, service label, EN/ES pending label, StreamScout branding. Compact list thumbnails and full grid posters. Poster error retries matched backdrop then falls back to placeholder. Existing lazy TVmaze replacement retained.
- Generated title pages include labeled placeholder when no poster assigned. Artwork report distinguishes backdrop-only and placeholder candidates; no synthetic poster URLs added to feed.
- Added browser regression test and bumped service worker cache. Deployment and test results pending.

## Premiere evidence filter
- Added all/recorded/needed filter, Spanish options, filter reset and browser regression test. Recorded means structural evidence exists; not independently certified.
- Generated title pages display source evidence or review-needed status. No release dates or records changed. Prior premium artwork build passed data, SEO and browser workflows; production deployment pending at inspection.

## Monthly and genre SEO directories
- Added crawlable monthly calendars from recorded month/day dates, broad nonempty genre groups, directory navigation, sitemap integration and Open Graph descriptions/URLs. No additional release claims; dates remain subject to verification.
- Added sitemap and route regression checks. Generated directory pages currently English; primary navigation EN/ES. CI and production verification pending.
