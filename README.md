# US Inheritance Property Index & Living-Trust Share Dataset (USLeadList)

Open, zero-PII aggregate dataset of US inherited-property volume across all 50 states and Washington, DC, the top 100 US counties, state-level living-trust ownership share, and a 51-jurisdiction US probate court records directory.

Published monthly by **[USLeadList](https://usleadlist.com/)** from the live **[Inheritance Property Index](https://usleadlist.com/data/inheritance-property-index)** (`2026-12` edition, published `2026-12-04`).

- **Canonical live page:** https://usleadlist.com/data/inheritance-property-index
- **Zenodo DOI (all versions):** https://doi.org/10.5281/zenodo.25072715 (`2026-12` edition: https://doi.org/10.5281/zenodo.25072716)
- **Hugging Face Dataset mirror:** https://huggingface.co/datasets/usleadlist/us-inheritance-property-index
- **Live probate court directory:** https://usleadlist.com/probate-court-records
- **License:** Creative Commons Attribution 4.0 International (`CC BY 4.0`)
- **Privacy & scope:** Strictly aggregate state and top-100-county counts plus public government court URLs. Contains zero personal data, zero individual property addresses, and zero lead records.

---

## Key Highlights (December 2026 Edition)

- **1,213,316 observed records** across all 50 states and Washington, DC in the trailing 12 months (`2026-01` through `2026-12`), with 24 monthly time-series columns (`2025-01` through `2026-12`).
- **Top 5 states (trailing 12 months):** Texas (`92,460`, `7.62%`), Florida (`81,265`, `6.70%`), California (`78,739`, `6.49%`), Pennsylvania (`56,736`, `4.68%`), and Ohio (`54,518`, `4.49%`).
- **Top 5 counties (trailing 12 months):** Los Angeles, CA (`16,909`, `1.39%` of US), Cook, IL (`12,678`, `1.04%`), Maricopa, AZ (`10,716`, `0.88%`), Harris, TX (`9,884`, `0.81%`), and Dallas, TX (`6,541`, `0.54%`).
- **Living-trust share (`1,201,432` observed records, Nov 2025 through Oct 2026):** Roughly **1 in 7 (14.4%)** inherited homes nationally had a trust listed as owner of record, meaning they typically pass outside probate court filings. Share varies widely by state: **Hawaii (55%)**, **California (53%)**, **Nevada (41%)**, **Utah (39%)**, and **Arizona (34%)** at the top versus **West Virginia (2%)**, **Mississippi (3%)**, **Alabama (3%)**, **Louisiana (3%)**, and **Pennsylvania (4%)** at the bottom.
- **Probate court public-record fragmentation:** Across 51 US jurisdictions, **27** offer a statewide online search portal, **4** offer partial or paid statewide access, and **20** require county-by-county, parish-by-parish, or town-by-town lookup.

---

## Files Included

| File | Rows | Description |
| --- | ---: | --- |
| [`data/states_monthly.csv`](data/states_monthly.csv) | 51 | Wide state-level table (50 states + DC): latest month, prior month, MoM % change, trailing 12 months, monthly average, records per county, US share %, all-time observed total, county count, and 24 monthly columns (`2025-01` to `2026-12`). |
| [`data/states_monthly_long.csv`](data/states_monthly_long.csv) | 1,224 | Tidy long-format time series (`state_code`, `state`, `month`, `year`, `month_num`, `observed_records`) for immediate plotting and econometric modeling. |
| [`data/top_100_counties.csv`](data/top_100_counties.csv) | 100 | Top 100 US counties by trailing-12-month inherited-property volume, including monthly average, share of US volume %, share of state volume %, and all-time observed counts. |
| [`data/living_trust_share_by_state.csv`](data/living_trust_share_by_state.csv) | 51 | State-by-state share of observed inherited-home records held in a living trust (`2025-11` through `2026-10`, `n = 1,201,432`), paired with trailing-12-month index volume to estimate trust-held vs. non-trust counts. |
| [`data/us_probate_court_directory.csv`](data/us_probate_court_directory.csv) | 51 | Reference directory of which court holds probate estate filings in each state + DC, statewide online search availability, and official court portal URLs. |
| [`data/march_seasonality_summary.csv`](data/march_seasonality_summary.csv) | 4 | Four-year March seasonal comparison (`2023` to `2026`) showing March lists ran `+8%` to `+32%` above the 12-month average in all 51/51 jurisdictions. |
| [`data/us_state_probate_rules.csv`](data/us_state_probate_rules.csv) | 51 | Public statutory summary of probate avoidance tools (TOD/beneficiary deeds, trusts), small-estate thresholds, statutory timelines, and `313` official government statute/court source URLs across all 50 states + DC. |
| [`notebooks/explore_inheritance_index.ipynb`](notebooks/explore_inheritance_index.ipynb) | Notebook | Starter Python/pandas + matplotlib notebook charting 24-month seasonality, living-trust extremes, top-15 counties, and joined state probate rules. |

Machine-readable schema metadata is provided in [`datapackage.json`](datapackage.json) (Frictionless Data standard).

---

## Methodology & Scope Notes

1. **What counts as one record:** One record represents one deceased property owner matched to a residential property record and added to a monthly county file. An owner holding multiple homes counts once in one county; if two owners of the same home die in different months, the second death can add a new record.
2. **List month vs. death month:** Each record is counted in the month of the monthly list it was added to (typically about five weeks after death), not the calendar month of death.
3. **Not a courthouse probate filing count:** Counts come from death-record-to-property-record matching, not probate court dockets. Because this process does not wait for a court filing, counts include inherited homes held in living trusts that normally stay off probate court lists.
4. **What a record does not imply:** A record does not prove title transfer, sale, authority to sell, vacancy, equity, motivation, distress, or discount. Counts reflect observed USLeadList production records rather than total US deaths or total housing transfers.
5. **Living-trust estimates:** In `living_trust_share_by_state.csv`, `trust_held_share_pct` is the directly observed whole-percent share across `1,201,432` main properties from November 2025 through October 2026; `est_trust_held_records_t12` applies that share to the December 2026 trailing-12-month state total for analytical convenience.

---

## Quick Start (Python / pandas)

```python
import pandas as pd

states = pd.read_csv("data/states_monthly.csv")
long_df = pd.read_csv("data/states_monthly_long.csv")
counties = pd.read_csv("data/top_100_counties.csv")
trusts = pd.read_csv("data/living_trust_share_by_state.csv")
courts = pd.read_csv("data/us_probate_court_directory.csv")

# Join state volume, living-trust share, and probate court access
merged = (
    states[["state_code", "state", "trailing_12_months", "share_of_us_pct"]]
    .merge(trusts[["state_code", "trust_held_share_pct"]], on="state_code")
    .merge(courts[["state_code", "probate_court_name", "has_statewide_online_search"]], on="state_code")
)
print(merged.sort_values("trust_held_share_pct", ascending=False).head(10))
```

### Refreshing Monthly From Live Endpoints

Live machine-readable files are always served without login at:
- `https://usleadlist.com/data/inheritance-property-index/states.csv`
- `https://usleadlist.com/data/inheritance-property-index/counties.csv`

Run `python scripts/build_dataset.py` to pull the newest published edition.

---

## Citation & License

Licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. Free to use, share, chart, and cite with attribution to the **USLeadList Inheritance Property Index** and edition month.

**Plain-text citation:**
> USLeadList. (2026). *US Inheritance Property Index & Living-Trust Share Dataset (December 2026 Edition)*. https://usleadlist.com/data/inheritance-property-index

**BibTeX:**
```bibtex
@dataset{usleadlist_inheritance_property_index_2026_12,
  author       = {{USLeadList}},
  title        = {{US Inheritance Property Index and Living-Trust Share Dataset}},
  year         = {2026},
  month        = dec,
  version      = {2026-12},
  publisher    = {USLeadList},
  doi          = {10.5281/zenodo.25072716},
  url          = {https://usleadlist.com/data/inheritance-property-index}
}
```

For full county coverage across all 3,143 US counties, state methodology guides, or custom research cuts, see [USLeadList Inheritance Property Index](https://usleadlist.com/data/inheritance-property-index) and [USLeadList County Probate & Inherited Property Coverage](https://usleadlist.com/probate-leads).
