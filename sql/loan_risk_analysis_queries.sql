SELECT
    TARGET,
    COUNT(*) AS total_applications,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM loan_applications),
        2
    ) AS percentage
FROM loan_applications
GROUP BY TARGET;
SELECT
    NAME_CONTRACT_TYPE,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY NAME_CONTRACT_TYPE
ORDER BY difficulty_rate DESC;

SELECT
    NAME_EDUCATION_TYPE,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY NAME_EDUCATION_TYPE
ORDER BY difficulty_rate DESC;

SELECT
    AGE_GROUP,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY AGE_GROUP
ORDER BY difficulty_rate DESC;

SELECT
    INCOME_CATEGORY,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY INCOME_CATEGORY
ORDER BY difficulty_rate DESC;

SELECT
    OCCUPATION_TYPE,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY OCCUPATION_TYPE
ORDER BY difficulty_rate DESC;

SELECT
    NAME_HOUSING_TYPE,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY NAME_HOUSING_TYPE
ORDER BY difficulty_rate DESC;

SELECT
    EMPLOYMENT_GROUP,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY EMPLOYMENT_GROUP
ORDER BY difficulty_rate DESC;

SELECT
    NAME_FAMILY_STATUS,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
GROUP BY NAME_FAMILY_STATUS
ORDER BY difficulty_rate DESC;

SELECT
    CASE
        WHEN EXT_SOURCE_MEAN < 0.2 THEN 'Very Low'
        WHEN EXT_SOURCE_MEAN < 0.4 THEN 'Low'
        WHEN EXT_SOURCE_MEAN < 0.6 THEN 'Medium'
        WHEN EXT_SOURCE_MEAN < 0.8 THEN 'High'
        ELSE 'Very High'
    END AS credit_score_group,
    COUNT(*) AS total_applications,
    SUM(TARGET) AS payment_difficulty_cases,
    ROUND(AVG(TARGET) * 100, 2) AS difficulty_rate
FROM loan_applications
WHERE EXT_SOURCE_MEAN IS NOT NULL
GROUP BY credit_score_group
ORDER BY difficulty_rate DESC;

SELECT
    TARGET,
    COUNT(*) AS total_applications,
    ROUND(AVG(AMT_CREDIT), 2) AS average_loan_amount,
    ROUND(AVG(AMT_ANNUITY), 2) AS average_annual_payment
FROM loan_applications
GROUP BY TARGET
ORDER BY TARGET;

SELECT
    COUNT(*) AS total_records,
    SUM(AMT_INCOME_TOTAL IS NULL) AS missing_income,
    SUM(AMT_CREDIT IS NULL) AS missing_credit,
    SUM(AMT_ANNUITY IS NULL) AS missing_annuity,
    SUM(EXT_SOURCE_MEAN IS NULL) AS missing_external_score,
    SUM(OCCUPATION_TYPE IS NULL) AS missing_occupation
FROM loan_applications;