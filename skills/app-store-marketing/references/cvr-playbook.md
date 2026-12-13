# CVR Playbook & Conversion Optimization Reference

Evidence-based rules for App Store product page conversion (Module 2: Click & Download Conversion / CVR).
Last verified against Apple Developer documentation: **December 13, 2026**.

## 1. First-Impression Anatomy (Where Conversion Happens)

Users decide whether to tap and install in seconds across two surfaces `[Apple Official]`:

1. **Search Results Card**: Displays App Icon, App Name, Subtitle, Rating, and the **first 3 portrait screenshots** (or 1 App Preview video + 2 portrait screenshots, or 1 landscape screenshot).
2. **Product Page Above the Fold**: Displays Icon, Name, Subtitle, Rating/Age/Chart/Category bar, Screenshots/Preview, **Promotional Text** (if set), and the **first 2–3 lines of the Description** before the `"more"` fold.

*Primary official references*:
- [Creating your product page](https://developer.apple.com/app-store/product-page/)
- [Product page optimization](https://developer.apple.com/app-store/product-page-optimization/)

---

## 2. Evidence-First Competitor & Benchmark Teardown

Never invent competitor positioning, copy, or screenshot structures from memory. Before drafting CVR copy or visual scripts, collect live Apple official data using [fetch_appstore.py](../scripts/fetch_appstore.py):

- **Direct Competitors (2–3 apps)**: Same core job-to-be-done in the target storefront.
- **Category / Cross-Category Benchmarks (1–2 apps)**: High-rating or top-charting apps known for clear visual storytelling or onboarding clarity.

### Standardized Teardown Dimensions `[Case Insight]`

| Dimension | What to Extract from Official Listing | Why It Matters |
| --- | --- | --- |
| **Title + Subtitle Pair** | Brand vs. keyword split, clarity of promise | Benchmarks comprehension speed in search results |
| **Visual Narrative (First 3 Screens)** | Claim order, UI density, tone, visual hierarchy | Shows what the market expects to see immediately |
| **Description Opening (Above Fold)** | First 2–3 sentences, hook style, social proof | Reveals dominant user pain points and framing |
| **Monetization Framing** | Listed IAPs/subscriptions, free vs. paid signals | Guides transparent paywall and value positioning |
| **Differentiation Gap** | What incumbents say poorly, overcomplicate, or omit | Defines your unique angle in Subtitle + Screen 1–3 |

Store reusable teardowns in `cases/` following [cases/README.md](../cases/README.md).

---

## 3. High-Conversion Copy Rules

### Promotional Text (≤170 characters)
- **Not indexed for search**; built strictly for conversion. `[Apple Official]`
- **Editable at any time without submitting a new build or waiting for App Review.** `[Apple Official]`
- **Best use**: Timely highlights, major new capabilities, clear proof points, or quick value-prop wording tests. `[Apple Official]` `[Case Insight]`

### Description (≤4,000 characters)
- **Plain text only** (no HTML tags) and **not indexed** for iOS App Store search. `[Apple Official]`
- **Above-the-Fold Rule**: The first 2–3 lines carry most of the conversion weight because most visitors do not tap `"more"`. Lead with the concrete user outcome and who the app is for — not company backstory. `[Apple Official]` `[Case Insight]`
- **Scannable Structure** `[Case Insight]`:
  1. **Hook (2–3 lines)**: Core outcome + emotional or practical payoff.
  2. **Key Benefits / Workflows (3–5 short blocks or bulleted items)**: Feature → concrete result, using real capability names.
  3. **Trust & Friction Reducers**: Privacy/offline/iCloud sync/no-account-needed (only if genuinely true).
  4. **Mandatory Disclosures**: Clearly identify features requiring a paid subscription or in-app purchase (Guideline 2.3.2 & 3.1.2). `[Apple Official]`

### What's New (≤4,000 characters)
- Clearly describe user-facing improvements and new features (Guideline 2.3.12). `[Apple Official]`
- Keep release notes human-readable to reinforce active maintenance for returning viewers. `[Case Insight]`

---

## 4. Visual Conversion Assets

### App Icon Quick Audit
- **Legibility**: Recognizable at small search-card and home-screen sizes; avoid tiny text. `[Apple Official]` `[Case Insight]`
- **Category Contrast**: Visually distinct silhouette and color palette against the top 5 search results for your primary keyword. `[Case Insight]`
- **Consistency & 4+ Safety**: Must match in-app brand identity and be appropriate for a 4+ audience (Guideline 2.3.8). `[Apple Official]`

### Golden First 3 Screenshots Framework
Because search results display the first 3 portrait slots (or 1 video + 2 slots), treat Slots 1–3 as a single cohesive billboard `[Case Insight]`:

1. **Slot 1 — Primary Outcome + Hero UI**: Answer *"What does this app do for me?"* in under 3 seconds. One bold, concrete benefit headline paired with the single clearest live screen (plus verifiable social proof once earned).
2. **Slot 2 — Signature Workflow / Key Differentiator**: Show *how effortless or distinct* the experience is compared to default alternatives. Enlarged real UI focus cards can improve readability at search-card size without misrepresenting the app.
3. **Slot 3 — Payoff, Depth, or Tangible Result**: Show the reward of using the app (e.g., visual timeline, calendar overview, insights, customization, or widget).
4. **Slots 4–10 (Optional Supporting Depth)**: Secondary workflows, customization, privacy/local-first storage, Widgets/Watch/iCloud ecosystem integrations. Stop adding screenshots once each slot no longer adds a distinct reason to install.

**Truthfulness Constraint**: Screenshots must accurately represent the live app UI and must never depict unavailable features or hide subscription requirements on paid-only features (Guideline 2.3.1 & 2.3.2). `[Apple Official]`

**Handoff to Visual Production**: Once the screenshot sequence and copy script are approved, follow:
- [visual-profile.md](visual-profile.md) — Typography, canvas proportions, background glow, and fade rules
- [compositor.md](compositor.md) — Swift compositor JSON schema and layer verification
- [submission.md](submission.md) — Target pixel dimensions, opaque sRGB PNG checks, and `sips` verification

### App Preview Video (Optional, 15–30 seconds)
If including an App Preview video `[Apple Official]`:
- **Duration**: 15 to 30 seconds (max 500 MB, max 30 fps).
- **Format**: H.264 (`.mp4`, `.mov`, `.m4v`) or ProRes 422 HQ (`.mov`); up to 3 previews per device size and locale.
- **Content Rule**: Primarily real captured app footage; avoid misleading promotional animation that does not reflect actual app interaction.
- **Poster Frame**: Choose a crisp, high-contrast poster frame because autoplay may be paused or muted in search results (`[Case Insight]`).

---

## 5. Product Page Optimization (PPO) A/B Testing

Use Apple's built-in **Product Page Optimization** in App Store Connect to validate CVR hypotheses after launch `[Apple Official]`:

- **Testable Assets**: Screenshots, App Previews, and App Icons (up to **3 treatments** tested simultaneously against the default baseline).
  - *Icon constraint*: Alternate icons must be bundled inside the live app binary, requiring a new app build.
- **Traffic & Scope**: Choose traffic allocation percentage (split equally among baseline and treatments); run globally or target specific localizations.
- **Lifecycle Constraints**: Maximum **90 days**; tests cannot be edited once running; every treatment asset must pass App Review before launch.
- **Decision Threshold**: Wait until Apple's Bayesian analytics reaches at least **90% statistical confidence** before applying a winning treatment.
- **Hypothesis Discipline `[Case Insight]`**: Change **one clear conversion variable per test** (e.g., *Outcome-led first 3 headlines vs. Feature-led first 3 headlines*, or *Dark vs. Light hero framing*) so the result produces reusable learning.
