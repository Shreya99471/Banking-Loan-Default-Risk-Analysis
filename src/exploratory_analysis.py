"""Exploratory Data Analysis (EDA) module for Banking & Loan Default Risk Analysis."""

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
    EMPLOYMENT_GROUP_ORDER,
    INCOME_CATEGORY_ORDER,
)
from src.data_cleaning import run_cleaning_pipeline


def load_cleaned_data() -> pd.DataFrame:
    """Load the cleaned dataset, running the cleaning pipeline if not yet generated."""
    if CLEANED_DATA_PATH.exists():
        return pd.read_csv(CLEANED_DATA_PATH, low_memory=False)
    cleaned_df, _ = run_cleaning_pipeline(save_csv=True)
    return cleaned_df


def summarize_by_group(
    df: pd.DataFrame,
    group_col: str,
    order: list[str] | None = None,
    min_count: int = 1,
) -> pd.DataFrame:
    """
    Compute standardized portfolio volume, payment difficulty counts/rates,
    and monetary averages for any categorical or binned grouping column.
    """
    grouped = (
        df.groupby(group_col, dropna=False)
        .agg(
            applications=("SK_ID_CURR", "count"),
            difficulty_count=("TARGET", "sum"),
            difficulty_rate_pct=("TARGET", lambda s: round(float(s.mean()) * 100, 2)),
            avg_income=("AMT_INCOME_TOTAL", lambda s: round(float(s.mean()), 2)),
            median_income=("AMT_INCOME_TOTAL", lambda s: round(float(s.median()), 2)),
            avg_credit=("AMT_CREDIT", lambda s: round(float(s.mean()), 2)),
            avg_annuity=("AMT_ANNUITY", lambda s: round(float(s.mean()), 2)),
            avg_age=("AGE_YEARS", lambda s: round(float(s.mean()), 2)),
            avg_ext_score=("EXT_SOURCE_MEAN", lambda s: round(float(s.mean()), 4)),
        )
        .reset_index()
    )
    grouped["share_of_applications_pct"] = (
        grouped["applications"] / len(df) * 100
    ).round(2)
    grouped = grouped[grouped["applications"] >= min_count].copy()

    if order is not None:
        cat_type = pd.CategoricalDtype(categories=order, ordered=True)
        grouped["_sort_key"] = grouped[group_col].astype(cat_type)
        grouped = grouped.sort_values("_sort_key").drop(columns="_sort_key")
    else:
        grouped = grouped.sort_values("difficulty_rate_pct", ascending=False)

    return grouped.reset_index(drop=True)


def compute_portfolio_kpis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute top-level banking loan portfolio KPIs."""
    total_apps = int(len(df))
    difficulty_apps = int(df["TARGET"].sum())
    no_difficulty_apps = total_apps - difficulty_apps
    return {
        "total_applications": total_apps,
        "no_difficulty_count": no_difficulty_apps,
        "payment_difficulty_count": difficulty_apps,
        "payment_difficulty_pct": round(difficulty_apps / total_apps * 100, 2),
        "avg_income": round(float(df["AMT_INCOME_TOTAL"].mean()), 2),
        "median_income": round(float(df["AMT_INCOME_TOTAL"].median()), 2),
        "avg_credit_amount": round(float(df["AMT_CREDIT"].mean()), 2),
        "median_credit_amount": round(float(df["AMT_CREDIT"].median()), 2),
        "avg_annuity": round(float(df["AMT_ANNUITY"].mean()), 2),
        "avg_age_years": round(float(df["AGE_YEARS"].mean()), 2),
        "avg_credit_income_ratio": round(float(df["CREDIT_INCOME_RATIO"].mean()), 2),
        "median_credit_income_ratio": round(float(df["CREDIT_INCOME_RATIO"].median()), 2),
    }


def compute_numeric_target_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Compare descriptive statistics of key numeric variables across TARGET=0 vs TARGET=1."""
    metrics = [
        "AGE_YEARS",
        "EMPLOYMENT_YEARS",
        "AMT_INCOME_TOTAL",
        "AMT_CREDIT",
        "AMT_ANNUITY",
        "AMT_GOODS_PRICE",
        "CREDIT_INCOME_RATIO",
        "ANNUITY_INCOME_RATIO",
        "ESTIMATED_TERM_MONTHS",
        "EXT_SOURCE_1",
        "EXT_SOURCE_2",
        "EXT_SOURCE_3",
        "EXT_SOURCE_MEAN",
        "REGION_RATING_CLIENT",
    ]
    rows = []
    for col in metrics:
        g0 = df.loc[df["TARGET"] == 0, col].dropna()
        g1 = df.loc[df["TARGET"] == 1, col].dropna()
        corr = float(df[col].corr(df["TARGET"]))
        rows.append(
            {
                "feature": col,
                "mean_no_difficulty": round(float(g0.mean()), 4),
                "median_no_difficulty": round(float(g0.median()), 4),
                "mean_difficulty": round(float(g1.mean()), 4),
                "median_difficulty": round(float(g1.median()), 4),
                "corr_with_target": round(corr, 4),
            }
        )
    return pd.DataFrame(rows).sort_values(
        by="corr_with_target", key=lambda s: s.abs(), ascending=False
    ).reset_index(drop=True)


def compute_ext_source_bands(df: pd.DataFrame) -> pd.DataFrame:
    """Evaluate payment difficulty rates across external credit score quartiles."""
    temp = df[["TARGET", "EXT_SOURCE_MEAN"]].dropna().copy()
    temp["EXT_SCORE_BAND"] = pd.cut(
        temp["EXT_SOURCE_MEAN"],
        bins=[0.0, 0.30, 0.45, 0.60, 0.75, 1.0],
        labels=["Very Low (0-0.30)", "Low (0.30-0.45)", "Medium (0.45-0.60)", "High (0.60-0.75)", "Very High (0.75-1.0)"],
        include_lowest=True,
    )
    res = (
        temp.groupby("EXT_SCORE_BAND", observed=False)
        .agg(
            applications=("TARGET", "count"),
            difficulty_count=("TARGET", "sum"),
            difficulty_rate_pct=("TARGET", lambda s: round(float(s.mean()) * 100, 2)),
        )
        .reset_index()
    )
    return res


def compute_cross_segments(df: pd.DataFrame, min_count: int = 200) -> pd.DataFrame:
    """Identify multi-dimensional customer segments (Age Group x Income Category x Contract Type)."""
    seg = (
        df.groupby(["AGE_GROUP", "INCOME_CATEGORY", "NAME_CONTRACT_TYPE"], dropna=False)
        .agg(
            applications=("SK_ID_CURR", "count"),
            difficulty_count=("TARGET", "sum"),
            difficulty_rate_pct=("TARGET", lambda s: round(float(s.mean()) * 100, 2)),
            avg_income=("AMT_INCOME_TOTAL", lambda s: round(float(s.mean()), 2)),
            avg_credit=("AMT_CREDIT", lambda s: round(float(s.mean()), 2)),
            avg_ext_score=("EXT_SOURCE_MEAN", lambda s: round(float(s.mean()), 4)),
        )
        .reset_index()
    )
    seg = seg[seg["applications"] >= min_count].sort_values(
        "difficulty_rate_pct", ascending=False
    )
    return seg.reset_index(drop=True)


def run_full_eda(df: pd.DataFrame | None = None) -> dict[str, Any]:
    """Run all EDA aggregations and return a dictionary of structured result tables."""
    if df is None:
        df = load_cleaned_data()

    results = {
        "kpis": compute_portfolio_kpis(df),
        "numeric_comparison": compute_numeric_target_comparison(df),
        "by_contract_type": summarize_by_group(df, "NAME_CONTRACT_TYPE"),
        "by_gender": summarize_by_group(df, "CODE_GENDER"),
        "by_age_group": summarize_by_group(df, "AGE_GROUP", order=AGE_GROUP_ORDER),
        "by_income_category": summarize_by_group(
            df, "INCOME_CATEGORY", order=INCOME_CATEGORY_ORDER
        ),
        "by_income_type": summarize_by_group(df, "NAME_INCOME_TYPE"),
        "by_occupation": summarize_by_group(df, "OCCUPATION_TYPE"),
        "by_employment_group": summarize_by_group(
            df, "EMPLOYMENT_GROUP", order=EMPLOYMENT_GROUP_ORDER
        ),
        "by_education": summarize_by_group(df, "NAME_EDUCATION_TYPE"),
        "by_family_status": summarize_by_group(df, "NAME_FAMILY_STATUS"),
        "by_housing": summarize_by_group(df, "NAME_HOUSING_TYPE"),
        "by_own_car": summarize_by_group(df, "FLAG_OWN_CAR"),
        "by_own_realty": summarize_by_group(df, "FLAG_OWN_REALTY"),
        "by_region_rating": summarize_by_group(df, "REGION_RATING_CLIENT"),
        "by_ext_score_band": compute_ext_source_bands(df),
        "cross_segments": compute_cross_segments(df),
    }
    return results


if __name__ == "__main__":
    eda = run_full_eda()
    print("=== PORTFOLIO KPI SUMMARY ===")
    for k, v in eda["kpis"].items():
        print(f"  {k}: {v}")
    print("\n=== PAYMENT DIFFICULTY BY AGE GROUP ===")
    print(eda["by_age_group"][["AGE_GROUP", "applications", "difficulty_count", "difficulty_rate_pct"]].to_string(index=False))
    print("\n=== PAYMENT DIFFICULTY BY INCOME CATEGORY ===")
    print(eda["by_income_category"][["INCOME_CATEGORY", "applications", "difficulty_count", "difficulty_rate_pct"]].to_string(index=False))
    print("\n=== TOP OCCUPATIONS BY DIFFICULTY RATE ===")
    print(eda["by_occupation"][["OCCUPATION_TYPE", "applications", "difficulty_count", "difficulty_rate_pct"]].head(10).to_string(index=False))
