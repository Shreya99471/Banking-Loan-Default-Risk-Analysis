# MySQL Database Setup & Execution Guide

This guide explains how to load the cleaned loan dataset into **MySQL 8.0** and run the analysis queries in `sql/data_analysis_queries.sql`.

---

## Prerequisites

1. **MySQL Server 8.0+** installed and running (service `MySQL80` on Windows).
2. Python pipeline executed at least once so that `dataset/application_train_cleaned.csv` exists:
   ```powershell
   python src/data_cleaning.py
   ```

---

## Step 1: Create the Database and Table

Open a terminal (PowerShell or MySQL Workbench) and run `sql/create_tables.sql`:

```powershell
mysql -u root -p < sql/create_tables.sql
```

*(Enter your MySQL `root` password when prompted. Never store database passwords inside project files or Git repositories.)*

---

## Step 2: Import `application_train_cleaned.csv`

### Option A: Fast Load via `LOAD DATA LOCAL INFILE` (Recommended)

1. Connect to MySQL with local infile enabled:
   ```powershell
   mysql --local-infile=1 -u root -p banking_loan_risk
   ```
2. If `local_infile` is disabled on your server, enable it for the session (requires `SUPER` / `SYSTEM_VARIABLES_ADMIN`):
   ```sql
   SET GLOBAL local_infile = 1;
   ```
3. Run the import command (replace the path below with your absolute path using forward slashes `/`):
   ```sql
   LOAD DATA LOCAL INFILE 'C:/Users/shivu/Downloads/Banking & Loan Default Risk Analysis/dataset/application_train_cleaned.csv'
   INTO TABLE loan_applications
   FIELDS TERMINATED BY ','
   OPTIONALLY ENCLOSED BY '"'
   LINES TERMINATED BY '\n'
   IGNORE 1 LINES
   (
       SK_ID_CURR, TARGET, TARGET_LABEL, NAME_CONTRACT_TYPE, CODE_GENDER,
       FLAG_OWN_CAR, FLAG_OWN_REALTY, CNT_CHILDREN, CNT_FAM_MEMBERS,
       AMT_INCOME_TOTAL, AMT_CREDIT, AMT_ANNUITY, AMT_GOODS_PRICE,
       NAME_TYPE_SUITE, NAME_INCOME_TYPE, NAME_EDUCATION_TYPE,
       NAME_FAMILY_STATUS, NAME_HOUSING_TYPE, OCCUPATION_TYPE, ORGANIZATION_TYPE,
       REGION_POPULATION_RELATIVE, REGION_RATING_CLIENT, REGION_RATING_CLIENT_W_CITY,
       DAYS_BIRTH, DAYS_EMPLOYED, DAYS_REGISTRATION, DAYS_ID_PUBLISH,
       DAYS_LAST_PHONE_CHANGE, @OWN_CAR_AGE, AGE_YEARS, AGE_GROUP,
       DAYS_EMPLOYED_ANOMALY, @EMPLOYMENT_YEARS, EMPLOYMENT_GROUP,
       REGISTRATION_YEARS, ID_PUBLISH_YEARS, LAST_PHONE_CHANGE_YEARS,
       INCOME_CATEGORY, IS_INCOME_IQR_OUTLIER, IS_INCOME_EXTREME_OUTLIER,
       CREDIT_INCOME_RATIO, ANNUITY_INCOME_RATIO, @CREDIT_TO_GOODS_RATIO,
       @ESTIMATED_TERM_MONTHS, @EXT_SOURCE_1, @EXT_SOURCE_2, @EXT_SOURCE_3,
       @EXT_SOURCE_MEAN, EXT_SOURCES_AVAILABLE, @OBS_30_CNT_SOCIAL_CIRCLE,
       @DEF_30_CNT_SOCIAL_CIRCLE, @AMT_REQ_CREDIT_BUREAU_YEAR,
       BUILDING_INFO_AVAILABLE
   )
   SET
       OWN_CAR_AGE = NULLIF(@OWN_CAR_AGE, ''),
       EMPLOYMENT_YEARS = NULLIF(@EMPLOYMENT_YEARS, ''),
       CREDIT_TO_GOODS_RATIO = NULLIF(@CREDIT_TO_GOODS_RATIO, ''),
       ESTIMATED_TERM_MONTHS = NULLIF(@ESTIMATED_TERM_MONTHS, ''),
       EXT_SOURCE_1 = NULLIF(@EXT_SOURCE_1, ''),
       EXT_SOURCE_2 = NULLIF(@EXT_SOURCE_2, ''),
       EXT_SOURCE_3 = NULLIF(@EXT_SOURCE_3, ''),
       EXT_SOURCE_MEAN = NULLIF(@EXT_SOURCE_MEAN, ''),
       OBS_30_CNT_SOCIAL_CIRCLE = NULLIF(@OBS_30_CNT_SOCIAL_CIRCLE, ''),
       DEF_30_CNT_SOCIAL_CIRCLE = NULLIF(@DEF_30_CNT_SOCIAL_CIRCLE, ''),
       AMT_REQ_CREDIT_BUREAU_YEAR = NULLIF(@AMT_REQ_CREDIT_BUREAU_YEAR, '');
   ```
   *(On Windows, if line endings are `\r\n`, replace `LINES TERMINATED BY '\n'` with `LINES TERMINATED BY '\r\n'` if needed; pandas writes `\n` by default on Python 3 unless specified.)*

4. Verify row count:
   ```sql
   SELECT COUNT(*) FROM loan_applications;
   -- Expected: 307511
   ```

### Option B: MySQL Workbench Table Data Import Wizard

1. Open **MySQL Workbench** and connect to your local MySQL instance.
2. Run `sql/create_tables.sql` in a SQL tab.
3. Right-click `banking_loan_risk` -> `Tables` -> `loan_applications` -> **Table Data Import Wizard** and select `dataset/application_train_cleaned.csv`. *(Note: Command-line `LOAD DATA LOCAL INFILE` is much faster for 307,511 rows—typically 5–10 seconds.)*

---

## Step 3: Run the Analysis Queries

Execute all 10 analytical queries from `sql/data_analysis_queries.sql`:

```powershell
mysql -u root -p banking_loan_risk < sql/data_analysis_queries.sql
```

Or open `sql/data_analysis_queries.sql` in MySQL Workbench and execute individual queries (`Ctrl + Enter`) to inspect each result grid.
