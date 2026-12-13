# ASO Rules & Search Discovery Reference

Evidence-based rules for App Store search visibility (Module 1: Discovery / ASO).
Last verified against Apple Developer documentation: **December 13, 2026**.

## Evidence Labels (Mandatory)

Every recommendation produced using this reference must carry one of these tags:

- **`[Apple Official]`** — Grounded in Apple Developer documentation, App Store Connect Help, App Review Guidelines, or Apple Ads documentation.
- **`[Case Insight]`** — Pattern synthesized from real App Store listings or observed storefront behavior (always cite the analyzed app and storefront).
- **`[External Input Required]`** — Depends on live account-level data (e.g., Apple Ads Search Popularity) that cannot be inferred statically.

---

## 1. Metadata Fields: Indexing, Weight & Editability

| Field | Limit | Indexed for Search? | Relative Weight | Editable Without New Build? | Basis |
| --- | --- | --- | --- | --- | --- |
| **App Name (Title)** | 30 characters | Yes | Highest | No (requires new version) | `[Apple Official]` |
| **Subtitle** | 30 characters | Yes | High | No (requires new version) | `[Apple Official]` |
| **Keywords** | 100 characters | Yes | Medium–High | No (requires new version) | `[Apple Official]` |
| **Primary Category** | 1 selection | Context / Browse | Context | No (requires new version) | `[Apple Official]` |
| **Secondary Category** | 1 optional | Context / Browse | Low | No (requires new version) | `[Apple Official]` |
| **Promoted IAP Display Name** | 30 characters | Yes (exact/relevant match) | Contextual | Separate IAP review | `[Apple Official]` |
| **Promotional Text** | 170 characters | **No** | None (CVR only) | **Yes (anytime, no review)** | `[Apple Official]` |
| **Description** | 4,000 characters | **No** (iOS App Store) | None (CVR only) | No (requires new version) | `[Apple Official]` |
| **What's New** | 4,000 characters | **No** | None (Retention) | No (requires new version) | `[Apple Official]` |

*Primary official references*:
- [Optimizing for App Store search](https://developer.apple.com/app-store/search/)
- [Creating your product page](https://developer.apple.com/app-store/product-page/)

---

## 2. Field-by-Field Rules

### App Name (≤30 characters)
- **Structure**: Pair a concise, memorable brand name with the single highest-intent category or outcome keyword (e.g., `Brand - Core Function` or `Brand: Core Outcome`). `[Apple Official]` `[Case Insight]`
- **Limits & Compliance**: Stay strictly within 30 characters; do not include prices, generic filler, unverified superlatives, or competitor trademarks (Guideline 2.3.7). `[Apple Official]`
- **Readability**: Keep the brand legible when truncated on narrow search cards and home screens. `[Case Insight]`

### Subtitle (≤30 characters)
- **Purpose**: Summarize the core value proposition or primary use case right under the app name on search results and the product page. `[Apple Official]`
- **Zero Duplication**: Never repeat words already present in the App Name — Apple indexes both fields and deduplicates them. `[Apple Official]`
- **Intent Coverage**: Spend these 30 characters on high-relevance secondary keywords that also read naturally to humans (it impacts both ASO and CVR). `[Case Insight]`

### Keywords Field (≤100 characters)
- **Formatting**: Separate terms with commas and **no spaces after commas** (`mood,diary,habit,tracker` instead of `mood, diary, habit`). Spaces waste characters unless separating words inside a multi-word phrase where needed; single root tokens generally combine across Name + Subtitle + Keywords. `[Apple Official]`
- **Zero Duplication**: Omit words already used in your App Name, Subtitle, or Primary Category name. `[Apple Official]`
- **Avoid Low-Value Words**: Do not waste slots on generic words like `app`, `free`, `iPhone`, `iPad`, or `best`. `[Apple Official]`
- **Plurals (English)**: Apple's search engine generally handles standard English singular/plural forms automatically, so prefer singular forms to save characters unless testing a specific irregular term. `[Case Insight]`
- **No Competitor Trademarks**: Including trademarked names of other apps or brands violates Guideline 2.3.7 and risks rejection. `[Apple Official]`

### Categories
- **Primary Category**: Choose the category that best reflects your core purpose; it drives browse placement and chart eligibility. `[Apple Official]`
- **Competition Trade-off**: When two categories fit accurately, weigh chart competitiveness and user browse intent using live Apple official charts (`scripts/fetch_appstore.py chart`). `[Case Insight]`

### Promoted In-App Purchases (IAPs / Subscriptions)
- Apple search can surface promoted IAPs alongside app results when metadata matches user queries. `[Apple Official]`
- Give each promoted subscription/IAP a clear, descriptive display name rather than an opaque internal tier code (e.g., `Pro Mood Insights & Sync` instead of `Tier 2 Annual`). `[Apple Official]` `[Case Insight]`

---

## 3. Multi-Locale Indexing & Localization Strategy

- **Localize for Real Demand**: Provide localized metadata (Name, Subtitle, Keywords, Screenshots, Description) for every priority storefront rather than relying on English fallback. `[Apple Official]`
- **Secondary Locale Cross-Indexing**: Many App Store storefronts index more than one localization simultaneously (for example, the US storefront historically indexes `en-US` plus `es-MX`, and several non-English storefronts also index `en-GB` or `en-US`). `[Case Insight]`
  - **Rule of thumb**: Cross-field keyword combinations occur **within the same localization**, not across two different localizations. Keep multi-word target phrases inside the same locale's Name + Subtitle + Keywords set. `[Case Insight]`
  - **Quality constraint**: Only use a secondary locale if the metadata remains accurate and compliant with Guideline 2.3.7; never stuff gibberish or unrelated languages. `[Apple Official]`

---

## 4. Apple Ads Keyword Research Workflow

Apple Ads (formerly Apple Search Ads) provides official **Search Popularity** (1–5 scale, where 5 = highest search volume) and automated **Keyword Recommendations** (with 7-day estimated installs/spend/CPA). `[Apple Official]`

- **Source**: [Apple Ads — Keyword recommendations & Search Popularity](https://ads.apple.com/)
- **Constraint `[External Input Required]`**: Search Popularity is live account-level data inside Apple Ads and is not available via public unauthenticated endpoints.
- **How to run this step in v2.0**:
  1. If the user provides an exported keyword list or Search Popularity scores from Apple Ads, use those scores to balance **head terms** (popularity 4–5, broad demand) with **specific high-intent terms** (popularity 2–3, lower competition).
  2. If the user does **not** have Apple Ads data yet, build a candidate keyword matrix from:
     - Product core job-to-be-done & synonyms
     - Live Apple App Store competitor titles/subtitles/descriptions collected via `scripts/fetch_appstore.py`
  3. **Strict Anti-Hallucination Rule**: Never invent numerical Search Popularity scores or monthly search volumes. Explicitly mark unverified lists as:
     > *Keyword Basis: Semantic & Official Competitor Metadata (Apple Ads Search Popularity not yet supplied).*

---

## 5. ASO Deliverable Quality Gate

Before finalizing an ASO package for any locale, verify:

1. Exact character count is reported for **App Name** (`<= 30`), **Subtitle** (`<= 30`), and **Keywords** (`<= 100`).
2. Zero repeated words across Name, Subtitle, and Keywords within the same locale.
3. No spaces after commas in the Keywords string.
4. No competitor brand names, trademarked terms, pricing, or unverified claims (Guideline 2.3.7).
5. Every naming and keyword decision explicitly states its basis (`[Apple Official]`, `[Case Insight]` with app name, or `[External Input Required]`).
