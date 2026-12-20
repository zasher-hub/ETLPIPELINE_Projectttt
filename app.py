import duckdb
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Tubig Watch", page_icon="💧", layout="wide")


# A small helper: run an SQL query and give back the rows as a list.
# The "?" signs in the SQL are filled with the values in "values".
@st.cache_data
def ask(sql, values=()):
    return duckdb.execute(sql, list(values)).fetchall()


# ---------------------------------------------------------------- Title
st.title("💧 Tubig Watch: Philippine Dam Water Levels")

last_day = ask("SELECT MAX(date) FROM 'gold_daily.parquet'")[0][0]
st.write(
    "Daily water levels of 9 dams in Luzon, reported by PAGASA. "
    "Angat, Ipo and La Mesa supply drinking water to Metro Manila. "
    f"Latest reading: **{last_day}**."
)

# ---------------------------------------------------------------- Angat numbers
st.header("Angat Dam (98% of Metro Manila's water)")

angat = ask(
    "SELECT level_m, below_full_m, change_7_days_m, status FROM 'gold_latest.parquet' WHERE dam = 'Angat'"
)[0]
lowest = ask(
    "SELECT level_m, date FROM 'gold_daily.parquet' WHERE dam = 'Angat' ORDER BY level_m LIMIT 1"
)[0]
days_low = ask(
    "SELECT COUNT(*) FROM 'gold_daily.parquet' WHERE dam = 'Angat' AND level_m < 180"
)[0][0]

col1, col2, col3, col4 = st.columns(4)
change_text = "no reading 7 days ago" if angat[2] is None else f"{angat[2]:+} m in 7 days"
col1.metric("Water level now", f"{angat[0]} m", change_text)
col2.metric("Compared with full level", f"{abs(angat[1])} m", "above full" if angat[1] < 0 else "below full",
            delta_color="off")
col3.metric("Lowest level", f"{lowest[0]} m", f"on {lowest[1]}", delta_color="off")
col4.metric("Days below 180 m", days_low, "minimum operating level", delta_color="off")

# ---------------------------------------------------------------- Map
st.header("How full are the dams now?")
st.write(
    "Fullness compares today's level with the dam's own lowest and highest level since April 2024 "
    "(0% = its lowest, 100% = its highest)."
)

latest = ask(
    "SELECT dam, province, lat, long, level_m, fullness_pct, status, main_use FROM 'gold_latest.parquet'"
)

map_figure = px.scatter_geo(
    lat=[float(r[2]) for r in latest],
    lon=[float(r[3]) for r in latest],
    color=[r[5] for r in latest],
    hover_name=[r[0] + " Dam" for r in latest],
    hover_data={"Fullness": [str(r[5]) + "%" for r in latest]},
    color_continuous_scale="RdYlBu",
    range_color=(0, 100),
    labels={"color": "Fullness %"},
)
map_figure.update_traces(marker=dict(size=18))
map_figure.update_geos(
    lataxis_range=[13, 18], lonaxis_range=[119, 123.5],
    resolution=50, showland=True, landcolor="#EEEEEE", showocean=True, oceancolor="#DDEEFF",
)
map_figure.update_layout(height=450, margin=dict(l=0, r=0, t=0, b=0))
st.plotly_chart(map_figure, width="stretch")
st.caption("Dam locations are approximate. All 9 dams are in Luzon.")

bar_figure = px.bar(
    x=[r[0] for r in latest],
    y=[r[5] for r in latest],
    color=[r[5] for r in latest],
    color_continuous_scale="RdYlBu",
    range_color=(0, 100),
    labels={"x": "Dam", "y": "Fullness %", "color": "Fullness %"},
)
st.plotly_chart(bar_figure, width="stretch")

st.dataframe(
    [
        {"Dam": r[0], "Province": r[1], "Water level (m)": r[4], "Fullness %": r[5],
         "Status": r[6], "Main use": r[7]}
        for r in latest
    ],
    hide_index=True,
    width="stretch",
)

# ---------------------------------------------------------------- One dam
st.header("Look at one dam over time")

dam_names = [r[0] for r in ask("SELECT DISTINCT dam FROM 'gold_daily.parquet' ORDER BY dam")]
left, right = st.columns(2)
dam = left.selectbox("Dam", dam_names, index=dam_names.index("Angat"))
period = right.selectbox("Period", ["Last 90 days", "Last 365 days", "All data"], index=2)

days = {"Last 90 days": 90, "Last 365 days": 365, "All data": 5000}[period]

rows = ask(
    """
    SELECT date, level_m, nhwl_m FROM 'gold_daily.parquet'
    WHERE dam = ? AND date >= (SELECT MAX(date) FROM 'gold_daily.parquet') - ?
    ORDER BY date
    """,
    (dam, days),
)

line_figure = px.line(
    x=[r[0] for r in rows],
    y=[r[1] for r in rows],
    labels={"x": "Date", "y": "Water level (meters)"},
)

full_level = rows[0][2]
if full_level is not None:
    line_figure.add_hline(y=full_level, line_dash="dash", line_color="green",
                          annotation_text="Normal high water level")
if dam == "Angat":
    line_figure.add_hline(y=180, line_dash="dash", line_color="red",
                          annotation_text="Minimum operating level (180 m)")
st.plotly_chart(line_figure, width="stretch")

# ---------------------------------------------------------------- Compare dams
st.header("Compare dams by month")

picked = st.multiselect("Dams", dam_names, default=["Angat", "Ipo", "La Mesa"])

if picked:
    marks = ", ".join(["?"] * len(picked))
    monthly = ask(
        f"""
        SELECT dam, year_month, avg_fullness_pct FROM 'gold_monthly.parquet'
        WHERE dam IN ({marks})
        ORDER BY year_month
        """,
        picked,
    )
    compare_figure = px.line(
        x=[r[1] for r in monthly],
        y=[r[2] for r in monthly],
        color=[r[0] for r in monthly],
        markers=True,
        labels={"x": "Month", "y": "Average fullness %", "color": "Dam"},
    )
    st.plotly_chart(compare_figure, width="stretch")
    st.caption("April 2024 and December 2026 are partial months.")

# ---------------------------------------------------------------- Notes
st.header("About the data")
st.write(
    "Source: PAGASA daily dam water level reports, collected by the panukatan/paglaom project "
    "(CC0). Readings come from 8:00 am each day. "
    "Fullness is not the official storage: it only compares a dam with its own range since April 2024, "
    "so a dam with a small range (like Caliraya) can swing a lot."
)
