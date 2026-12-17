"""Visualization module producing publication-ready EDA charts for Banking & Loan Default Risk Analysis."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from src.config import (
    AGE_GROUP_ORDER,
    EMPLOYMENT_GROUP_ORDER,
    INCOME_CATEGORY_ORDER,
    RAW_DATA_PATH,
    VISUALIZATIONS_DIR,
)
from src.data_cleaning import inspect_data_quality, load_raw_data
from src.exploratory_analysis import load_cleaned_data, run_full_eda

# Consistent visual theme & palette
PRIMARY_BLUE = "#2B5B84"
CORAL_RISK = "#D64550"
TEAL_ACCENT = "#2A9D8F"
SLATE_GRAY = "#5C677D"
TARGET_PALETTE = {
    "No Payment Difficulty": PRIMARY_BLUE,
    "Payment Difficulty": CORAL_RISK,
}


def _configure_style() -> None:
    """Apply clean matplotlib/seaborn visual defaults."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "axes.edgecolor": "#CCCCCC",
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.labelsize": 11,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
        }
    )


def _save_figure(fig: plt.Figure, filename: str, output_dir: Path = VISUALIZATIONS_DIR) -> Path:
    """Save figure cleanly with tight layout and close handle."""
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / filename
    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _plot_category_rate_bar(
    summary_df: pd.DataFrame,
    cat_col: str,
    title: str,
    xlabel: str,
    filename: str,
    portfolio_avg: float,
    horizontal: bool = False,
    figsize: tuple[int, int] = (10, 5.5),
    output_dir: Path = VISUALIZATIONS_DIR,
) -> Path:
    """Reusable chart helper plotting payment difficulty rate (%) and application count annotations."""
    fig, ax = plt.subplots(figsize=figsize)
    plot_df = summary_df.copy()

    if horizontal:
        plot_df = plot_df.sort_values("difficulty_rate_pct", ascending=True)
        colors = [
            CORAL_RISK if val >= portfolio_avg else PRIMARY_BLUE
            for val in plot_df["difficulty_rate_pct"]
        ]
        bars = ax.barh(plot_df[cat_col], plot_df["difficulty_rate_pct"], color=colors, edgecolor="none")
        ax.axvline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.4, label=f"Portfolio Avg ({portfolio_avg:.2f}%)")
        ax.set_xlabel("Payment Difficulty Rate (%)")
        ax.set_ylabel(xlabel)
        ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
        max_x = max(plot_df["difficulty_rate_pct"].max(), portfolio_avg) * 1.25
        ax.set_xlim(0, max_x)
        for bar, (_, row) in zip(bars, plot_df.iterrows()):
            ax.text(
                bar.get_width() + max_x * 0.015,
                bar.get_y() + bar.get_height() / 2,
                f"{row['difficulty_rate_pct']:.2f}% (n={int(row['applications']):,})",
                va="center",
                fontsize=8.5,
                color="#222222",
            )
    else:
        colors = [
            CORAL_RISK if val >= portfolio_avg else PRIMARY_BLUE
            for val in plot_df["difficulty_rate_pct"]
        ]
        bars = ax.bar(plot_df[cat_col], plot_df["difficulty_rate_pct"], color=colors, width=0.6)
        ax.axhline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.4, label=f"Portfolio Avg ({portfolio_avg:.2f}%)")
        ax.set_ylabel("Payment Difficulty Rate (%)")
        ax.set_xlabel(xlabel)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
        max_y = max(plot_df["difficulty_rate_pct"].max(), portfolio_avg) * 1.22
        ax.set_ylim(0, max_y)
        plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
        for bar, (_, row) in zip(bars, plot_df.iterrows()):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max_y * 0.02,
                f"{row['difficulty_rate_pct']:.2f}%\n(n={int(row['applications']):,})",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color="#222222",
            )

    ax.set_title(title, pad=12)
    ax.legend(loc="best", frameon=True)
    return _save_figure(fig, filename, output_dir)


def generate_all_charts(
    df: pd.DataFrame | None = None,
    eda: dict[str, Any] | None = None,
    quality_audit: dict[str, Any] | None = None,
    output_dir: Path = VISUALIZATIONS_DIR,
) -> list[Path]:
    """Generate all 12 EDA visualizations and return the list of saved PNG paths."""
    _configure_style()
    if df is None:
        df = load_cleaned_data()
    if eda is None:
        eda = run_full_eda(df)
    if quality_audit is None and RAW_DATA_PATH.exists():
        quality_audit = inspect_data_quality(load_raw_data(RAW_DATA_PATH))

    portfolio_avg = eda["kpis"]["payment_difficulty_pct"]
    saved_paths: list[Path] = []

    # 1. Target variable distribution (count & percentage)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    target_counts = df["TARGET_LABEL"].value_counts().reindex(["No Payment Difficulty", "Payment Difficulty"])
    target_pct = target_counts / len(df) * 100
    bars = axes[0].bar(
        target_counts.index,
        target_counts.values,
        color=[PRIMARY_BLUE, CORAL_RISK],
        width=0.55,
    )
    axes[0].set_title("Loan Applications by Payment Status (Count)")
    axes[0].set_ylabel("Number of Applications")
    axes[0].yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    axes[0].set_ylim(0, target_counts.max() * 1.15)
    for bar, cnt, pct in zip(bars, target_counts.values, target_pct.values):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + target_counts.max() * 0.02,
            f"{cnt:,}\n({pct:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=9.5,
            fontweight="bold",
        )

    axes[1].pie(
        target_counts.values,
        labels=[f"{lbl}\n({pct:.2f}%)" for lbl, pct in zip(target_counts.index, target_pct.values)],
        colors=[PRIMARY_BLUE, CORAL_RISK],
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 10},
    )
    axes[1].set_title("Portfolio Share: TARGET = 0 vs TARGET = 1")
    fig.suptitle("1. Target Variable Distribution (307,511 Applications)", fontsize=14, fontweight="bold", y=1.02)
    saved_paths.append(_save_figure(fig, "01_target_distribution.png", output_dir))

    # 2. Top 20 features by missing percentage (from raw audit)
    if quality_audit is not None:
        top_miss = quality_audit["missing_table"].head(20).sort_values("missing_pct", ascending=True)
        fig, ax = plt.subplots(figsize=(10, 6.5))
        bars = ax.barh(top_miss["column"], top_miss["missing_pct"], color=SLATE_GRAY)
        ax.set_title("2. Top 20 Columns by Missing Value Percentage (Raw Dataset)")
        ax.set_xlabel("Missing Values (%)")
        ax.set_ylabel("Feature Name")
        ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
        ax.set_xlim(0, 82)
        for bar, pct in zip(bars, top_miss["missing_pct"]):
            ax.text(bar.get_width() + 0.8, bar.get_y() + bar.get_height() / 2, f"{pct:.1f}%", va="center", fontsize=8.5)
        saved_paths.append(_save_figure(fig, "02_missing_values_top20.png", output_dir))

    # 3. Applicant age distribution & difficulty rate by age group
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    sns.kdeplot(
        data=df,
        x="AGE_YEARS",
        hue="TARGET_LABEL",
        palette=TARGET_PALETTE,
        common_norm=False,
        fill=True,
        alpha=0.25,
        linewidth=2,
        ax=axes[0],
    )
    axes[0].set_title("Applicant Age Density by Payment Status")
    axes[0].set_xlabel("Applicant Age (Years)")
    axes[0].set_ylabel("Density")

    age_df = eda["by_age_group"]
    bars = axes[1].bar(
        age_df["AGE_GROUP"],
        age_df["difficulty_rate_pct"],
        color=[CORAL_RISK if r >= portfolio_avg else PRIMARY_BLUE for r in age_df["difficulty_rate_pct"]],
        width=0.58,
    )
    axes[1].axhline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.3, label=f"Portfolio Avg ({portfolio_avg:.2f}%)")
    axes[1].set_title("Payment Difficulty Rate by Age Group")
    axes[1].set_xlabel("Age Group (Years)")
    axes[1].set_ylabel("Payment Difficulty Rate (%)")
    axes[1].yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    axes[1].set_ylim(0, age_df["difficulty_rate_pct"].max() * 1.25)
    axes[1].legend(loc="upper right")
    for bar, (_, row) in zip(bars, age_df.iterrows()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.25,
            f"{row['difficulty_rate_pct']:.2f}%\n(n={int(row['applications']):,})",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    fig.suptitle("3. Customer Age Analysis", fontsize=14, fontweight="bold", y=1.02)
    saved_paths.append(_save_figure(fig, "03_age_distribution_and_difficulty.png", output_dir))

    # 4. Income & credit amount distributions (capped at 99th pct for clear readability)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    inc_cap = df["AMT_INCOME_TOTAL"].quantile(0.99)
    cred_cap = df["AMT_CREDIT"].quantile(0.99)

    sns.histplot(
        data=df[df["AMT_INCOME_TOTAL"] <= inc_cap],
        x="AMT_INCOME_TOTAL",
        hue="TARGET_LABEL",
        palette=TARGET_PALETTE,
        stat="density",
        common_norm=False,
        bins=35,
        alpha=0.4,
        ax=axes[0],
    )
    axes[0].set_title("Annual Income Distribution (Up to 99th Percentile)")
    axes[0].set_xlabel("Total Income (AMT_INCOME_TOTAL)")
    axes[0].set_ylabel("Density")
    axes[0].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    axes[0].tick_params(axis="x", rotation=20)

    sns.histplot(
        data=df[df["AMT_CREDIT"] <= cred_cap],
        x="AMT_CREDIT",
        hue="TARGET_LABEL",
        palette=TARGET_PALETTE,
        stat="density",
        common_norm=False,
        bins=35,
        alpha=0.4,
        ax=axes[1],
    )
    axes[1].set_title("Loan Credit Amount Distribution (Up to 99th Percentile)")
    axes[1].set_xlabel("Credit Amount (AMT_CREDIT)")
    axes[1].set_ylabel("Density")
    axes[1].xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    axes[1].tick_params(axis="x", rotation=20)
    fig.suptitle("4. Income & Credit Amount Distributions by Target Status", fontsize=14, fontweight="bold", y=1.02)
    saved_paths.append(_save_figure(fig, "04_income_and_credit_distributions.png", output_dir))

    # 5. Outlier boxplots (log scale for income/credit/annuity/ratio)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    box_specs = [
        ("AMT_INCOME_TOTAL", "Annual Income (Log Scale)", True),
        ("AMT_CREDIT", "Loan Credit Amount (Log Scale)", True),
        ("AMT_ANNUITY", "Loan Annuity Amount (Log Scale)", True),
        ("CREDIT_INCOME_RATIO", "Credit-to-Income Ratio (Capped <= 15)", False),
    ]
    for ax, (col, title, use_log) in zip(axes.ravel(), box_specs):
        sub = df if col != "CREDIT_INCOME_RATIO" else df[df[col] <= 15]
        sns.boxplot(
            data=sub,
            x="TARGET_LABEL",
            y=col,
            hue="TARGET_LABEL",
            palette=TARGET_PALETTE,
            legend=False,
            fliersize=1.5,
            ax=ax,
        )
        if use_log:
            ax.set_yscale("log")
        ax.set_title(title)
        ax.set_xlabel("")
        ax.set_ylabel(col)
    fig.suptitle("5. Outlier & Spread Analysis Across Core Monetary Metrics", fontsize=14, fontweight="bold", y=1.01)
    saved_paths.append(_save_figure(fig, "05_outlier_boxplots.png", output_dir))

    # 6. Occupation payment difficulty rate
    saved_paths.append(
        _plot_category_rate_bar(
            eda["by_occupation"],
            cat_col="OCCUPATION_TYPE",
            title="6. Payment Difficulty Rate by Occupation Type",
            xlabel="Occupation Type",
            filename="06_occupation_payment_difficulty.png",
            portfolio_avg=portfolio_avg,
            horizontal=True,
            figsize=(11, 7.5),
            output_dir=output_dir,
        )
    )

    # 7. Employment tenure groups (including 365243 sentinel group)
    saved_paths.append(
        _plot_category_rate_bar(
            eda["by_employment_group"],
            cat_col="EMPLOYMENT_GROUP",
            title="7. Payment Difficulty Rate by Employment Tenure",
            xlabel="Employment Tenure Group",
            filename="07_employment_tenure_analysis.png",
            portfolio_avg=portfolio_avg,
            horizontal=False,
            figsize=(10.5, 5.5),
            output_dir=output_dir,
        )
    )

    # 8. Education & family status side-by-side
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8))
    for ax, (sub_df, col, sub_title) in zip(
        axes,
        [
            (eda["by_education"].sort_values("difficulty_rate_pct", ascending=True), "NAME_EDUCATION_TYPE", "By Education Level"),
            (eda["by_family_status"].sort_values("difficulty_rate_pct", ascending=True), "NAME_FAMILY_STATUS", "By Family Status"),
        ],
    ):
        colors = [CORAL_RISK if r >= portfolio_avg else PRIMARY_BLUE for r in sub_df["difficulty_rate_pct"]]
        bars = ax.barh(sub_df[col], sub_df["difficulty_rate_pct"], color=colors)
        ax.axvline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.3, label=f"Avg ({portfolio_avg:.2f}%)")
        ax.set_title(sub_title)
        ax.set_xlabel("Payment Difficulty Rate (%)")
        ax.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
        max_x = sub_df["difficulty_rate_pct"].max() * 1.32
        ax.set_xlim(0, max_x)
        ax.legend(loc="lower right")
        for bar, (_, row) in zip(bars, sub_df.iterrows()):
            ax.text(
                bar.get_width() + max_x * 0.015,
                bar.get_y() + bar.get_height() / 2,
                f"{row['difficulty_rate_pct']:.2f}% (n={int(row['applications']):,})",
                va="center",
                fontsize=8.5,
            )
    fig.suptitle("8. Payment Difficulty Patterns by Education & Family Status", fontsize=14, fontweight="bold", y=1.02)
    saved_paths.append(_save_figure(fig, "08_education_and_family_status.png", output_dir))

    # 9. Housing type & asset ownership
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))
    housing_df = eda["by_housing"].sort_values("difficulty_rate_pct", ascending=True)
    bars = axes[0].barh(
        housing_df["NAME_HOUSING_TYPE"],
        housing_df["difficulty_rate_pct"],
        color=[CORAL_RISK if r >= portfolio_avg else PRIMARY_BLUE for r in housing_df["difficulty_rate_pct"]],
    )
    axes[0].axvline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.3, label=f"Avg ({portfolio_avg:.2f}%)")
    axes[0].set_title("Payment Difficulty Rate by Housing Type")
    axes[0].set_xlabel("Payment Difficulty Rate (%)")
    axes[0].xaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    axes[0].set_xlim(0, housing_df["difficulty_rate_pct"].max() * 1.3)
    axes[0].legend(loc="lower right")
    for bar, (_, row) in zip(bars, housing_df.iterrows()):
        axes[0].text(
            bar.get_width() + 0.25,
            bar.get_y() + bar.get_height() / 2,
            f"{row['difficulty_rate_pct']:.2f}% (n={int(row['applications']):,})",
            va="center",
            fontsize=8.5,
        )

    ownership_rows = []
    for flag_col, label in [("FLAG_OWN_CAR", "Owns Car"), ("FLAG_OWN_REALTY", "Owns Realty")]:
        for val, grp in df.groupby(flag_col):
            ownership_rows.append(
                {
                    "Category": f"{label}: {val}",
                    "difficulty_rate_pct": round(float(grp["TARGET"].mean()) * 100, 2),
                    "applications": len(grp),
                }
            )
    own_df = pd.DataFrame(ownership_rows)
    bars2 = axes[1].bar(
        own_df["Category"],
        own_df["difficulty_rate_pct"],
        color=[CORAL_RISK if r >= portfolio_avg else PRIMARY_BLUE for r in own_df["difficulty_rate_pct"]],
        width=0.55,
    )
    axes[1].axhline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.3, label=f"Avg ({portfolio_avg:.2f}%)")
    axes[1].set_title("Payment Difficulty Rate by Car & Realty Ownership")
    axes[1].set_ylabel("Payment Difficulty Rate (%)")
    axes[1].yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    axes[1].set_ylim(0, own_df["difficulty_rate_pct"].max() * 1.25)
    axes[1].legend(loc="upper right")
    for bar, (_, row) in zip(bars2, own_df.iterrows()):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.15,
            f"{row['difficulty_rate_pct']:.2f}%\n(n={int(row['applications']):,})",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    fig.suptitle("9. Housing & Property Ownership Analysis", fontsize=14, fontweight="bold", y=1.02)
    saved_paths.append(_save_figure(fig, "09_housing_and_property_analysis.png", output_dir))

    # 10. External credit scores (EXT_SOURCE_1, 2, 3) & score bands
    fig, axes = plt.subplots(2, 2, figsize=(13, 8.5))
    for ax, col in zip(axes.ravel()[:3], ["EXT_SOURCE_1", "EXT_SOURCE_2", "EXT_SOURCE_3"]):
        sns.kdeplot(
            data=df.dropna(subset=[col]),
            x=col,
            hue="TARGET_LABEL",
            palette=TARGET_PALETTE,
            common_norm=False,
            fill=True,
            alpha=0.25,
            linewidth=1.8,
            ax=ax,
        )
        ax.set_title(f"{col} Distribution by Payment Status")
        ax.set_xlabel("Normalized External Credit Score")
        ax.set_ylabel("Density")

    band_df = eda["by_ext_score_band"]
    bars = axes[1, 1].bar(
        band_df["EXT_SCORE_BAND"].astype(str),
        band_df["difficulty_rate_pct"],
        color=[CORAL_RISK if r >= portfolio_avg else PRIMARY_BLUE for r in band_df["difficulty_rate_pct"]],
        width=0.58,
    )
    axes[1, 1].axhline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.3, label=f"Avg ({portfolio_avg:.2f}%)")
    axes[1, 1].set_title("Payment Difficulty Rate by Mean External Score Band")
    axes[1, 1].set_ylabel("Payment Difficulty Rate (%)")
    axes[1, 1].yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    axes[1, 1].set_ylim(0, band_df["difficulty_rate_pct"].max() * 1.22)
    axes[1, 1].tick_params(axis="x", rotation=18)
    axes[1, 1].legend(loc="upper right")
    for bar, (_, row) in zip(bars, band_df.iterrows()):
        axes[1, 1].text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.4,
            f"{row['difficulty_rate_pct']:.2f}%",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )
    fig.suptitle("10. External Credit Score Analysis (EXT_SOURCE_1, 2, 3)", fontsize=14, fontweight="bold", y=1.01)
    saved_paths.append(_save_figure(fig, "10_external_credit_scores.png", output_dir))

    # 11. Income category vs difficulty rate & average credit amount
    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    inc_df = eda["by_income_category"]
    x_pos = np.arange(len(inc_df))
    bars = ax1.bar(
        x_pos,
        inc_df["difficulty_rate_pct"],
        color=[CORAL_RISK if r >= portfolio_avg else PRIMARY_BLUE for r in inc_df["difficulty_rate_pct"]],
        width=0.5,
        label="Payment Difficulty Rate (%)",
    )
    ax1.axhline(portfolio_avg, color=SLATE_GRAY, linestyle="--", linewidth=1.3, label=f"Portfolio Avg ({portfolio_avg:.2f}%)")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(inc_df["INCOME_CATEGORY"], rotation=15, ha="right")
    ax1.set_ylabel("Payment Difficulty Rate (%)")
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=1))
    ax1.set_ylim(0, inc_df["difficulty_rate_pct"].max() * 1.25)
    for bar, (_, row) in zip(bars, inc_df.iterrows()):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.18,
            f"{row['difficulty_rate_pct']:.2f}%\n(n={int(row['applications']):,})",
            ha="center",
            va="bottom",
            fontsize=8.5,
        )

    ax2 = ax1.twinx()
    ax2.plot(
        x_pos,
        inc_df["avg_credit"],
        color=TEAL_ACCENT,
        marker="o",
        linewidth=2.2,
        label="Average Credit Amount",
    )
    ax2.set_ylabel("Average Credit Amount (Currency Units)", color=TEAL_ACCENT)
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax2.grid(False)

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center", ncol=3, frameon=True)
    ax1.set_title("11. Payment Difficulty Rate & Average Credit Amount by Income Category", pad=14)
    saved_paths.append(_save_figure(fig, "11_income_vs_credit_and_ratios.png", output_dir))

    # 12. Correlation heatmap of core numeric features & TARGET
    corr_cols = [
        "TARGET",
        "AGE_YEARS",
        "EMPLOYMENT_YEARS",
        "AMT_INCOME_TOTAL",
        "AMT_CREDIT",
        "AMT_ANNUITY",
        "AMT_GOODS_PRICE",
        "CREDIT_INCOME_RATIO",
        "ANNUITY_INCOME_RATIO",
        "EXT_SOURCE_1",
        "EXT_SOURCE_2",
        "EXT_SOURCE_3",
        "EXT_SOURCE_MEAN",
        "REGION_RATING_CLIENT",
    ]
    corr_matrix = df[corr_cols].corr()
    fig, ax = plt.subplots(figsize=(11.5, 9))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(
        corr_matrix,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0,
        vmin=-0.6,
        vmax=0.6,
        linewidths=0.5,
        cbar_kws={"shrink": 0.8},
        ax=ax,
    )
    ax.set_title("12. Correlation Matrix of Key Loan, Demographic & External Score Features", pad=12)
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    saved_paths.append(_save_figure(fig, "12_correlation_heatmap.png", output_dir))

    return saved_paths


if __name__ == "__main__":
    paths = generate_all_charts()
    print(f"Generated {len(paths)} charts in {VISUALIZATIONS_DIR}:")
    for p in paths:
        print(f"  - {p.name}")
