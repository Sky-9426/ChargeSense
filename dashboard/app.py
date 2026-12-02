import os
import time
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# =====================================================
# 1. PAGE CONFIG + PATHS
# =====================================================

st.set_page_config(
    page_title="ChargeSense | EV Analytics",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_CANDIDATES = [
    os.path.join(BASE_DIR, "results", "received_sessions.csv"),  # local MQTT output
    os.path.join(BASE_DIR, "data", "received_sessions.csv"),     # hosted / demo dataset
]


def resolve_csv_file():
    for path in CSV_CANDIDATES:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            return path
    return CSV_CANDIDATES[0]


CSV_FILE = resolve_csv_file()

INDIGO, TEAL, AMBER, PINK, BLUE, SLATE = "#6366f1", "#14b8a6", "#f59e0b", "#ec4899", "#3b82f6", "#64748b"
PALETTE = [INDIGO, TEAL, AMBER, PINK, BLUE, "#8b5cf6", "#f97316", "#22c55e"]
SCALE = [[0, "#eef2ff"], [0.4, "#a5b4fc"], [0.75, "#6366f1"], [1, "#312e81"]]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# =====================================================
# 2. CSS  (every text colour is set explicitly)
# =====================================================

st.markdown(
    """
<style>
    html, body, .stApp { background: #f4f6fb !important; }
    .stApp, .stApp p, .stApp span, .stApp label, .stApp div { color: #1e293b; }
    header[data-testid="stHeader"] { background: transparent; }
    .block-container { padding-top: 1.2rem; padding-bottom: 3rem; max-width: 1500px; }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] { background: #ffffff !important; border-right: 1px solid #e2e8f0; }
    section[data-testid="stSidebar"] * { color: #334155 !important; }
    section[data-testid="stSidebar"] label p { font-weight: 600; font-size: .86rem; }
    section[data-testid="stSidebar"] h2 { color: #1e1b4b !important; font-weight: 800; }
    section[data-testid="stSidebar"] [data-baseweb="select"] > div,
    section[data-testid="stSidebar"] [data-baseweb="input"] {
        background: #f8fafc !important; border: 1px solid #e2e8f0 !important; border-radius: 10px;
    }
    span[data-baseweb="tag"] { background: #6366f1 !important; border-radius: 8px !important; }
    span[data-baseweb="tag"] span, span[data-baseweb="tag"] svg { color: #ffffff !important; fill: #ffffff !important; }

    /* ---------- Top bar ---------- */
    .topbar {
        display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
        background: #ffffff; border-radius: 20px; padding: 20px 28px; margin-bottom: 18px;
        border: 1px solid #e8ecf4; box-shadow: 0 4px 20px rgba(99,102,241,.07);
    }
    .brand { display: flex; align-items: center; gap: 14px; }
    .logo {
        width: 52px; height: 52px; border-radius: 16px; display: grid; place-items: center; font-size: 1.6rem;
        background: linear-gradient(135deg, #6366f1, #14b8a6);
        box-shadow: 0 8px 18px rgba(99,102,241,.35);
    }
    .brand h1 { margin: 0; font-size: 1.65rem; font-weight: 800; color: #1e1b4b !important; }
    .brand p { margin: 2px 0 0 0; color: #64748b !important; font-size: .9rem; }
    .chips { display: flex; gap: 8px; flex-wrap: wrap; }
    .chip {
        padding: 6px 14px; border-radius: 999px; font-size: .78rem; font-weight: 600;
        background: #eef2ff; color: #4338ca !important; border: 1px solid #e0e7ff;
    }
    .chip.live { background: #ecfdf5; color: #047857 !important; border-color: #a7f3d0; }
    .chip.live::before {
        content: ""; display: inline-block; width: 8px; height: 8px; border-radius: 50%;
        background: #10b981; margin-right: 7px; animation: blink 1.4s infinite;
    }
    .chip.off { background: #fef2f2; color: #b91c1c !important; border-color: #fecaca; }
    @keyframes blink { 50% { opacity: .25; } }

    /* ---------- KPI cards ---------- */
    .kpi {
        position: relative; overflow: hidden; background: #ffffff; border-radius: 18px;
        padding: 18px 20px 12px 20px; border: 1px solid #e8ecf4;
        box-shadow: 0 4px 16px rgba(15,23,42,.05); transition: all .25s ease;
    }
    .kpi:hover { transform: translateY(-5px); box-shadow: 0 16px 34px rgba(99,102,241,.18); }
    .kpi .top { display: flex; justify-content: space-between; align-items: center; }
    .kpi .icon {
        width: 38px; height: 38px; border-radius: 12px; display: grid; place-items: center;
        font-size: 1.15rem; background: var(--bg);
    }
    .kpi .label { color: #64748b !important; font-size: .78rem; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }
    .kpi .value { color: #0f172a !important; font-size: 1.8rem; font-weight: 800; margin: 8px 0 0 0; line-height: 1.1; }
    .kpi .delta { font-size: .78rem; font-weight: 700; margin: 4px 0 2px 0; }
    .up { color: #059669 !important; } .down { color: #dc2626 !important; } .flat { color: #64748b !important; }
    .kpi svg { display: block; width: 100%; height: 44px; margin-top: 4px; }
    .kpi .quality-spacer { height: 44px; margin-top: 4px; }

    /* ---------- Section titles + charts ---------- */
    .section { display: flex; align-items: center; gap: 10px; margin: 26px 0 10px 0; }
    .section .bar { width: 5px; height: 24px; border-radius: 4px; background: linear-gradient(#6366f1, #14b8a6); }
    .section h3 { margin: 0; font-size: 1.15rem; font-weight: 800; color: #1e1b4b !important; }
    .section span { color: #94a3b8 !important; font-size: .85rem; margin-left: 4px; }
    div[data-testid="stPlotlyChart"] {
        background: #ffffff; border: 1px solid #e8ecf4; border-radius: 18px; padding: 8px;
        box-shadow: 0 4px 16px rgba(15,23,42,.05);
    }
    div[data-testid="stDataFrame"] { border: 1px solid #e8ecf4; border-radius: 16px; overflow: hidden; background: #fff; }
    .insight {
        background: linear-gradient(120deg, #eef2ff, #ecfeff); border: 1px solid #e0e7ff; border-radius: 16px;
        padding: 14px 20px; margin-bottom: 6px; color: #334155 !important; font-size: .95rem;
    }
    .insight b { color: #4338ca !important; }
    /* radio as segmented pills */
    div[data-testid="stRadio"] label p { font-weight: 600; }
    .stDownloadButton button {
        background: linear-gradient(135deg, #6366f1, #14b8a6); color: #fff !important; border: 0;
        border-radius: 12px; padding: .6rem 1.2rem; font-weight: 700;
    }
    .stDownloadButton button p { color: #fff !important; }
</style>
""",
    unsafe_allow_html=True,
)

# =====================================================
# 3. HELPERS
# =====================================================


def show_chart(fig, key):
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, key=key)


def show_table(data, **kwargs):
    try:
        st.dataframe(data, width="stretch", hide_index=True, **kwargs)
    except TypeError:
        st.dataframe(data, use_container_width=True, hide_index=True, **kwargs)


def style(fig, height=380, title=None):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color="#334155", size=13),
        title=dict(text=title, font=dict(size=16, color="#1e1b4b"), x=0.02) if title else None,
        margin=dict(l=20, r=20, t=55 if title else 20, b=20),
        height=height,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#334155")),
        hoverlabel=dict(bgcolor="#1e1b4b", font=dict(color="#ffffff", size=13)),
    )
    fig.update_xaxes(gridcolor="#eef1f7", zeroline=False, tickfont=dict(color="#475569"))
    fig.update_yaxes(gridcolor="#eef1f7", zeroline=False, tickfont=dict(color="#475569"))
    return fig


def section(title, hint=""):
    st.markdown(
        f"<div class='section'><div class='bar'></div><h3>{title}</h3><span>{hint}</span></div>",
        unsafe_allow_html=True,
    )


def sparkline(values, color):
    vals = [float(v) for v in values][-30:]
    if len(vals) < 2:
        return ""
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    pts = [(i / (len(vals) - 1) * 200, 40 - (v - lo) / span * 34) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"0,44 {line} 200,44"
    return (
        f"<svg viewBox='0 0 200 44' preserveAspectRatio='none'>"
        f"<polygon points='{area}' fill='{color}' opacity='0.12'/>"
        f"<polyline points='{line}' fill='none' stroke='{color}' stroke-width='2.5' "
        f"stroke-linecap='round' stroke-linejoin='round'/></svg>"
    )


def delta_html(series):
    """Last 7 days vs the 7 days before (for additive series)."""
    s = list(series)
    if len(s) < 14:
        return "<div class='delta flat'>— not enough days for trend</div>"
    cur, prev = sum(s[-7:]), sum(s[-14:-7])
    if prev == 0:
        return "<div class='delta flat'>—</div>"
    pct = (cur - prev) / prev * 100
    cls, arrow = ("up", "▲") if pct > 0.5 else (("down", "▼") if pct < -0.5 else ("flat", "■"))
    return f"<div class='delta {cls}'>{arrow} {abs(pct):.1f}% vs previous 7 days</div>"


def kpi(col, icon, label, value, delta, spark, color, bg):
    col.markdown(
        f"""<div class="kpi" style="--bg:{bg}">
              <div class="top"><div class="label">{label}</div><div class="icon">{icon}</div></div>
              <div class="value">{value}</div>
              {delta}
              {spark}
            </div>""",
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def _read_csv(path, mtime):
    return pd.read_csv(path)


def load_data(realtime=False):
    csv_file = resolve_csv_file()
    if not os.path.exists(csv_file):
        return None, "Waiting for charging records..."
    try:
        raw = _read_csv(csv_file, os.path.getmtime(csv_file))
    except (pd.errors.EmptyDataError, pd.errors.ParserError, PermissionError, OSError):
        return None, "Data is being updated. Retrying shortly..."
    if raw.empty:
        return None, "No charging records available yet."

    df = raw.copy()
    for c in ["UserID", "ChargerID", "ChargerCompany", "ChargerType", "Duration", "Demand"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["StartDatetime"] = pd.to_datetime(df["StartDatetime"], errors="coerce")
    df["Location"] = df["Location"].fillna("Unknown").astype(str).str.title()
    df = df.dropna(subset=["Demand", "StartDatetime", "ChargerID"]).copy()
    if df.empty:
        return None, "No valid charging records available."

    if realtime:
        # Shift whole days so the newest record lands on today (time of day is kept)
        offset = pd.Timestamp.today().normalize() - df["StartDatetime"].max().normalize()
        df["StartDatetime"] = df["StartDatetime"] + offset

    df["Date"] = df["StartDatetime"].dt.date
    df["Hour"] = df["StartDatetime"].dt.hour
    df["Weekday"] = pd.Categorical(df["StartDatetime"].dt.day_name(), WEEKDAYS, ordered=True)
    df["Charger Category"] = df["ChargerType"].map({1: "Fast Charger", 0: "Slow Charger"}).fillna("Unknown")
    df["Company"] = df["ChargerCompany"].map({0: "Company A", 1: "Company B"}).fillna("Unknown")
    return df, None


# =====================================================
# 4. SIDEBAR
# =====================================================

st.sidebar.markdown("## 🔋 ChargeSense")
st.sidebar.caption("Filter the data. Every chart updates instantly.")
# Auto-refresh is useful for local MQTT replay; keep it off by default for hosted demos.
_hosted = os.path.exists(os.path.join(BASE_DIR, "data", "received_sessions.csv")) and not os.path.exists(
    os.path.join(BASE_DIR, "results", "received_sessions.csv")
)
live = st.sidebar.toggle("Live auto-refresh", value=not _hosted)
refresh_s = st.sidebar.select_slider("Refresh interval (sec)", [2, 5, 10, 30], value=5, disabled=not live)
time_basis = st.sidebar.radio(
    "Time basis", ["Original dates", "Real-time (newest = today)"],
    help="Real-time shifts the historical dataset by whole days so the newest session falls on today. "
         "Hours of the day are kept; weekdays change.")
realtime = time_basis.startswith("Real")
st.sidebar.markdown("---")

base_df, base_msg = load_data(realtime)

if base_df is not None:
    all_locations = sorted(base_df["Location"].unique())
    sel_locations = st.sidebar.multiselect("Location", all_locations, default=all_locations)
    sel_type = st.sidebar.selectbox("Charger type", ["All", "Fast Charger", "Slow Charger"])
    sel_company = st.sidebar.multiselect("Company", ["Company A", "Company B"], default=["Company A", "Company B"])
    sel_hours = st.sidebar.slider("Start hour", 0, 23, (0, 23))

    dmin, dmax = base_df["Date"].min(), base_df["Date"].max()
    presets = {"Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90, "Last 1 year": 365,
               "Last 2 years": 730, "All data": None, "Custom": "custom"}
    quick = st.sidebar.selectbox("Quick date range", list(presets), index=5)
    if quick == "Custom":
        today = date.today()
        cal_min = min(dmin, today - timedelta(days=730))   # calendar reaches back 2 years
        cal_max = max(dmax, today)
        picked = st.sidebar.date_input("Pick dates", value=(dmin, dmax), min_value=cal_min, max_value=cal_max)
        sel_dates = picked if isinstance(picked, (tuple, list)) else (picked, picked)
    elif presets[quick] is None:
        sel_dates = (dmin, dmax)
    else:
        sel_dates = (max(dmin, dmax - timedelta(days=presets[quick] - 1)), dmax)
    if len(sel_dates) == 2:
        st.sidebar.caption(f"📅 {sel_dates[0]} → {sel_dates[1]}")
    drop_dupes = st.sidebar.checkbox("Remove duplicate rows", value=True)
else:
    sel_locations, sel_type, sel_company = [], "All", []
    sel_hours, sel_dates, drop_dupes = (0, 23), (), True

# =====================================================
# 5. DASHBOARD BODY (auto-refreshing fragment)
# =====================================================


def dashboard(locations, ctype, companies, hours, dates, dedupe, realtime):
    df, msg = load_data(realtime)
    if df is None:
        st.warning(msg)
        return

    total_received = len(df)
    if dedupe:
        df = df.drop_duplicates()

    f = df[df["Location"].isin(locations) & df["Company"].isin(companies)]
    f = f[f["Hour"].between(hours[0], hours[1])]
    if ctype != "All":
        f = f[f["Charger Category"] == ctype]
    if isinstance(dates, (tuple, list)) and len(dates) == 2:
        f = f[(f["Date"] >= dates[0]) & (f["Date"] <= dates[1])]

    window_txt = f"{dates[0]} → {dates[1]}" if isinstance(dates, (tuple, list)) and len(dates) == 2 else "All dates"
    live_chip = "<span class='chip live'>LIVE</span>" if live else "<span class='chip off'>PAUSED</span>"
    st.markdown(
        f"""<div class="topbar">
              <div class="brand"><div class="logo">⚡</div>
                <div><h1>EV Charging Demand Analytics</h1>
                <p>Historical sessions replayed through MQTT · observed demand, not predictions</p></div></div>
              <div class="chips">{live_chip}
                <span class="chip">Updated {time.strftime('%H:%M:%S')}</span>
                <span class="chip">{'Real-time' if realtime else 'Original'} dates</span>
                <span class="chip">{window_txt}</span>
                <span class="chip">{total_received:,} received</span>
                <span class="chip">{len(f):,} shown</span></div>
            </div>""",
        unsafe_allow_html=True,
    )

    if f.empty:
        st.warning("No records match the selected filters.")
        return
    f = f.copy()

    # ---------- metric switch (drives most charts) ----------
    c_a, c_b = st.columns([1.2, 2])
    with c_a:
        metric = st.radio("Show charts by", ["⚡ Energy (kWh)", "🔢 Sessions"], horizontal=True, key="metric")
    by_energy = metric.startswith("⚡")
    f["Value"] = f["Demand"] if by_energy else 1.0
    unit = "kWh" if by_energy else "sessions"

    # ---------- KPI row ----------
    daily = f.groupby("Date").agg(Energy=("Demand", "sum"), Sessions=("Demand", "count"),
                                  Dur=("Duration", lambda s: s[s > 0].mean()),
                                  Chargers=("ChargerID", "nunique"),
                                  AvgE=("Demand", "mean")).fillna(0)
    avg_dur = f.loc[f["Duration"] > 0, "Duration"].mean()
    fast_share = (f["ChargerType"] == 1).mean() * 100

    k = st.columns(5)
    kpi(k[0], "🔌", "Total sessions", f"{len(f):,}", delta_html(daily["Sessions"]),
        sparkline(daily["Sessions"], INDIGO), INDIGO, "#eef2ff")
    kpi(k[1], "⚡", "Total energy", f"{f['Demand'].sum() / 1000:,.2f} MWh", delta_html(daily["Energy"]),
        sparkline(daily["Energy"], TEAL), TEAL, "#ccfbf1")
    kpi(k[2], "📊", "Avg energy / session", f"{f['Demand'].mean():.1f} kWh",
        f"<div class='delta flat'>median {f['Demand'].median():.1f} kWh</div>",
        sparkline(daily["AvgE"], AMBER), AMBER, "#fef3c7")
    kpi(k[3], "⏱️", "Avg duration", f"{avg_dur:.0f} min" if pd.notna(avg_dur) else "N/A",
        f"<div class='delta flat'>≈ {avg_dur / 60:.1f} hours per session</div>" if pd.notna(avg_dur) else "",
        sparkline(daily["Dur"], PINK), PINK, "#fce7f3")
    kpi(k[4], "🏷️", "Unique chargers", f"{f['ChargerID'].nunique():,}",
        f"<div class='delta flat'>{f['UserID'].nunique():,} unique users</div>",
        sparkline(daily["Chargers"], BLUE), BLUE, "#dbeafe")

    st.write("")
    peak_hour = f.groupby("Hour")["Value"].sum().idxmax()
    top_loc = f.groupby("Location")["Value"].sum().idxmax()
    peak_day = f.groupby("Weekday", observed=True)["Value"].sum().idxmax()
    st.markdown(
        f"<div class='insight'>💡 <b>Insight:</b> demand peaks at <b>{peak_hour:02d}:00</b>, "
        f"<b>{peak_day}</b> is the busiest weekday and <b>{top_loc}</b> leads all locations.</div>",
        unsafe_allow_html=True,
    )

    # ---------- trend + gauge ----------
    section("Demand trend", "daily totals with 7-day moving average")
    t1, t2 = st.columns([2.6, 1])
    with t1:
        d = f.groupby("Date", as_index=False).agg(V=("Value", "sum"))
        d["MA"] = d["V"].rolling(7, min_periods=1).mean()
        fig = go.Figure()
        fig.add_trace(go.Bar(x=d["Date"], y=d["V"], name="Daily", marker_color="#c7d2fe",
                             hovertemplate="%{x}<br>%{y:,.0f} " + unit + "<extra></extra>"))
        fig.add_trace(go.Scatter(x=d["Date"], y=d["MA"], name="7-day avg", mode="lines",
                                 line=dict(color=INDIGO, width=3.5, shape="spline")))
        fig.update_layout(hovermode="x unified", yaxis_title=unit, bargap=0.25,
                          legend=dict(orientation="h", y=1.12, x=0))
        fig.update_xaxes(rangeslider=dict(visible=True, thickness=0.06))
        show_chart(style(fig, 420), "trend")
    with t2:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=fast_share, number=dict(suffix="%", font=dict(color="#1e1b4b", size=40)),
            title=dict(text="Fast-charger share of sessions", font=dict(size=14, color="#475569")),
            gauge=dict(axis=dict(range=[0, 100], tickcolor="#94a3b8"), bar=dict(color=INDIGO, thickness=0.28),
                       bgcolor="#eef2ff", borderwidth=0,
                       steps=[dict(range=[0, 33], color="#e0e7ff"), dict(range=[33, 66], color="#c7d2fe"),
                              dict(range=[66, 100], color="#a5b4fc")])))
        show_chart(style(fig, 420), "gauge")

    # ---------- location ----------
    section("Where is the demand?", "click a sunburst slice to zoom in")
    l1, l2 = st.columns([1.1, 1])
    with l1:
        sb = f.groupby(["Location", "Charger Category"], as_index=False).agg(V=("Value", "sum"))
        fig = px.sunburst(sb, path=["Location", "Charger Category"], values="V",
                          color_discrete_sequence=PALETTE)
        fig.update_traces(textinfo="label+percent parent", insidetextorientation="radial",
                          marker=dict(line=dict(color="#ffffff", width=2)))
        show_chart(style(fig, 500, "Location → charger type"), "sunburst")
    with l2:
        loc = f.groupby("Location", as_index=False).agg(V=("Value", "sum")).sort_values("V")
        fig = px.bar(loc, x="V", y="Location", orientation="h", color="V", color_continuous_scale=SCALE,
                     text_auto=".3s")
        fig.update_layout(coloraxis_showscale=False, xaxis_title=unit, yaxis_title=None)
        fig.update_traces(textposition="outside", cliponaxis=False)
        show_chart(style(fig, 500, "Ranking by location"), "loc_rank")

    # ---------- time patterns ----------
    section("When do people charge?", "hour of day and weekday patterns")
    p1, p2 = st.columns([1, 1.3])
    with p1:
        h = f.groupby("Hour", as_index=False).agg(V=("Value", "sum"))
        fig = go.Figure(go.Barpolar(
            r=h["V"], theta=h["Hour"] * 15, width=13, marker=dict(color=h["V"], colorscale=SCALE, line=dict(color="#fff", width=1)),
            hovertemplate="%{customdata:02d}:00<br>%{r:,.0f} " + unit + "<extra></extra>", customdata=h["Hour"]))
        fig.update_layout(polar=dict(
            bgcolor="rgba(0,0,0,0)", radialaxis=dict(showticklabels=False, gridcolor="#e2e8f0"),
            angularaxis=dict(direction="clockwise", rotation=90, tickmode="array",
                             tickvals=[0, 45, 90, 135, 180, 225, 270, 315],
                             ticktext=["00h", "03h", "06h", "09h", "12h", "15h", "18h", "21h"],
                             gridcolor="#e2e8f0", tickfont=dict(color="#475569"))))
        show_chart(style(fig, 440, "24-hour clock"), "clock")
    with p2:
        heat = f.pivot_table(index="Weekday", columns="Hour", values="Value", aggfunc="sum",
                             observed=False).reindex(WEEKDAYS).fillna(0)
        fig = px.imshow(heat, aspect="auto", color_continuous_scale=SCALE, labels=dict(x="Hour", y="", color=unit))
        fig.update_xaxes(dtick=2)
        show_chart(style(fig, 440, "Weekday × hour heatmap"), "heat")

    # ---------- chargers ----------
    section("Chargers & companies", "top performers and usage profile")
    n_top = st.slider("How many top chargers to show", 5, 25, 10, key="topn")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        top = (f.groupby("ChargerID", as_index=False).agg(V=("Value", "sum"), Sessions=("Demand", "count"))
               .sort_values("V", ascending=False).head(n_top))
        top["Charger"] = "#" + top["ChargerID"].astype(int).astype(str)
        fig = px.bar(top.sort_values("V"), x="V", y="Charger", orientation="h", color="V",
                     color_continuous_scale=SCALE, hover_data=["Sessions"], text_auto=".3s")
        fig.update_layout(coloraxis_showscale=False, xaxis_title=unit, yaxis_title=None)
        show_chart(style(fig, 80 + 34 * n_top, f"🏆 Top {n_top} chargers"), "top")
    with c2:
        comp = f.groupby(["Location", "Company"], as_index=False).agg(V=("Value", "sum"))
        order = comp.groupby("Location")["V"].sum().sort_values(ascending=False).index
        fig = px.bar(comp, x="Location", y="V", color="Company", category_orders={"Location": list(order)},
                     color_discrete_sequence=[INDIGO, TEAL])
        fig.update_layout(yaxis_title=unit, xaxis_title=None, xaxis_tickangle=-40, legend_title=None,
                          legend=dict(orientation="h", y=1.1))
        show_chart(style(fig, 80 + 34 * n_top, "Company split by location"), "company")

    b1, b2 = st.columns(2)
    with b1:
        dur = f[f["Duration"] > 0].copy()
        dur["Bucket"] = pd.cut(dur["Duration"], [0, 60, 120, 240, 480, 100000],
                               labels=["< 1h", "1–2h", "2–4h", "4–8h", "8h+"])
        db = dur.groupby(["Bucket", "Charger Category"], observed=True).size().reset_index(name="Sessions")
        fig = px.bar(db, x="Bucket", y="Sessions", color="Charger Category", barmode="group",
                     color_discrete_sequence=[INDIGO, AMBER])
        fig.update_layout(xaxis_title="Session length", legend_title=None, legend=dict(orientation="h", y=1.12))
        show_chart(style(fig, 380, "How long do sessions last?"), "dur")
    with b2:
        s = f[f["Duration"] > 0]
        s = s.sample(min(2500, len(s)), random_state=1) if len(s) else s
        fig = px.scatter(s, x="Duration", y="Demand", color="Charger Category", opacity=0.55,
                         color_discrete_sequence=[INDIGO, AMBER], hover_data=["ChargerID", "Location"])
        fig.update_layout(xaxis_title="Duration (min)", yaxis_title="Energy (kWh)", legend_title=None,
                          legend=dict(orientation="h", y=1.12))
        show_chart(style(fig, 380, "Duration vs energy"), "scatter")

    # ---------- table + quality ----------
    section("Latest sessions", "most recent 15 in the current view")
    recent = f.sort_values("StartDatetime", ascending=False).head(15)
    cols = ["UserID", "ChargerID", "Location", "Charger Category", "Company", "StartDatetime", "Duration", "Demand"]
    show_table(
        recent[cols],
        column_config={
            "Demand": st.column_config.ProgressColumn(
                "Energy (kWh)", format="%.2f", min_value=0, max_value=float(df["Demand"].max())),
            "Duration": st.column_config.NumberColumn("Duration (min)"),
            "StartDatetime": st.column_config.DatetimeColumn("Start", format="YYYY-MM-DD HH:mm"),
        },
    )

    section("Data quality", "checks on the filtered view")
    q = st.columns(4)
    kpi(q[0], "⚠️", "Negative durations", f"{int((f['Duration'] < 0).sum()):,}", "<div class='delta flat'>excluded from averages</div>", "<div class='quality-spacer'></div>", PINK, "#fce7f3")
    kpi(q[1], "♻️", "Duplicate rows", f"{int(f.duplicated().sum()):,}", "<div class='delta flat'>in filtered view</div>", "<div class='quality-spacer'></div>", AMBER, "#fef3c7")
    kpi(q[2], "❓", "Missing values", f"{int(f.isnull().sum().sum()):,}", "<div class='delta flat'>all columns</div>", "<div class='quality-spacer'></div>", INDIGO, "#eef2ff")
    kpi(q[3], "🪫", "Zero-energy sessions", f"{int((f['Demand'] <= 0).sum()):,}", "<div class='delta flat'>Demand ≤ 0</div>", "<div class='quality-spacer'></div>", TEAL, "#ccfbf1")
    st.write("")
    st.download_button("⬇️  Download filtered data (CSV)",
                       f.drop(columns=["Date", "Value"]).to_csv(index=False).encode("utf-8"),
                       file_name="ev_charging_filtered_data.csv", mime="text/csv")


runner = st.fragment(run_every=f"{refresh_s}s" if live else None)(dashboard)

if base_df is None:
    st.warning(base_msg)
    if live:
        time.sleep(refresh_s)
        st.rerun()
else:
    runner(sel_locations, sel_type, sel_company, sel_hours, sel_dates, drop_dupes, realtime)