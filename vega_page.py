"""Vega Ecosystem Page - Options Positioning Dashboard."""

import streamlit as st
import pandas as pd
import altair as alt
import numpy as np


def apply_styles():
    """Apply custom CSS styles."""
    st.markdown("""
    <style>
        .subscript {
            font-size: 0.65em;
            vertical-align: sub;
            opacity: 0.6;
        }
        .centered-section {
            display: flex;
            flex-direction: column;
            align-items: center;
        }
        .centered-section h3 {
            margin-bottom: 0.5rem;
        }
        .params-row {
            display: flex;
            gap: 3rem;
            justify-content: center;
        }
        .param-item {
            text-align: center;
        }
        .param-label {
            font-size: 0.85rem;
            color: rgba(128, 128, 128, 0.9);
            margin-bottom: 0.25rem;
        }
        .param-value {
            font-size: 1.5rem;
            font-weight: 500;
        }
    </style>
    """, unsafe_allow_html=True)


def get_delta_color(value: float) -> str:
    """Return 'normal' for positive, 'inverse' for negative."""
    return "normal" if value >= 0 else "inverse"


# Mock data for demonstration - Flows vs Baseline
SINGLE_STOCK_COHORTS = [
    {"cohort": "Asset Managers", "vega": 245.3, "sigma": 1.85},
    {"cohort": "Hedge Funds", "vega": -182.7, "sigma": -2.34},
    {"cohort": "ETF", "vega": 89.4, "sigma": 0.67},
    {"cohort": "Exo", "vega": -156.2, "sigma": -1.12},
]

INDEX_COHORTS = [
    {"cohort": "Asset Managers", "vega": 512.8, "sigma": 2.41},
    {"cohort": "Hedge Funds", "vega": -423.5, "sigma": -1.89},
    {"cohort": "ETF", "vega": 167.2, "sigma": 1.23},
    {"cohort": "Exo", "vega": -289.1, "sigma": -0.78},
]

# Mock data for Vega Evolution stress test
SINGLE_STOCK_STRESS = [
    {"Cohort": "Asset Managers", "Baseline Vega": 245, "Stressed Vega": 312, "Change": 67},
    {"Cohort": "Hedge Funds", "Baseline Vega": -183, "Stressed Vega": -241, "Change": -58},
    {"Cohort": "ETF", "Baseline Vega": 89, "Stressed Vega": 134, "Change": 45},
    {"Cohort": "Exo", "Baseline Vega": -156, "Stressed Vega": -189, "Change": -33},
]

INDEX_STRESS = [
    {"Cohort": "Asset Managers", "Baseline Vega": 513, "Stressed Vega": 698, "Change": 185},
    {"Cohort": "Hedge Funds", "Baseline Vega": -424, "Stressed Vega": -567, "Change": -143},
    {"Cohort": "ETF", "Baseline Vega": 167, "Stressed Vega": 245, "Change": 78},
    {"Cohort": "Exo", "Baseline Vega": -289, "Stressed Vega": -356, "Change": -67},
]


def calculate_total(cohorts: list[dict]) -> dict:
    """Calculate total vega and aggregate sigma for a set of cohorts."""
    total_vega = sum(c["vega"] for c in cohorts)
    avg_sigma = sum(c["sigma"] for c in cohorts) / len(cohorts) if cohorts else 0
    return {"vega": total_vega, "sigma": avg_sigma}


def subscript_label(name: str, sub: str) -> str:
    """Create a label with subscript using HTML."""
    return f'{name}<span class="subscript">{sub}</span>'


def render_cohort_metrics(title: str, subscript: str, cohorts: list[dict]) -> None:
    """Render cohort metrics using native Streamlit components."""
    total = calculate_total(cohorts)

    st.subheader(title)

    # Create columns: Total + cohorts
    cols = st.columns(len(cohorts) + 1)

    # Total column (no subscript)
    with cols[0]:
        st.metric(
            label="Total",
            value=f"{total['vega']:,.0f}mm",
            delta=f"{total['sigma']:.1f}σ",
            delta_color=get_delta_color(total['sigma'])
        )

    # Cohort columns with subscript in label
    for i, cohort in enumerate(cohorts):
        with cols[i + 1]:
            st.markdown(subscript_label(cohort["cohort"], subscript), unsafe_allow_html=True)
            st.metric(
                label="",
                value=f"{cohort['vega']:,.0f}mm",
                delta=f"{cohort['sigma']:.1f}σ",
                delta_color=get_delta_color(cohort['sigma']),
                label_visibility="collapsed"
            )


def render_stress_table(title: str, subscript: str, data: list[dict]) -> None:
    """Render a stress test table using pandas dataframe."""
    # Sort by absolute change (descending)
    sorted_data = sorted(data, key=lambda x: abs(x["Change"]), reverse=True)

    # Build rows
    rows = []
    for d in sorted_data:
        rows.append({
            "Cohort": d["Cohort"],
            "Baseline Vega": d["Baseline Vega"],
            "Stressed Vega": d["Stressed Vega"],
            "Change": d["Change"],
        })

    # Calculate totals
    total_row = {
        "Cohort": "Total",
        "Baseline Vega": sum(d["Baseline Vega"] for d in data),
        "Stressed Vega": sum(d["Stressed Vega"] for d in data),
        "Change": sum(d["Change"] for d in data),
    }

    # Create dataframe with total first
    df = pd.DataFrame([total_row] + rows)

    st.subheader(title)

    # Style the dataframe
    def color_change(val):
        if isinstance(val, (int, float)):
            color = "green" if val >= 0 else "red"
            return f"color: {color}"
        return ""

    styled_df = df.style.applymap(color_change, subset=["Change"])
    st.dataframe(styled_df, use_container_width=True, hide_index=True)


def render_moneyness_chart() -> None:
    """Render the stress in moneyness space chart."""
    np.random.seed(42)
    moneyness_values = list(range(80, 121))  # 80% to 120%

    # Generate mock vega distribution (bell-curve centered around ATM)
    def generate_vega_dist(center=100, scale=50, peak=350):
        return [max(0, int(peak * np.exp(-0.5 * ((m - center) / 10) ** 2) + np.random.normal(0, scale * 0.1)))
                for m in moneyness_values]

    baseline_vega = generate_vega_dist(center=100, scale=50, peak=320)
    stressed_vega = generate_vega_dist(center=100, scale=50, peak=400)

    # Create long-form dataframe for Altair grouped bars
    moneyness_df = pd.DataFrame({
        "Moneyness": moneyness_values * 2,
        "Vega": baseline_vega + stressed_vega,
        "Type": ["Baseline"] * len(moneyness_values) + ["Stressed"] * len(moneyness_values)
    })

    # Create grouped bar chart with Altair
    chart = alt.Chart(moneyness_df).mark_bar().encode(
        x=alt.X("Moneyness:O", title="Moneyness (%)", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Vega:Q", title="Vega (mm)"),
        color=alt.Color("Type:N", scale=alt.Scale(domain=["Baseline", "Stressed"], range=["#4A90D9", "#E57373"])),
        xOffset="Type:N"
    ).properties(
        height=400
    )

    st.altair_chart(chart, use_container_width=True)


def render_page():
    """Render the full Vega Ecosystem page."""
    apply_styles()

    st.title("Vega Ecosystem")

    # --- Flows vs Baseline Section ---
    st.header("Flows vs. Baseline")

    render_cohort_metrics("Single Stock", "SS", SINGLE_STOCK_COHORTS)
    st.divider()
    render_cohort_metrics("Index", "I", INDEX_COHORTS)

    # --- Vega Evolution Section ---
    st.header("Vega Evolution in (Time, Spot, Vol)")

    # Centered subtitle and params together
    st.markdown("""
    <div class="centered-section">
        <h3>Stress Parameters</h3>
        <div class="params-row">
            <div class="param-item">
                <div class="param-label">Time</div>
                <div class="param-value">+5d</div>
            </div>
            <div class="param-item">
                <div class="param-label">Spot</div>
                <div class="param-value">-2%</div>
            </div>
            <div class="param-item">
                <div class="param-label">Vol</div>
                <div class="param-value">+3pts</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Stress test tables side by side
    table_cols = st.columns(2)

    with table_cols[0]:
        render_stress_table("Single Stock", "SS", SINGLE_STOCK_STRESS)

    with table_cols[1]:
        render_stress_table("Index", "I", INDEX_STRESS)

    st.divider()

    # --- Stress in Moneyness Space Section ---
    st.header("Stress in Moneyness Space")
    render_moneyness_chart()
