"""Generate clean, Power BI-ready CSV exports in powerbi/dashboard_data/."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.config import AGE_GROUP_ORDER, INCOME_CATEGORY_ORDER, POWERBI_DATA_DIR
from src.exploratory_analysis import load_cleaned_data, run_full_eda

POWERBI_FACT_COLUMNS = [
    "SK_ID_CURR",
    "TARGET",
    "TARGET_LABEL",
    "NAME_CONTRACT_TYPE",
    "CODE_GENDER",
    "FLAG_OWN_CAR",
    "FLAG_OWN_REALTY",
    "CNT_CHILDREN",
    "CNT_FAM_MEMBERS",
    "AGE_YEARS",
    "AGE_GROUP",
    "AMT_INCOME_TOTAL",
    "INCOME_CATEGORY",
    "IS_INCOME_EXTREME_OUTLIER",
    "AMT_CREDIT",
    "AMT_ANNUITY",
    "AMT_GOODS_PRICE",
    "CREDIT_INCOME_RATIO",
    "ANNUITY_INCOME_RATIO",
    "NAME_INCOME_TYPE",
    "NAME_EDUCATION_TYPE",
    "NAME_FAMILY_STATUS",
    "NAME_HOUSING_TYPE",
    "OCCUPATION_TYPE",
    "EMPLOYMENT_GROUP",
    "DAYS_EMPLOYED_ANOMALY",
    "REGION_RATING_CLIENT",
    "EXT_SOURCE_1",
    "EXT_SOURCE_2",
    "EXT_SOURCE_3",
    "EXT_SOURCE_MEAN",
]


def export_powerbi_datasets(
    df: pd.DataFrame | None = None,
    eda: dict[str, Any] | None = None,
    output_dir: Path = POWERBI_DATA_DIR,
) -> list[Path]:
    """Export record-level fact table, dimension tables, and pre-aggregated summary tables for Power BI."""
    if df is None:
        df = load_cleaned_data()
    if eda is None:
        eda = run_full_eda(df)

    output_dir.mkdir(parents=True, exist_ok=True)
    exported: list[Path] = []

    def _write(frame: pd.DataFrame, name: str) -> None:
        path = output_dir / name
        frame.to_csv(path, index=False)
        exported.append(path)

    # 1. Fact table for dynamic slicing & Income vs Credit visuals
    _write(df[POWERBI_FACT_COLUMNS], "fact_loan_applications.csv")

    # 2. Dimension sort tables for clean Power BI axis ordering
    _write(
        pd.DataFrame(
            {
                "AGE_GROUP": AGE_GROUP_ORDER,
                "age_sort_order": list(range(1, len(AGE_GROUP_ORDER) + 1)),
            }
        ),
        "dim_age_group.csv",
    )
    _write(
        pd.DataFrame(
            {
                "INCOME_CATEGORY": INCOME_CATEGORY_ORDER,
                "income_sort_order": list(range(1, len(INCOME_CATEGORY_ORDER) + 1)),
            }
        ),
        "dim_income_category.csv",
    )

    # 3. Portfolio KPI summary & pre-aggregated dashboard tables
    _write(pd.DataFrame([eda["kpis"]]), "agg_portfolio_kpis.csv")
    _write(eda["by_age_group"], "agg_by_age_group.csv")
    _write(eda["by_occupation"], "agg_by_occupation.csv")
    _write(eda["by_education"], "agg_by_education.csv")
    _write(eda["by_income_category"], "agg_by_income_category.csv")
    _write(eda["by_housing"], "agg_by_housing_type.csv")
    _write(eda["cross_segments"], "agg_customer_segments.csv")

    return exported


if __name__ == "__main__":
    files = export_powerbi_datasets()
    print(f"Exported {len(files)} Power BI CSV files to {POWERBI_DATA_DIR}:")
    for f in files:
        print(f"  - {f.name}")
