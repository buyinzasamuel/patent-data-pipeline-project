#!/usr/bin/env python3
"""
Patent Data Pipeline Dashboard - Complete & Robust
No missing text, no broken layouts - handles missing data gracefully.
"""

import json
import os
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Patent Data Pipeline",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==================== CUSTOM CSS (FIXED TEXT VISIBILITY) ====================
st.markdown(
    """
    <style>
        /* Force all text to be light on dark backgrounds */
        html, body, .stApp, div, p, span, label, .stMarkdown, .stMetric label, .stMetric value {
            color: #e2e8f0 !important;
        }
        /* Main background */
        .stApp {
            background: linear-gradient(135deg, #0b1120 0%, #111827 100%);
        }
        /* Glassmorphism cards */
        .metric-card, .detail-card, .stDataFrame {
            background: rgba(15, 25, 45, 0.6);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 1rem;
            border: 1px solid rgba(59, 130, 246, 0.2);
            transition: all 0.3s ease;
        }
        .metric-card:hover, .detail-card:hover {
            transform: translateY(-5px);
            border-color: #3b82f6;
            box-shadow: 0 20px 35px -10px rgba(59, 130, 246, 0.3);
        }
        .metric-value {
            font-size: 2.5rem !important;
            font-weight: 800;
            background: linear-gradient(135deg, #60a5fa, #a78bfa);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent !important;
            margin: 0.5rem 0;
        }
        h1, h2, h3, h4 {
            color: #f1f5f9 !important;
            font-weight: 600;
        }
        .stButton > button {
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            border: none;
            border-radius: 12px;
            font-weight: 600;
            transition: 0.2s;
            color: white !important;
        }
        .stButton > button:hover {
            transform: scale(1.02);
            box-shadow: 0 5px 15px rgba(59,130,246,0.4);
        }
        /* Sidebar */
        .stSidebar {
            background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
            border-right: 1px solid rgba(59,130,246,0.2);
        }
        /* Tabs */
        .stTabs [data-baseweb="tab-list"] button {
            background: transparent;
            border-radius: 30px;
            font-weight: 600;
            color: #94a3b8 !important;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            color: white !important;
        }
        /* Scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        ::-webkit-scrollbar-track {
            background: #1e293b;
            border-radius: 10px;
        }
        ::-webkit-scrollbar-thumb {
            background: #3b82f6;
            border-radius: 10px;
        }
        hr {
            border-color: rgba(148,163,184,0.2);
        }
        .footer-text {
            text-align: center;
            font-size: 0.85rem;
            color: #64748b !important;
            margin-top: 2rem;
        }
        /* Info/Warning boxes */
        .stAlert {
            background: rgba(59, 130, 246, 0.1) !important;
            border-left: 4px solid #3b82f6 !important;
            color: #e2e8f0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==================== DATA LOADING WITH FALLBACKS ====================
@st.cache_data
def load_pipeline_data():
    """Load all generated reports. Returns empty DataFrames if missing."""
    data = {}
    report_dir = Path("reports")
    if not report_dir.exists():
        st.warning("⚠️ 'reports/' folder not found. Please run the ETL pipeline first.")
        return data

    expected_files = {
        "top_inventors": "top_inventors.csv",
        "top_companies": "top_companies.csv",
        "country_trends": "country_trends.csv",
        "trends_over_time": "trends_over_time.csv",
        "join_query": "join_query.csv",
        "cte_query": "cte_query.csv",
        "ranking_query": "ranking_query.csv",
    }
    for key, file in expected_files.items():
        path = report_dir / file
        if path.exists():
            data[key] = pd.read_csv(path)
        else:
            data[key] = pd.DataFrame()  # empty fallback

    summary_path = report_dir / "summary_report.json"
    if summary_path.exists():
        with open(summary_path) as f:
            data["summary"] = json.load(f)   
    else:
        data["summary"] = {}
    return data


@st.cache_data
def get_db_stats():
    """Retrieve database statistics safely."""
    db_file = "patent_data.db"
    if not os.path.exists(db_file):
        return None
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        stats = {}
        cursor.execute("SELECT COUNT(*) FROM patents")
        stats["total_patents"] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM inventors")
        stats["total_inventors"] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM companies")
        stats["total_companies"] = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM relationships")
        stats["total_relationships"] = cursor.fetchone()[0]
        conn.close()
        return stats
    except Exception as e:
        st.error(f"Database error: {e}")
        return None


# ==================== HELPER FUNCTIONS ====================
def render_ranked_page(df, name_col, count_col, title, chart_title, color_scale):
    """Generic ranked data page (inventors, companies). Handles empty df."""
    if df.empty:
        st.info(f"📂 No {title.lower()} data found. Run your ETL pipeline to generate reports.")
        return
    df_sorted = df.sort_values(count_col, ascending=False).reset_index(drop=True)
    st.dataframe(df_sorted, use_container_width=True)

    # Detail selection
    selected_item = st.selectbox(f"View {title[:-1]} details:", df_sorted[name_col].tolist())
    selected = df_sorted[df_sorted[name_col] == selected_item].iloc[0]
    with st.expander(f"📋 {title[:-1]} Details", expanded=False):
        for col in selected.index:
            st.metric(col.replace("_", " ").title(), selected[col])

    # Bar chart
    fig = px.bar(
        df_sorted.head(15),
        x=count_col,
        y=name_col,
        orientation="h",
        title=chart_title,
        color=count_col,
        color_continuous_scale=color_scale,
        text_auto=True,
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.metric(f"🏆 Top {title[:-1]}", df_sorted.iloc[0][name_col], f"{df_sorted.iloc[0][count_col]} patents")
    with col2:
        st.metric("📊 Average patents", f"{df_sorted[count_col].mean():.1f}")


def render_detail_card(title, details_dict):
    """Display a clean detail card."""
    st.markdown(f"<div class='detail-card'><h4>{title}</h4>", unsafe_allow_html=True)
    for k, v in details_dict.items():
        st.markdown(f"**{k}:** {v}")
    st.markdown("</div>", unsafe_allow_html=True)


# ==================== SIDEBAR ====================
pipeline_data = load_pipeline_data()
db_stats = get_db_stats()

with st.sidebar:
    st.markdown("## 🧭 Navigation")
    page = st.radio(
        "Go to",
        [
            "🏠 Overview",
            "🏆 Top Inventors",
            "🏢 Top Companies",
            "🌍 Countries Analysis",
            "📈 Trends Over Time",
            "🔗 Data Relationships",
            "⚡ Advanced Queries",
        ],
        label_visibility="collapsed"
    )
    st.markdown("---")
    if db_stats:
        st.markdown("### 📊 Live Stats")
        st.metric("💡 Patents", f"{db_stats['total_patents']:,}")
        st.metric("👥 Inventors", f"{db_stats['total_inventors']:,}")
        st.metric("🏭 Companies", f"{db_stats['total_companies']:,}")
        st.metric("🔗 Links", f"{db_stats['total_relationships']:,}")
    else:
        st.info("📭 Database not found. Run pipeline to populate stats.")
    st.markdown("---")
    st.caption("⚡ Patent Data Pipeline | USPTO Data")

# ==================== MAIN CONTENT ====================
st.markdown(
    """
    <div style='text-align: center; padding: 1rem 0 2rem 0;'>
        <h1 style='font-size: 3rem; background: linear-gradient(135deg, #60a5fa, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>
            ⚡ Patent Intelligence
        </h1>
        <p style='color: #94a3b8; font-size: 1.1rem;'>Interactive analytics on innovation, inventors, and global trends</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- OVERVIEW PAGE ----------
if page == "🏠 Overview":
    st.header("📊 Dashboard Overview")
    if db_stats:
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("📄 Total Patents", f"{db_stats['total_patents']:,}")
        col2.metric("👩‍🔬 Unique Inventors", f"{db_stats['total_inventors']:,}")
        col3.metric("🏢 Companies", f"{db_stats['total_companies']:,}")
        col4.metric("🔗 Patent-Inventor Links", f"{db_stats['total_relationships']:,}")

    if pipeline_data.get("summary"):
        summary = pipeline_data["summary"]
        st.subheader("🌟 Key Insights")
        insight_cols = st.columns(2)
        with insight_cols[0]:
            if summary.get("top_inventors"):
                inv = summary["top_inventors"][0]
                st.info(f"🏅 **Top Inventor**: {inv['name']} with **{inv['patent_count']}** patents")
            if summary.get("top_companies"):
                comp = summary["top_companies"][0]
                st.success(f"🏭 **Top Company**: {comp['name']} with **{comp['patent_count']}** patents")
        with insight_cols[1]:
            if not pipeline_data.get("trends_over_time", pd.DataFrame()).empty:
                trend = pipeline_data["trends_over_time"]
                latest = trend[trend["year"] == trend["year"].max()]
                if not latest.empty:
                    st.metric("📅 Latest Year Patents", f"{latest['patent_count'].values[0]:,}")
                    if len(trend) > 1:
                        prev = trend[trend["year"] == trend["year"].max() - 1]
                        if not prev.empty:
                            growth = latest["patent_count"].values[0] - prev["patent_count"].values[0]
                            st.metric("📈 YoY Growth", f"{growth:+,}")

    # Show sample of top inventors and companies if available
    if not pipeline_data.get("top_inventors", pd.DataFrame()).empty:
        st.subheader("👥 Top 5 Inventors")
        st.dataframe(pipeline_data["top_inventors"].head(5), use_container_width=True)
    if not pipeline_data.get("top_companies", pd.DataFrame()).empty:
        st.subheader("🏢 Top 5 Companies")
        st.dataframe(pipeline_data["top_companies"].head(5), use_container_width=True)

# ---------- TOP INVENTORS ----------
elif page == "🏆 Top Inventors":
    st.markdown("## 👩‍🔬 Top Inventors by Patent Count")
    render_ranked_page(pipeline_data.get("top_inventors", pd.DataFrame()), "name", "patent_count", "Top Inventors", "Most Prolific Inventors", "tealrose")

# ---------- TOP COMPANIES ----------
elif page == "🏢 Top Companies":
    st.markdown("## 🏭 Leading Companies")
    render_ranked_page(pipeline_data.get("top_companies", pd.DataFrame()), "name", "patent_count", "Top Companies", "Corporate Innovation Leaders", "blugrn")

# ---------- COUNTRY ANALYSIS ----------
elif page == "🌍 Countries Analysis":
    st.markdown("## 🌍 Global Patent Distribution")
    df_country = pipeline_data.get("country_trends", pd.DataFrame())
    if not df_country.empty:
        df_country = df_country.sort_values("patent_count", ascending=False).reset_index(drop=True)
        col1, col2 = st.columns([3, 2])
        with col1:
            fig_bar = px.bar(
                df_country.head(15),
                x="country",
                y="patent_count",
                color="patent_count",
                color_continuous_scale="Viridis",
                title="Top 15 Countries by Patent Volume",
                labels={"country": "Country", "patent_count": "Patents"}
            )
            fig_bar.update_layout(xaxis_tickangle=-45, height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_bar, use_container_width=True)
        with col2:
            fig_treemap = px.treemap(
                df_country.head(20),
                path=["country"],
                values="patent_count",
                title="Patent Share by Country",
                color="patent_count",
                color_continuous_scale="Plasma"
            )
            fig_treemap.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_treemap, use_container_width=True)

        selected_country = st.selectbox("🔍 Explore a country", df_country["country"].tolist())
        country_data = df_country[df_country["country"] == selected_country].iloc[0]
        render_detail_card(f"📌 {selected_country} Details", {k.replace("_", " ").title(): v for k, v in country_data.items()})
    else:
        st.info("📂 Country trends data not found. Run your ETL pipeline to generate country_trends.csv.")

# ---------- TRENDS OVER TIME ----------
elif page == "📈 Trends Over Time":
    st.markdown("## 📅 Patent Filing Trends")
    df_time = pipeline_data.get("trends_over_time", pd.DataFrame())
    if not df_time.empty:
        df_time = df_time.sort_values("year")
        fig_line = px.line(
            df_time, x="year", y="patent_count",
            markers=True, title="Patents Granted per Year",
            labels={"year": "Year", "patent_count": "Number of Patents"},
            line_shape="spline"
        )
        fig_line.update_traces(line=dict(width=3, color="#3b82f6"), marker=dict(size=8, color="#f97316"))
        fig_line.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_line, use_container_width=True)

        # Growth rate
        df_time["growth"] = df_time["patent_count"].pct_change() * 100
        fig_growth = px.bar(df_time, x="year", y="growth", title="Year-over-Year Growth (%)",
                            labels={"year": "Year", "growth": "Growth (%)"},
                            color_discrete_sequence=["#10b981"])
        fig_growth.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_growth, use_container_width=True)

        year = st.select_slider("Select a year for details", options=df_time["year"].astype(str))
        selected = df_time[df_time["year"] == int(year)].iloc[0]
        render_detail_card(f"📆 {year} Snapshot", {"Patents": selected["patent_count"], "Growth %": f"{selected.get('growth', 0):.2f}%"})
    else:
        st.info("📂 Trends over time data not found. Run pipeline to generate trends_over_time.csv.")

# ---------- DATA RELATIONSHIPS ----------
elif page == "🔗 Data Relationships":
    st.markdown("## 🔗 Patent–Inventor–Company Relationships")
    df_rels = pipeline_data.get("join_query", pd.DataFrame())
    if not df_rels.empty:
        st.dataframe(df_rels.head(200), use_container_width=True, height=400)
        if len(df_rels) > 0:
            st.subheader("🔍 Explore a specific relationship")
            idx = st.number_input("Row index", min_value=0, max_value=len(df_rels)-1, step=1)
            selected = df_rels.iloc[idx]
            render_detail_card("Relationship Details", {col: selected[col] for col in df_rels.columns})
    else:
        st.info("📂 Relationship data not found. Run pipeline to generate join_query.csv.")

# ---------- ADVANCED QUERIES ----------
elif page == "⚡ Advanced Queries":
    st.markdown("## 🧠 Advanced SQL Analytics")
    tab1, tab2 = st.tabs(["📊 CTE Ranking", "🎯 Window Ranking"])
    with tab1:
        df_cte = pipeline_data.get("cte_query", pd.DataFrame())
        if not df_cte.empty:
            st.dataframe(df_cte, use_container_width=True)
            st.caption("Common Table Expression – inventor rankings with patent counts")
        else:
            st.info("📂 CTE results not found. Run pipeline to generate cte_query.csv")
    with tab2:
        df_rank = pipeline_data.get("ranking_query", pd.DataFrame())
        if not df_rank.empty:
            st.dataframe(df_rank, use_container_width=True)
            st.caption("Window functions: RANK() and DENSE_RANK() over inventors")
        else:
            st.info("📂 Window ranking results not found. Run pipeline to generate ranking_query.csv")

# ==================== FOOTER & EXPORT ====================
st.markdown("---")
col_export, _ = st.columns([1, 3])
with col_export:
    with st.expander("📥 Export Reports (CSV/JSON)"):
        reports = [
            ("top_inventors", "Top Inventors", "top_inventors.csv"),
            ("top_companies", "Top Companies", "top_companies.csv"),
            ("country_trends", "Country Trends", "country_trends.csv"),
            ("trends_over_time", "Trends over Time", "trends_over_time.csv"),
        ]
        for key, label, filename in reports:
            df = pipeline_data.get(key, pd.DataFrame())
            if not df.empty:
                csv_data = df.to_csv(index=False)
                st.download_button(f"📄 {label}", csv_data, filename, "text/csv")

st.markdown(
    """
    <div class='footer-text'>
        ⚡ Patent Data Pipeline · Powered by USPTO PatentsView · Built with Streamlit & Plotly<br>
        © 2024 – Interactive Innovation Analytics
    </div>
    """,
    unsafe_allow_html=True,
)