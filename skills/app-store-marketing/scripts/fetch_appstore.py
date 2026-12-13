#!/usr/bin/env python3
"""
fetch_appstore.py — Official Apple public data collector for app-store-marketing.

Uses ONLY official Apple public endpoints (Python 3 standard library, zero third-party deps):
  1. iTunes Search API:            https://itunes.apple.com/search
  2. iTunes Lookup API:            https://itunes.apple.com/lookup
  3. Apple Marketing Tools RSS:    https://rss.applemarketingtools.com/api/v2/...
  4. Public App Store Web Page:    https://apps.apple.com/{country}/app/id{id}

Commands:
  search   Search iOS apps on a specific App Store storefront
  chart    Fetch official Apple top-free or top-paid charts
  lookup   Fetch full iTunes metadata + public webpage subtitle/IAP/promotional text
  case     Generate a standardized Markdown case file from live official Apple data
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"
)
TIMEOUT_SECONDS = 20


def http_get_response(
    url: str, accept: str = "*/*", lang: str = "en-US,en;q=0.9"
) -> tuple[str, str]:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": accept,
            "Accept-Language": lang,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            final_url = resp.geturl()
            body = resp.read().decode(charset, errors="replace")
            return body, final_url
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} fetching {url}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error fetching {url}: {exc.reason}") from exc


def http_get_text(url: str, accept: str = "*/*", lang: str = "en-US,en;q=0.9") -> str:
    body, _ = http_get_response(url, accept=accept, lang=lang)
    return body


def http_get_json(url: str) -> dict[str, Any]:
    raw = http_get_text(url, accept="application/json")
    return json.loads(raw)


def itunes_search(term: str, country: str = "us", limit: int = 5) -> list[dict[str, Any]]:
    params = urllib.parse.urlencode(
        {
            "term": term,
            "country": country.lower(),
            "entity": "software",
            "limit": max(1, min(limit, 50)),
        }
    )
    data = http_get_json(f"https://itunes.apple.com/search?{params}")
    return data.get("results", [])


def itunes_lookup(
    app_id: str | None = None,
    bundle_id: str | None = None,
    country: str = "us",
) -> dict[str, Any] | None:
    query: dict[str, str] = {"country": country.lower(), "entity": "software"}
    if app_id:
        query["id"] = str(app_id)
    elif bundle_id:
        query["bundleId"] = bundle_id
    else:
        raise ValueError("Provide either app_id or bundle_id.")
    params = urllib.parse.urlencode(query)
    data = http_get_json(f"https://itunes.apple.com/lookup?{params}")
    results = data.get("results", [])
    return results[0] if results else None


def apple_chart(country: str = "us", chart: str = "top-free", limit: int = 10) -> dict[str, Any]:
    valid_charts = {"top-free", "top-paid"}
    if chart not in valid_charts:
        raise ValueError(f"Unsupported chart '{chart}'. Choose from: {sorted(valid_charts)}")
    n = max(1, min(limit, 100))
    url = f"https://rss.applemarketingtools.com/api/v2/{country.lower()}/apps/{chart}/{n}/apps.json"
    return http_get_json(url)


def _clean_text(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = html.unescape(re.sub(r"<[^>]+>", "", value))
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or None


def fetch_web_enrichment(app_id: str, country: str = "us") -> dict[str, Any]:
    """
    Fetch public apps.apple.com product page and extract fields missing from iTunes Lookup API:
    - subtitle (verified against lockup.adamId == app_id)
    - promotional_text
    - in_app_purchases (list of {name, price})
    - privacy_summary (list of {title, categories})
    - is_editors_choice
    """
    lang_map = {
        "cn": "zh-CN,zh;q=0.9",
        "tw": "zh-TW,zh;q=0.9",
        "hk": "zh-HK,zh;q=0.9",
        "jp": "ja-JP,ja;q=0.9",
        "kr": "ko-KR,ko;q=0.9",
    }
    lang = lang_map.get(country.lower(), "en-US,en;q=0.9")
    url = f"https://apps.apple.com/{country.lower()}/app/id{app_id}"
    result: dict[str, Any] = {
        "webpage_url": url,
        "final_url": url,
        "subtitle": None,
        "promotional_text": None,
        "is_editors_choice": None,
        "in_app_purchases": [],
        "privacy_summary": [],
        "web_fetch_status": "ok",
    }

    try:
        page_html, final_url = http_get_response(
            url, accept="text/html,application/xhtml+xml", lang=lang
        )
        result["final_url"] = final_url
    except Exception as exc:
        result["web_fetch_status"] = f"failed: {exc}"
        return result

    # Guard against CDN storefront geo-redirects (e.g., /us/app/id... -> /cn/iphone/today)
    if f"id{app_id}" not in final_url:
        result["web_fetch_status"] = f"redirected_away ({final_url})"
        return result

    # 1. Parse serialized-server-data SSR JSON (current apps.apple.com schema)
    m_ssr = re.search(
        r'<script[^>]+id="serialized-server-data"[^>]*>(.*?)</script>',
        page_html,
        flags=re.S | re.I,
    )
    if m_ssr:
        try:
            payload = json.loads(m_ssr.group(1).strip())
            entries = payload.get("data", []) if isinstance(payload, dict) else []
            page_data = entries[0].get("data", {}) if entries and isinstance(entries[0], dict) else {}
            lockup = page_data.get("lockup", {}) if isinstance(page_data, dict) else {}
            canonical_url = str(page_data.get("canonicalURL") or "")

            # Strict identity verification before extracting any field
            lockup_id = str(lockup.get("adamId") or "")
            if lockup_id and lockup_id != str(app_id):
                result["web_fetch_status"] = f"mismatched_app_id (got {lockup_id})"
                return result
            if canonical_url and f"id{app_id}" not in canonical_url:
                result["web_fetch_status"] = f"redirected_away ({canonical_url})"
                return result

            if isinstance(lockup.get("subtitle"), str):
                result["subtitle"] = _clean_text(lockup.get("subtitle"))
            if isinstance(lockup.get("isEditorsChoice"), bool):
                result["is_editors_choice"] = lockup.get("isEditorsChoice")

            shelf_mapping = page_data.get("shelfMapping", {}) if isinstance(page_data, dict) else {}

            # Promotional text (if present in description or top shelves)
            for shelf_name in ("description", "topLockup"):
                shelf = shelf_mapping.get(shelf_name, {})
                for item in shelf.get("items", []) if isinstance(shelf, dict) else []:
                    if not isinstance(item, dict):
                        continue
                    for key in ("promotionalText", "promoText"):
                        if isinstance(item.get(key), str) and not result["promotional_text"]:
                            result["promotional_text"] = _clean_text(item.get(key))

            # In-App Purchases from shelfMapping.information
            info_shelf = shelf_mapping.get("information", {})
            iaps_seen: set[tuple[str, str]] = set()
            for info_item in info_shelf.get("items", []) if isinstance(info_shelf, dict) else []:
                if not isinstance(info_item, dict):
                    continue
                subitems = info_item.get("items") or []
                if not isinstance(subitems, list):
                    continue
                for sub in subitems:
                    if isinstance(sub, dict) and sub.get("$kind") == "textPair":
                        name = _clean_text(sub.get("leadingText"))
                        price = _clean_text(sub.get("trailingText"))
                        if name and price and (name, price) not in iaps_seen:
                            iaps_seen.add((name, price))
                            result["in_app_purchases"].append({"name": name, "price": price})

            # Privacy cards from shelfMapping.privacyTypes
            privacy_shelf = shelf_mapping.get("privacyTypes", {})
            for ptype in privacy_shelf.get("items", []) if isinstance(privacy_shelf, dict) else []:
                if not isinstance(ptype, dict):
                    continue
                ptitle = _clean_text(ptype.get("title") or ptype.get("privacyType"))
                cats = [
                    _clean_text(c.get("title"))
                    for c in (ptype.get("categories") or [])
                    if isinstance(c, dict) and _clean_text(c.get("title"))
                ]
                if ptitle:
                    result["privacy_summary"].append({"title": ptitle, "categories": cats})

            return result
        except json.JSONDecodeError:
            pass

    # 2. Fallback HTML heuristics if SSR JSON is absent on an older cached response
    if not result["subtitle"]:
        m = re.search(
            r'<h2[^>]*class="[^"]*product-header__subtitle[^"]*"[^>]*>(.*?)</h2>',
            page_html,
            flags=re.S | re.I,
        )
        if m:
            result["subtitle"] = _clean_text(m.group(1))

    if not result["in_app_purchases"]:
        iaps_seen = set()
        for m in re.finditer(
            r'<span[^>]*class="[^"]*list-with-numbers__item__title[^"]*"[^>]*>(.*?)</span>.*?'
            r'<span[^>]*class="[^"]*list-with-numbers__item__price[^"]*"[^>]*>(.*?)</span>',
            page_html,
            flags=re.S | re.I,
        ):
            name = _clean_text(m.group(1))
            price = _clean_text(m.group(2))
            if name and price and (name, price) not in iaps_seen:
                iaps_seen.add((name, price))
                result["in_app_purchases"].append({"name": name, "price": price})

    return result


def normalize_app_record(
    itunes_item: dict[str, Any],
    country: str,
    web: dict[str, Any] | None = None,
) -> dict[str, Any]:
    description = (itunes_item.get("description") or "").strip()
    desc_lines = [line.strip() for line in description.splitlines() if line.strip()]
    above_fold_preview = "\n".join(desc_lines[:3])

    track_name = itunes_item.get("trackName") or ""
    subtitle = (web or {}).get("subtitle")
    promo_text = (web or {}).get("promotional_text")

    return {
        "fetched_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "storefront": country.lower(),
        "app_id": str(itunes_item.get("trackId", "")),
        "bundle_id": itunes_item.get("bundleId"),
        "name": track_name,
        "name_length": len(track_name),
        "subtitle": subtitle,
        "subtitle_length": len(subtitle) if subtitle else None,
        "developer": itunes_item.get("artistName"),
        "primary_category": itunes_item.get("primaryGenreName"),
        "categories": itunes_item.get("genres", []),
        "price_formatted": itunes_item.get("formattedPrice"),
        "price": itunes_item.get("price"),
        "currency": itunes_item.get("currency"),
        "rating_average": itunes_item.get("averageUserRating"),
        "rating_count": itunes_item.get("userRatingCount"),
        "content_advisory_rating": itunes_item.get("contentAdvisoryRating"),
        "version": itunes_item.get("version"),
        "release_date": itunes_item.get("releaseDate"),
        "current_version_release_date": itunes_item.get("currentVersionReleaseDate"),
        "languages": itunes_item.get("languageCodesISO2A", []),
        "promotional_text": promo_text,
        "promotional_text_length": len(promo_text) if promo_text else None,
        "description": description,
        "description_length": len(description),
        "description_above_fold_preview": above_fold_preview,
        "release_notes": (itunes_item.get("releaseNotes") or "").strip(),
        "in_app_purchases": (web or {}).get("in_app_purchases", []),
        "privacy_summary": (web or {}).get("privacy_summary", []),
        "icon_url": itunes_item.get("artworkUrl512") or itunes_item.get("artworkUrl100"),
        "screenshot_urls_iphone": itunes_item.get("screenshotUrls", []),
        "screenshot_urls_ipad": itunes_item.get("ipadScreenshotUrls", []),
        "app_store_url": itunes_item.get("trackViewUrl") or (web or {}).get("webpage_url"),
        "web_fetch_status": (web or {}).get("web_fetch_status", "skipped"),
    }


def render_case_markdown(record: dict[str, Any], case_type: str = "benchmark") -> str:
    name = record["name"] or "Unknown App"
    country = record["storefront"].upper()
    subtitle_display = (
        f"`{record['subtitle']}` ({record['subtitle_length']}/30 chars)"
        if record["subtitle"]
        else "_Not exposed in public HTML snapshot — verify manually on App Store_"
    )
    promo_display = (
        f"`{record['promotional_text']}` ({record['promotional_text_length']}/170 chars)"
        if record["promotional_text"]
        else "_None visible on public page_"
    )
    rating_avg = f"{record['rating_average']:.2f}" if isinstance(record["rating_average"], (int, float)) else "N/A"
    rating_cnt = f"{record['rating_count']:,}" if isinstance(record["rating_count"], int) else "N/A"

    iap_lines = (
        "\n".join(f"- {item['name']} — {item['price']}" for item in record["in_app_purchases"])
        if record["in_app_purchases"]
        else "- _None extracted from public HTML snapshot_"
    )
    if record["privacy_summary"]:
        p_rows = []
        for p in record["privacy_summary"]:
            if isinstance(p, dict):
                cats = ", ".join(p.get("categories") or [])
                p_rows.append(f"- **{p.get('title')}**: {cats}" if cats else f"- **{p.get('title')}**")
            else:
                p_rows.append(f"- {p}")
        privacy_lines = "\n".join(p_rows)
    else:
        privacy_lines = "- _Not extracted — inspect App Privacy card on the App Store page_"
    iphone_shots = (
        "\n".join(f"{idx}. {u}" for idx, u in enumerate(record["screenshot_urls_iphone"], 1))
        if record["screenshot_urls_iphone"]
        else "_None returned_"
    )
    langs = ", ".join(record["languages"]) if record["languages"] else "N/A"

    return f"""# Case Study: {name} ({country})

- **Case Type**: {case_type}
- **Storefront**: `{record['storefront']}`
- **App ID**: `{record['app_id']}` (`{record['bundle_id']}`)
- **Official URL**: {record['app_store_url']}
- **Fetched At**: {record['fetched_at_utc']}
- **Data Source**: Apple Official Public Data (iTunes Lookup API + `apps.apple.com` public page; web status: `{record['web_fetch_status']}`)

---

## 1. Official Snapshot (Raw Verifiable Facts)

| Field | Value |
| --- | --- |
| **App Name** | `{name}` ({record['name_length']}/30 chars) |
| **Subtitle** | {subtitle_display} |
| **Developer** | {record['developer']} |
| **Primary Category** | {record['primary_category']} (All: {', '.join(record['categories'])}) |
| **Price** | {record['price_formatted']} |
| **Rating** | {rating_avg} ({rating_cnt} ratings) |
| **Age Rating** | {record['content_advisory_rating']} |
| **Current Version** | {record['version']} (Updated: {record['current_version_release_date']}) |
| **Languages ({len(record['languages'])})** | {langs} |
| **Promotional Text** | {promo_display} |
| **Description Length** | {record['description_length']}/4,000 chars |

### Description — Above-the-Fold Preview (First 3 Non-Empty Lines)

> {record['description_above_fold_preview'].replace(chr(10), chr(10) + '> ')}

### Listed In-App Purchases (Public Page)

{iap_lines}

### App Privacy Cards (Public Page)

{privacy_lines}

### Official Screenshot Assets ({len(record['screenshot_urls_iphone'])} iPhone)

{iphone_shots}

### Full Description (Reference Copy)

```text
{record['description']}
```

---

## 2. ASO Analysis `[Case Insight]`

- **Title + Subtitle Keyword Architecture**: _(Analyze brand vs. intent keywords, character utilization, and zero-duplication discipline.)_
- **Category & Localization Signals**: _(Analyze primary/secondary category choice and language footprint.)_
- **IAP Display Name Signals**: _(Analyze whether IAP titles communicate clear benefits.)_

## 3. CVR & Visual Narrative Analysis `[Case Insight]`

- **Above-the-Fold Hook**: _(Evaluate the first 2–3 lines of the description and value clarity.)_
- **Golden First 3 Screens Arc**: _(Inspect screenshots 1–3 and record each screen's claim, UI framing, and progression.)_
- **Monetization & Trust Framing**: _(How free vs. paid value and privacy/ease-of-use are communicated.)_

## 4. Transferable Patterns & Differentiation Opportunities

- **What to Adopt**: _(Concrete structural patterns backed by this listing.)_
- **Where to Differentiate**: _(Gaps or friction points a challenger app can exploit.)_
"""


def cmd_search(args: argparse.Namespace) -> int:
    results = itunes_search(args.term, country=args.country, limit=args.limit)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0
    if not results:
        print(f"No results for '{args.term}' on storefront '{args.country}'.")
        return 0
    for idx, item in enumerate(results, 1):
        rating = item.get("averageUserRating")
        rating_str = f"{rating:.2f}" if isinstance(rating, (int, float)) else "N/A"
        cnt = item.get("userRatingCount", 0)
        print(
            f"{idx}. [{item.get('trackId')}] {item.get('trackName')} "
            f"({len(item.get('trackName') or '')}/30) | {item.get('primaryGenreName')} | "
            f"{item.get('formattedPrice')} | ★ {rating_str} ({cnt:,})"
        )
    return 0


def cmd_chart(args: argparse.Namespace) -> int:
    data = apple_chart(country=args.country, chart=args.chart, limit=args.limit)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    feed = data.get("feed", {})
    print(f"=== {feed.get('title', args.chart)} ({args.country.upper()}) | Updated: {feed.get('updated', 'N/A')} ===")
    for idx, item in enumerate(feed.get("results", []), 1):
        genres = ", ".join(g.get("name", "") for g in item.get("genres", []))
        print(f"{idx:2d}. [{item.get('id')}] {item.get('name')} — {item.get('artistName')} ({genres})")
    return 0


def resolve_single_app(args: argparse.Namespace) -> dict[str, Any]:
    if args.id or getattr(args, "bundle_id", None):
        item = itunes_lookup(app_id=args.id, bundle_id=getattr(args, "bundle_id", None), country=args.country)
        if not item:
            raise RuntimeError("No app found for the specified ID / bundle ID.")
        return item
    if args.term:
        results = itunes_search(args.term, country=args.country, limit=5)
        if not results:
            raise RuntimeError(f"No app found matching '{args.term}' in storefront '{args.country}'.")
        # Prefer exact case-insensitive match or prefix match on trackName
        term_lower = args.term.strip().lower()
        for cand in results:
            if (cand.get("trackName") or "").lower().startswith(term_lower):
                return cand
        return results[0]
    raise RuntimeError("Provide --id, --bundle-id, or --term.")


def cmd_lookup(args: argparse.Namespace) -> int:
    item = resolve_single_app(args)
    web = None if args.no_web else fetch_web_enrichment(str(item["trackId"]), country=args.country)
    record = normalize_app_record(item, country=args.country, web=web)
    if args.json:
        print(json.dumps(record, ensure_ascii=False, indent=2))
        return 0
    print(f"App:        {record['name']} ({record['name_length']}/30 chars)")
    print(f"Subtitle:   {record['subtitle'] or 'N/A'}" + (f" ({record['subtitle_length']}/30 chars)" if record["subtitle"] else ""))
    print(f"ID/Bundle:  {record['app_id']} / {record['bundle_id']}")
    print(f"Category:   {record['primary_category']} | Price: {record['price_formatted']}")
    print(f"Rating:     {record['rating_average']} ({record['rating_count']} ratings) | Age: {record['content_advisory_rating']}")
    print(f"URL:        {record['app_store_url']}")
    print(f"Web Status: {record['web_fetch_status']}")
    print(f"IAPs ({len(record['in_app_purchases'])}):")
    for iap in record["in_app_purchases"]:
        print(f"  - {iap['name']}: {iap['price']}")
    print(f"Privacy Cards ({len(record['privacy_summary'])}):")
    for p in record["privacy_summary"]:
        if isinstance(p, dict):
            print(f"  - {p.get('title')}: {', '.join(p.get('categories') or [])}")
    print(f"Screenshots (iPhone): {len(record['screenshot_urls_iphone'])}")
    return 0


def cmd_case(args: argparse.Namespace) -> int:
    item = resolve_single_app(args)
    web = None if args.no_web else fetch_web_enrichment(str(item["trackId"]), country=args.country)
    record = normalize_app_record(item, country=args.country, web=web)
    md = render_case_markdown(record, case_type=args.type)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(f"Wrote case file: {out_path}")

    if args.json_out:
        json_path = Path(args.json_out)
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Wrote raw JSON:  {json_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch live official Apple App Store data (RSS charts, iTunes API, public product page)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search apps via iTunes Search API")
    p_search.add_argument("--term", required=True, help="Search query")
    p_search.add_argument("--country", default="us", help="Two-letter storefront code (default: us)")
    p_search.add_argument("--limit", type=int, default=5, help="Max results (1-50)")
    p_search.add_argument("--json", action="store_true", help="Output raw JSON")
    p_search.set_defaults(func=cmd_search)

    p_chart = sub.add_parser("chart", help="Fetch official Apple top charts RSS")
    p_chart.add_argument("--country", default="us", help="Two-letter storefront code (default: us)")
    p_chart.add_argument("--chart", default="top-free", choices=["top-free", "top-paid"], help="Chart type")
    p_chart.add_argument("--limit", type=int, default=10, help="Number of entries (1-100)")
    p_chart.add_argument("--json", action="store_true", help="Output raw JSON")
    p_chart.set_defaults(func=cmd_chart)

    p_lookup = sub.add_parser("lookup", help="Fetch full metadata + public webpage subtitle/IAPs")
    p_lookup.add_argument("--id", help="Apple App ID (trackId)")
    p_lookup.add_argument("--bundle-id", help="iOS Bundle Identifier")
    p_lookup.add_argument("--term", help="Search term to resolve top match")
    p_lookup.add_argument("--country", default="us", help="Two-letter storefront code (default: us)")
    p_lookup.add_argument("--no-web", action="store_true", help="Skip apps.apple.com HTML enrichment")
    p_lookup.add_argument("--json", action="store_true", help="Output structured JSON")
    p_lookup.set_defaults(func=cmd_lookup)

    p_case = sub.add_parser("case", help="Generate a standardized Markdown case study file")
    p_case.add_argument("--id", help="Apple App ID (trackId)")
    p_case.add_argument("--bundle-id", help="iOS Bundle Identifier")
    p_case.add_argument("--term", help="Search term to resolve top match")
    p_case.add_argument("--country", default="us", help="Two-letter storefront code (default: us)")
    p_case.add_argument("--type", default="benchmark", choices=["benchmark", "competitor"], help="Case role")
    p_case.add_argument("--out", required=True, help="Destination Markdown path")
    p_case.add_argument("--json-out", help="Optional path to save normalized JSON snapshot")
    p_case.add_argument("--no-web", action="store_true", help="Skip apps.apple.com HTML enrichment")
    p_case.set_defaults(func=cmd_case)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
