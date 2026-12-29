
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================================
# 1. PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed" /
    "jabalpur_site_suitability.csv"
)

MAP_FILE = (
    BASE_DIR / "outputs" /
    "jabalpur_ev_smartmap.html"
)

# =========================================
# 2. PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Jabalpur EV SmartMap Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================
# 3. THEME SELECTOR
# =========================================

if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Light Mode"

st.sidebar.header("🎨 Appearance")

theme_mode = st.sidebar.radio(
    "Choose Dashboard Theme",
    ["Light Mode", "Dark Mode"],
    key="theme_mode"
)

is_dark = theme_mode == "Dark Mode"

# Theme colours

if is_dark:

    background_color = "#0E1117"
    text_color = "#FAFAFA"
    card_color = "#1E293B"
    border_color = "#334155"
    plotly_template = "plotly_dark"
    map_style = "carto-darkmatter"

else:

    background_color = "#FFFFFF"
    text_color = "#262730"
    card_color = "#F0F2F6"
    border_color = "#DCE0E5"
    plotly_template = "plotly_white"
    map_style = "open-street-map"

# =========================================
# 4. DYNAMIC CSS STYLING
# =========================================

st.markdown(
    f"""
    <style>

    .stApp {{
        background-color: {background_color};
        color: {text_color};
    }}

    [data-testid="stSidebar"] {{
        background-color: {card_color};
    }}

    [data-testid="stMetric"] {{
        background-color: {card_color};
        border: 1px solid {border_color};
        padding: 16px;
        border-radius: 12px;
    }}

    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {{
        color: {text_color};
    }}

    h1, h2, h3, h4, p, label {{
        color: {text_color};
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid {border_color};
        border-radius: 10px;
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# =========================================
# 5. LOAD DATA
# =========================================

@st.cache_data
def load_data():

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    data = pd.read_csv(INPUT_FILE)

    numeric_columns = [
        "latitude",
        "longitude",
        "suitability_score",
        "site_rank"
    ]

    for col in numeric_columns:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    required_columns = [
        "latitude",
        "longitude",
        "suitability_score",
        "site_rank",
        "site_type",
        "amenity",
        "suitability_category"
    ]

    for col in required_columns:
        if col not in data.columns:
            raise ValueError(
                f"Missing column: {col}"
            )

    data = data.dropna(
        subset=[
            "latitude",
            "longitude",
            "suitability_score",
            "site_rank"
        ]
    ).copy()

    return data


try:
    df = load_data()

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# =========================================
# 6. DASHBOARD HEADER
# =========================================

st.title("⚡ Jabalpur EV SmartMap Dashboard")

st.subheader(
    "Electric Vehicle Charging Station "
    "Site Suitability Analysis"
)

st.markdown(
    """
    Interactive GIS-based dashboard for analysing
    potential EV charging station locations in Jabalpur.
    """
)

st.divider()

# =========================================
# 7. SIDEBAR FILTERS
# =========================================

st.sidebar.header("🔎 Data Filters")

site_types = sorted(
    df["site_type"].dropna().unique().tolist()
)

selected_types = st.sidebar.multiselect(
    "Select Site Type",
    site_types,
    default=site_types
)

categories = sorted(
    df["suitability_category"]
    .dropna()
    .unique()
    .tolist()
)

selected_categories = st.sidebar.multiselect(
    "Select Priority",
    categories,
    default=categories
)

filtered_df = df[
    (df["site_type"].isin(selected_types)) &
    (df["suitability_category"].isin(selected_categories))
].copy()

# =========================================
# 8. KPI CARDS
# =========================================

st.subheader("📊 Key Performance Indicators")

total_sites = len(filtered_df)

fuel_count = (
    filtered_df["amenity"]
    .astype(str)
    .str.lower()
    .eq("fuel")
    .sum()
)

parking_count = (
    filtered_df["amenity"]
    .astype(str)
    .str.lower()
    .eq("parking")
    .sum()
)

average_score = (
    filtered_df["suitability_score"].mean()
    if total_sites > 0 else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Candidate Sites",
    total_sites
)

col2.metric(
    "Fuel Stations",
    int(fuel_count)
)

col3.metric(
    "Parking Locations",
    int(parking_count)
)

col4.metric(
    "Average Suitability Score",
    f"{average_score:.1f}"
)

st.divider()

# =========================================
# 9. SUITABILITY ANALYSIS
# =========================================

st.subheader("📈 Suitability Analysis")

if filtered_df.empty:

    st.warning(
        "No locations match the selected filters."
    )

else:

    col1, col2 = st.columns(2)

    # Site Type Distribution

    with col1:

        type_counts = (
            filtered_df["site_type"]
            .value_counts()
            .reset_index()
        )

        type_counts.columns = [
            "Site Type",
            "Count"
        ]

        fig_type = px.pie(
            type_counts,
            names="Site Type",
            values="Count",
            title="Site Type Distribution",
            hole=0.4,
            template=plotly_template
        )

        st.plotly_chart(
            fig_type,
            use_container_width=True
        )

    # Priority Distribution

    with col2:

        priority_counts = (
            filtered_df["suitability_category"]
            .value_counts()
            .reset_index()
        )

        priority_counts.columns = [
            "Priority",
            "Count"
        ]

        fig_priority = px.bar(
            priority_counts,
            x="Priority",
            y="Count",
            color="Priority",
            title="Priority Distribution",
            text="Count",
            template=plotly_template
        )

        st.plotly_chart(
            fig_priority,
            use_container_width=True
        )

    # Score and Rank Charts

    col3, col4 = st.columns(2)

    with col3:

        score_counts = (
            filtered_df["suitability_score"]
            .value_counts()
            .sort_index()
            .reset_index()
        )

        score_counts.columns = [
            "Score",
            "Count"
        ]

        fig_score = px.bar(
            score_counts,
            x="Score",
            y="Count",
            title="Suitability Score Distribution",
            text="Count",
            template=plotly_template
        )

        st.plotly_chart(
            fig_score,
            use_container_width=True
        )

    with col4:

        rank_counts = (
            filtered_df["site_rank"]
            .value_counts()
            .sort_index()
            .reset_index()
        )

        rank_counts.columns = [
            "Rank",
            "Count"
        ]

        fig_rank = px.bar(
            rank_counts,
            x="Rank",
            y="Count",
            title="Site Rank Distribution",
            text="Count",
            template=plotly_template
        )

        st.plotly_chart(
            fig_rank,
            use_container_width=True
        )


# =========================================
# 10. INTERACTIVE LOCATION MAP
# =========================================

st.divider()

st.subheader("🗺️ Candidate Location Map")

if not filtered_df.empty:

    map_df = filtered_df.copy()

    map_df["display_name"] = (
        map_df["name"]
        .fillna("Name unavailable")
        .astype(str)
    )

    # Create interactive map
    fig_map = px.scatter_map(
        map_df,
        lat="latitude",
        lon="longitude",
        color="site_rank",
        hover_name="display_name",
        hover_data=[
            "site_type",
            "suitability_score",
            "suitability_category",
            "site_rank"
        ],
        zoom=10,
        height=600,
        color_continuous_scale="RdYlGn_r",
        map_style=map_style,
        title="Jabalpur EV Candidate Locations",
        template=plotly_template
    )

    fig_map.update_layout(
        map_center={
            "lat": 23.18,
            "lon": 79.95
        },
        margin={
            "r": 0,
            "t": 40,
            "l": 0,
            "b": 0
        }
    )

    st.plotly_chart(
        fig_map,
        use_container_width=True
    )

else:

    st.warning("No candidate locations available.")

# =========================================
# 11. TOP RANKED LOCATIONS
# =========================================

st.divider()

st.subheader("🏆 Best Ranked Candidate Locations")

if not filtered_df.empty:

    top_sites = filtered_df.sort_values(
        by=["site_rank", "suitability_score"],
        ascending=[True, False]
    )

    display_columns = [
        "name",
        "site_type",
        "suitability_score",
        "suitability_category",
        "site_rank",
        "latitude",
        "longitude"
    ]

    st.dataframe(
        top_sites[display_columns],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No candidate locations to display.")

# =========================================
# 12. DOWNLOAD ANALYSIS DATA
# =========================================

st.divider()

st.subheader("📥 Download Analysis Data")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Filtered CSV",
    data=csv_data,
    file_name="jabalpur_ev_analysis.csv",
    mime="text/csv"
)

# =========================================
# 13. DETAILED GIS MAP
# =========================================

st.divider()

st.subheader("🌍 Detailed GIS SmartMap")

if MAP_FILE.exists():

    with open(MAP_FILE, "rb") as file:

        st.download_button(
            label="Download Interactive GIS Map",
            data=file,
            file_name="jabalpur_ev_smartmap.html",
            mime="text/html"
        )

else:

    st.info(
        "Generate the GIS map first using "
        "modules/map_visualization.py"
    )

# =========================================
# 14. FOOTER
# =========================================

st.divider()

st.caption(
    "Jabalpur EV SmartMap | GIS-Based Site Suitability Analysis"
)

st.caption(
    "Data Source: Project CSV Dataset"
)

st.caption(
    f"Current Dashboard Theme: {theme_mode}"
)
