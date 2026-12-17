"""Data inspection, cleaning, and feature engineering for application_train.csv."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.config import (
    AGE_GROUP_ORDER,
    CLEANED_DATA_PATH,
    CORE_CLEANED_COLUMNS,
    DAYS_EMPLOYED_SENTINEL,
    DAYS_PER_YEAR,
    EMPLOYMENT_GROUP_ORDER,
    INCOME_CATEGORY_ORDER,
    RAW_DATA_PATH,
)


def load_raw_data(filepath: Path | str = RAW_DATA_PATH) -> pd.DataFrame:
    """Load the raw application_train.csv dataset without modifying the source file."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(
            f"Raw dataset not found at {path}. "
            "Please place application_train.csv in the dataset/ directory."
        )
    return pd.read_csv(path, low_memory=False)


def inspect_data_quality(df: pd.DataFrame) -> dict[str, Any]:
    """Run comprehensive data quality checks and return structured audit tables."""
    n_rows, n_cols = df.shape
    duplicate_rows = int(df.duplicated().sum())
    duplicate_ids = int(df["SK_ID_CURR"].duplicated().sum())

    missing_counts = df.isna().sum()
    missing_table = (
        pd.DataFrame(
            {
                "column": missing_counts.index,
                "dtype": df.dtypes.astype(str).values,
                "missing_count": missing_counts.values,
                "missing_pct": (missing_counts.values / n_rows * 100).round(2),
                "n_unique": [df[col].nunique(dropna=True) for col in df.columns],
            }
        )
        .sort_values(by=["missing_count", "column"], ascending=[False, True])
        .reset_index(drop=True)
    )

    dtype_summary = df.dtypes.astype(str).value_counts().to_dict()

    # Known domain anomalies verified in application_train.csv
    anomalies = {
        "days_employed_sentinel_365243": int((df["DAYS_EMPLOYED"] == DAYS_EMPLOYED_SENTINEL).sum()),
        "code_gender_xna": int((df["CODE_GENDER"] == "XNA").sum()),
        "family_status_unknown": int((df["NAME_FAMILY_STATUS"] == "Unknown").sum()),
        "organization_type_xna": int((df["ORGANIZATION_TYPE"] == "XNA").sum()),
        "amt_income_over_1m": int((df["AMT_INCOME_TOTAL"] > 1_000_000).sum()),
        "amt_income_max": float(df["AMT_INCOME_TOTAL"].max()),
        "social_circle_obs30_over_30": int((df["OBS_30_CNT_SOCIAL_CIRCLE"] > 30).sum()),
        "cnt_children_over_10": int((df["CNT_CHILDREN"] > 10).sum()),
    }

    # IQR outlier summary on key monetary & demographic columns
    outlier_rows = []
    for col in ["AMT_INCOME_TOTAL", "AMT_CREDIT", "AMT_ANNUITY", "AMT_GOODS_PRICE"]:
        series = df[col].dropna()
        q1 = float(series.quantile(0.25))
        median = float(series.median())
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        upper_fence = q3 + 1.5 * iqr
        lower_fence = q1 - 1.5 * iqr
        outlier_count = int(((series < lower_fence) | (series > upper_fence)).sum())
        outlier_rows.append(
            {
                "column": col,
                "q1": round(q1, 2),
                "median": round(median, 2),
                "q3": round(q3, 2),
                "iqr": round(iqr, 2),
                "upper_iqr_fence": round(upper_fence, 2),
                "outlier_count": outlier_count,
                "outlier_pct": round(outlier_count / len(series) * 100, 2),
                "max_value": round(float(series.max()), 2),
            }
        )
    outlier_summary = pd.DataFrame(outlier_rows)

    return {
        "n_rows": n_rows,
        "n_cols": n_cols,
        "duplicate_rows": duplicate_rows,
        "duplicate_ids": duplicate_ids,
        "dtype_summary": dtype_summary,
        "cols_with_missing": int((missing_counts > 0).sum()),
        "cols_over_45pct_missing": int(((missing_counts / n_rows * 100) > 45).sum()),
        "missing_table": missing_table,
        "anomalies": anomalies,
        "outlier_summary": outlier_summary,
    }


def _categorize_employment_years(years: pd.Series, anomaly_flag: pd.Series) -> pd.Series:
    """Bucket employment tenure into interpretable groups while preserving sentinel records."""
    conditions = [
        anomaly_flag == 1,
        years < 1,
        (years >= 1) & (years < 3),
        (years >= 3) & (years < 5),
        (years >= 5) & (years < 10),
        years >= 10,
    ]
    choices = EMPLOYMENT_GROUP_ORDER
    return pd.Series(np.select(conditions, choices, default="Unknown"), index=years.index)


def clean_and_engineer_features(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean anomalies, impute small operational missing values, and engineer
    human-readable features for EDA, SQL loading, and Power BI reporting.
    """
    df = raw_df.copy()

    # 1. Target human-readable label
    df["TARGET_LABEL"] = np.where(
        df["TARGET"] == 1, "Payment Difficulty", "No Payment Difficulty"
    )

    # 2. Convert negative day offsets to positive years
    df["AGE_YEARS"] = (-df["DAYS_BIRTH"] / DAYS_PER_YEAR).round(2)
    df["REGISTRATION_YEARS"] = (-df["DAYS_REGISTRATION"] / DAYS_PER_YEAR).round(2)
    df["ID_PUBLISH_YEARS"] = (-df["DAYS_ID_PUBLISH"] / DAYS_PER_YEAR).round(2)

    # 1 row missing DAYS_LAST_PHONE_CHANGE: impute with median before converting
    phone_median = df["DAYS_LAST_PHONE_CHANGE"].median()
    df["DAYS_LAST_PHONE_CHANGE"] = df["DAYS_LAST_PHONE_CHANGE"].fillna(phone_median)
    df["LAST_PHONE_CHANGE_YEARS"] = (-df["DAYS_LAST_PHONE_CHANGE"] / DAYS_PER_YEAR).round(2)

    # 3. Handle DAYS_EMPLOYED sentinel value (365243) cleanly
    df["DAYS_EMPLOYED_ANOMALY"] = (df["DAYS_EMPLOYED"] == DAYS_EMPLOYED_SENTINEL).astype(int)
    valid_days_employed = df["DAYS_EMPLOYED"].replace(DAYS_EMPLOYED_SENTINEL, np.nan)
    df["EMPLOYMENT_YEARS"] = (-valid_days_employed / DAYS_PER_YEAR).round(2)
    df["EMPLOYMENT_GROUP"] = _categorize_employment_years(
        df["EMPLOYMENT_YEARS"], df["DAYS_EMPLOYED_ANOMALY"]
    )

    # 4. Standardize categorical missing values and rare anomalous labels
    df["OCCUPATION_TYPE"] = df["OCCUPATION_TYPE"].fillna("Not Specified")
    df["NAME_TYPE_SUITE"] = df["NAME_TYPE_SUITE"].fillna("Not Specified")
    df["CODE_GENDER"] = df["CODE_GENDER"].replace("XNA", "Not Specified")
    df["NAME_FAMILY_STATUS"] = df["NAME_FAMILY_STATUS"].replace("Unknown", "Not Specified")

    # 5. Impute minor numeric missingness (preserve core distributions)
    # AMT_ANNUITY has 12 missing rows; impute using median annuity-to-credit ratio * AMT_CREDIT
    median_annuity_rate = (df["AMT_ANNUITY"] / df["AMT_CREDIT"]).median()
    annuity_missing = df["AMT_ANNUITY"].isna()
    df.loc[annuity_missing, "AMT_ANNUITY"] = (
        df.loc[annuity_missing, "AMT_CREDIT"] * median_annuity_rate
    ).round(2)

    # AMT_GOODS_PRICE has 278 missing rows; impute with AMT_CREDIT where missing
    df["AMT_GOODS_PRICE"] = df["AMT_GOODS_PRICE"].fillna(df["AMT_CREDIT"])

    # CNT_FAM_MEMBERS has 2 missing rows; impute with median (2.0)
    df["CNT_FAM_MEMBERS"] = df["CNT_FAM_MEMBERS"].fillna(df["CNT_FAM_MEMBERS"].median())

    # 6. Demographic & income bands
    df["AGE_GROUP"] = pd.cut(
        df["AGE_YEARS"],
        bins=[18, 30, 40, 50, 60, 100],
        labels=AGE_GROUP_ORDER,
        right=False,
    ).astype(str)

    df["INCOME_CATEGORY"] = pd.cut(
        df["AMT_INCOME_TOTAL"],
        bins=[0, 100_000, 150_000, 225_000, 350_000, float("inf")],
        labels=INCOME_CATEGORY_ORDER,
        right=False,
    ).astype(str)

    # 7. Outlier flags for AMT_INCOME_TOTAL (retain records, flag for transparent analysis)
    inc_q1 = df["AMT_INCOME_TOTAL"].quantile(0.25)
    inc_q3 = df["AMT_INCOME_TOTAL"].quantile(0.75)
    inc_upper_fence = inc_q3 + 1.5 * (inc_q3 - inc_q1)
    df["IS_INCOME_IQR_OUTLIER"] = (df["AMT_INCOME_TOTAL"] > inc_upper_fence).astype(int)
    df["IS_INCOME_EXTREME_OUTLIER"] = (df["AMT_INCOME_TOTAL"] > 1_000_000).astype(int)

    # 8. Loan affordability & external score composites
    df["CREDIT_INCOME_RATIO"] = (df["AMT_CREDIT"] / df["AMT_INCOME_TOTAL"]).round(4)
    df["ANNUITY_INCOME_RATIO"] = (df["AMT_ANNUITY"] / df["AMT_INCOME_TOTAL"]).round(4)
    df["CREDIT_TO_GOODS_RATIO"] = (
        df["AMT_CREDIT"] / df["AMT_GOODS_PRICE"].replace(0, np.nan)
    ).round(4)
    df["ESTIMATED_TERM_MONTHS"] = (
        df["AMT_CREDIT"] / df["AMT_ANNUITY"].replace(0, np.nan)
    ).round(2)

    ext_cols = ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]
    df["EXT_SOURCE_MEAN"] = df[ext_cols].mean(axis=1).round(4)
    df["EXT_SOURCES_AVAILABLE"] = df[ext_cols].notna().sum(axis=1)

    # Flag whether normalized building/housing metadata is present (APARTMENTS_AVG proxy)
    df["BUILDING_INFO_AVAILABLE"] = df["APARTMENTS_AVG"].notna().astype(int)

    return df[CORE_CLEANED_COLUMNS].copy()


def run_cleaning_pipeline(
    raw_path: Path | str = RAW_DATA_PATH,
    cleaned_path: Path | str = CLEANED_DATA_PATH,
    save_csv: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load raw data, audit quality, clean/engineer features, and optionally save cleaned CSV."""
    raw_df = load_raw_data(raw_path)
    quality_audit = inspect_data_quality(raw_df)
    cleaned_df = clean_and_engineer_features(raw_df)

    if save_csv:
        out_path = Path(cleaned_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        cleaned_df.to_csv(out_path, index=False)

    return cleaned_df, quality_audit


if __name__ == "__main__":
    cleaned, audit = run_cleaning_pipeline()
    print(f"Raw shape: {audit['n_rows']:,} rows x {audit['n_cols']} columns")
    print(f"Cleaned core shape: {cleaned.shape[0]:,} rows x {cleaned.shape[1]} columns")
    print(f"Duplicate rows: {audit['duplicate_rows']}, Duplicate IDs: {audit['duplicate_ids']}")
    print(f"Saved cleaned dataset to: {CLEANED_DATA_PATH}")
