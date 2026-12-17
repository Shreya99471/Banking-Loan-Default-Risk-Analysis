# Banking & Loan Default Risk Analysis

An end-to-end data analytics project analyzing **307,511 banking loan applications** (`application_train.csv`) to understand borrower demographics, income and credit distributions, external credit scores, and observed patterns associated with loan payment difficulties.

---

## 1. Business Problem

Retail banks and consumer lenders must balance loan portfolio growth with repayment stability. Understanding which applicant segments, loan structures, and credit-history profiles exhibit higher historical payment difficulty rates helps credit-risk analysts and business stakeholders refine underwriting reviews, affordability checks, and portfolio monitoring.

---

## 2. Project Objectives

1. **Audit & Clean Data:** Inspect data types, missing values, duplicate records, extreme monetary outliers, and domain anomalies (such as `DAYS_EMPLOYED = 365243`) without modifying the raw dataset.
2. **Perform Exploratory Data Analysis (EDA):** Analyze target distribution, age, income, credit amount, annuity, employment tenure, occupation, education, family status, housing, and external credit scores (`EXT_SOURCE_1/2/3`).
3. **Create Publication-Ready Visuals:** Produce 12 formatted Matplotlib & Seaborn visualizations in `visualizations/` and an executed interactive Jupyter Notebook (`notebooks/Banking_Loan_EDA.ipynb`).
4. **Analyze via SQL (MySQL 8.0):** Design a normalized table schema and 10 practical analytical SQL queries covering KPIs, aggregations, `CASE WHEN` logic, CTEs, subqueries, and window functions.
5. **Prepare Power BI Dashboard Exports:** Generate clean star-schema-ready CSV datasets and a step-by-step Power BI dashboard guide (`powerbi/dashboard_guide.md`).
6. **Deliver Business Insights:** Document observed portfolio correlations and practical recommendations while clearly distinguishing correlation from causation.

---

## 3. Dataset Description

- **Primary File:** `dataset/application_train.csv` (158.4 MB, **307,511 rows × 122 columns**, 0 duplicates)
- **Target Variable (`TARGET`):**
  - `0` = No recorded payment difficulty (**282,686** applications | **91.93%**)
  - `1` = Payment difficulty recorded (**24,825** applications | **8.07%**)
- **Core Feature Groups:** Applicant demographics (`CODE_GENDER`, `DAYS_BIRTH`, `NAME_FAMILY_STATUS`, `NAME_EDUCATION_TYPE`), employment & income (`AMT_INCOME_TOTAL`, `NAME_INCOME_TYPE`, `OCCUPATION_TYPE`, `DAYS_EMPLOYED`), loan terms (`NAME_CONTRACT_TYPE`, `AMT_CREDIT`, `AMT_ANNUITY`, `AMT_GOODS_PRICE`), housing/assets (`NAME_HOUSING_TYPE`, `FLAG_OWN_CAR`, `FLAG_OWN_REALTY`), and normalized external credit bureau scores (`EXT_SOURCE_1`, `EXT_SOURCE_2`, `EXT_SOURCE_3`).

> **Note on Large CSVs & Git:** Raw and cleaned CSV files inside `dataset/` are excluded by `.gitignore`. See `dataset/README.md` for instructions on obtaining `application_train.csv`.

---

## 4. Technologies Used

- **Python 3.12** (`pandas`, `numpy`, `scipy`)
- **Interactive Web Dashboard:** **Flask**, HTML5, CSS3, JavaScript, **Chart.js**
- **Static Visualization:** `matplotlib`, `seaborn`
- **Interactive Analysis:** `jupyter` / `nbformat` / `nbconvert`
- **Relational Database & SQL:** **MySQL 8.0**
- **BI Reporting:** **Power BI Desktop** (model-ready CSV exports + DAX/visual guide)

---

## 5. Project Folder Structure

```text
Banking & Loan Default Risk Analysis/
│
├── dataset/
│   ├── README.md
│   ├── application_train.csv            # Raw dataset (ignored in Git)
│   └── application_train_cleaned.csv    # Cleaned 53-column dataset (ignored in Git)
│
├── notebooks/
│   └── Banking_Loan_EDA.ipynb           # Executed end-to-end EDA notebook
│
├── src/
│   ├── __init__.py
│   ├── config.py                        # Shared paths & ordered category constants
│   ├── data_cleaning.py                 # Quality audit, cleaning & feature engineering
│   ├── exploratory_analysis.py          # Reusable EDA aggregation functions
│   ├── dashboard_service.py             # Pandas aggregation engine for Flask dashboard
│   ├── visualizations.py                # Generates 12 PNG charts in visualizations/
│   ├── export_powerbi.py                # Generates 10 Power BI CSVs
│   └── run_all.py                       # Runs the full Python pipeline end-to-end
│
├── templates/
│   └── index.html                       # Interactive Flask dashboard UI
│
├── static/
│   ├── css/dashboard.css                # Navy/teal/gold banking analytics styling
│   └── js/dashboard.js                  # Chart.js rendering & dynamic filter updates
│
├── app.py                               # Flask web server entry point
│
├── sql/
│   ├── create_tables.sql                # MySQL 8.0 database & table DDL
│   ├── data_analysis_queries.sql        # 10 analytical queries (CTEs, window functions, CASE)
│   └── database_setup_guide.md          # Import & execution instructions
│
├── visualizations/                      # 12 saved high-DPI EDA charts (.png)
│
├── powerbi/
│   ├── dashboard_data/                  # Clean Power BI fact, dimension & aggregate CSVs
│   └── dashboard_guide.md               # Relationships, DAX measures, KPIs & layout guide
│
├── reports/
│   ├── business_insights.md             # Findings & practical recommendations
│   └── data_quality_report.md           # Missingness, anomalies & outlier audit
│
├── README.md
├── requirements.txt
└── .gitignore
```

---

## 6. Installation Instructions

1. Clone or open the project folder:
   ```powershell
   cd "Banking & Loan Default Risk Analysis"
   ```
2. *(Recommended)* Create and activate a Python virtual environment:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install required Python packages:
   ```powershell
   pip install -r requirements.txt
   ```
4. Ensure `application_train.csv` is placed inside `dataset/application_train.csv`.

---

## 7. How to Run the Python Analysis

Run the complete end-to-end pipeline (cleaning -> EDA -> 12 charts -> 10 Power BI CSVs):

```powershell
python src/run_all.py
```

Or run individual modules step-by-step:

```powershell
python src/data_cleaning.py
python src/exploratory_analysis.py
python src/visualizations.py
python src/export_powerbi.py
```

To re-execute the Jupyter Notebook:

```powershell
python -m nbconvert --to notebook --execute --inplace notebooks/Banking_Loan_EDA.ipynb
```

---

## 7B. How to Run the Interactive Flask Dashboard

Make sure `dataset/application_train_cleaned.csv` exists (if not, run `python src/data_cleaning.py` first), then launch the Flask web server from the project root:

```powershell
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

Features included in the interactive dashboard:
- **3 Live KPI Cards:** Total Applications, Payment Difficulty Cases (`TARGET = 1`), and Payment Difficulty Rate (`AVG(TARGET) × 100`).
- **9 Interactive Chart.js Visualizations:** TARGET distribution donut, Contract Type, Age Group, Education Level, Occupation (horizontal bar), Employment Experience, Housing Type, `EXT_SOURCE_MEAN` category, and Average Loan Amount comparison (`TARGET = 0` vs `TARGET = 1`).
- **5 Dynamic Filters:** Loan Type, Gender, Education, Age Group, and Occupation (plus Reset All).
- **Automated Business Insights:** Updates dynamically with active filter selections while preserving non-causal correlation wording.

---

## 8. How to Execute the MySQL Queries

1. Run `python src/data_cleaning.py` so `dataset/application_train_cleaned.csv` exists.
2. Follow `sql/database_setup_guide.md` to create the `banking_loan_risk` database and load the cleaned CSV using `sql/create_tables.sql` and `LOAD DATA LOCAL INFILE`.
3. Execute the 10 business queries:
   ```powershell
   mysql -u root -p banking_loan_risk < sql/data_analysis_queries.sql
   ```

---

## 9. How to Use the Power BI Dashboard Exports

1. Open **Power BI Desktop**.
2. Import the CSV files from `powerbi/dashboard_data/` (starting with `fact_loan_applications.csv`, `dim_age_group.csv`, and `dim_income_category.csv`).
3. Follow `powerbi/dashboard_guide.md` to wire relationships, configure sort-by-column ordering, add the provided DAX measures, and build the 2-page Executive & Customer Segment dashboard.

---

## 10. Key Findings (Observed Portfolio Associations)

- **Overall Payment Difficulty Rate:** **8.07%** (24,825 of 307,511 applications).
- **External Credit Scores (`EXT_SOURCE_*`):** Strongest numeric correlate with payment status (`EXT_SOURCE_MEAN` correlation = **-0.2221**). Observed difficulty drops from **23.13%** in the Very Low band (`0–0.30`) to **1.81%** in the Very High band (`0.75–1.00`).
- **Age & Employment Tenure:** Younger borrowers (`20–29`: **11.45%**) and shorter employment tenures (`1–3 Years`: **11.07%**, `< 1 Year`: **10.99%**) show substantially higher difficulty rates than borrowers aged `60+` (**4.92%**) or with `10+ Years` tenure (**5.19%**).
- **Occupation & Education:** Higher observed difficulty rates appear among `Low-skill Laborers` (**17.15%**), `Drivers` (**11.33%**), `Waiters/barmen staff` (**11.28%**), `Security staff` (**10.74%**), and `Laborers` (**10.58%**), as well as `Lower secondary` education (**10.93%**), compared to `Accountants` (**4.83%**) and `Higher education` (**5.36%**).
- **Housing & Contract Type:** `Rented apartment` (**12.31%**) and `With parents` (**11.70%**) show higher difficulty rates than `House / apartment` (**7.80%**); `Cash loans` (**8.35%**) exceed `Revolving loans` (**5.48%**).

*(See `reports/business_insights.md` and `reports/data_quality_report.md` for full quantitative details and methodology notes.)*

---

## 11. Future Improvements

- Integrate relational tables from the full Home Credit schema (`bureau.csv`, `previous_application.csv`, `installments_payments.csv`) for multi-table SQL joins and repayment-history features.
- Build controlled multivariate models (e.g., logistic regression with confidence intervals) to isolate independent risk factors from correlated demographics.
- Add automated `pytest` unit tests for cleaning and ratio calculations.
