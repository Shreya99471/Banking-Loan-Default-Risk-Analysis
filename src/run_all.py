"""End-to-end runner executing cleaning, EDA, visualizations, and Power BI exports."""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running as `python src/run_all.py` from the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_cleaning import run_cleaning_pipeline
from src.exploratory_analysis import run_full_eda
from src.export_powerbi import export_powerbi_datasets
from src.visualizations import generate_all_charts


def main() -> None:
    """Execute the full Python analytics pipeline."""
    print("Step 1/4: Running data inspection, cleaning, and feature engineering...")
    cleaned_df, quality_audit = run_cleaning_pipeline(save_csv=True)
    print(
        f"  -> Cleaned dataset ready: {cleaned_df.shape[0]:,} rows x {cleaned_df.shape[1]} columns"
    )

    print("Step 2/4: Computing exploratory data analysis summaries...")
    eda_results = run_full_eda(cleaned_df)
    kpis = eda_results["kpis"]
    print(
        f"  -> Applications: {kpis['total_applications']:,} | "
        f"Payment Difficulty: {kpis['payment_difficulty_count']:,} ({kpis['payment_difficulty_pct']}%)"
    )

    print("Step 3/4: Generating Matplotlib & Seaborn visualizations...")
    chart_paths = generate_all_charts(
        df=cleaned_df, eda=eda_results, quality_audit=quality_audit
    )
    print(f"  -> Saved {len(chart_paths)} visualizations")

    print("Step 4/4: Exporting Power BI-ready CSV datasets...")
    pbi_paths = export_powerbi_datasets(df=cleaned_df, eda=eda_results)
    print(f"  -> Exported {len(pbi_paths)} CSV files")

    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    main()
