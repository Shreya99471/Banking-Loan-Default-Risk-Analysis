-- ============================================================================
-- Banking & Loan Default Risk Analysis - MySQL 8.0 Analysis Queries
-- Database: banking_loan_risk | Table: loan_applications
-- ============================================================================

USE banking_loan_risk;

-- ----------------------------------------------------------------------------
-- Query 1: Total loan applications
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*) AS total_loan_applications,
    COUNT(DISTINCT SK_ID_CURR) AS unique_applicants
FROM loan_applications;


-- ----------------------------------------------------------------------------
-- Query 2: Payment difficulty distribution (counts by TARGET)
-- ----------------------------------------------------------------------------
SELECT
    TARGET,
    CASE
        WHEN TARGET = 0 THEN 'No Recorded Payment Difficulty'
        WHEN TARGET = 1 THEN 'Payment Difficulty'
        ELSE 'Other'
    END AS payment_status,
    COUNT(*) AS application_count
FROM loan_applications
GROUP BY TARGET, payment_status
ORDER BY TARGET;


-- ----------------------------------------------------------------------------
-- Query 3: Payment difficulty percentage (with window function share)
-- ----------------------------------------------------------------------------
SELECT
    TARGET,
    TARGET_LABEL,
    COUNT(*) AS application_count,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS portfolio_share_pct
FROM loan_applications
GROUP BY TARGET, TARGET_LABEL
ORDER BY TARGET;


-- ----------------------------------------------------------------------------
-- Query 4: Average income by education type (with median-proxy & rank)
-- ----------------------------------------------------------------------------
SELECT
    NAME_EDUCATION_TYPE AS education_type,
    COUNT(*) AS total_applications,
    ROUND(AVG(AMT_INCOME_TOTAL), 2) AS avg_annual_income,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount,
    SUM(TARGET) AS payment_difficulty_count,
    ROUND(AVG(TARGET) * 100.0, 2) AS payment_difficulty_pct,
    RANK() OVER (ORDER BY AVG(AMT_INCOME_TOTAL) DESC) AS income_rank
FROM loan_applications
GROUP BY NAME_EDUCATION_TYPE
ORDER BY avg_annual_income DESC;


-- ----------------------------------------------------------------------------
-- Query 5: Average credit amount by occupation
-- ----------------------------------------------------------------------------
SELECT
    OCCUPATION_TYPE AS occupation,
    COUNT(*) AS total_applications,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount,
    ROUND(AVG(AMT_INCOME_TOTAL), 2) AS avg_income,
    ROUND(AVG(CREDIT_INCOME_RATIO), 2) AS avg_credit_to_income_ratio,
    ROUND(AVG(TARGET) * 100.0, 2) AS payment_difficulty_pct
FROM loan_applications
GROUP BY OCCUPATION_TYPE
ORDER BY avg_credit_amount DESC;


-- ----------------------------------------------------------------------------
-- Query 6: Payment difficulties by age group
-- ----------------------------------------------------------------------------
SELECT
    AGE_GROUP AS age_group,
    COUNT(*) AS total_applications,
    SUM(CASE WHEN TARGET = 1 THEN 1 ELSE 0 END) AS payment_difficulty_count,
    SUM(CASE WHEN TARGET = 0 THEN 1 ELSE 0 END) AS no_difficulty_count,
    ROUND(AVG(TARGET) * 100.0, 2) AS payment_difficulty_pct,
    ROUND(AVG(EXT_SOURCE_MEAN), 4) AS avg_ext_score
FROM loan_applications
GROUP BY AGE_GROUP
ORDER BY
    CASE AGE_GROUP
        WHEN '20-29' THEN 1
        WHEN '30-39' THEN 2
        WHEN '40-49' THEN 3
        WHEN '50-59' THEN 4
        WHEN '60+'   THEN 5
        ELSE 6
    END;


-- ----------------------------------------------------------------------------
-- Query 7: Payment difficulties by income category (vs portfolio average)
-- ----------------------------------------------------------------------------
SELECT
    INCOME_CATEGORY AS income_category,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_count,
    ROUND(AVG(TARGET) * 100.0, 2) AS payment_difficulty_pct,
    ROUND(
        AVG(TARGET) * 100.0 - (SELECT AVG(TARGET) * 100.0 FROM loan_applications),
        2
    ) AS diff_from_portfolio_avg_pct,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount
FROM loan_applications
GROUP BY INCOME_CATEGORY
ORDER BY
    CASE INCOME_CATEGORY
        WHEN 'Low (<100K)'           THEN 1
        WHEN 'Lower-Mid (100K-150K)' THEN 2
        WHEN 'Upper-Mid (150K-225K)' THEN 3
        WHEN 'High (225K-350K)'      THEN 4
        WHEN 'Very High (350K+)'     THEN 5
        ELSE 6
    END;


-- ----------------------------------------------------------------------------
-- Query 8: Highest-risk customer segments based on observed payment difficulties
-- (Multi-dimensional segment with >= 500 applications for statistical stability)
-- ----------------------------------------------------------------------------
WITH segment_stats AS (
    SELECT
        AGE_GROUP,
        INCOME_CATEGORY,
        NAME_EDUCATION_TYPE,
        NAME_HOUSING_TYPE,
        COUNT(*) AS total_applications,
        SUM(TARGET) AS payment_difficulty_count,
        ROUND(AVG(TARGET) * 100.0, 2) AS payment_difficulty_pct,
        ROUND(AVG(AMT_INCOME_TOTAL), 2) AS avg_income,
        ROUND(AVG(AMT_CREDIT), 2) AS avg_credit,
        ROUND(AVG(EXT_SOURCE_MEAN), 4) AS avg_ext_score
    FROM loan_applications
    GROUP BY
        AGE_GROUP,
        INCOME_CATEGORY,
        NAME_EDUCATION_TYPE,
        NAME_HOUSING_TYPE
    HAVING COUNT(*) >= 500
)
SELECT
    AGE_GROUP,
    INCOME_CATEGORY,
    NAME_EDUCATION_TYPE,
    NAME_HOUSING_TYPE,
    total_applications,
    payment_difficulty_count,
    payment_difficulty_pct,
    avg_income,
    avg_credit,
    avg_ext_score,
    DENSE_RANK() OVER (ORDER BY payment_difficulty_pct DESC) AS observed_risk_rank
FROM segment_stats
ORDER BY payment_difficulty_pct DESC, total_applications DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- Query 9: Top occupations by loan application count (excluding 'Not Specified')
-- ----------------------------------------------------------------------------
SELECT
    OCCUPATION_TYPE AS occupation,
    COUNT(*) AS application_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loan_applications), 2) AS share_of_total_pct,
    SUM(TARGET) AS payment_difficulty_count,
    ROUND(AVG(TARGET) * 100.0, 2) AS payment_difficulty_pct,
    RANK() OVER (ORDER BY COUNT(*) DESC) AS volume_rank
FROM loan_applications
WHERE OCCUPATION_TYPE <> 'Not Specified'
GROUP BY OCCUPATION_TYPE
ORDER BY application_count DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 10: Comparison of credit amount and annuity across customer groups
-- (By Contract Type and Income Type, comparing TARGET = 0 vs TARGET = 1)
-- ----------------------------------------------------------------------------
SELECT
    NAME_CONTRACT_TYPE AS contract_type,
    NAME_INCOME_TYPE AS income_type,
    TARGET_LABEL AS payment_status,
    COUNT(*) AS applications,
    ROUND(AVG(AMT_INCOME_TOTAL), 2) AS avg_income,
    ROUND(AVG(AMT_CREDIT), 2) AS avg_credit_amount,
    ROUND(AVG(AMT_ANNUITY), 2) AS avg_annuity_amount,
    ROUND(AVG(CREDIT_INCOME_RATIO), 2) AS avg_credit_income_ratio,
    ROUND(AVG(ANNUITY_INCOME_RATIO), 4) AS avg_annuity_income_ratio
FROM loan_applications
GROUP BY NAME_CONTRACT_TYPE, NAME_INCOME_TYPE, TARGET_LABEL
HAVING COUNT(*) >= 100
ORDER BY NAME_CONTRACT_TYPE, NAME_INCOME_TYPE, TARGET_LABEL;
