# Power BI Dashboard Preparation & Design Guide

Because Power BI Desktop (`.pbix` authoring) is a Windows desktop GUI application, this folder provides **clean, model-ready CSV exports** in `powerbi/dashboard_data/` along with complete instructions to assemble the interactive dashboard in Power BI Desktop in minutes.

---

## 1. Exported CSV Datasets (`powerbi/dashboard_data/`)

| File Name | Role | Rows | Purpose |
| :--- | :--- | ---: | :--- |
| `fact_loan_applications.csv` | Fact Table | 307,511 | Record-level loan applications for dynamic KPIs, slicers, scatter plots, and cross-filtering |
| `dim_age_group.csv` | Dimension Table | 5 | Enforces chronological sorting of `AGE_GROUP` (`20-29` through `60+`) |
| `dim_income_category.csv` | Dimension Table | 5 | Enforces ordered sorting of `INCOME_CATEGORY` (`Low` through `Very High`) |
| `agg_portfolio_kpis.csv` | Summary Table | 1 | Pre-computed portfolio baseline KPIs for quick validation |
| `agg_by_age_group.csv` | Summary Table | 5 | Pre-aggregated payment difficulty metrics by age group |
| `agg_by_occupation.csv` | Summary Table | 19 | Pre-aggregated payment difficulty metrics by occupation |
| `agg_by_education.csv` | Summary Table | 5 | Pre-aggregated payment difficulty metrics by education level |
| `agg_by_income_category.csv` | Summary Table | 5 | Pre-aggregated payment difficulty metrics by income band |
| `agg_by_housing_type.csv` | Summary Table | 6 | Pre-aggregated payment difficulty metrics by housing type |
| `agg_customer_segments.csv` | Summary Table | 43 | Cross-segment summary (`AGE_GROUP` × `INCOME_CATEGORY` × `NAME_CONTRACT_TYPE`, n >= 200) |

---

## 2. Importing Data & Setting Relationships

1. Open **Power BI Desktop** -> **Home** -> **Get Data** -> **Text/CSV**.
2. Import at minimum:
   - `fact_loan_applications.csv`
   - `dim_age_group.csv`
   - `dim_income_category.csv`
   - *(Optional for fast summary pages)*: `agg_customer_segments.csv`, `agg_by_occupation.csv`.
3. Open **Model View** and verify/create these **Many-to-One (`*:1`, Single direction)** relationships:
   - `fact_loan_applications[AGE_GROUP]` -> `dim_age_group[AGE_GROUP]`
   - `fact_loan_applications[INCOME_CATEGORY]` -> `dim_income_category[INCOME_CATEGORY]`
4. Configure **Sort by Column** so chart axes appear in natural order (not alphabetical):
   - In **Data View**, select `dim_age_group[AGE_GROUP]` -> **Column tools** -> **Sort by column** -> `age_sort_order`.
   - Select `dim_income_category[INCOME_CATEGORY]` -> **Column tools** -> **Sort by column** -> `income_sort_order`.

---

## 3. Recommended DAX Measures

Create a dedicated `_Measures` table (or add measures directly to `fact_loan_applications`):

```dax
Total Applications = COUNTROWS(fact_loan_applications)

Payment Difficulty Count =
CALCULATE(
    COUNTROWS(fact_loan_applications),
    fact_loan_applications[TARGET] = 1
)

Payment Difficulty Rate % =
DIVIDE([Payment Difficulty Count], [Total Applications], 0)

Average Income = AVERAGE(fact_loan_applications[AMT_INCOME_TOTAL])

Median Income = MEDIAN(fact_loan_applications[AMT_INCOME_TOTAL])

Average Credit Amount = AVERAGE(fact_loan_applications[AMT_CREDIT])

Average Annuity = AVERAGE(fact_loan_applications[AMT_ANNUITY])

Avg External Score = AVERAGE(fact_loan_applications[EXT_SOURCE_MEAN])
```

*(Format `[Payment Difficulty Rate %]` as Percentage with 2 decimal places, `[Total Applications]` and `[Payment Difficulty Count]` with thousands separators, and monetary measures as Currency or Whole Number.)*

---

## 4. Recommended Dashboard Layout (2 Pages)

### Page 1: Executive Portfolio Overview
1. **Top KPI Card Row (5 Cards)**:
   - **Total Loan Applications**: `[Total Applications]`
   - **Payment Difficulty Cases**: `[Payment Difficulty Count]`
   - **Payment Difficulty Rate**: `[Payment Difficulty Rate %]`
   - **Average Income**: `[Average Income]` *(Note: consider adding Median Income as tooltip due to right-skewed income outliers)*
   - **Average Credit Amount**: `[Average Credit Amount]`
2. **Payment Difficulty by Age Group (Clustered Column Chart)**:
   - X-axis: `dim_age_group[AGE_GROUP]`
   - Y-axis: `[Payment Difficulty Rate %]`
   - Tooltips: `[Total Applications]`, `[Payment Difficulty Count]`
3. **Payment Difficulty by Occupation (Horizontal Bar Chart)**:
   - Y-axis: `fact_loan_applications[OCCUPATION_TYPE]`
   - X-axis: `[Payment Difficulty Rate %]`
   - Sort descending by `[Payment Difficulty Rate %]`
4. **Payment Difficulty by Education (Horizontal Bar Chart)**:
   - Y-axis: `fact_loan_applications[NAME_EDUCATION_TYPE]`
   - X-axis: `[Payment Difficulty Rate %]`
5. **Income vs. Credit Amount (Line and Clustered Column Chart OR Scatter Plot)**:
   - *Option A (Clear Category View)*: X-axis `dim_income_category[INCOME_CATEGORY]`, Column Y-axis `[Average Credit Amount]`, Line Y-axis `[Payment Difficulty Rate %]`.
   - *Option B (Scatter Plot)*: X-axis `AMT_INCOME_TOTAL`, Y-axis `AMT_CREDIT`, Legend `TARGET_LABEL`, Filter `IS_INCOME_EXTREME_OUTLIER = 0` to keep the 117M income outlier from compressing the X-axis.

### Page 2: Customer Segment Deep-Dive
1. **Customer Segment Matrix**:
   - Rows: `dim_age_group[AGE_GROUP]`, `dim_income_category[INCOME_CATEGORY]`
   - Columns: `fact_loan_applications[NAME_CONTRACT_TYPE]`
   - Values: `[Total Applications]`, `[Payment Difficulty Rate %]`, `[Avg External Score]`
   - Apply **Conditional Formatting (Background Color)** on `[Payment Difficulty Rate %]` (blue -> coral gradient) to spotlight high-difficulty segments.
2. **Housing & Family Status Breakdown**:
   - Bar chart of `NAME_HOUSING_TYPE` vs `[Payment Difficulty Rate %]`
   - Bar chart of `NAME_FAMILY_STATUS` vs `[Payment Difficulty Rate %]`

---

## 5. Recommended Page Slicers (Filters)

Place these slicers in a collapsible left panel or top filter bar:
- **Contract Type** (`NAME_CONTRACT_TYPE`: Cash loans, Revolving loans)
- **Gender** (`CODE_GENDER`)
- **Age Group** (`dim_age_group[AGE_GROUP]`)
- **Income Category** (`dim_income_category[INCOME_CATEGORY]`)
- **Exclude Extreme Income Outliers (>1M)** (`IS_INCOME_EXTREME_OUTLIER = 0`)
- **Housing Type** (`NAME_HOUSING_TYPE`)
