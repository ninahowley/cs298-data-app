import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Instagram Typology Exploration", layout="wide")


@st.cache_data
def load_data():
    df = pd.read_csv("data/cleaned_data.csv", encoding="utf-8")
    for col in [
        "account_nature",
        "account_category",
        "account_typology",
        "account_ideology",
    ]:
        df[col] = df[col].fillna("unknown").astype(str).str.lower().str.strip()
    df["device_ideology"] = df["device_ideology"].fillna("unknown").astype(str).str.lower().str.strip()
    df = df[(df["account_ideology"] != "unknown") & (df["account_category"] != ("UNKNOWN" or "unknown"))]
    return df


data_df = load_data()

# --- Color Scheme & Y-Axis Order ---
TYPOLOGY_COLORS = {
    "leftward progressive": "#174d79",
    "loyal liberal": "#12689b",
    "left-out left": "#5a7dbe",
    "order and opportunity left": "#61a9bf",
    "tuned-out middle": "#cebf48",
    "pragmatic and polite right": "#ce703f",
    "unconventional right": "#f18878",
    "faith first conservative": "#c13c29",
    "no apologies right": "#912e20",
    "not applicable": "#747474",
}

TYPOLOGY_ORDER = list(TYPOLOGY_COLORS.keys())

IDEOLOGY_COLORS = {
    "left": "#174d79",
    "center-left": "#5a7dbe",
    "center": "#cebf48",
    "moderate": "#cebf48",
    "center-right": "#ce703f",
    "right": "#912e20",
    "non-political": "#747474",
    "not applicable": "#747474",
}

# --- Sidebar Controls ---
st.sidebar.header("Filters")

show_non_political = st.sidebar.toggle(
    "Include non-political accounts", value=False
)

all_categories = sorted(data_df["account_category"].unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Account Categories", options=all_categories, default=all_categories
)

all_ideologies = sorted(data_df["account_ideology"].unique().tolist())
selected_ideologies = st.sidebar.multiselect(
    "Account Ideology", options=all_ideologies, default=all_ideologies
)

color_by = st.sidebar.radio(
    "Color Dots By",
    options=["account_ideology", "account_typology"],
    index=0,
    format_func=lambda x: x.replace("_", " ").title(),
)

# --- Filter Logic ---
filtered_df = data_df[
    (data_df["account_category"].isin(selected_categories))
    & (data_df["account_ideology"].isin(selected_ideologies))
]

if not show_non_political:
    filtered_df = filtered_df[
        (filtered_df["account_nature"] != "non-political")
        & (filtered_df["account_ideology"] != "non-political")
    ]

active_typology_order = [
    t for t in TYPOLOGY_ORDER if show_non_political or t != "not applicable"
]
extra_typologies = sorted(
    set(filtered_df["account_typology"].unique()) - set(TYPOLOGY_ORDER)
)
active_typology_order.extend(extra_typologies)

# --- Main Title & Top Raw Data Expander ---
st.title("Instagram Typology Exploration")

with st.expander("View Raw Data", expanded=False):
    st.write(
        "The following columns are LLM labels by Qwen: account_category, account_typology, account_ideology, typology_justification, typology_certainty, and account_summary."
    )
    st.dataframe(filtered_df, use_container_width=True)

# --- Primary Timeline Charts ---
def render_ideology_chart(df_subset, title):
    if df_subset.empty:
        st.info(f"No data available for {title} with current filters.")
        return

    color_map = (
        TYPOLOGY_COLORS if color_by == "account_typology" else IDEOLOGY_COLORS
    )

    fig = px.strip(
        df_subset,
        x="relative_capture_time",
        y="account_typology",
        color=color_by,
        color_discrete_map=color_map,
        category_orders={
            "account_typology": active_typology_order,
            "account_ideology": list(IDEOLOGY_COLORS.keys()),
        },
        hover_data=[
            "account",
            "device_id",
            "account_category",
            "account_ideology",
            "typology_certainty",
            "account_summary",
        ],
        stripmode="overlay",
    )

    fig.update_traces(
        jitter=0.35, marker=dict(size=7, opacity=0.8), selector=dict(type="box")
    )

    fig.update_layout(
        title=title,
        xaxis_title="Relative Capture Time",
        yaxis_title="Account Typology",
        legend_title=color_by.replace("_", " ").title(),
        height=max(380, len(active_typology_order) * 42),
        margin=dict(l=20, r=20, t=40, b=20),
        plot_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eeeeee")
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#eeeeee",
        categoryorder="array",
        categoryarray=active_typology_order,
    )

    st.plotly_chart(fig, use_container_width=True)


left_df = filtered_df[filtered_df["device_ideology"] == "left"]
right_df = filtered_df[filtered_df["device_ideology"] == "right"]

render_ideology_chart(left_df, "Device Ideology: Left")
render_ideology_chart(right_df, "Device Ideology: Right")

# --- Additional Exploration Expanders ---

# 1. Proportional Distribution Comparison
with st.expander("Typology & Ideology Share (Left vs. Right Devices)", expanded=False):
    if filtered_df.empty:
        st.info("No data available with current filters.")
    else:
        col1, col2 = st.columns([3, 1])
        with col2:
            norm_mode = st.radio(
                "Metric",
                options=["Percentage (%)", "Raw Count"],
                index=0,
                key="dist_metric",
            )

        dist_df = (
            filtered_df.groupby(["device_ideology", "account_typology"])
            .size()
            .reset_index(name="count")
        )
        if norm_mode == "Percentage (%)":
            dist_df["value"] = dist_df.groupby("device_ideology")["count"].transform(
                lambda x: (x / x.sum()) * 100
            )
            x_label = "Share of Captured Accounts (%)"
        else:
            dist_df["value"] = dist_df["count"]
            x_label = "Account Appearances"

        fig_bar = px.bar(
            dist_df,
            x="value",
            y="device_ideology",
            color="account_typology",
            orientation="h",
            color_discrete_map=TYPOLOGY_COLORS,
            category_orders={
                "account_typology": active_typology_order,
                "device_ideology": ["left", "right"],
            },
            labels={"value": x_label, "device_ideology": "Device Ideology"},
        )
        fig_bar.update_layout(
            barmode="stack",
            height=260,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white",
            legend_title="Account Typology",
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# 2. Category x Typology Heatmap
with st.expander("Category vs. Typology Matrix", expanded=False):
    if filtered_df.empty:
        st.info("No data available with current filters.")
    else:
        device_choice = st.radio(
            "Device Group",
            options=["All Filtered", "Left Devices", "Right Devices"],
            horizontal=True,
            key="heatmap_device",
        )
        hm_df = filtered_df
        if device_choice == "Left Devices":
            hm_df = left_df
        elif device_choice == "Right Devices":
            hm_df = right_df

        if hm_df.empty:
            st.info("No data for selected device group.")
        else:
            ct = pd.crosstab(hm_df["account_typology"], hm_df["account_category"])
            ct = ct.reindex(
                [t for t in active_typology_order if t in ct.index]
            )
            fig_hm = px.imshow(
                ct,
                text_auto=True,
                aspect="auto",
                color_continuous_scale="Blues",
                labels=dict(
                    x="Account Category",
                    y="Account Typology",
                    color="Appearances",
                ),
            )
            fig_hm.update_layout(
                height=max(350, len(ct) * 38),
                margin=dict(l=20, r=20, t=20, b=20),
            )
            st.plotly_chart(fig_hm, use_container_width=True)

# 3. Top Accounts & LLM Justification Inspector
with st.expander("Account Leaderboard & LLM Justification Inspector", expanded=False):
    if filtered_df.empty:
        st.info("No data available with current filters.")
    else:
        search_col, cert_col = st.columns([2, 1])
        with search_col:
            account_query = st.text_input(
                "Search account handle or summary keyword", ""
            ).strip().lower()
        with cert_col:
            # Handle numeric or categorical certainty gracefully
            cert_values = sorted(
                filtered_df["typology_certainty"].dropna().unique().tolist()
            )
            selected_cert = st.multiselect(
                "Filter by Typology Certainty",
                options=cert_values,
                default=cert_values,
            )

        inspect_df = filtered_df[
            filtered_df["typology_certainty"].isin(selected_cert)
        ]
        if account_query:
            inspect_df = inspect_df[
                inspect_df["account"].str.lower().str.contains(account_query, na=False)
                | inspect_df["account_summary"]
                .str.lower()
                .str.contains(account_query, na=False)
            ]

        summary_table = (
            inspect_df.groupby(
                [
                    "account",
                    "account_typology",
                    "account_ideology",
                    "account_category",
                    "typology_certainty",
                    "typology_justification",
                    "account_summary",
                ],
                dropna=False,
            )
            .agg(
                total_appearances=("device_id", "count"),
                left_device_hits=(
                    "device_ideology",
                    lambda s: (s == "left").sum(),
                ),
                right_device_hits=(
                    "device_ideology",
                    lambda s: (s == "right").sum(),
                ),
            )
            .reset_index()
            .sort_values("total_appearances", ascending=False)
        )

        st.dataframe(
            summary_table[
                [
                    "account",
                    "total_appearances",
                    "left_device_hits",
                    "right_device_hits",
                    "account_typology",
                    "account_ideology",
                    "account_category",
                    "typology_certainty",
                    "typology_justification",
                    "account_summary",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

# 4. Single Device Trajectory Inspector
with st.expander("Single Device Session Trajectory", expanded=False):
    available_devices = sorted(filtered_df["device_id"].dropna().unique().tolist())
    if not available_devices:
        st.info("No devices available with current filters.")
    else:
        selected_device = st.selectbox(
            "Select Device ID",
            options=available_devices,
            format_func=lambda d: f"Device {d} ({data_df.loc[data_df['device_id'] == d, 'device_ideology'].iloc[0]})",
        )
        dev_df = filtered_df[filtered_df["device_id"] == selected_device].sort_values(
            "relative_capture_time"
        )

        fig_dev = px.scatter(
            dev_df,
            x="relative_capture_time",
            y="account_typology",
            color="account_typology",
            color_discrete_map=TYPOLOGY_COLORS,
            category_orders={"account_typology": active_typology_order},
            hover_data=["account", "account_category", "typology_justification"],
        )
        fig_dev.update_traces(marker=dict(size=10))
        fig_dev.update_layout(
            height=max(320, len(active_typology_order) * 36),
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white",
            showlegend=False,
            xaxis_title="Relative Capture Time",
            yaxis_title="Account Typology",
        )
        fig_dev.update_xaxes(showgrid=True, gridcolor="#eeeeee")
        fig_dev.update_yaxes(
            showgrid=True,
            gridcolor="#eeeeee",
            categoryorder="array",
            categoryarray=active_typology_order,
        )
        st.plotly_chart(fig_dev, use_container_width=True)