# Data Quality & Preprocessing Report

**Source Dataset:** `dataset/application_train.csv` (left untouched / read-only)  
**Cleaned Output:** `dataset/application_train_cleaned.csv` (307,511 rows × 53 core & engineered columns)  
**Audit Script:** `src/data_cleaning.py`

---

## 1. Structural & Integrity Summary

| Check | Observed Result | Notes |
| :--- | :--- | :--- |
| Row Count | **307,511** | All loan application records retained |
| Raw Column Count | **122** | 65 `float64`, 41 `int64`, 16 `object` |
| Exact Duplicate Rows | **0** | Verified via `df.duplicated().sum()` |
| Duplicate Applicant IDs (`SK_ID_CURR`) | **0** | Unique primary key across all 307,511 rows |
| Target Classes (`TARGET`) | **2** (`0` and `1`) | `0` = 282,686 (91.93%), `1` = 24,825 (8.07%); 0 missing |

---

## 2. Missing Value Profile

Out of 122 raw columns, **68 columns contain missing values** and **49 columns have more than 45% missing data**.

### High-Missingness Feature Groups (> 45% Missing)
1. **Normalized Building / Housing Metadata (47 columns):** Attributes such as `COMMONAREA_AVG` (69.87% missing), `NONLIVINGAPARTMENTS_AVG` (69.43%), `FONDKAPREMONT_MODE` (68.39%), `LIVINGAPARTMENTS_AVG` (68.35%), `FLOORSMIN_AVG` (67.85%), and `YEARS_BUILD_AVG` (66.50%) are missing for roughly half to 70% of applicants.
   - **Decision:** Rather than dropping records or blindly imputing building dimensions, these sparse columns were summarized via a binary indicator `BUILDING_INFO_AVAILABLE` (`1` when `APARTMENTS_AVG` is present, `0` otherwise) in the cleaned core table.
2. **Car Age (`OWN_CAR_AGE` — 65.99% missing, 202,929 rows):** Structural missingness because 202,924 applicants reported `FLAG_OWN_CAR = 'N'`.
   - **Decision:** Retained as `NULL` / `NaN` for non-car owners rather than imputing `0` (which would falsely imply a brand-new car).
3. **External Credit Score 1 (`EXT_SOURCE_1` — 56.38% missing, 173,378 rows):** Not available for all applicants.
   - **Decision:** Preserved raw missingness in `EXT_SOURCE_1`, `EXT_SOURCE_2` (0.21% missing), and `EXT_SOURCE_3` (19.83% missing), and engineered `EXT_SOURCE_MEAN` (row-wise average of available scores) plus `EXT_SOURCES_AVAILABLE` (count `0–3`).

### Operational & Moderate Missingness
| Column | Missing Count | Missing % | Cleaning Decision |
| :--- | ---: | ---: | :--- |
| `OCCUPATION_TYPE` | 96,391 | 31.35% | Filled with `'Not Specified'` (large share are Pensioners/unemployed) |
| `AMT_REQ_CREDIT_BUREAU_*` | 41,519 | 13.50% | Retained as nullable numeric in cleaned table |
| `NAME_TYPE_SUITE` | 1,292 | 0.42% | Filled with `'Not Specified'` |
| `OBS_30_CNT_SOCIAL_CIRCLE` / `DEF_30_*` | 1,021 | 0.33% | Retained as nullable numeric |
| `AMT_GOODS_PRICE` | 278 | 0.09% | Imputed with `AMT_CREDIT` (same-scale loan principal) |
| `AMT_ANNUITY` | 12 | < 0.01% | Imputed using `AMT_CREDIT × median(AMT_ANNUITY / AMT_CREDIT)` |
| `CNT_FAM_MEMBERS` | 2 | < 0.01% | Imputed with dataset median (`2.0`) |
| `DAYS_LAST_PHONE_CHANGE` | 1 | < 0.01% | Imputed with dataset median before year conversion |

---

## 3. Domain Anomalies & Special Values

1. **Sentinel Employment Value (`DAYS_EMPLOYED == 365243`):**
   - **Observation:** `55,374` rows (`18.01%`) contain `365243` (~1,000 positive years), whereas valid employment records are negative day offsets (`0` to `-17,912` days, or `0` to `49.04` years).
   - **Context:** These records predominantly belong to older/pensioner applicants (mean age `59.71` years) with an observed payment difficulty rate of `5.40%` (compared to `8.66%` among valid employment records).
   - **Decision:** Created binary flag `DAYS_EMPLOYED_ANOMALY = 1`, replaced `365243` with `NaN` in `EMPLOYMENT_YEARS` so averages/correlations are not distorted, and assigned `'Not Employed / Pensioner (Sentinel)'` in `EMPLOYMENT_GROUP`.
2. **Negative `DAYS_*` Offsets:**
   - `DAYS_BIRTH`, `DAYS_EMPLOYED`, `DAYS_REGISTRATION`, `DAYS_ID_PUBLISH`, and `DAYS_LAST_PHONE_CHANGE` are stored as negative days relative to the application date.
   - **Decision:** Converted to positive years (`AGE_YEARS`, `EMPLOYMENT_YEARS`, `REGISTRATION_YEARS`, `ID_PUBLISH_YEARS`, `LAST_PHONE_CHANGE_YEARS`) for interpretability.
3. **Rare Categorical Values:**
   - `CODE_GENDER == 'XNA'` (`4` records) and `NAME_FAMILY_STATUS == 'Unknown'` (`2` records) were standardized to `'Not Specified'` so slicers and SQL groupings remain consistent.

---

## 4. Outlier Analysis (IQR Method & Extreme Values)

| Feature | Q1 | Median | Q3 | Upper IQR Fence | IQR Outliers | Max Value |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `AMT_INCOME_TOTAL` | 112,500 | 147,150 | 202,500 | 337,500 | 14,035 (4.56%) | 117,000,000 |
| `AMT_CREDIT` | 270,000 | 513,531 | 808,650 | 1,616,625 | 6,562 (2.13%) | 4,050,000 |
| `AMT_ANNUITY` | 16,524 | 24,903 | 34,596 | 61,704 | 7,504 (2.44%) | 258,025.50 |
| `AMT_GOODS_PRICE` | 238,500 | 450,000 | 679,500 | 1,341,000 | 14,728 (4.79%) | 4,050,000 |

- **Handling Strategy:** All records were **retained** in the cleaned dataset to preserve true portfolio totals (307,511 applications, 24,825 payment difficulties). Binary flags `IS_INCOME_IQR_OUTLIER` (`> 337,500`) and `IS_INCOME_EXTREME_OUTLIER` (`> 1,000,000`) were added so analysts and Power BI users can toggle extreme income outliers cleanly (notably `SK_ID_CURR = 114967` with `AMT_INCOME_TOTAL = 117,000,000` and `TARGET = 1`). Both **mean** and **median** are reported alongside log-scaled/capped visualizations.
