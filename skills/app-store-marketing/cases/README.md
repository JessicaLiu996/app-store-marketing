# App Store Case Library

Dynamic, evidence-backed library of real App Store product pages used to ground ASO and CVR decisions with `[Case Insight]` citations.

## Data Integrity Rules

1. **Official Apple Public Data Only (v2.0)**: Every case file must be created from live official Apple data fetched via [fetch_appstore.py](../scripts/fetch_appstore.py) (Apple Marketing Tools RSS charts, iTunes Search/Lookup API, and public `apps.apple.com` product pages).
2. **No Fabricated Metrics**: Never invent download estimates, revenue figures, or Apple Ads Search Popularity scores. Record only verifiable facts (app ID, storefront, fetch date, exact metadata, rating count, price/IAPs, screenshot URLs, and observed structure).
3. **Separate Facts from Analysis**: Keep raw fetched metadata in a dedicated `Official Snapshot` section and place takeaways in `ASO & CVR Analysis` so future updates can refresh facts without losing strategic notes.

## Case Index

| Case File | App | Type | Storefront | Category | Last Fetched | Key Lesson |
| --- | --- | --- | --- | --- | --- | --- |
| [dailybean-us.md](dailybean-us.md) | DailyBean - simplest journal | Benchmark | `us` | Lifestyle | 2026-12-13 | 28/30 sharp positioning title, 7-word anti-friction hook, contrast Screen 1 social proof + popped-out focus cards on Screens 2–3 |
| [dailybean-cn.md](dailybean-cn.md) | 天天豆 - 最简单的日记应用记录一天 | Benchmark | `cn` | Lifestyle | 2026-12-13 | Strong localized 3-screen visuals, but Title/Subtitle repeat 3 words (`简单/记录/一天`) and broad privacy tracking creates a clear challenger wedge |

## Adding a New Case

Run the official data fetcher from the skill directory:

```sh
python3 scripts/fetch_appstore.py case --term "App Name" --country us --out cases/<slug>-us.md
```

Or by exact Apple App ID:

```sh
python3 scripts/fetch_appstore.py case --id <APP_ID> --country us --out cases/<slug>-us.md
```

Then fill in the analytical teardown sections (`ASO Analysis`, `CVR & Visual Narrative Analysis`, `Transferable Patterns`) by inspecting the fetched metadata and screenshot URLs, and register the new file in the **Case Index** table above.
