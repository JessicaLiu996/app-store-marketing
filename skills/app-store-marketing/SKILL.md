---
name: app-store-marketing
description: >-
  Evidence-based App Store Connect launch and marketing workflow covering ASO discovery
  metadata (Name, Subtitle, Keywords, Categories, IAP names), CVR conversion assets
  (competitor teardown, Promotional Text, Description, Golden First-3-Screens script,
  and local Swift screenshot rendering), and first-pass App Review compliance. Use for
  a full App Store Connect listing package, ASO/CVR optimization, official App Store
  case teardowns, or producing and revising App Store marketing screenshots.
---

# App Store Connect Launch & Marketing

Deliver evidence-backed App Store Connect listings and coordinated marketing screenshots grounded in **Apple official guidelines** and **live official App Store case data** — never guesswork.

## Scope & Routing

Identify which mode the user needs before loading references:

- **Full App Store Connect Package** (default for launch/overhaul): Run Stages 1 → 4 in order.
- **ASO Only** (discovery metadata): Load [aso-rules.md](references/aso-rules.md) + run live competitor lookup via [fetch_appstore.py](scripts/fetch_appstore.py).
- **CVR / Copy & Competitor Teardown Only**: Load [cvr-playbook.md](references/cvr-playbook.md) + run [fetch_appstore.py](scripts/fetch_appstore.py).
- **Screenshots Only** (existing proof/batch workflow): Jump straight to Stage 3B and load [visual-profile.md](references/visual-profile.md), [compositor.md](references/compositor.md), and [submission.md](references/submission.md).
- **Review Pre-Flight Only**: Load [review-checklist.md](references/review-checklist.md).

## Evidence Discipline (Non-Negotiable)

1. **Tag Every Recommendation**: Mark every strategic claim or metadata choice with `[Apple Official]`, `[Case Insight]` (citing the analyzed app and storefront), or `[External Input Required]`.
2. **Official Public Data Only**: Collect competitor metadata, charts, subtitles, and IAP lists exclusively through [fetch_appstore.py](scripts/fetch_appstore.py) (Apple Marketing Tools RSS, iTunes Search/Lookup API, and public `apps.apple.com` pages). Never invent competitor copy, ratings, download numbers, or Apple Ads Search Popularity scores.
3. **Product Truthfulness**: Never invent app screens, features, measurements, replies, completion states, or hide paid/subscription requirements (Guideline 2.3.1 & 2.3.2).

---

## Stage 1 — Gather Inputs & Collect Live Evidence

1. Reuse approved decisions from the conversation and workspace. Identify:
   - App name/concept, core job-to-be-done, and key differentiators
   - Target storefronts & localizations (e.g., `us` / `cn` / `jp`)
   - Monetization model (free, paid, subscription, IAP)
   - Available real app captures, brand assets, and any user-supplied Apple Ads keyword popularity table
   - Ask only for missing decisions that materially change the output.
2. Fetch real market benchmarks before writing copy or scripts:
   - Check existing teardowns in [cases/README.md](cases/README.md).
   - Run [fetch_appstore.py](scripts/fetch_appstore.py) to inspect 2–3 direct competitors and 1–2 category benchmarks on the target storefront (`search`, `chart`, `lookup`, or `case`).
   - Save reusable high-value teardowns into `cases/` so the library compounds over time.

---

## Stage 2 — Module 1: ASO Discovery Package (Exposure)

Load [aso-rules.md](references/aso-rules.md) and produce per target locale:

- **App Name** (`<= 30 chars`), **Subtitle** (`<= 30 chars`), and **Keywords** (`<= 100 chars`, comma-separated, no spaces after commas, zero duplication across fields).
- **Primary & Secondary Categories** with chart-competition rationale.
- **Promoted IAP / Subscription Display Names** (descriptive, user-intent aligned).
- **Multi-Locale Expansion Plan** (when targeting multi-indexed storefronts).
- **Apple Ads Basis Note**: Use user-supplied Apple Ads Search Popularity if provided; otherwise explicitly label the list as *Semantic & Official Competitor Metadata (Apple Ads Search Popularity not yet supplied)*.

Verify exact character counts and zero cross-field duplicates before moving on.

---

## Stage 3 — Module 2: CVR Conversion Package (Click & Download)

### 3A. Copy & Visual Narrative Script

Load [cvr-playbook.md](references/cvr-playbook.md) and produce:

- **Competitor & Benchmark Teardown Summary**: Positioning, title/subtitle pattern, first-3-screens arc, monetization framing, and differentiation gap.
- **Promotional Text** (`<= 170 chars`, editable anytime without review).
- **Description** (`<= 4,000 chars`, plain text, outcome-led first 2–3 lines above the fold, scannable benefits, and required subscription/IAP disclosures).
- **What's New** (`<= 4,000 chars`, concise release highlights).
- **Visual Script (Golden First 3 Screens + Supporting Slots)**: One clear claim per screen, mapped to a real app screen capture, plus optional App Preview video outline (15–30s) and PPO A/B test hypothesis for post-launch iteration.

### 3B. Screenshot Production & Rendering

When producing or revising PNG screenshots, load [visual-profile.md](references/visual-profile.md), [compositor.md](references/compositor.md), and [submission.md](references/submission.md):

1. **Proof First**: If the visual style is new, render one representative PNG proof (default **1206 × 2622 px** portrait, opaque sRGB PNG) with its editable layout JSON and request user approval before batching the remaining screens. Reuse an approved template directly when explicitly requested.
2. **Compose Locally**: On macOS, run [compose.swift](scripts/compose.swift) against the editable JSON layout. Preserve real UI captures, verified fonts, uniform scaling, and readable key UI above the bottom fade.
3. **Inspect & Verify**: Reopen every export at full size and store preview size, and check dimensions, sRGB space, and zero alpha channel (e.g., via `sips`).

---

## Stage 4 — Module 3: First-Pass Review Checklist & Final Handoff

Load [review-checklist.md](references/review-checklist.md) and append to the deliverable:

- **Compliance Pre-Flight**: Guideline 2.3 metadata/4+ safety checks, Guideline 3.1.2 subscription disclosures, Guideline 5.1 privacy labels & required URLs (Support URL, Privacy Policy URL).
- **Copy-Paste App Store Connect Sheet**: Consolidated table of every ready-to-paste field (with character counts and `[Apple Official]` / `[Case Insight]` rationale), plus the filled **App Review Information** template.
- **Visual Artifacts (if produced)**: Final PNGs, editable layout JSONs, render commands, and an overview flagging any draft or missing captures.

Uploading or submitting directly to App Store Connect requires a separate explicit user request.
