"""Pandas data processing and aggregation service for the Flask Loan Risk Dashboard."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.config import AGE_GROUP_ORDER, CLEANED_DATA_PATH, EMPLOYMENT_GROUP_ORDER

DASHBOARD_COLUMNS = [
    "SK_ID_CURR",
    "TARGET",
    "NAME_CONTRACT_TYPE",
    "CODE_GENDER",
    "AMT_CREDIT",
    "NAME_EDUCATION_TYPE",
    "NAME_HOUSING_TYPE",
    "OCCUPATION_TYPE",
    "AGE_GROUP",
    "EMPLOYMENT_GROUP",
    "EXT_SOURCE_MEAN",
]

EXT_SCORE_BAND_ORDER = [
    "Very Low (0.00-0.30)",
    "Low (0.30-0.45)",
    "Medium (0.45-0.60)",
    "High (0.60-0.75)",
    "Very High (0.75-1.00)",
    "Missing / Unavailable",
]

EMPLOYMENT_SHORT_LABELS = {
    "Not Employed / Pensioner (Sentinel)": "Not Employed / Pensioner",
    "< 1 Year": "< 1 Year",
    "1-3 Years": "1-3 Years",
    "3-5 Years": "3-5 Years",
    "5-10 Years": "5-10 Years",
    "10+ Years": "10+ Years",
}


class DashboardDataService:
    """Loads the cleaned CSV once (read-only) and serves filtered analytics payloads."""

    def __init__(self, csv_path: Any = CLEANED_DATA_PATH) -> None:
        if not csv_path.exists():
            raise FileNotFoundError(
                f"Cleaned dataset not found at {csv_path}. "
                "Run `python src/data_cleaning.py` first."
            )

        df = pd.read_csv(csv_path, usecols=DASHBOARD_COLUMNS, low_memory=False)

        # Bin EXT_SOURCE_MEAN while preserving missing values in an explicit category
        ext_bins = pd.cut(
            df["EXT_SOURCE_MEAN"],
            bins=[0.0, 0.30, 0.45, 0.60, 0.75, 1.0],
            labels=EXT_SCORE_BAND_ORDER[:5],
            include_lowest=True,
        ).astype(object)
        df["EXT_SCORE_CATEGORY"] = ext_bins.fillna("Missing / Unavailable")

        # Shorten sentinel label slightly for clean chart axis labels
        df["EMPLOYMENT_LABEL"] = (
            df["EMPLOYMENT_GROUP"].map(EMPLOYMENT_SHORT_LABELS).fillna(df["EMPLOYMENT_GROUP"])
        )

        # Use categorical dtypes for fast filtering and predictable chart ordering
        df["AGE_GROUP"] = pd.Categorical(
            df["AGE_GROUP"], categories=AGE_GROUP_ORDER, ordered=True
        )
        emp_short_order = [EMPLOYMENT_SHORT_LABELS[k] for k in EMPLOYMENT_GROUP_ORDER]
        df["EMPLOYMENT_LABEL"] = pd.Categorical(
            df["EMPLOYMENT_LABEL"], categories=emp_short_order, ordered=True
        )
        df["EXT_SCORE_CATEGORY"] = pd.Categorical(
            df["EXT_SCORE_CATEGORY"], categories=EXT_SCORE_BAND_ORDER, ordered=True
        )

        self.df = df
        self.employment_order = emp_short_order

    def get_filter_options(self) -> dict[str, list[str]]:
        """Return unique filter dropdown values grounded in the cleaned dataset."""
        return {
            "loan_types": sorted(self.df["NAME_CONTRACT_TYPE"].dropna().unique().tolist()),
            "genders": sorted(self.df["CODE_GENDER"].dropna().unique().tolist()),
            "educations": sorted(self.df["NAME_EDUCATION_TYPE"].dropna().unique().tolist()),
            "age_groups": [g for g in AGE_GROUP_ORDER if g in self.df["AGE_GROUP"].values],
            "occupations": sorted(self.df["OCCUPATION_TYPE"].dropna().unique().tolist()),
        }

    def _apply_filters(self, filters: dict[str, str]) -> pd.DataFrame:
        """Filter the dataset using active dropdown selections without mutating self.df."""
        mask = pd.Series(True, index=self.df.index)
        column_map = {
            "loan_type": "NAME_CONTRACT_TYPE",
            "gender": "CODE_GENDER",
            "education": "NAME_EDUCATION_TYPE",
            "age_group": "AGE_GROUP",
            "occupation": "OCCUPATION_TYPE",
        }
        for param_key, col_name in column_map.items():
            val = (filters.get(param_key) or "").strip()
            if val and val != "All":
                mask &= self.df[col_name] == val
        return self.df.loc[mask]

    @staticmethod
    def _group_difficulty_rate(
        df: pd.DataFrame,
        col: str,
        ordered_categories: list[str] | None = None,
        sort_desc: bool = True,
    ) -> dict[str, list[Any]]:
        """Compute group counts, difficulty cases, and mean(TARGET) * 100 rate."""
        if df.empty:
            return {"labels": [], "rates": [], "counts": [], "difficulty_cases": []}

        grouped = (
            df.groupby(col, observed=True)
            .agg(
                counts=("TARGET", "count"),
                difficulty_cases=("TARGET", "sum"),
                rate=("TARGET", lambda s: round(float(s.mean()) * 100, 2)),
            )
            .reset_index()
        )
        grouped = grouped[grouped["counts"] > 0]

        if ordered_categories is not None:
            order_map = {name: idx for idx, name in enumerate(ordered_categories)}
            grouped["_ord"] = grouped[col].astype(str).map(order_map).fillna(999)
            grouped = grouped.sort_values("_ord").drop(columns="_ord")
        elif sort_desc:
            grouped = grouped.sort_values("rate", ascending=False)

        return {
            "labels": grouped[col].astype(str).tolist(),
            "rates": [float(x) for x in grouped["rate"].tolist()],
            "counts": [int(x) for x in grouped["counts"].tolist()],
            "difficulty_cases": [int(x) for x in grouped["difficulty_cases"].tolist()],
        }

    @staticmethod
    def _build_insights(
        filtered: pd.DataFrame,
        kpis: dict[str, Any],
        charts: dict[str, Any],
    ) -> list[dict[str, str]]:
        """Generate dynamic, non-causal observations from the filtered dataset slice."""
        if filtered.empty:
            return [
                {
                    "category": "Filter Selection",
                    "title": "No Matching Applications Found",
                    "metric": "0 records",
                    "description": (
                        "The current filter combination matches zero loan applications. "
                        "Reset one or more filters to view portfolio patterns."
                    ),
                }
            ]

        insights: list[dict[str, str]] = []
        overall_rate = kpis["payment_difficulty_rate_pct"]

        # 1. Highest observed difficulty groups (Age & Occupation)
        occ_labels = charts["by_occupation"]["labels"]
        occ_rates = charts["by_occupation"]["rates"]
        occ_counts = charts["by_occupation"]["counts"]
        age_labels = charts["by_age_group"]["labels"]
        age_rates = charts["by_age_group"]["rates"]

        if occ_labels and age_labels:
            # Prefer occupation with meaningful sample size when available
            substantial_occ = [
                (lbl, rt, cnt)
                for lbl, rt, cnt in zip(occ_labels, occ_rates, occ_counts)
                if cnt >= 30
            ]
            top_occ_lbl, top_occ_rt, top_occ_cnt = (
                substantial_occ[0]
                if substantial_occ
                else (occ_labels[0], occ_rates[0], occ_counts[0])
            )
            max_age_idx = int(np.argmax(age_rates))
            min_age_idx = int(np.argmin(age_rates))
            insights.append(
                {
                    "category": "Higher-Rate Segments",
                    "title": "Concentrated Payment Difficulty Across Occupation & Age",
                    "metric": f"{top_occ_rt:.2f}% ({top_occ_lbl})",
                    "description": (
                        f"Within the selected slice ({kpis['total_applications']:,} applications, "
                        f"overall rate {overall_rate:.2f}%), {top_occ_lbl} exhibits the highest "
                        f"observed payment difficulty rate at {top_occ_rt:.2f}% (n={top_occ_cnt:,}). "
                        f"Across age brackets, {age_labels[max_age_idx]} records {age_rates[max_age_idx]:.2f}% "
                        f"compared to {age_labels[min_age_idx]} at {age_rates[min_age_idx]:.2f}%."
                    ),
                }
            )

        # 2. Loan contract type comparison
        ct_labels = charts["by_contract_type"]["labels"]
        ct_rates = charts["by_contract_type"]["rates"]
        ct_counts = charts["by_contract_type"]["counts"]
        if len(ct_labels) >= 2:
            diff_pp = abs(ct_rates[0] - ct_rates[1])
            insights.append(
                {
                    "category": "Loan Contract Structure",
                    "title": f"{ct_labels[0]} vs. {ct_labels[1]}",
                    "metric": f"+{diff_pp:.2f} pp gap",
                    "description": (
                        f"{ct_labels[0]} (n={ct_counts[0]:,}) shows a {ct_rates[0]:.2f}% recorded "
                        f"payment difficulty rate versus {ct_rates[1]:.2f}% for {ct_labels[1]} "
                        f"(n={ct_counts[1]:,}). This reflects observed portfolio segmentation "
                        f"rather than a causal effect of contract type alone."
                    ),
                }
            )
        elif len(ct_labels) == 1:
            insights.append(
                {
                    "category": "Loan Contract Structure",
                    "title": f"Filtered to {ct_labels[0]}",
                    "metric": f"{ct_rates[0]:.2f}% rate",
                    "description": (
                        f"All {ct_counts[0]:,} applications in this view are {ct_labels[0]}, "
                        f"with a recorded payment difficulty rate of {ct_rates[0]:.2f}%."
                    ),
                }
            )

        # 3. External credit score relationship
        ext_labels = charts["by_ext_score"]["labels"]
        ext_rates = charts["by_ext_score"]["rates"]
        scored_pairs = [
            (lbl, rt)
            for lbl, rt in zip(ext_labels, ext_rates)
            if lbl != "Missing / Unavailable"
        ]
        if len(scored_pairs) >= 2:
            low_lbl, low_rt = scored_pairs[0]
            high_lbl, high_rt = scored_pairs[-1]
            ext_0 = filtered.loc[filtered["TARGET"] == 0, "EXT_SOURCE_MEAN"].mean()
            ext_1 = filtered.loc[filtered["TARGET"] == 1, "EXT_SOURCE_MEAN"].mean()
            score_note = ""
            if pd.notna(ext_0) and pd.notna(ext_1):
                score_note = (
                    f" Mean external score is {ext_0:.3f} for TARGET = 0 versus "
                    f"{ext_1:.3f} for TARGET = 1."
                )
            insights.append(
                {
                    "category": "External Credit Scores",
                    "title": "Strong Inverse Association with EXT_SOURCE_MEAN",
                    "metric": f"{low_rt:.2f}% -> {high_rt:.2f}%",
                    "description": (
                        f"Observed payment difficulty shifts from {low_rt:.2f}% in the "
                        f"{low_lbl} band down to {high_rt:.2f}% in the {high_lbl} band.{score_note}"
                    ),
                }
            )

        # 4. Demographic & housing / loan amount patterns
        house_labels = charts["by_housing"]["labels"]
        house_rates = charts["by_housing"]["rates"]
        loan_comp = charts["loan_amount_comparison"]
        avg_c0, avg_c1 = loan_comp["averages"][0], loan_comp["averages"][1]
        if house_labels:
            insights.append(
                {
                    "category": "Demographics & Credit Profile",
                    "title": "Housing Profile & Average Loan Amount Patterns",
                    "metric": f"{house_labels[0]} ({house_rates[0]:.2f}%)",
                    "description": (
                        f"Among housing categories, {house_labels[0]} carries the highest "
                        f"observed difficulty rate ({house_rates[0]:.2f}%) vs. {house_labels[-1]} "
                        f"({house_rates[-1]:.2f}%). Average credit amount is {avg_c0:,.0f} for "
                        f"TARGET = 0 and {avg_c1:,.0f} for TARGET = 1—highlighting observed "
                        f"compositional correlations rather than direct causation."
                    ),
                }
            )

        return insights

    def get_dashboard_payload(self, filters: dict[str, str]) -> dict[str, Any]:
        """Compute all KPIs, 9 chart payloads, and dynamic insights for the filter slice."""
        filtered = self._apply_filters(filters)
        total_apps = int(len(filtered))

        if total_apps == 0:
            kpis = {
                "total_applications": 0,
                "no_difficulty_cases": 0,
                "payment_difficulty_cases": 0,
                "payment_difficulty_rate_pct": 0.0,
                "avg_credit_amount": 0.0,
                "avg_ext_score": None,
            }
            empty_bar = {"labels": [], "rates": [], "counts": [], "difficulty_cases": []}
            charts = {
                "target_distribution": {"labels": [], "counts": [], "percentages": []},
                "by_contract_type": empty_bar,
                "by_age_group": empty_bar,
                "by_education": empty_bar,
                "by_occupation": empty_bar,
                "by_employment": empty_bar,
                "by_housing": empty_bar,
                "by_ext_score": empty_bar,
                "loan_amount_comparison": {
                    "labels": [
                        "TARGET = 0 (No Recorded Difficulty)",
                        "TARGET = 1 (Recorded Difficulty)",
                    ],
                    "averages": [0.0, 0.0],
                    "counts": [0, 0],
                },
            }
            return {
                "kpis": kpis,
                "charts": charts,
                "insights": self._build_insights(filtered, kpis, charts),
            }

        difficulty_cases = int(filtered["TARGET"].sum())
        no_difficulty_cases = total_apps - difficulty_cases
        difficulty_rate_pct = round(float(filtered["TARGET"].mean()) * 100, 2)
        avg_credit = round(float(filtered["AMT_CREDIT"].mean()), 2)
        ext_mean = filtered["EXT_SOURCE_MEAN"].mean()
        avg_ext_score = round(float(ext_mean), 4) if pd.notna(ext_mean) else None

        kpis = {
            "total_applications": total_apps,
            "no_difficulty_cases": no_difficulty_cases,
            "payment_difficulty_cases": difficulty_cases,
            "payment_difficulty_rate_pct": difficulty_rate_pct,
            "avg_credit_amount": avg_credit,
            "avg_ext_score": avg_ext_score,
        }

        # Chart 9: Average loan amount (AMT_CREDIT) for TARGET 0 and TARGET 1
        t0_mask = filtered["TARGET"] == 0
        t1_mask = filtered["TARGET"] == 1
        avg_credit_t0 = round(float(filtered.loc[t0_mask, "AMT_CREDIT"].mean()), 2) if t0_mask.any() else 0.0
        avg_credit_t1 = round(float(filtered.loc[t1_mask, "AMT_CREDIT"].mean()), 2) if t1_mask.any() else 0.0

        charts = {
            # 1. Donut chart – Application distribution by TARGET
            "target_distribution": {
                "labels": [
                    "No Recorded Payment Difficulty (TARGET = 0)",
                    "Recorded Payment Difficulty (TARGET = 1)",
                ],
                "counts": [no_difficulty_cases, difficulty_cases],
                "percentages": [
                    round(no_difficulty_cases / total_apps * 100, 2),
                    round(difficulty_cases / total_apps * 100, 2),
                ],
            },
            # 2. Bar chart – Payment difficulty rate by loan contract type
            "by_contract_type": self._group_difficulty_rate(filtered, "NAME_CONTRACT_TYPE"),
            # 3. Bar chart – Payment difficulty rate by age group
            "by_age_group": self._group_difficulty_rate(
                filtered, "AGE_GROUP", ordered_categories=AGE_GROUP_ORDER
            ),
            # 4. Bar chart – Payment difficulty rate by education level
            "by_education": self._group_difficulty_rate(filtered, "NAME_EDUCATION_TYPE"),
            # 5. Horizontal bar chart – Payment difficulty rate by occupation
            "by_occupation": self._group_difficulty_rate(filtered, "OCCUPATION_TYPE"),
            # 6. Bar chart – Payment difficulty rate by employment experience
            "by_employment": self._group_difficulty_rate(
                filtered, "EMPLOYMENT_LABEL", ordered_categories=self.employment_order
            ),
            # 7. Bar chart – Payment difficulty rate by housing type
            "by_housing": self._group_difficulty_rate(filtered, "NAME_HOUSING_TYPE"),
            # 8. Bar chart – Payment difficulty rate by EXT_SOURCE_MEAN category
            "by_ext_score": self._group_difficulty_rate(
                filtered, "EXT_SCORE_CATEGORY", ordered_categories=EXT_SCORE_BAND_ORDER
            ),
            # 9. Comparison chart – Average loan amount for TARGET 0 and TARGET 1
            "loan_amount_comparison": {
                "labels": [
                    "TARGET = 0 (No Recorded Difficulty)",
                    "TARGET = 1 (Recorded Difficulty)",
                ],
                "averages": [avg_credit_t0, avg_credit_t1],
                "counts": [no_difficulty_cases, difficulty_cases],
            },
        }

        insights = self._build_insights(filtered, kpis, charts)
        return {"kpis": kpis, "charts": charts, "insights": insights}
