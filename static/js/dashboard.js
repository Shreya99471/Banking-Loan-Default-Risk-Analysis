/* ==========================================================================
   Banking & Loan Risk Analysis Dashboard - Frontend Controller & Chart.js
   ========================================================================== */

const COLORS = {
    navy: "#0b1f3a",
    navyLight: "#1d3c66",
    teal: "#0d9488",
    tealSoft: "rgba(13, 148, 136, 0.85)",
    gold: "#d4a843",
    goldSoft: "rgba(212, 168, 67, 0.88)",
    coral: "#c2414b",
    slate: "#64748b",
    grid: "#e8eef5",
};

const chartInstances = {};

const filterSelectors = {
    loan_type: document.getElementById("filterLoanType"),
    gender: document.getElementById("filterGender"),
    education: document.getElementById("filterEducation"),
    age_group: document.getElementById("filterAgeGroup"),
    occupation: document.getElementById("filterOccupation"),
};

function formatNumber(num) {
    return new Intl.NumberFormat("en-US").format(num);
}

function formatCurrency(num) {
    return new Intl.NumberFormat("en-US", {
        maximumFractionDigits: 0,
    }).format(num);
}

function getRateBarColors(rates, portfolioRate) {
    return rates.map((rate) => {
        if (rate >= portfolioRate * 1.25) return COLORS.coral;
        if (rate >= portfolioRate) return COLORS.gold;
        return COLORS.teal;
    });
}

function buildRateTooltip(series) {
    return {
        callbacks: {
            label: (ctx) => {
                const idx = ctx.dataIndex;
                const rate = series.rates[idx];
                const count = series.counts[idx];
                const diff = series.difficulty_cases[idx];
                return [
                    ` Payment Difficulty Rate: ${rate.toFixed(2)}%`,
                    ` Applications: ${formatNumber(count)}`,
                    ` Recorded Difficulty Cases: ${formatNumber(diff)}`,
                ];
            },
        },
    };
}

function renderOrUpdateChart(canvasId, config) {
    const ctx = document.getElementById(canvasId).getContext("2d");
    if (chartInstances[canvasId]) {
        chartInstances[canvasId].destroy();
    }
    chartInstances[canvasId] = new Chart(ctx, config);
}

function createBarConfig(series, portfolioRate, horizontal = false) {
    const colors = getRateBarColors(series.rates, portfolioRate);
    const valueAxis = {
        beginAtZero: true,
        grid: { color: COLORS.grid },
        ticks: {
            callback: (val) => `${val}%`,
            color: COLORS.slate,
            font: { size: 11 },
        },
        title: {
            display: true,
            text: "Payment Difficulty Rate (%)",
            color: COLORS.navy,
            font: { size: 11, weight: "600" },
        },
    };
    const catAxis = {
        grid: { display: false },
        ticks: {
            color: COLORS.navy,
            font: { size: 11 },
        },
    };

    return {
        type: "bar",
        data: {
            labels: series.labels,
            datasets: [
                {
                    label: "Payment Difficulty Rate (%)",
                    data: series.rates,
                    backgroundColor: colors,
                    borderRadius: 6,
                    maxBarThickness: horizontal ? 20 : 42,
                },
            ],
        },
        options: {
            indexAxis: horizontal ? "y" : "x",
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: buildRateTooltip(series),
            },
            scales: horizontal
                ? { x: valueAxis, y: catAxis }
                : { x: catAxis, y: valueAxis },
        },
    };
}

function updateKPIs(kpis) {
    document.getElementById("kpiTotalApps").textContent = formatNumber(kpis.total_applications);
    document.getElementById("kpiNoDiffSub").textContent =
        `${formatNumber(kpis.no_difficulty_cases)} with no recorded difficulty (TARGET = 0)`;

    document.getElementById("kpiDiffCases").textContent = formatNumber(kpis.payment_difficulty_cases);
    document.getElementById("kpiAvgCreditSub").textContent =
        `Avg Loan Credit Amount: ${formatCurrency(kpis.avg_credit_amount)}`;

    document.getElementById("kpiDiffRate").textContent = `${kpis.payment_difficulty_rate_pct.toFixed(2)}%`;
    const extText =
        kpis.avg_ext_score !== null
            ? `Avg EXT_SOURCE_MEAN: ${kpis.avg_ext_score.toFixed(3)}`
            : "EXT_SOURCE_MEAN unavailable for selection";
    document.getElementById("kpiExtScoreSub").textContent = extText;

    document.getElementById("activeSliceBadge").textContent =
        `Active Portfolio Slice: ${formatNumber(kpis.total_applications)} applications`;
}

function updateAllCharts(charts, portfolioRate) {
    // 1. Donut chart – Application distribution by TARGET
    const targetDist = charts.target_distribution;
    renderOrUpdateChart("chartTargetDonut", {
        type: "doughnut",
        data: {
            labels: targetDist.labels,
            datasets: [
                {
                    data: targetDist.counts,
                    backgroundColor: [COLORS.navyLight, COLORS.coral],
                    borderColor: "#ffffff",
                    borderWidth: 3,
                    hoverOffset: 6,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "64%",
            plugins: {
                legend: {
                    position: "bottom",
                    labels: {
                        boxWidth: 12,
                        padding: 14,
                        color: COLORS.navy,
                        font: { size: 11.5 },
                    },
                },
                tooltip: {
                    callbacks: {
                        label: (ctx) => {
                            const idx = ctx.dataIndex;
                            return ` ${formatNumber(targetDist.counts[idx])} (${targetDist.percentages[idx].toFixed(2)}%)`;
                        },
                    },
                },
            },
        },
    });

    // 2-8. Rate Bar Charts
    renderOrUpdateChart("chartContractType", createBarConfig(charts.by_contract_type, portfolioRate));
    renderOrUpdateChart("chartAgeGroup", createBarConfig(charts.by_age_group, portfolioRate));
    renderOrUpdateChart("chartEducation", createBarConfig(charts.by_education, portfolioRate));
    renderOrUpdateChart("chartOccupation", createBarConfig(charts.by_occupation, portfolioRate, true));
    renderOrUpdateChart("chartEmployment", createBarConfig(charts.by_employment, portfolioRate));
    renderOrUpdateChart("chartHousing", createBarConfig(charts.by_housing, portfolioRate));
    renderOrUpdateChart("chartExtScore", createBarConfig(charts.by_ext_score, portfolioRate));

    // 9. Comparison chart – Average loan amount for TARGET 0 and TARGET 1
    const loanComp = charts.loan_amount_comparison;
    renderOrUpdateChart("chartLoanComparison", {
        type: "bar",
        data: {
            labels: loanComp.labels,
            datasets: [
                {
                    label: "Average Loan Credit Amount",
                    data: loanComp.averages,
                    backgroundColor: [COLORS.navyLight, COLORS.gold],
                    borderRadius: 8,
                    maxBarThickness: 64,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (ctx) => {
                            const idx = ctx.dataIndex;
                            return [
                                ` Avg AMT_CREDIT: ${formatCurrency(loanComp.averages[idx])}`,
                                ` Applications: ${formatNumber(loanComp.counts[idx])}`,
                            ];
                        },
                    },
                },
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: COLORS.navy, font: { size: 11 } },
                },
                y: {
                    beginAtZero: true,
                    grid: { color: COLORS.grid },
                    ticks: {
                        color: COLORS.slate,
                        callback: (val) => formatCurrency(val),
                    },
                    title: {
                        display: true,
                        text: "Average AMT_CREDIT",
                        color: COLORS.navy,
                        font: { size: 11, weight: "600" },
                    },
                },
            },
        },
    });
}

function updateInsights(insights) {
    const container = document.getElementById("insightsGrid");
    container.innerHTML = "";
    insights.forEach((item) => {
        const card = document.createElement("article");
        card.className = "insight-card";
        card.innerHTML = `
            <div class="insight-top">
                <span class="insight-category"></span>
                <span class="insight-metric"></span>
            </div>
            <h3 class="insight-title"></h3>
            <p class="insight-desc"></p>
        `;
        card.querySelector(".insight-category").textContent = item.category;
        card.querySelector(".insight-metric").textContent = item.metric;
        card.querySelector(".insight-title").textContent = item.title;
        card.querySelector(".insight-desc").textContent = item.description;
        container.appendChild(card);
    });
}

function updateActiveFilterPills() {
    const strip = document.getElementById("activeFilterPills");
    const labels = {
        loan_type: "Loan Type",
        gender: "Gender",
        education: "Education",
        age_group: "Age Group",
        occupation: "Occupation",
    };

    const active = [];
    Object.entries(filterSelectors).forEach(([key, el]) => {
        if (el.value && el.value !== "All") {
            active.push({ label: labels[key], value: el.value });
        }
    });

    if (active.length === 0) {
        strip.classList.add("hidden");
        strip.innerHTML = "";
        return;
    }

    strip.classList.remove("hidden");
    strip.innerHTML = "";
    active.forEach((f) => {
        const pill = document.createElement("span");
        pill.className = "filter-pill";
        const strong = document.createElement("strong");
        strong.textContent = `${f.label}: `;
        pill.appendChild(strong);
        pill.appendChild(document.createTextNode(f.value));
        strip.appendChild(pill);
    });
}

async function refreshDashboard() {
    const loading = document.getElementById("loadingIndicator");
    loading.classList.remove("hidden");
    updateActiveFilterPills();

    const params = new URLSearchParams();
    Object.entries(filterSelectors).forEach(([key, el]) => {
        params.set(key, el.value);
    });

    try {
        const response = await fetch(`/api/dashboard-data?${params.toString()}`);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        const data = await response.json();
        updateKPIs(data.kpis);
        updateAllCharts(data.charts, data.kpis.payment_difficulty_rate_pct);
        updateInsights(data.insights);
    } catch (err) {
        console.error("Failed to fetch dashboard data:", err);
    } finally {
        loading.classList.add("hidden");
    }
}

function initSidebarNavigation() {
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const openBtn = document.getElementById("openSidebarBtn");
    const closeBtn = document.getElementById("closeSidebarBtn");
    const navLinks = document.querySelectorAll(".nav-link");

    const closeSidebar = () => {
        sidebar.classList.remove("open");
        overlay.classList.remove("active");
    };

    if (openBtn) {
        openBtn.addEventListener("click", () => {
            sidebar.classList.add("open");
            overlay.classList.add("active");
        });
    }
    if (closeBtn) closeBtn.addEventListener("click", closeSidebar);
    if (overlay) overlay.addEventListener("click", closeSidebar);

    navLinks.forEach((link) => {
        link.addEventListener("click", () => {
            navLinks.forEach((n) => n.classList.remove("active"));
            link.classList.add("active");
            closeSidebar();
        });
    });
}

document.addEventListener("DOMContentLoaded", () => {
    initSidebarNavigation();

    Object.values(filterSelectors).forEach((el) => {
        el.addEventListener("change", refreshDashboard);
    });

    document.getElementById("resetFiltersBtn").addEventListener("click", () => {
        Object.values(filterSelectors).forEach((el) => {
            el.value = "All";
        });
        refreshDashboard();
    });

    refreshDashboard();
});
