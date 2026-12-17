"""Central paths and domain constants for Banking & Loan Default Risk Analysis."""

from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data paths
DATASET_DIR = PROJECT_ROOT / "dataset"
RAW_DATA_PATH = DATASET_DIR / "application_train.csv"
CLEANED_DATA_PATH = DATASET_DIR / "application_train_cleaned.csv"

# Output paths
VISUALIZATIONS_DIR = PROJECT_ROOT / "visualizations"
POWERBI_DATA_DIR = PROJECT_ROOT / "powerbi" / "dashboard_data"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Domain constants observed in application_train.csv
DAYS_EMPLOYED_SENTINEL = 365243
DAYS_PER_YEAR = 365.25

# Ordered category labels for consistent charts, SQL alignment, and Power BI sorting
AGE_GROUP_ORDER = ["20-29", "30-39", "40-49", "50-59", "60+"]
INCOME_CATEGORY_ORDER = [
    "Low (<100K)",
    "Lower-Mid (100K-150K)",
    "Upper-Mid (150K-225K)",
    "High (225K-350K)",
    "Very High (350K+)",
]
EMPLOYMENT_GROUP_ORDER = [
    "Not Employed / Pensioner (Sentinel)",
    "< 1 Year",
    "1-3 Years",
    "3-5 Years",
    "5-10 Years",
    "10+ Years",
]

# Core columns retained in the cleaned dataset for EDA, MySQL, and Power BI
CORE_CLEANED_COLUMNS = [
    "SK_ID_CURR",
    "TARGET",
    "TARGET_LABEL",
    "NAME_CONTRACT_TYPE",
    "CODE_GENDER",
    "FLAG_OWN_CAR",
    "FLAG_OWN_REALTY",
    "CNT_CHILDREN",
    "CNT_FAM_MEMBERS",
    "AMT_INCOME_TOTAL",
    "AMT_CREDIT",
    "AMT_ANNUITY",
    "AMT_GOODS_PRICE",
    "NAME_TYPE_SUITE",
    "NAME_INCOME_TYPE",
    "NAME_EDUCATION_TYPE",
    "NAME_FAMILY_STATUS",
    "NAME_HOUSING_TYPE",
    "OCCUPATION_TYPE",
    "ORGANIZATION_TYPE",
    "REGION_POPULATION_RELATIVE",
    "REGION_RATING_CLIENT",
    "REGION_RATING_CLIENT_W_CITY",
    "DAYS_BIRTH",
    "DAYS_EMPLOYED",
    "DAYS_REGISTRATION",
    "DAYS_ID_PUBLISH",
    "DAYS_LAST_PHONE_CHANGE",
    "OWN_CAR_AGE",
    "AGE_YEARS",
    "AGE_GROUP",
    "DAYS_EMPLOYED_ANOMALY",
    "EMPLOYMENT_YEARS",
    "EMPLOYMENT_GROUP",
    "REGISTRATION_YEARS",
    "ID_PUBLISH_YEARS",
    "LAST_PHONE_CHANGE_YEARS",
    "INCOME_CATEGORY",
    "IS_INCOME_IQR_OUTLIER",
    "IS_INCOME_EXTREME_OUTLIER",
    "CREDIT_INCOME_RATIO",
    "ANNUITY_INCOME_RATIO",
    "CREDIT_TO_GOODS_RATIO",
    "ESTIMATED_TERM_MONTHS",
    "EXT_SOURCE_1",
    "EXT_SOURCE_2",
    "EXT_SOURCE_3",
    "EXT_SOURCE_MEAN",
    "EXT_SOURCES_AVAILABLE",
    "OBS_30_CNT_SOCIAL_CIRCLE",
    "DEF_30_CNT_SOCIAL_CIRCLE",
    "AMT_REQ_CREDIT_BUREAU_YEAR",
    "BUILDING_INFO_AVAILABLE",
]
