#!/usr/bin/env python3
"""Build and refresh the USLeadList Inheritance Property Index Open Dataset (v2026.12.1).

Fetches the latest live public CSV cuts from https://usleadlist.com/data/inheritance-property-index/
and packages strictly aggregated, zero-PII research files:
  1. data/states_monthly.csv              (51 jurisdictions, wide 24-month time series)
  2. data/states_monthly_long.csv         (1,224 state-month rows, tidy long format)
  3. data/top_100_counties.csv            (top 100 US counties with national & state share metrics)
  4. data/living_trust_share_by_state.csv (51 jurisdictions, observed living-trust share Nov 2025-Oct 2026)
  5. data/us_probate_court_directory.csv  (51 jurisdictions, public court names & official portals)
  6. data/march_seasonality_summary.csv   (4-year March seasonal spike across all 51 jurisdictions, 2023-2026)
  7. data/us_state_probate_rules.csv      (51 jurisdictions, public statutory probate & small-estate rules)

Zero individual lead records and zero non-top-100 county counts are included.
"""

import csv
import io
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
REPO_ROOT = Path(r"C:\dev\USLL_Website_Development\main-site-seo-tier1")
REPO_DATA_DIR = REPO_ROOT / "src" / "lib" / "data"
STATE_FACTS_PATH = REPO_ROOT / "tools" / "county_content" / "state_facts.json"

STATES_CSV_URL = "https://usleadlist.com/data/inheritance-property-index/states.csv"
COUNTIES_CSV_URL = "https://usleadlist.com/data/inheritance-property-index/counties.csv"

STATE_NAME_TO_CODE = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI",
    "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
    "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME",
    "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE",
    "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH",
    "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI",
    "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX",
    "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}
CODE_TO_STATE_NAME = {v: k for k, v in STATE_NAME_TO_CODE.items()}


def fetch_text(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "USLeadList-OpenDataset-Builder/1.1 (+https://usleadlist.com)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def parse_trust_share() -> list[tuple[str, int]]:
    src = (REPO_DATA_DIR / "resource-trust-share.js").read_text(encoding="utf-8")
    pairs = re.findall(r"\['([^']+)',\s*(\d+)\]", src)
    if len(pairs) != 51:
        raise RuntimeError(f"Expected 51 trust-share rows, found {len(pairs)}")
    return [(state, int(pct)) for state, pct in pairs]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Fetch live public states.csv and counties.csv
    states_raw = list(csv.DictReader(io.StringIO(fetch_text(STATES_CSV_URL))))
    counties_raw = list(csv.DictReader(io.StringIO(fetch_text(COUNTIES_CSV_URL))))

    if len(states_raw) != 51:
        raise RuntimeError(f"Expected 51 state rows, got {len(states_raw)}")
    if len(counties_raw) != 100:
        raise RuntimeError(f"Expected 100 county rows, got {len(counties_raw)}")

    edition = states_raw[0]["edition"]
    published = states_raw[0]["published"]
    month_cols = [c for c in states_raw[0].keys() if re.fullmatch(r"\d{4}-\d{2}", c)]
    national_t12 = sum(int(r["trailing_12_months"]) for r in states_raw)
    state_t12_by_code = {r["state_code"]: int(r["trailing_12_months"]) for r in states_raw}

    # Dataset 1A & 1B: states_monthly.csv (wide) & states_monthly_long.csv (long)
    states_wide_rows = []
    states_long_rows = []
    for r in states_raw:
        t12 = int(r["trailing_12_months"])
        counties_n = int(r["counties"])
        row = {
            "rank": int(r["rank"]),
            "state_code": r["state_code"],
            "state": r["state"],
            "volume_this_month": int(r["volume_this_month"]),
            "volume_prior_month": int(r["volume_prior_month"]),
            "change_vs_prior_month_pct": r["change_vs_prior_month_pct"],
            "trailing_12_months": t12,
            "monthly_avg_trailing_12": round(t12 / 12.0, 1),
            "records_per_county_trailing_12": round(t12 / counties_n, 1) if counties_n else 0.0,
            "share_of_us_pct": r["share_of_us_pct"],
            "recorded_all_time": int(r["recorded_all_time"]),
            "counties": counties_n,
        }
        for m in month_cols:
            row[m] = int(r[m])
            y, mo = m.split("-")
            states_long_rows.append({
                "state_code": r["state_code"],
                "state": r["state"],
                "month": m,
                "year": int(y),
                "month_num": int(mo),
                "observed_records": int(r[m]),
                "edition": edition,
                "published": published,
            })
        row["edition"] = edition
        row["published"] = published
        states_wide_rows.append(row)

    write_csv(
        DATA_DIR / "states_monthly.csv",
        [
            "rank", "state_code", "state", "volume_this_month", "volume_prior_month",
            "change_vs_prior_month_pct", "trailing_12_months", "monthly_avg_trailing_12",
            "records_per_county_trailing_12", "share_of_us_pct", "recorded_all_time", "counties",
            *month_cols, "edition", "published",
        ],
        states_wide_rows,
    )
    write_csv(
        DATA_DIR / "states_monthly_long.csv",
        ["state_code", "state", "month", "year", "month_num", "observed_records", "edition", "published"],
        states_long_rows,
    )

    # Dataset 2: top_100_counties.csv
    counties_rows = []
    for r in counties_raw:
        t12 = int(r["trailing_12_months"])
        st_code = r["state_code"]
        st_t12 = state_t12_by_code[st_code]
        counties_rows.append({
            "rank": int(r["rank"]),
            "county": r["county"],
            "state_code": st_code,
            "state": r["state"],
            "volume_this_month": int(r["volume_this_month"]),
            "trailing_12_months": t12,
            "monthly_avg_trailing_12": round(t12 / 12.0, 1),
            "share_of_us_trailing_12_pct": round((t12 / national_t12) * 100.0, 2),
            "share_of_state_trailing_12_pct": round((t12 / st_t12) * 100.0, 2) if st_t12 else 0.0,
            "recorded_all_time": int(r["recorded_all_time"]),
            "edition": r["edition"],
            "published": r["published"],
        })
    write_csv(
        DATA_DIR / "top_100_counties.csv",
        [
            "rank", "county", "state_code", "state", "volume_this_month",
            "trailing_12_months", "monthly_avg_trailing_12", "share_of_us_trailing_12_pct",
            "share_of_state_trailing_12_pct", "recorded_all_time", "edition", "published",
        ],
        counties_rows,
    )

    # Dataset 3: living_trust_share_by_state.csv
    trust_rows = []
    for idx, (state_name, trust_pct) in enumerate(parse_trust_share(), start=1):
        code = STATE_NAME_TO_CODE[state_name]
        st_t12 = state_t12_by_code[code]
        est_trust = round(st_t12 * (trust_pct / 100.0))
        trust_rows.append({
            "trust_rank": idx,
            "state_code": code,
            "state": state_name,
            "trust_held_share_pct": trust_pct,
            "non_trust_share_pct": 100 - trust_pct,
            "trailing_12_months_index": st_t12,
            "est_trust_held_records_t12": est_trust,
            "est_non_trust_records_t12": st_t12 - est_trust,
            "trust_observation_window": "2025-11/2026-10",
            "national_trust_sample_size": 1201432,
            "index_edition": edition,
        })
    write_csv(
        DATA_DIR / "living_trust_share_by_state.csv",
        [
            "trust_rank", "state_code", "state", "trust_held_share_pct", "non_trust_share_pct",
            "trailing_12_months_index", "est_trust_held_records_t12", "est_non_trust_records_t12",
            "trust_observation_window", "national_trust_sample_size", "index_edition",
        ],
        trust_rows,
    )

    # Dataset 4: us_probate_court_directory.csv
    court_data = json.loads((REPO_DATA_DIR / "probate-records-directory.json").read_text(encoding="utf-8"))
    court_rows = []
    for code in sorted(court_data["states"].keys()):
        entry = court_data["states"][code]
        search_txt = entry["search"]
        links = entry.get("search_links", [])
        lower = search_txt.lower()
        if lower.startswith("statewide:") or code == "DC":
            statewide = "yes"
        elif "paid statewide" in lower or "eCourts" in search_txt or "micourt" in lower:
            statewide = "partial_or_paid"
        else:
            statewide = "no"
        court_rows.append({
            "state_code": code,
            "state": CODE_TO_STATE_NAME[code],
            "probate_court_name": entry["court"],
            "has_statewide_online_search": statewide,
            "online_search_access_summary": search_txt,
            "primary_portal_name": links[0]["text"] if len(links) >= 1 else "",
            "primary_portal_url": links[0]["href"] if len(links) >= 1 else "",
            "secondary_portal_name": links[1]["text"] if len(links) >= 2 else "",
            "secondary_portal_url": links[1]["href"] if len(links) >= 2 else "",
            "links_checked_date": court_data["search_links_checked"],
            "directory_updated_date": court_data["updated"],
        })
    write_csv(
        DATA_DIR / "us_probate_court_directory.csv",
        [
            "state_code", "state", "probate_court_name", "has_statewide_online_search",
            "online_search_access_summary", "primary_portal_name", "primary_portal_url",
            "secondary_portal_name", "secondary_portal_url", "links_checked_date",
            "directory_updated_date",
        ],
        court_rows,
    )

    # Dataset 5: march_seasonality_summary.csv (from index-seasonality-202611.json)
    seasonal = json.loads((REPO_DATA_DIR / "index-seasonality-202611.json").read_text(encoding="utf-8"))
    seasonal_rows = [
        {
            "year": int(r["year"]),
            "march_list_vs_12mo_avg_pct": int(r["pct_above"]),
            "jurisdictions_above_avg": int(r["states_above"]),
            "total_jurisdictions": int(r["states"]),
            "series_through": seasonal["through"],
            "methodology_note": seasonal["method"],
        }
        for r in seasonal["rows"]
    ]
    write_csv(
        DATA_DIR / "march_seasonality_summary.csv",
        [
            "year", "march_list_vs_12mo_avg_pct", "jurisdictions_above_avg",
            "total_jurisdictions", "series_through", "methodology_note",
        ],
        seasonal_rows,
    )

    # Dataset 6: us_state_probate_rules.csv (ONLY public rendered fields from publicStateFacts)
    facts_raw = json.loads(STATE_FACTS_PATH.read_text(encoding="utf-8"))
    rules_rows = []
    for code in sorted(CODE_TO_STATE_NAME.keys()):
        row = facts_raw.get(code)
        if not row:
            raise RuntimeError(f"Missing state_facts entry for {code}")
        srcs = row.get("sources") or []
        rules_rows.append({
            "state_code": code,
            "state": CODE_TO_STATE_NAME[code],
            "court_name": row.get("court_name", ""),
            "probate_avoidance_tools": row.get("avoids_probate", ""),
            "small_estate_rules": row.get("small_estate", ""),
            "probate_timeline_summary": row.get("timeline", ""),
            "state_estate_mechanism": row.get("mechanism", ""),
            "case_search_summary": row.get("case_search", ""),
            "official_source_urls": " | ".join(srcs),
            "source_count": len(srcs),
        })
    write_csv(
        DATA_DIR / "us_state_probate_rules.csv",
        [
            "state_code", "state", "court_name", "probate_avoidance_tools",
            "small_estate_rules", "probate_timeline_summary", "state_estate_mechanism",
            "case_search_summary", "official_source_urls", "source_count",
        ],
        rules_rows,
    )

    print(json.dumps({
        "edition": edition,
        "published": published,
        "states_monthly": len(states_wide_rows),
        "states_monthly_long": len(states_long_rows),
        "top_100_counties": len(counties_rows),
        "living_trust_share_by_state": len(trust_rows),
        "us_probate_court_directory": len(court_rows),
        "march_seasonality_summary": len(seasonal_rows),
        "us_state_probate_rules": len(rules_rows),
        "total_statute_sources": sum(r["source_count"] for r in rules_rows),
    }, indent=2))


if __name__ == "__main__":
    main()
