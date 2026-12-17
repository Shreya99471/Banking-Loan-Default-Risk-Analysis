# Business Insights & Portfolio Recommendations Report

**Dataset Analyzed:** `application_train.csv` (307,511 loan applications)  
**Target Definition:** `TARGET = 0` (No recorded payment difficulty: 282,686 | 91.93%) vs. `TARGET = 1` (Payment difficulty recorded: 24,825 | 8.07%)

> **Methodological Disclaimer:** All findings below reflect **observed historical associations and group-level correlations** in the application dataset. They do **not** prove causal mechanisms, nor does this descriptive analysis predict whether an individual borrower will default.

---

## 1. Executive Portfolio Summary

- **Overall Payment Difficulty Rate:** **8.07%** (24,825 out of 307,511 applications).
- **Applicant Income & Credit Profile:** Average annual income is **168,797.92** (median **147,150.00**, indicating right skew from high-income outliers). Average credit amount is **599,026.00** (median **513,531.00**), and average loan annuity is **27,108.62**.
- **Average Credit-to-Income Ratio:** **3.96x** (median **3.27x**).

---

## 2. Key Observed Patterns in the Data

### A. External Credit Scores Show the Strongest Association with Payment Difficulty
Among all numerical attributes, normalized external credit scores (`EXT_SOURCE_1`, `EXT_SOURCE_2`, `EXT_SOURCE_3`, and their composite `EXT_SOURCE_MEAN`) show the strongest negative correlation with `TARGET`:
- **`EXT_SOURCE_MEAN` correlation with `TARGET`:** **-0.2221** (`EXT_SOURCE_3`: -0.1789, `EXT_SOURCE_2`: -0.1605, `EXT_SOURCE_1`: -0.1553).
- Applicants with `TARGET = 0` have a mean `EXT_SOURCE_MEAN` of **0.5191** (median 0.5338), compared to **0.3970** (median 0.3991) for `TARGET = 1`.
- Across score bands:
  - **Very Low (`0.00–0.30`):** **23.13%** payment difficulty rate (6,870 / 29,697)
  - **Low (`0.30–0.45`):** **12.19%** (8,478 / 69,528)
  - **Medium (`0.45–0.60`):** **5.89%** (6,716 / 113,932)
  - **High (`0.60–0.75`):** **3.01%** (2,611 / 86,686)
  - **Very High (`0.75–1.00`):** **1.81%** (136 / 7,496)

### B. Younger Applicants & Shorter Employment Tenures Exhibit Higher Observed Difficulty Rates
Observed payment difficulty declines steadily across every older age bracket:
- **20–29 years:** **11.45%** (5,166 / 45,137) — **3.38 percentage points above** portfolio average
- **30–39 years:** **9.59%** (7,902 / 82,367)
- **40–49 years:** **7.64%** (5,852 / 76,581)
- **50–59 years:** **6.12%** (4,167 / 68,100)
- **60+ years:** **4.92%** (1,738 / 35,326)

A parallel pattern appears in employment tenure (`DAYS_EMPLOYED` excluding the `365243` sentinel):
- **< 1 Year:** **10.99%** difficulty rate
- **1–3 Years:** **11.07%** difficulty rate
- **3–5 Years:** **9.67%** difficulty rate
- **5–10 Years:** **7.37%** difficulty rate
- **10+ Years:** **5.19%** difficulty rate
- **Sentinel (`DAYS_EMPLOYED = 365243`, predominantly Pensioners, mean age 59.71):** **5.40%** difficulty rate

### C. Income, Credit Amount & Contract Type Relationships
- **Income Categories:**
  - `Lower-Mid (100K–150K)`: **8.62%** (highest observed rate; 91,591 applications)
  - `Upper-Mid (150K–225K)`: **8.37%** (84,406 applications)
  - `Low (<100K)`: **8.20%** (63,698 applications)
  - `High (225K–350K)`: **7.10%** (53,951 applications)
  - `Very High (350K+)`: **5.83%** (13,865 applications)
- **Why Raw Income Has Near-Zero Linear Correlation (`-0.0040`):** A small number of extreme income outliers (including a `117,000,000` income application with `TARGET = 1`) distort linear Pearson correlation. Median income highlights the actual center difference: **148,500** for `TARGET = 0` vs. **135,000** for `TARGET = 1`.
- **Credit Size & Contract Type:**
  - **Cash loans** (278,232 applications) show an **8.35%** difficulty rate vs. **5.48%** for **Revolving loans** (29,279 applications).
  - Average credit amount increases with income (from **387,216** in `<100K` to **1,002,618** in `350K+`), while average `ANNUITY_INCOME_RATIO` is slightly higher in the difficulty group (`0.1855` vs `0.1805`).

### D. Occupation, Education, Family Status & Housing Patterns
- **Occupation (`OCCUPATION_TYPE`):**
  - **Highest observed rates:** `Low-skill Laborers` (**17.15%**, n=2,093), `Drivers` (**11.33%**, n=18,603), `Waiters/barmen staff` (**11.28%**, n=1,348), `Security staff` (**10.74%**, n=6,721), `Laborers` (**10.58%**, n=55,186 — largest single occupation by volume), and `Cooking staff` (**10.44%**, n=5,946).
  - **Lowest observed rates:** `Accountants` (**4.83%**, n=9,813), `High skill tech staff` (**6.16%**, n=11,380), `Managers` (**6.21%**, n=21,371), and `Core staff` (**6.30%**, n=27,570).
- **Education (`NAME_EDUCATION_TYPE`):**
  - `Lower secondary`: **10.93%** (n=3,816)
  - `Secondary / secondary special`: **8.94%** (n=218,391; 71.02% of portfolio)
  - `Incomplete higher`: **8.48%** (n=10,277)
  - `Higher education`: **5.36%** (n=74,863)
  - `Academic degree`: **1.83%** (n=164)
- **Housing & Family Status:**
  - Applicants in `Rented apartment` (**12.31%**, avg age 35.90) and living `With parents` (**11.70%**, avg age 31.98) show noticeably higher difficulty rates than `House / apartment` (**7.80%**, avg age 44.68) and `Office apartment` (**6.57%**).
  - `Civil marriage` (**9.94%**) and `Single / not married` (**9.81%**) exceed `Married` (**7.56%**) and `Widow` (**5.82%**).
  - *Important overlap note:* Younger applicants are disproportionately represented in `With parents`, `Rented apartment`, and `Single / not married`, so age, housing, and external credit history are correlated rather than independent drivers.

### E. Highest-Risk Multi-Dimensional Segments (`n >= 500`)
Combining age, income, education, and housing reveals concentrated segments with ~2x the portfolio average rate:
1. **20–29 | Low (<100K) | Secondary / secondary special | With parents:** **15.52%** (185 / 1,192; avg `EXT_SOURCE_MEAN` = 0.3755)
2. **30–39 | Low (<100K) | Secondary / secondary special | With parents:** **15.29%** (115 / 752; avg `EXT_SOURCE_MEAN` = 0.4458)
3. **20–29 | Lower-Mid (100K–150K) | Secondary / secondary special | House / apartment:** **15.01%** (1,069 / 7,120 — high volume and elevated difficulty rate)
4. **20–29 | Lower-Mid (100K–150K) | Secondary / secondary special | With parents:** **14.74%** (245 / 1,662)

---

## 3. Practical Recommendations for Banking Operations

1. **Prioritize Multi-Bureau External Credit Checks:** Because `EXT_SOURCE_MEAN` below `0.30` corresponds to a **23.13%** difficulty rate (over 12x higher than the `0.75–1.00` band at `1.81%`), loan officers should ensure at least two external bureau scores are verified before approving unsecured cash loans, especially when `EXT_SOURCE_1` or `EXT_SOURCE_3` is missing.
2. **Apply Enhanced Affordability Review on High-Volume Cash Loan Segments:** Cash loans carry an `8.35%` difficulty rate vs. `5.48%` for revolving loans. Young applicants (ages `20–39`) with `< 3 years` of employment tenure and `Lower-Mid` or `Low` income represent high-volume segments where payment-to-income (`ANNUITY_INCOME_RATIO`) stress testing and smaller initial credit limits can help manage portfolio exposure.
3. **Tailor Documentation & Financial Guidance for Volatile-Income Occupations:** Roles such as `Low-skill Laborers` (17.15%), `Drivers` (11.33%), `Waiters/barmen staff` (11.28%), and `Laborers` (10.58%) show elevated payment difficulties. Offering flexible repayment schedules, reminders, or verified income-stability checks may support healthier repayment outcomes.
4. **Use Median & Outlier-Aware Metrics in Internal Reporting:** Portfolio dashboards should track **median income** alongside mean income and flag extreme values (`> 1,000,000`) so executive summaries are not skewed by rare outliers.

---

## 4. Areas for Further Banking Analysis

- **Time-Series & Macroeconomic Integration:** Join application outcomes with regional unemployment, inflation, and interest-rate trends to separate borrower characteristics from macroeconomic cycles.
- **Bureau & Previous-Application History:** Incorporate historical bureau records (`bureau.csv`), installment payment logs (`installments_payments.csv`), and previous Home Credit applications (`previous_application.csv`) to measure prior late-payment frequency and debt utilization.
- **Multivariate Statistical Modeling (Controlled Risk Factors):** Fit interpretable logistic regression or tree-based models to quantify how much of the observed difference across age, housing, and occupation remains after controlling for `EXT_SOURCE_*` and debt-to-income ratios.
