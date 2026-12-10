---
license: cc-by-4.0
pretty_name: US Inheritance Property Index & Living-Trust Share Dataset
language:
  - en
tags:
  - real-estate
  - housing
  - demographics
  - economics
  - probate
  - living-trusts
  - united-states
  - tabular
  - time-series
task_categories:
  - tabular-regression
  - other
size_categories:
  - 1K<n<10K
configs:
  - config_name: states_monthly
    data_files:
      - split: train
        path: data/states_monthly.csv
  - config_name: states_monthly_long
    data_files:
      - split: train
        path: data/states_monthly_long.csv
  - config_name: top_100_counties
    data_files:
      - split: train
        path: data/top_100_counties.csv
  - config_name: living_trust_share_by_state
    data_files:
      - split: train
        path: data/living_trust_share_by_state.csv
  - config_name: us_probate_court_directory
    data_files:
      - split: train
        path: data/us_probate_court_directory.csv
  - config_name: march_seasonality_summary
    data_files:
      - split: train
        path: data/march_seasonality_summary.csv
  - config_name: us_state_probate_rules
    data_files:
      - split: train
        path: data/us_state_probate_rules.csv
---

# US Inheritance Property Index & Living-Trust Share Dataset

Open, zero-PII aggregate dataset of US inherited-property volume across all 50 states and Washington, DC (`1,213,316` trailing 12-month observed records, `2026-12` edition), the top 100 US counties, state-level living-trust ownership share (`1,201,432` observed records, Nov 2025 through Oct 2026), and a 51-jurisdiction US probate court records directory.

- **Canonical source:** [USLeadList Inheritance Property Index](https://usleadlist.com/data/inheritance-property-index)
- **Academic DOI (Zenodo):** [10.5281/zenodo.25072716](https://doi.org/10.5281/zenodo.25072716) ([all versions](https://doi.org/10.5281/zenodo.25072715))
- **GitHub repository:** [usleadlist/us-inheritance-property-index](https://github.com/usleadlist/us-inheritance-property-index)
- **Probate court directory:** [USLeadList Probate Court Records Directory](https://usleadlist.com/probate-court-records)
- **License:** Creative Commons Attribution 4.0 International (`CC BY 4.0`)

## Dataset Summary

| Config / File | Rows | Contents |
| --- | ---: | --- |
| `states_monthly` (`data/states_monthly.csv`) | 51 | Wide state table with trailing 12-month totals, MoM change, US share %, county count, and 24 monthly columns (`2025-01` to `2026-12`). |
| `states_monthly_long` (`data/states_monthly_long.csv`) | 1,224 | Tidy long state-month time series for plotting, forecasting, and seasonality analysis. |
| `top_100_counties` (`data/top_100_counties.csv`) | 100 | Top 100 US counties with monthly, trailing-12-month, national share %, state share %, and all-time observed counts. |
| `living_trust_share_by_state` (`data/living_trust_share_by_state.csv`) | 51 | Share of observed inherited-home records held in a living trust by state (ranges from `55%` in Hawaii and `53%` in California to `2%` in West Virginia). |
| `us_probate_court_directory` (`data/us_probate_court_directory.csv`) | 51 | Probate court names, statewide online search availability, and official court portal URLs for all 50 states and DC. |
| `march_seasonality_summary` (`data/march_seasonality_summary.csv`) | 4 | Four-year March seasonal comparison (`2023` to `2026`) showing `+8%` to `+32%` above 12-month average in all 51/51 jurisdictions. |
| `us_state_probate_rules` (`data/us_state_probate_rules.csv`) | 51 | Public statutory probate avoidance tools, small-estate thresholds, timelines, and `313` official government source URLs across all 50 states and DC. |

## Usage

```python
from datasets import load_dataset

trusts = load_dataset("usleadlist/us-inheritance-property-index", "living_trust_share_by_state", split="train")
print(trusts.to_pandas().head(10))
```

## Methodology & Privacy

- Contains strictly aggregated state and top-100-county counts plus public government court URLs. Zero PII, zero property addresses, and zero individual lead records are included.
- Records represent death-record-to-property-record matches counted in the monthly list they were added to, not courthouse probate filings. Homes held in living trusts typically bypass probate court and are captured in these counts.
- A record does not imply sale, title transfer, vacancy, equity, or distress.

## Citation

```bibtex
@dataset{usleadlist_inheritance_property_index_2026_12,
  author    = {{USLeadList}},
  title     = {{US Inheritance Property Index and Living-Trust Share Dataset}},
  year      = {2026},
  month     = dec,
  version   = {2026-12},
  publisher = {USLeadList},
  doi       = {10.5281/zenodo.25072716},
  url       = {https://usleadlist.com/data/inheritance-property-index}
}
```
