# App Store Connect Launch & Marketing
**Agent Skill · Evidence-Based ASO, CVR, Official Case Teardowns & Screenshot Design**

Turn a real app and verified Apple official data into a complete, ready-to-paste App Store Connect launch package — covering search discovery (ASO), product page conversion (CVR), pixel-accurate marketing screenshots, and first-pass App Review compliance.

## What v2.0 Delivers

Built on two evidence pillars — **Apple official guidelines** (`[Apple Official]`) and **live official App Store data** (`[Case Insight]`) — this skill supports either a full launch workflow or individual modules:

1. **Module 1 — ASO Discovery (Exposure)**: Verified App Name (`<=30`), Subtitle (`<=30`), Keywords (`<=100`), categories, promoted IAP display names, multi-locale expansion strategy, and Apple Ads Search Popularity integration rules.
2. **Module 2 — CVR Conversion (Click & Download)**:
   - Live official competitor & benchmark teardowns powered by `scripts/fetch_appstore.py` (Apple Marketing Tools RSS charts, iTunes Search/Lookup API, and public `apps.apple.com` pages — no third-party scrapers required).
   - Promotional Text (`<=170`), above-the-fold Description (`<=4,000`), What's New, Golden First-3-Screens narrative scripts, and Product Page Optimization (PPO) test hypotheses.
   - Local macOS Swift screenshot compositor (`scripts/compose.swift`) for opaque sRGB PNGs (default **1206 × 2622 px** portrait) with editable JSON layouts.
3. **Module 3 — First-Pass Review Checklist**: Concise compliance pre-flight for Guidelines 2.3, 3.1.2, and 5.1, plus a copy-paste App Review Information template.

## Install

Use Node.js and npm with a compatible agent:

```sh
npx skills add JessicaLiu996/app-store-marketing
```

Verify that `app-store-marketing` appears in your agent's skill list.
- `scripts/fetch_appstore.py` uses Python 3 standard library only (zero third-party dependencies).
- `scripts/compose.swift` requires macOS, a working Swift toolchain, and the fonts specified in your layout.

## Try the Skill

**Full App Store Connect package:**
> Use `$app-store-marketing` to prepare a US App Store Connect launch package for my habit journal app. Fetch 3 direct competitors from the US App Store, deliver ASO metadata with character counts, CVR copy, a Golden First-3-Screens script, and the App Review checklist. Tag every decision with `[Apple Official]` or `[Case Insight]`.

**Screenshot proof & batch (original workflow, fully preserved):**
> Use `$app-store-marketing` to make one 1206 × 2622 portrait proof from my calendar screen. Use "Revisit any day" as the headline and "Pick a date to see what you wrote." as the subtitle. Keep the date selector above the fade. Return the PNG and the editable layout for review.

## Run Bundled Tools Directly

### 1. Official App Store Data Fetcher (Python 3 stdlib)

```sh
# Search the App Store
python3 skills/app-store-marketing/scripts/fetch_appstore.py search --term "DailyBean" --country us --limit 5

# Fetch official top charts (top-free / top-paid)
python3 skills/app-store-marketing/scripts/fetch_appstore.py chart --country us --chart top-free --limit 10

# Lookup full metadata + webpage subtitle/IAPs and generate a reusable case file
python3 skills/app-store-marketing/scripts/fetch_appstore.py case --term "DailyBean" --country us --out skills/app-store-marketing/cases/dailybean-us.md
```

### 2. Local Screenshot Compositor (macOS Swift)

The repository includes an [example layout](examples/layout.json) with illustrative copy. Place your own upright 1206 × 2622 screenshot at `examples/screen.png`, update the brand/copy, and run:

```sh
swift skills/app-store-marketing/scripts/compose.swift examples/layout.json
```

This writes `examples/output/preview.png` and `examples/output/report.json`. Check [Apple's screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/) for your target slot before exporting.

## Skill Structure

```text
skills/app-store-marketing/
├── SKILL.md                        # Main workflow orchestrator
├── agents/openai.yaml              # Agent interface metadata
├── references/
│   ├── aso-rules.md                # Module 1: Official search indexing, fields, localization & Apple Ads rules
│   ├── cvr-playbook.md             # Module 2: Product page anatomy, teardown framework, copy, visuals & PPO
│   ├── review-checklist.md         # Module 3: Guidelines 2.3/3.1.2/5.1 & App Review template
│   ├── visual-profile.md           # Default screenshot visual hierarchy and styling
│   ├── compositor.md               # Swift compositor JSON schema
│   └── submission.md               # Screenshot pixel specs and sips verification
├── scripts/
│   ├── fetch_appstore.py           # Official Apple data collector (RSS + iTunes API + apps.apple.com)
│   └── compose.swift               # Local macOS Swift screenshot renderer
└── cases/
    ├── README.md                   # Case library standards and index
    ├── dailybean-us.md             # Verified US benchmark teardown
    └── dailybean-cn.md             # Verified CN benchmark teardown (incl. subtitle, IAP & privacy)
```

## License

[MIT](LICENSE). Supply screenshots, fonts, and brand assets that you have permission to use.
