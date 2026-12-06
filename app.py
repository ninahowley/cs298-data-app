import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Instagram Ideology Exploration", layout="wide")


@st.cache_data
def load_data():
    df = pd.read_csv("data/cleaned_data.csv", encoding="utf-8")
    for col in [
        "account_category",
        "account_ideology",
        "device_ideology",
    ]:
        if col in df.columns:
            df[col] = df[col].fillna("unknown").astype(str).str.lower().str.strip()

    df = df[
        (df["account_ideology"] != "unknown")
        & (df["account_category"] != "unknown")
    ].copy()

    df = df.sort_values("relative_capture_time").reset_index(drop=True)

    if "ideology_relative_capture_time" not in df.columns:
        df["ideology_relative_capture_time"] = (
            df.groupby("device_ideology").cumcount() + 1
        )

    if "device_relative_capture_time" not in df.columns:
        df["device_relative_capture_time"] = (
            df.groupby("device_id").cumcount() + 1
        )

    return df


data_df = load_data()

# --- Color Scheme & Y-Axis Order ---
IDEOLOGY_COLORS = {
    "left": "#5b8ae2",
    "moderate": "#9e9e9e",
    "right": "#e25b5b",
    "not applicable": "#747474",
}

IDEOLOGY_ORDER = [
    "left",
    "moderate",
    "right",
    "not applicable",
]

NON_POLITICAL_VALUES = {"non-political", "not applicable"}
ALL_CATEGORIES = sorted(data_df["account_category"].unique().tolist())
ALL_IDEOLOGIES = sorted(data_df["account_ideology"].unique().tolist())


# --- Global Styling & Fixed Top Navbar ---
st.markdown(
    """
    <style>
    html {
        scroll-behavior: smooth;
    }
    header[data-testid="stHeader"] {
        background: transparent !important;
        pointer-events: none;
    }
    header[data-testid="stHeader"] * {
        pointer-events: auto;
    }
    .block-container {
        padding-top: 4.5rem;
        padding-bottom: 4rem;
        max-width: 1440px;
    }
    .top-navbar {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 999990;
        background-color: #f8fafc;
        padding: 0.65rem 7rem 0.65rem 2rem;
        border-bottom: 2px solid #cbd5e1;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 0.75rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    .nav-links {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.5rem;
    }
    .top-navbar a {
        text-decoration: none;
        color: #1e293b;
        background-color: #ffffff;
        padding: 0.42rem 0.9rem;
        border-radius: 4px;
        font-size: 0.875rem;
        font-weight: 600;
        border: 1px solid #cbd5e1;
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }
    .block-container {
        padding-top: 4.5rem;
        padding-bottom: 4rem;
        max-width: 1440px;
    }
    .top-navbar {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 999990;
        background-color: #f8fafc;
        padding: 0.55rem 7.5rem 0.55rem 1.5rem;
        border-bottom: 2px solid #cbd5e1;
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
    }
    .nav-links {
        display: flex;
        flex-wrap: nowrap;
        align-items: center;
        gap: 0.4rem;
        flex-shrink: 0;
    }
    .top-navbar a {
        text-decoration: none;
        color: #1e293b;
        background-color: #ffffff;
        padding: 0.38rem 0.7rem;
        border-radius: 4px;
        font-size: 0.82rem;
        font-weight: 600;
        white-space: nowrap;
        border: 1px solid #cbd5e1;
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }
    .top-navbar a:hover {
        background-color: #e2e8f0;
        color: #0f172a;
        border-color: #94a3b8;
    }
    .nav-note {
        margin-left: auto;
        text-align: right;
        font-size: 0.74rem;
        color: #475569;
        line-height: 1.25;
        max-width: 300px;
    }
    .section-anchor {
        scroll-margin-top: 4.75rem;
    }
    .bold-divider {
        border: none;
        border-top: 3px solid #cbd5e1;
        margin: 3rem 0 2.5rem 0;
    }
    h2 {
        color: #0f172a;
        letter-spacing: -0.01em;
        padding-bottom: 0.5rem;
    }
    /* Force neutral slate grey across all filter cards, tags, pills, and radio controls */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #f8fafc !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
    }
    [data-baseweb="tag"] {
        background-color: #475569 !important;
        color: #ffffff !important;
    }
    [data-baseweb="tag"] span, [data-baseweb="tag"] svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }
    [data-baseweb="radio"] input {
        accent-color: #475569 !important;
    }
    button[kind="pillsActive"] {
        background-color: #475569 !important;
        border-color: #475569 !important;
        color: #ffffff !important;
    }
    </style>

    <div class="top-navbar">
        <div class="nav-links">
            <a href="#timeline">1. Ideology Timeline</a>
            <a href="#ideology-share">2. Ideology Share</a>
            <a href="#category-matrix">3. Category Matrix</a>
            <a href="#device-trajectory">4. Device Trajectory</a>
            <a href="#leaderboard">5. Account Leaderboard</a>
            <a href="#raw-data">6. Raw Data</a>
        </div>
        <div class="nav-note">
            Note: account category and ideology are labelled by Qwen2.5-14B-Instruct-AWQ. Accounts labeled 'left' or 'right' have a 90.63% agreement with human annotators.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

def section_divider():
    st.markdown('<hr class="bold-divider">', unsafe_allow_html=True)


# --- Helper: Compact Grey Left Filter Panel ---
def render_filter_panel(
    key_prefix,
    single_select_fn=None,
    default_non_political=False,
    default_moderate=False,
):
    """
    Renders toggles + optional section-specific single-select controls at top,
    followed by compact Account Ideology pills and a Category selector popover.
    """
    show_np = st.toggle(
        "Include non-political / N/A",
        value=default_non_political,
        key=f"{key_prefix}_np",
    )
    show_mod = st.toggle(
        "Include moderate",
        value=default_moderate,
        key=f"{key_prefix}_mod",
    )

    extra_result = None
    if single_select_fn is not None:
        extra_result = single_select_fn()

    st.markdown("---")

    visible_ideologies = [
        i
        for i in ALL_IDEOLOGIES
        if (show_np or i not in NON_POLITICAL_VALUES)
        and (show_mod or i != "moderate")
    ]
    sel_ideos = st.pills(
        "Account Ideology",
        options=visible_ideologies,
        default=visible_ideologies,
        selection_mode="multi",
        key=f"{key_prefix}_ideos",
    )
    if sel_ideos is None:
        sel_ideos = []

    with st.popover("Select Account Categories", use_container_width=True):
        c_all, c_none = st.columns(2)
        if c_all.button("Select All", key=f"{key_prefix}_cat_all", use_container_width=True):
            st.session_state[f"{key_prefix}_cats"] = ALL_CATEGORIES
        if c_none.button("Clear", key=f"{key_prefix}_cat_none", use_container_width=True):
            st.session_state[f"{key_prefix}_cats"] = []

        sel_cats = st.multiselect(
            "Categories",
            options=ALL_CATEGORIES,
            default=ALL_CATEGORIES,
            key=f"{key_prefix}_cats",
            label_visibility="collapsed",
        )

    st.caption(f"{len(sel_cats)} of {len(ALL_CATEGORIES)} categories selected")

    excluded = set()
    if not show_np:
        excluded.update(NON_POLITICAL_VALUES)
    if not show_mod:
        excluded.add("moderate")

    sub_df = data_df[
        (data_df["account_category"].isin(sel_cats))
        & (data_df["account_ideology"].isin(sel_ideos))
        & (~data_df["account_ideology"].isin(excluded))
    ]

    active_order = [
        i
        for i in IDEOLOGY_ORDER
        if i not in excluded and i in sub_df["account_ideology"].unique()
    ]
    extra = sorted(set(sub_df["account_ideology"].unique()) - set(IDEOLOGY_ORDER))
    active_order.extend(extra)

    if not active_order:
        active_order = [i for i in IDEOLOGY_ORDER if i not in excluded]

    return sub_df, active_order, extra_result


st.title("Instagram Ideology Exploration")

# ==============================================================================
# 1. PRIMARY IDEOLOGY TIMELINE
# ==============================================================================
st.markdown('<div id="timeline" class="section-anchor"></div>', unsafe_allow_html=True)
st.header("1. Ideology Exposure Timeline (Left vs. Right Devices)")

col_f1, col_v1 = st.columns([1, 3.2], gap="large")

with col_f1:
    with st.container(border=True):
        tl_df, tl_order, color_by = render_filter_panel(
            "timeline",
            single_select_fn=lambda: st.radio(
                "Color Dots By",
                options=["account_ideology", "account_category"],
                index=0,
                format_func=lambda x: x.replace("_", " ").title(),
                key="timeline_color_by",
            ),
        )


def render_ideology_chart(df_subset, title, active_order, color_col):
    if df_subset.empty:
        st.info(f"No data available for {title} with current filters.")
        return

    color_map = IDEOLOGY_COLORS if color_col == "account_ideology" else None

    fig = px.strip(
        df_subset,
        x="ideology_relative_capture_time",
        y="account_ideology",
        color=color_col,
        color_discrete_map=color_map,
        category_orders={
            "account_ideology": active_order,
            "account_category": ALL_CATEGORIES,
        },
        hover_data=[
            "account",
            "id",
            "device_id",
            "captured_at",
            "account_category",
            "account_ideology",
            "qwen_certainty",
        ],
        stripmode="overlay",
    )

    fig.update_traces(
        jitter=0.35, marker=dict(size=7, opacity=0.8), selector=dict(type="box")
    )

    fig.update_layout(
        title=title,
        xaxis_title="Relative Capture Time",
        yaxis_title="Account Ideology",
        legend_title=color_col.replace("_", " ").title(),
        height=max(340, len(active_order) * 46),
        margin=dict(l=20, r=20, t=40, b=20),
        plot_bgcolor="white",
    )
    fig.update_xaxes(showgrid=True, gridcolor="#eeeeee")
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#eeeeee",
        categoryorder="array",
        categoryarray=active_order,
    )

    st.plotly_chart(fig, use_container_width=True)


with col_v1:
    render_ideology_chart(
        tl_df[tl_df["device_ideology"] == "left"],
        "Device Ideology: Left",
        tl_order,
        color_by,
    )
    render_ideology_chart(
        tl_df[tl_df["device_ideology"] == "right"],
        "Device Ideology: Right",
        tl_order,
        color_by,
    )

section_divider()

# ==============================================================================
# 2. PROPORTIONAL DISTRIBUTION COMPARISON
# ==============================================================================
st.markdown('<div id="ideology-share" class="section-anchor"></div>', unsafe_allow_html=True)
st.header("2. Ideology Share (Left vs. Right Devices)")

col_f2, col_v2 = st.columns([1, 3.2], gap="large")


def render_share_controls():
    metric = st.radio(
        "Metric",
        options=["Percentage (%)", "Raw Count"],
        index=0,
        key="dist_metric",
    )
    color_col = st.radio(
        "Color Bars By",
        options=["account_ideology", "account_category"],
        index=0,
        format_func=lambda x: x.replace("_", " ").title(),
        key="share_color_by",
    )
    return metric, color_col


with col_f2:
    with st.container(border=True):
        share_df, share_order, (norm_mode, share_color_by) = render_filter_panel(
            "share",
            single_select_fn=render_share_controls,
        )

with col_v2:
    if share_df.empty:
        st.info("No data available with current filters.")
    else:
        dist_df = (
            share_df.groupby(["device_ideology", share_color_by])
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

        color_map = IDEOLOGY_COLORS if share_color_by == "account_ideology" else None

        fig_bar = px.bar(
            dist_df,
            x="value",
            y="device_ideology",
            color=share_color_by,
            orientation="h",
            color_discrete_map=color_map,
            category_orders={
                "account_ideology": share_order,
                "account_category": ALL_CATEGORIES,
                "device_ideology": ["left", "right"],
            },
            labels={"value": x_label, "device_ideology": "Device Ideology"},
        )
        fig_bar.update_layout(
            barmode="stack",
            height=320,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white",
            legend_title=share_color_by.replace("_", " ").title(),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

section_divider()

# ==============================================================================
# 3. CATEGORY X IDEOLOGY HEATMAP
# ==============================================================================
st.markdown('<div id="category-matrix" class="section-anchor"></div>', unsafe_allow_html=True)
st.header("3. Category vs. Ideology Matrix")

col_f3, col_v3 = st.columns([1, 3.2], gap="large")

with col_f3:
    with st.container(border=True):
        hm_base_df, hm_order, device_choice = render_filter_panel(
            "heatmap",
            single_select_fn=lambda: st.radio(
                "Device Group",
                options=["All Filtered", "Left Devices", "Right Devices"],
                key="heatmap_device",
            ),
        )

with col_v3:
    hm_df = hm_base_df
    if device_choice == "Left Devices":
        hm_df = hm_base_df[hm_base_df["device_ideology"] == "left"]
    elif device_choice == "Right Devices":
        hm_df = hm_base_df[hm_base_df["device_ideology"] == "right"]

    if hm_df.empty:
        st.info("No data for selected device group and filters.")
    else:
        ct = pd.crosstab(hm_df["account_ideology"], hm_df["account_category"])
        ct = ct.reindex([i for i in hm_order if i in ct.index])
        fig_hm = px.imshow(
            ct,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Blues",
            labels=dict(
                x="Account Category",
                y="Account Ideology",
                color="Appearances",
            ),
        )
        fig_hm.update_layout(
            height=max(360, len(ct) * 48),
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig_hm, use_container_width=True)

section_divider()

# ==============================================================================
# 4. SINGLE DEVICE SESSION TRAJECTORY
# ==============================================================================
st.markdown('<div id="device-trajectory" class="section-anchor"></div>', unsafe_allow_html=True)
st.header("4. Single Device Session Trajectory")

col_f4, col_v4 = st.columns([1, 3.2], gap="large")

all_available_devices = sorted(data_df["device_id"].dropna().unique().tolist())


def render_trajectory_controls():
    dev = (
        st.selectbox(
            "Select Device ID",
            options=all_available_devices,
            format_func=lambda d: f"Device {d} ({data_df.loc[data_df['device_id'] == d, 'device_ideology'].iloc[0]})",
            key="traj_device_select",
        )
        if all_available_devices
        else None
    )
    color_col = st.radio(
        "Color Dots By",
        options=["account_ideology", "account_category"],
        index=0,
        format_func=lambda x: x.replace("_", " ").title(),
        key="traj_color_by",
    )
    return dev, color_col


with col_f4:
    with st.container(border=True):
        traj_df, traj_order, (selected_device, traj_color_by) = render_filter_panel(
            "trajectory",
            single_select_fn=render_trajectory_controls,
        )

with col_v4:
    dev_df = (
        traj_df[traj_df["device_id"] == selected_device].sort_values(
            "device_relative_capture_time"
        )
        if selected_device is not None
        else pd.DataFrame()
    )

    if dev_df.empty:
        st.info("No trajectory data available for this device with current filters.")
    else:
        color_map = IDEOLOGY_COLORS if traj_color_by == "account_ideology" else None

        fig_dev = px.scatter(
            dev_df,
            x="device_relative_capture_time",
            y="account_ideology",
            color=traj_color_by,
            color_discrete_map=color_map,
            category_orders={
                "account_ideology": traj_order,
                "account_category": ALL_CATEGORIES,
            },
            hover_data=["account", "id", "captured_at", "account_category", "qwen_certainty"],
        )
        fig_dev.update_traces(marker=dict(size=10))
        fig_dev.update_layout(
            height=max(360, len(traj_order) * 48),
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor="white",
            showlegend=(traj_color_by == "account_category"),
            legend_title=traj_color_by.replace("_", " ").title(),
            xaxis_title="Device Relative Capture Time",
            yaxis_title="Account Ideology",
        )
        fig_dev.update_xaxes(showgrid=True, gridcolor="#eeeeee")
        fig_dev.update_yaxes(
            showgrid=True,
            gridcolor="#eeeeee",
            categoryorder="array",
            categoryarray=traj_order,
        )
        st.plotly_chart(fig_dev, use_container_width=True)

section_divider()

# ==============================================================================
# 5. TOP ACCOUNTS & QWEN LABEL INSPECTOR
# ==============================================================================
st.markdown('<div id="leaderboard" class="section-anchor"></div>', unsafe_allow_html=True)
st.header("5. Account Leaderboard & Qwen Label Inspector")

col_f5, col_v5 = st.columns([1, 3.2], gap="large")

with col_f5:
    with st.container(border=True):
        lb_df, _, account_query = render_filter_panel(
            "leaderboard",
            single_select_fn=lambda: st.text_input("Search handle or ID", "", key="lb_search")
            .strip()
            .lower(),
        )
        cert_series = data_df["qwen_certainty"].fillna("Unlabeled").astype(str)
        cert_values = sorted(cert_series.unique().tolist())
        selected_cert = st.pills(
            "Qwen Certainty",
            options=cert_values,
            default=cert_values,
            selection_mode="multi",
            key="lb_cert",
        )
        if selected_cert is None:
            selected_cert = []

with col_v5:
    if lb_df.empty:
        st.info("No data available with current filters.")
    else:
        inspect_df = lb_df.copy()
        inspect_df["qwen_certainty_display"] = (
            inspect_df["qwen_certainty"].fillna("Unlabeled").astype(str)
        )
        inspect_df = inspect_df[
            inspect_df["qwen_certainty_display"].isin(selected_cert)
        ]

        if account_query:
            inspect_df = inspect_df[
                inspect_df["account"].astype(str).str.lower().str.contains(account_query, na=False)
                | inspect_df["id"].astype(str).str.lower().str.contains(account_query, na=False)
            ]

        summary_table = (
            inspect_df.groupby(
                [
                    "account",
                    "id",
                    "account_ideology",
                    "account_category",
                    "qwen_certainty_display",
                ],
                dropna=False,
            )
            .agg(
                total_appearances=("device_id", "count"),
                left_device_hits=("device_ideology", lambda s: (s == "left").sum()),
                right_device_hits=("device_ideology", lambda s: (s == "right").sum()),
            )
            .reset_index()
            .rename(columns={"qwen_certainty_display": "qwen_certainty"})
            .sort_values("total_appearances", ascending=False)
        )

        st.dataframe(
            summary_table[
                [
                    "account",
                    "id",
                    "total_appearances",
                    "left_device_hits",
                    "right_device_hits",
                    "account_ideology",
                    "account_category",
                    "qwen_certainty",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

section_divider()

# ==============================================================================
# 6. RAW DATA TABLE
# ==============================================================================
st.markdown('<div id="raw-data" class="section-anchor"></div>', unsafe_allow_html=True)
st.header("6. Raw Data")

col_f6, col_v6 = st.columns([1, 3.2], gap="large")

with col_f6:
    with st.container(border=True):
        raw_df, _, _ = render_filter_panel("raw")

with col_v6:
    st.dataframe(raw_df, use_container_width=True)