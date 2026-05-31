import streamlit as st
import requests
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime, timedelta

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="세계 지진 위험도 분석 시스템",
    page_icon="🌍",
    layout="wide",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700;900&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
  --navy:   #07111f;
  --navy2:  #0d1f38;
  --navy3:  #102845;
  --gold:   #c8a84b;
  --gold2:  #e6c97a;
  --red:    #e63946;
  --orange: #f4a261;
  --teal:   #2a9d8f;
  --blue:   #457b9d;
  --border: #d8dde8;
  --bg:     #f2f4f8;
  --text:   #1a2535;
  --muted:  #6b7a99;
}

html, body, [class*="css"] {
  font-family: 'Noto Sans KR', sans-serif;
  background: var(--bg) !important;
  color: var(--text);
}

/* ── TOP HEADER BAR ── */
.sys-header {
  background: linear-gradient(135deg, var(--navy) 0%, var(--navy2) 60%, var(--navy3) 100%);
  margin: -4rem -4rem 2rem -4rem;
  border-bottom: 3px solid var(--gold);
  box-shadow: 0 4px 30px rgba(0,0,0,0.5);
}
.sys-topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 2.4rem;
  border-bottom: 1px solid rgba(200,168,75,0.2);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem;
  color: rgba(255,255,255,0.4);
  letter-spacing: 0.6px;
}
.sys-topbar .accent { color: var(--gold); }

.sys-brand {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  padding: 1.4rem 2.4rem 1rem;
}
.brand-emblem {
  width: 62px; height: 62px;
  background: rgba(200,168,75,0.12);
  border: 2px solid var(--gold);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.9rem;
  flex-shrink: 0;
  box-shadow: 0 0 20px rgba(200,168,75,0.2);
}
.brand-en {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.65rem;
  color: var(--gold);
  letter-spacing: 2.5px;
  text-transform: uppercase;
  margin-bottom: 4px;
}
.brand-kr {
  font-size: 1.6rem;
  font-weight: 900;
  color: #fff;
  letter-spacing: -0.5px;
  line-height: 1.1;
}
.brand-sub {
  font-size: 0.75rem;
  color: rgba(255,255,255,0.45);
  margin-top: 5px;
  font-weight: 300;
  letter-spacing: 0.3px;
}
.status-badge {
  margin-left: auto;
  background: rgba(42,157,143,0.15);
  border: 1px solid rgba(42,157,143,0.5);
  color: #4ecdc4;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.65rem;
  padding: 4px 12px;
  border-radius: 3px;
  letter-spacing: 1.5px;
  display: flex; align-items: center; gap: 6px;
}
.status-dot {
  width: 7px; height: 7px;
  background: #4ecdc4;
  border-radius: 50%;
  animation: pulse 2s infinite;
}
@keyframes pulse {
  0%,100% { opacity:1; }
  50%      { opacity:0.3; }
}

.sys-nav {
  display: flex;
  border-top: 1px solid rgba(255,255,255,0.07);
  padding: 0 2.4rem;
}
.nav-tab {
  padding: 10px 22px;
  font-size: 0.8rem;
  color: rgba(255,255,255,0.5);
  border-right: 1px solid rgba(255,255,255,0.06);
  font-weight: 500;
  letter-spacing: 0.2px;
  cursor: default;
}
.nav-tab.active {
  background: rgba(200,168,75,0.12);
  color: var(--gold);
  border-bottom: 2px solid var(--gold);
}

/* ── INPUT SIDE PANEL ── */
.panel {
  background: #fff;
  border-radius: 8px;
  border: 1px solid var(--border);
  box-shadow: 0 2px 14px rgba(7,17,31,0.07);
  margin-bottom: 1rem;
  overflow: hidden;
}
.panel-head {
  background: var(--navy);
  padding: 0.65rem 1.1rem;
  display: flex; align-items: center; gap: 8px;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem;
  color: var(--gold);
  letter-spacing: 1.5px;
  text-transform: uppercase;
  font-weight: 600;
}
.panel-body { padding: 1rem 1.2rem; }

div[data-testid="stButton"] > button {
  background: linear-gradient(135deg, var(--navy), var(--navy3)) !important;
  color: #fff !important;
  border: 1px solid var(--gold) !important;
  border-radius: 4px !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-weight: 600 !important;
  font-size: 0.82rem !important;
  letter-spacing: 1.5px !important;
  text-transform: uppercase !important;
  width: 100% !important;
  padding: 0.7rem 1rem !important;
  box-shadow: 0 2px 10px rgba(7,17,31,0.3) !important;
  transition: all 0.2s !important;
}
div[data-testid="stButton"] > button:hover {
  background: linear-gradient(135deg, var(--navy2), #1a3e6e) !important;
  box-shadow: 0 4px 20px rgba(200,168,75,0.25) !important;
}

/* ── RICHTER SCALE VISUAL ── */
.richter-bar {
  display: flex;
  height: 8px;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 4px;
}
.richter-seg { flex:1; }

.ref-table { width:100%; border-collapse:collapse; }
.ref-table td {
  padding: 5px 4px;
  font-size: 0.75rem;
  color: #4a5568;
  border-bottom: 1px solid #f0f2f7;
  vertical-align: middle;
}
.ref-table td:first-child { width: 30px; text-align:center; }
.ref-table tr:last-child td { border-bottom: none; }
.mag-badge {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem;
  padding: 1px 6px;
  border-radius: 3px;
  font-weight: 600;
}

/* ── RISK RESULT BANNER ── */
.risk-banner {
  border-radius: 8px;
  padding: 1.1rem 1.4rem;
  margin-bottom: 1.2rem;
  display: flex;
  align-items: center;
  gap: 1.2rem;
  border-left: 5px solid;
  box-shadow: 0 3px 16px rgba(0,0,0,0.15);
}
.risk-meta {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.62rem;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  opacity: 0.65;
  margin-bottom: 4px;
}
.risk-value { font-size: 1.2rem; font-weight: 900; }
.risk-very-high { background:#180808; color:#ff7070; border-color:#e63946; }
.risk-high      { background:#1a1005; color:#ffb36b; border-color:#f4a261; }
.risk-medium    { background:#191600; color:#ffe26b; border-color:#e6b800; }
.risk-low       { background:#061510; color:#64ffbe; border-color:#2a9d8f; }
.risk-none      { background:#f0f4ff; color:#4a5568; border-color:#a0aec0; }

/* ── STAT CARDS ── */
.stat-row { display:grid; grid-template-columns:repeat(4,1fr); gap:0.75rem; margin-bottom:1rem; }
.stat-card {
  background: #fff;
  border-radius: 8px;
  border: 1px solid var(--border);
  padding: 0.85rem 0.9rem;
  box-shadow: 0 2px 8px rgba(7,17,31,0.05);
  position: relative;
  overflow: hidden;
  text-align: center;
}
.stat-card::after {
  content: '';
  position: absolute;
  bottom: 0; left: 0; right: 0;
  height: 3px;
}
.sc-total::after  { background: var(--navy); }
.sc-max::after    { background: var(--red); }
.sc-avg::after    { background: var(--orange); }
.sc-strong::after { background: var(--teal); }
.stat-icon  { font-size: 1.2rem; margin-bottom: 0.2rem; }
.stat-num   { font-family:'IBM Plex Mono',monospace; font-size:1.5rem; font-weight:600; color:var(--navy); line-height:1; }
.stat-lbl   { font-size:0.68rem; color:var(--muted); margin-top:3px; font-weight:500; letter-spacing:0.3px; }

/* ── MAP WRAPPER ── */
.map-wrap {
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid var(--border);
  box-shadow: 0 2px 14px rgba(7,17,31,0.08);
}
.map-topbar {
  background: var(--navy);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.65rem 1.1rem;
}
.map-title-txt {
  font-family:'IBM Plex Mono',monospace;
  font-size: 0.72rem;
  color: var(--gold);
  letter-spacing: 1.5px;
  text-transform: uppercase;
  font-weight: 600;
}
.map-live-badge {
  background: rgba(78,205,196,0.12);
  border: 1px solid rgba(78,205,196,0.4);
  color: #4ecdc4;
  font-family:'IBM Plex Mono',monospace;
  font-size: 0.6rem;
  padding: 2px 8px;
  border-radius: 3px;
  letter-spacing: 1.2px;
  display:flex; align-items:center; gap:5px;
}

.legend-bar {
  background: white;
  border-top: 1px solid var(--border);
  padding: 0.6rem 1.1rem;
  display: flex;
  gap: 1.4rem;
  align-items: center;
  flex-wrap: wrap;
}
.lg-label {
  font-family:'IBM Plex Mono',monospace;
  font-size: 0.6rem;
  color: var(--muted);
  letter-spacing:1px;
  text-transform:uppercase;
  font-weight:600;
  margin-right:0.2rem;
}
.lg-item { display:flex; align-items:center; gap:5px; font-size:0.75rem; color:#4a5568; }
.lg-dot  { width:10px; height:10px; border-radius:50%; flex-shrink:0; }

/* ── EMPTY STATE ── */
.empty-wrap {
  height: 460px;
  display: flex; flex-direction:column;
  align-items:center; justify-content:center;
  background: #fff;
  border-radius:8px;
  border: 1px solid var(--border);
  box-shadow: 0 2px 14px rgba(7,17,31,0.07);
}
.empty-icon { font-size:3.5rem; opacity:0.18; margin-bottom:1rem; }
.empty-txt  {
  font-family:'IBM Plex Mono',monospace;
  font-size:0.78rem;
  color:var(--muted);
  letter-spacing:2px;
  text-transform:uppercase;
}
.empty-sub  { font-size:0.72rem; color:#bbb; margin-top:6px; }

/* ── FOOTER ── */
.sys-footer {
  background: var(--navy);
  color: rgba(255,255,255,0.35);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.67rem;
  letter-spacing: 0.5px;
  text-align: center;
  padding: 1.1rem;
  margin: 2rem -4rem -4rem -4rem;
  border-top: 1px solid rgba(200,168,75,0.2);
}
.sys-footer .fg { color: var(--gold); }
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def fetch_earthquakes(lat, lon, radius_km=1000):
    end_time   = datetime.utcnow()
    start_time = end_time - timedelta(days=30)
    params = {
        "format": "geojson",
        "starttime": start_time.strftime("%Y-%m-%d"),
        "endtime":   end_time.strftime("%Y-%m-%d"),
        "latitude":  lat, "longitude": lon,
        "maxradiuskm": radius_km,
        "minmagnitude": 1.0,
        "orderby": "time", "limit": 500,
    }
    try:
        r = requests.get("https://earthquake.usgs.gov/fdsnws/event/1/query", params=params, timeout=15)
        r.raise_for_status()
        rows = []
        for f in r.json().get("features", []):
            p, c = f["properties"], f["geometry"]["coordinates"]
            rows.append({
                "magnitude": p.get("mag"),
                "place":     p.get("place", ""),
                "time":      datetime.utcfromtimestamp(p["time"] / 1000),
                "lon": c[0], "lat": c[1], "depth_km": c[2],
            })
        return pd.DataFrame(rows)
    except Exception as e:
        st.warning(f"데이터 로드 오류: {e}")
        return pd.DataFrame()


def classify_risk(df):
    if df.empty:
        return "데이터 없음", "risk-none", "🔘", "UNKNOWN"
    strong   = (df["magnitude"] >= 6.0).sum()
    moderate = (df["magnitude"] >= 4.5).sum()
    avg_mag  = df["magnitude"].mean()
    if strong >= 3 or avg_mag >= 5.5:
        return "매우 높음", "risk-very-high", "🔴", "CRITICAL"
    if strong >= 1 or moderate >= 5 or avg_mag >= 4.0:
        return "높음",    "risk-high",      "🟠", "HIGH"
    if moderate >= 2 or avg_mag >= 3.0:
        return "보통",    "risk-medium",    "🟡", "MODERATE"
    return     "낮음",    "risk-low",       "🟢", "LOW"


def marker_color(mag):
    if mag >= 6.0: return "#e63946"
    if mag >= 4.5: return "#f4a261"
    if mag >= 3.0: return "#2a9d8f"
    return "#457b9d"


def build_map(lat, lon, df):
    m = folium.Map(location=[lat, lon], zoom_start=5,
                   tiles="CartoDB positron", prefer_canvas=True)
    folium.Marker(
        location=[lat, lon],
        tooltip="<b>📍 분석 기준 좌표</b>",
        icon=folium.Icon(color="darkblue", icon="star", prefix="fa"),
    ).add_to(m)
    for _, row in df.iterrows():
        col = marker_color(row["magnitude"])
        folium.CircleMarker(
            location=[row["lat"], row["lon"]],
            radius=max(4, row["magnitude"] * 2.3),
            color=col, fill=True, fill_color=col,
            fill_opacity=0.72, weight=1.2,
            tooltip=(
                f"<b>규모 {row['magnitude']:.1f}</b><br>"
                f"깊이: {row['depth_km']:.0f} km<br>"
                f"일시: {row['time'].strftime('%Y-%m-%d %H:%M')} UTC<br>"
                f"{row['place']}"
            ),
        ).add_to(m)
    return m


# ── HEADER ───────────────────────────────────────────────────────────────────

now_str = datetime.utcnow().strftime("%Y-%m-%d  %H:%M  UTC")
st.markdown(f"""
<div class="sys-header">
  <div class="sys-topbar">
    <span>GLOBAL SEISMIC RISK INTELLIGENCE PLATFORM &nbsp;·&nbsp; POWERED BY USGS FDSN API</span>
    <span>LAST UPDATED: <span class="accent">{now_str}</span></span>
  </div>
  <div class="sys-brand">
    <div class="brand-emblem">🌍</div>
    <div>
      <div class="brand-en">Global Earthquake Risk Analysis System · v2.1</div>
      <div class="brand-kr">세계 지진 위험도 분석 시스템</div>
      <div class="brand-sub">USGS 실시간 지진 데이터 기반 &nbsp;·&nbsp; 반경 내 위험도 자동 산출 &nbsp;·&nbsp; 최근 30일 분석</div>
    </div>
    <div class="status-badge">
      <div class="status-dot"></div> SYSTEM ONLINE
    </div>
  </div>
  <div class="sys-nav">
    <div class="nav-tab active">⚡ 위험도 분석</div>
    <div class="nav-tab">🗺️ 지진 지도</div>
    <div class="nav-tab">📊 통계 현황</div>
    <div class="nav-tab">📡 데이터 출처</div>
    <div class="nav-tab">ℹ️ 시스템 안내</div>
  </div>
</div>
""", unsafe_allow_html=True)


# ── LAYOUT ───────────────────────────────────────────────────────────────────

left, right = st.columns([1, 2.1], gap="large")

with left:

    # Coordinate input panel
    st.markdown('<div class="panel"><div class="panel-head">📐 좌표 입력 &nbsp;·&nbsp; Coordinate Input</div><div class="panel-body">', unsafe_allow_html=True)
    lat    = st.number_input("🌐 위도 (Latitude)",  value=37.50,  min_value=-90.0,  max_value=90.0,  step=0.01, format="%.4f")
    lon    = st.number_input("🌐 경도 (Longitude)", value=127.00, min_value=-180.0, max_value=180.0, step=0.01, format="%.4f")
    radius = st.slider("🔭 분석 반경 (km)", min_value=200, max_value=2000, value=1000, step=100)
    st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    analyze = st.button("⚡  위험도 분석 실행  ·  ANALYZE")

    # Risk criteria
    st.markdown("""
    <div class="panel" style="margin-top:1rem">
      <div class="panel-head">⚠️ 위험도 판정 기준</div>
      <div class="panel-body">
        <table class="ref-table">
          <tr><td>🔴</td><td><b>매우 높음</b></td><td style="font-family:monospace;font-size:0.7rem;color:#888">M6.0+ 3회↑ / 평균 5.5↑</td></tr>
          <tr><td>🟠</td><td><b>높음</b></td><td style="font-family:monospace;font-size:0.7rem;color:#888">M6.0+ 1회↑ / M4.5+ 5회↑</td></tr>
          <tr><td>🟡</td><td><b>보통</b></td><td style="font-family:monospace;font-size:0.7rem;color:#888">M4.5+ 2회↑ / 평균 3.0↑</td></tr>
          <tr><td>🟢</td><td><b>낮음</b></td><td style="font-family:monospace;font-size:0.7rem;color:#888">그 외 경우</td></tr>
        </table>
      </div>
    </div>

    <div class="panel">
      <div class="panel-head">📊 규모 참조표 (리히터 척도)</div>
      <div class="panel-body">
        <div class="richter-bar">
          <div class="richter-seg" style="background:#457b9d;flex:3"></div>
          <div class="richter-seg" style="background:#2a9d8f;flex:2"></div>
          <div class="richter-seg" style="background:#f4a261;flex:2"></div>
          <div class="richter-seg" style="background:#e63946;flex:1"></div>
        </div>
        <table class="ref-table" style="margin-top:6px">
          <tr>
            <td><span style="color:#e63946;font-size:1rem">●</span></td>
            <td><span class="mag-badge" style="background:#1a0408;color:#e63946">M 6.0+</span></td>
            <td>강진 &nbsp;·&nbsp; 구조물 피해 가능</td>
          </tr>
          <tr>
            <td><span style="color:#f4a261;font-size:1rem">●</span></td>
            <td><span class="mag-badge" style="background:#1a1005;color:#f4a261">M 4.5–5.9</span></td>
            <td>중진 &nbsp;·&nbsp; 진동 명확히 감지</td>
          </tr>
          <tr>
            <td><span style="color:#2a9d8f;font-size:1rem">●</span></td>
            <td><span class="mag-badge" style="background:#04150f;color:#2a9d8f">M 3.0–4.4</span></td>
            <td>약진 &nbsp;·&nbsp; 일부 지역 감지</td>
          </tr>
          <tr>
            <td><span style="color:#457b9d;font-size:1rem">●</span></td>
            <td><span class="mag-badge" style="background:#040e17;color:#457b9d">M 3.0 미만</span></td>
            <td>미소지진 &nbsp;·&nbsp; 계기 감지</td>
          </tr>
        </table>
      </div>
    </div>

    <div class="panel">
      <div class="panel-head">🛰️ 데이터 정보</div>
      <div class="panel-body">
        <table class="ref-table">
          <tr><td>🏛️</td><td>출처</td><td style="font-family:monospace;font-size:0.72rem;color:#888">USGS FDSN API</td></tr>
          <tr><td>📅</td><td>분석 기간</td><td style="font-family:monospace;font-size:0.72rem;color:#888">최근 30일</td></tr>
          <tr><td>📏</td><td>최소 규모</td><td style="font-family:monospace;font-size:0.72rem;color:#888">M 1.0 이상</td></tr>
          <tr><td>📦</td><td>최대 수집</td><td style="font-family:monospace;font-size:0.72rem;color:#888">500건/회</td></tr>
        </table>
      </div>
    </div>
    """, unsafe_allow_html=True)


with right:
    if analyze or "df" in st.session_state:
        if analyze:
            with st.spinner("🛰️ USGS 위성 데이터 수집 중…"):
                df = fetch_earthquakes(lat, lon, radius)
            st.session_state.update({"df": df, "lat": lat, "lon": lon})
        else:
            df  = st.session_state["df"]
            lat = st.session_state["lat"]
            lon = st.session_state["lon"]

        risk_label, risk_class, risk_icon, risk_en = classify_risk(df)

        st.markdown(f"""
        <div class="risk-banner {risk_class}">
          <div style="font-size:2.2rem;line-height:1">{risk_icon}</div>
          <div style="flex:1">
            <div class="risk-meta">Seismic Risk Assessment · USGS Real-time · {risk_en}</div>
            <div class="risk-value">예상 위험도 &nbsp;:&nbsp; {risk_label}</div>
          </div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;
                      color:rgba(255,255,255,0.35);text-align:right;line-height:1.8">
            위도 {lat:.4f}°<br>경도 {lon:.4f}°<br>반경 {radius} km
          </div>
        </div>
        """, unsafe_allow_html=True)

        if not df.empty:
            strong_cnt = int((df["magnitude"] >= 6.0).sum())
            st.markdown(f"""
            <div class="stat-row">
              <div class="stat-card sc-total">
                <div class="stat-icon">🌐</div>
                <div class="stat-num">{len(df)}</div>
                <div class="stat-lbl">총 지진 횟수 (30일)</div>
              </div>
              <div class="stat-card sc-max">
                <div class="stat-icon">📈</div>
                <div class="stat-num">{df['magnitude'].max():.1f}</div>
                <div class="stat-lbl">최대 규모 (M)</div>
              </div>
              <div class="stat-card sc-avg">
                <div class="stat-icon">📊</div>
                <div class="stat-num">{df['magnitude'].mean():.2f}</div>
                <div class="stat-lbl">평균 규모 (M)</div>
              </div>
              <div class="stat-card sc-strong">
                <div class="stat-icon">⚠️</div>
                <div class="stat-num">{strong_cnt}</div>
                <div class="stat-lbl">강진 횟수 (M 6.0+)</div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Map
        st.markdown("""
        <div class="map-wrap">
          <div class="map-topbar">
            <span class="map-title-txt">〰 Seismic Event Map &nbsp;·&nbsp; 지진 발생 현황</span>
            <span class="map-live-badge"><span style="width:6px;height:6px;border-radius:50%;background:#4ecdc4;display:inline-block"></span> LIVE · 30 DAYS</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        fmap = build_map(lat, lon, df if not df.empty else pd.DataFrame())
        st_folium(fmap, use_container_width=True, height=440)

        st.markdown("""
        <div style="background:white;border:1px solid var(--border);border-top:none;
                    border-radius:0 0 8px 8px;padding:0.6rem 1.1rem;
                    display:flex;gap:1.4rem;align-items:center;flex-wrap:wrap;margin-bottom:1rem">
          <span class="lg-label">규모 범례</span>
          <div class="lg-item"><span class="lg-dot" style="background:#e63946"></span> M 6.0+ &nbsp;강진</div>
          <div class="lg-item"><span class="lg-dot" style="background:#f4a261"></span> M 4.5–5.9 &nbsp;중진</div>
          <div class="lg-item"><span class="lg-dot" style="background:#2a9d8f"></span> M 3.0–4.4 &nbsp;약진</div>
          <div class="lg-item"><span class="lg-dot" style="background:#457b9d"></span> M 3.0 미만 &nbsp;미소지진</div>
          <div class="lg-item">⭐ &nbsp;분석 위치</div>
        </div>
        """, unsafe_allow_html=True)

        if not df.empty:
            with st.expander("📋 지진 이벤트 상세 목록 보기"):
                display_df = df.copy()
                display_df["time"] = display_df["time"].dt.strftime("%Y-%m-%d %H:%M")
                display_df = display_df[["magnitude","place","time","depth_km","lat","lon"]]
                display_df.columns = ["규모(M)", "발생 위치", "발생 시각(UTC)", "깊이(km)", "위도", "경도"]
                st.dataframe(
                    display_df.sort_values("규모(M)", ascending=False).reset_index(drop=True),
                    use_container_width=True, height=280
                )
    else:
        st.markdown("""
        <div class="empty-wrap">
          <div class="empty-icon">🌍</div>
          <div class="empty-txt">좌표를 입력하고 분석을 실행하세요</div>
          <div class="empty-sub">USGS 실시간 데이터 기반 &nbsp;·&nbsp; 반경 내 위험도 자동 산출</div>
        </div>
        """, unsafe_allow_html=True)


# ── FOOTER ────────────────────────────────────────────────────────────────────

st.markdown("""
<div class="sys-footer">
  데이터 출처: <span class="fg">USGS Earthquake Hazards Program (FDSN API)</span> &nbsp;·&nbsp;
  지도 엔진: <span class="fg">Folium / Leaflet / CartoDB Positron</span> &nbsp;·&nbsp;
  분석 범위: 최근 30일 &nbsp;|&nbsp;
  <span class="fg">세계 지진 위험도 분석 시스템 &nbsp;·&nbsp; Global Seismic Risk Intelligence Platform © 2025</span>
</div>
""", unsafe_allow_html=True)
