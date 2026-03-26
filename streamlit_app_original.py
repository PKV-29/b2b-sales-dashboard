import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import requests

# ── PAGE CONFIG ──
st.set_page_config(
    page_title="B2B Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CUSTOM CSS ──
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,400&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; background-color: #060b18; }
.stApp { background-color: #060b18; }
h1,h2,h3 { font-family: 'Syne', sans-serif !important; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0d1b2e 0%,#0a1628 100%);
    border-right: 1px solid rgba(56,189,248,0.12);
}
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }

.kpi-card {
    background: linear-gradient(135deg,#0d1f35 0%,#112240 100%);
    border: 1px solid rgba(56,189,248,0.15);
    border-radius: 16px; padding: 22px 20px;
    position: relative; overflow: hidden;
}
.kpi-card::before {
    content:''; position:absolute; top:0; left:0; right:0; height:3px; border-radius:16px 16px 0 0;
}
.kpi-card.blue::before  { background:#38bdf8; }
.kpi-card.green::before { background:#34d399; }
.kpi-card.orange::before{ background:#fb923c; }
.kpi-card.purple::before{ background:#a78bfa; }
.kpi-label { font-size:11px; letter-spacing:1.5px; text-transform:uppercase; color:#64748b; margin-bottom:8px; }
.kpi-value { font-family:'Syne',sans-serif; font-size:26px; font-weight:800; line-height:1; }
.kpi-value.blue   { color:#38bdf8; }
.kpi-value.green  { color:#34d399; }
.kpi-value.orange { color:#fb923c; }
.kpi-value.purple { color:#a78bfa; }
.kpi-sub { font-size:11px; color:#475569; margin-top:6px; }

.sec-header {
    font-family:'Syne',sans-serif; font-size:17px; font-weight:700; color:#f1f5f9;
    margin:28px 0 12px; border-left:3px solid #38bdf8; padding-left:12px;
}

.insight-card {
    background:linear-gradient(135deg,#0d1f35 0%,#0f2340 100%);
    border:1px solid rgba(56,189,248,0.12);
    border-radius:14px; padding:20px; margin-bottom:14px;
}
.insight-icon { font-size:20px; margin-bottom:6px; }
.insight-title { font-family:'Syne',sans-serif; font-size:12px; font-weight:700;
                 color:#38bdf8; text-transform:uppercase; letter-spacing:1.2px; margin-bottom:8px; }
.insight-body { font-size:13.5px; color:#cbd5e1; line-height:1.65; }
.insight-body b { color:#f1f5f9; }

.improve-pill {
    display:block; background:rgba(52,211,153,0.07);
    border:1px solid rgba(52,211,153,0.2); border-radius:8px;
    padding:12px 14px; margin:6px 0;
    font-size:13px; color:#a7f3d0; line-height:1.55;
}
.improve-pill b { color:#6ee7b7; }

.ai-wrap {
    background:linear-gradient(135deg,#0c1a30 0%,#0e1e38 60%,#071426 100%);
    border:1px solid rgba(167,139,250,0.25);
    border-radius:18px; padding:28px; margin-top:4px;
}
.ai-badge {
    display:inline-flex; align-items:center; gap:6px;
    background:rgba(167,139,250,0.12); border:1px solid rgba(167,139,250,0.25);
    border-radius:20px; padding:4px 14px;
    font-size:11px; font-weight:600; color:#a78bfa;
    letter-spacing:1px; text-transform:uppercase; margin-bottom:18px;
}
.ai-text { font-size:14px; color:#cbd5e1; line-height:1.85; white-space:pre-wrap; }
.ai-text b { color:#f1f5f9; }

.filter-tag {
    display:inline-block; background:rgba(56,189,248,0.08);
    border:1px solid rgba(56,189,248,0.18); border-radius:20px;
    padding:2px 11px; font-size:11px; color:#38bdf8; margin:2px;
}
::-webkit-scrollbar { width:5px; }
::-webkit-scrollbar-track { background:#060b18; }
::-webkit-scrollbar-thumb { background:#1e3a5f; border-radius:3px; }
</style>
""", unsafe_allow_html=True)


# ────────────────────────────────────────
# HELPER: Claude API call
# ────────────────────────────────────────
def call_claude(prompt: str) -> str:
    try:
        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {st.secrets['GROQ_API_KEY']}"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 1000
            },
            timeout=40
        )
        return resp.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ AI service unavailable. Error: {e}"

# ────────────────────────────────────────
# HEADER
# ────────────────────────────────────────
st.markdown("""
<div style='padding:8px 0 4px;'>
  <div style='font-family:Syne,sans-serif;font-size:32px;font-weight:800;color:#f1f5f9;'>
    B2B Sales <span style='color:#38bdf8;'>Intelligence</span> Dashboard
  </div>
  <div style='font-size:13px;color:#475569;margin-top:5px;'>
    Upload · Filter · Analyse · Get AI-Powered Recommendations
  </div>
</div>
<hr style='border:none;border-top:1px solid rgba(56,189,248,0.1);margin:14px 0 8px;'>
""", unsafe_allow_html=True)


# ────────────────────────────────────────
# SIDEBAR
# ────────────────────────────────────────
with st.sidebar:
    st.markdown("<div style='font-family:Syne,sans-serif;font-size:17px;font-weight:700;color:#f1f5f9;padding:8px 0 14px;'>⚙️ Controls</div>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("📂 Upload Excel / CSV", type=["xlsx","csv"])
    st.markdown("---")
    st.markdown("**🔍 Filters**")


# ────────────────────────────────────────
# LOAD DATA
# ────────────────────────────────────────
@st.cache_data
def load_data(file):
    return pd.read_csv(file) if file.name.endswith(".csv") else pd.read_excel(file)

if uploaded_file is None:
    st.markdown("""
    <div style='display:flex;flex-direction:column;align-items:center;justify-content:center;
         height:52vh;text-align:center;'>
      <div style='font-size:60px;margin-bottom:18px;'>📂</div>
      <div style='font-family:Syne,sans-serif;font-size:20px;font-weight:700;color:#1e3a5f;'>
        Upload your sales Excel to begin</div>
      <div style='font-size:13px;color:#334155;margin-top:8px;'>
        Supports <b style='color:#38bdf8;'>.xlsx</b> and <b style='color:#38bdf8;'>.csv</b></div>
      <div style='margin-top:20px;font-size:12px;color:#1e3a5f;background:#0d1f35;
           border:1px solid #1e3a5f;border-radius:10px;padding:10px 22px;'>
        👈 Use the sidebar uploader</div>
    </div>""", unsafe_allow_html=True)
    st.stop()

df_raw = load_data(uploaded_file)
REQUIRED = ["Salesperson_Name","Region","Deals_Closed","Revenue","Target","Calls_Made","Meetings"]
if not all(c in df_raw.columns for c in REQUIRED):
    st.error(f"❌ Missing columns. Need: {REQUIRED}")
    st.stop()

df = df_raw.copy()
df["Achievement_%"] = (df["Revenue"] / df["Target"].replace(0, np.nan) * 100).round(2)
df["Performance_Score"] = (
    0.4 * df["Achievement_%"].fillna(0) / 100 +
    0.3 * df["Deals_Closed"] / df["Deals_Closed"].max() +
    0.2 * df["Calls_Made"]   / df["Calls_Made"].max() +
    0.1 * df["Meetings"]     / df["Meetings"].max()
) * 100


# ────────────────────────────────────────
# SIDEBAR FILTERS
# ────────────────────────────────────────
with st.sidebar:
    all_regions = sorted(df["Region"].unique())
    sel_regions = st.multiselect("Region", all_regions, default=all_regions)

    all_persons = sorted(df["Salesperson_Name"].unique())
    sel_persons = st.multiselect("Salesperson", all_persons, default=all_persons)

    rev_min, rev_max = int(df["Revenue"].min()), int(df["Revenue"].max())
    rev_range = st.slider("Revenue Range (Rs)", rev_min, rev_max,
                          (rev_min, rev_max), step=5000, format="₹%d")

    deal_max = int(df["Deals_Closed"].max())
    deal_range = st.slider("Deals Closed", 0, deal_max, (0, deal_max))

    st.markdown("---")
    top_n = st.slider("Top N in charts", 5, 20, 10)

# ── APPLY FILTERS ──
mask = (
    df["Region"].isin(sel_regions) &
    df["Salesperson_Name"].isin(sel_persons) &
    df["Revenue"].between(*rev_range) &
    df["Deals_Closed"].between(*deal_range)
)
dff = df[mask].copy()

if dff.empty:
    st.warning("⚠️ No data matches current filters. Please widen your selection.")
    st.stop()

sp = dff.groupby("Salesperson_Name").agg(
    Total_Revenue=("Revenue","sum"),
    Total_Target=("Target","sum"),
    Deals_Closed=("Deals_Closed","sum"),
    Calls_Made=("Calls_Made","sum"),
    Meetings=("Meetings","sum"),
    Avg_Perf=("Performance_Score","mean"),
    Region=("Region","first")
).reset_index()
sp["Achievement_%"] = (sp["Total_Revenue"] / sp["Total_Target"] * 100).round(2)

# ── KPI values ──
total_revenue   = dff["Revenue"].sum()
avg_achievement = sp["Achievement_%"].mean()
total_deals     = dff["Deals_Closed"].sum()
avg_perf        = dff["Performance_Score"].mean()
best_performer  = sp.loc[sp["Avg_Perf"].idxmax(), "Salesperson_Name"]
top_region      = dff.groupby("Region")["Revenue"].sum().idxmax()
corr_calls      = dff[["Calls_Made","Revenue"]].corr().loc["Calls_Made","Revenue"]
corr_meet       = dff[["Meetings","Revenue"]].corr().loc["Meetings","Revenue"]
top3            = sp.nlargest(3,"Avg_Perf")
bottom3         = sp.nsmallest(3,"Achievement_%")
reg_table       = dff.groupby("Region").agg(
                      Total_Revenue=("Revenue","sum"),
                      Avg_Achievement=("Achievement_%","mean")
                  ).sort_values("Total_Revenue", ascending=False)

# ── Filter summary ──
tags = ""
if sorted(sel_regions) != sorted(all_regions):
    tags += "".join(f"<span class='filter-tag'>📍 {r}</span>" for r in sel_regions)
if sorted(sel_persons) != sorted(all_persons):
    tags += f"<span class='filter-tag'>👤 {len(sel_persons)} reps</span>"
if tags:
    st.markdown(f"<div style='margin-bottom:8px;font-size:12px;color:#475569;'>Filters active: {tags}</div>",
                unsafe_allow_html=True)


# ════════════════════════════════════════
# KPI CARDS
# ════════════════════════════════════════
st.markdown("<div class='sec-header'>Key Performance Indicators</div>", unsafe_allow_html=True)
c1,c2,c3,c4 = st.columns(4)
for col,cls,label,val,sub in [
    (c1,"blue",  "Total Revenue",      f"Rs {total_revenue/1e7:.2f} Cr", f"{len(dff):,} records"),
    (c2,"green", "Avg Achievement",    f"{avg_achievement:.1f}%",        "vs target"),
    (c3,"orange","Total Deals Closed", f"{total_deals:,}",               f"{sp.shape[0]} reps"),
    (c4,"purple","Avg Perf Score",     f"{avg_perf:.1f}/100",            f"Best: {best_performer}"),
]:
    with col:
        st.markdown(f"""
        <div class='kpi-card {cls}'>
          <div class='kpi-label'>{label}</div>
          <div class='kpi-value {cls}'>{val}</div>
          <div class='kpi-sub'>{sub}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ════════════════════════════════════════
# CHARTS
# ════════════════════════════════════════
BG = "rgba(0,0,0,0)"; GRID = "rgba(30,58,95,0.4)"; FC = "#64748b"

st.markdown("<div class='sec-header'>Revenue Analysis</div>", unsafe_allow_html=True)
ca, cb = st.columns([6,4])

with ca:
    t = sp.nlargest(top_n,"Total_Revenue")
    clrs = ["#34d399" if a>=100 else "#fb923c" if a>=70 else "#f87171" for a in t["Achievement_%"]]
    fig1 = go.Figure(go.Bar(
        x=t["Total_Revenue"]/1e5, y=t["Salesperson_Name"], orientation="h",
        marker_color=clrs,
        text=[f"Rs {r/1e5:.1f}L" for r in t["Total_Revenue"]],
        textposition="outside", textfont=dict(color="white",size=10)
    ))
    fig1.update_layout(
        title=dict(text=f"Top {top_n} Salespersons — Revenue",
                   font=dict(color="#f1f5f9",size=14,family="Syne")),
        paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=FC,family="DM Sans"),
        xaxis=dict(title="Rs Lakhs",color=FC,gridcolor=GRID),
        yaxis=dict(color="#e2e8f0",autorange="reversed"),
        margin=dict(l=0,r=80,t=44,b=10), height=370
    )
    st.plotly_chart(fig1, use_container_width=True)

with cb:
    rr = dff.groupby("Region")["Revenue"].sum().reset_index()
    fig2 = px.pie(rr, values="Revenue", names="Region", hole=0.44,
                  color_discrete_sequence=["#38bdf8","#34d399","#fb923c","#a78bfa"])
    fig2.update_traces(textfont_color="white", textfont_size=12,
                       marker=dict(line=dict(color="#060b18",width=3)))
    fig2.update_layout(
        title=dict(text="Revenue by Region",font=dict(color="#f1f5f9",size=14,family="Syne")),
        paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=FC),
        legend=dict(font=dict(color="#cbd5e1")),
        margin=dict(l=0,r=0,t=44,b=0), height=370
    )
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("<div class='sec-header'>Target vs Achievement & Effort Analysis</div>",
            unsafe_allow_html=True)
cc, cd = st.columns([6,4])

with cc:
    t10 = sp.nlargest(top_n,"Total_Revenue")
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(name="Target", x=t10["Salesperson_Name"],
                          y=t10["Total_Target"]/1e5,
                          marker_color="rgba(100,116,139,0.35)",
                          text=[f"{v:.0f}" for v in t10["Total_Target"]/1e5],
                          textposition="outside", textfont=dict(color="#64748b",size=9)))
    fig3.add_trace(go.Bar(name="Achieved", x=t10["Salesperson_Name"],
                          y=t10["Total_Revenue"]/1e5,
                          marker_color=["#34d399" if a>=100 else "#fb923c" if a>=70
                                        else "#f87171" for a in t10["Achievement_%"]],
                          text=[f"{v:.0f}" for v in t10["Total_Revenue"]/1e5],
                          textposition="outside", textfont=dict(color="white",size=9)))
    fig3.update_layout(
        barmode="group",
        title=dict(text="Target vs Achieved Revenue",font=dict(color="#f1f5f9",size=14,family="Syne")),
        paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=FC,family="DM Sans"),
        xaxis=dict(color=FC,tickangle=-30,gridcolor=GRID),
        yaxis=dict(title="Rs Lakhs",color=FC,gridcolor=GRID),
        legend=dict(font=dict(color="#cbd5e1")),
        margin=dict(l=0,r=0,t=44,b=60), height=370
    )
    st.plotly_chart(fig3, use_container_width=True)

with cd:
    fig4 = px.scatter(sp, x="Calls_Made", y="Total_Revenue", size="Meetings",
                      color="Achievement_%", hover_name="Salesperson_Name",
                      color_continuous_scale="RdYlGn",
                      labels={"Total_Revenue":"Revenue","Calls_Made":"Calls","Achievement_%":"Achievement %"},
                      size_max=45)
    fig4.update_layout(
        title=dict(text="Effort vs Revenue (bubble = meetings)",font=dict(color="#f1f5f9",size=13,family="Syne")),
        paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=FC,family="DM Sans"),
        xaxis=dict(color=FC,gridcolor=GRID),
        yaxis=dict(color=FC,gridcolor=GRID),
        coloraxis_colorbar=dict(tickfont=dict(color=FC),title=dict(font=dict(color=FC))),
        margin=dict(l=0,r=0,t=44,b=10), height=370
    )
    st.plotly_chart(fig4, use_container_width=True)


# ════════════════════════════════════════
# PART D: BUSINESS INSIGHTS
# ════════════════════════════════════════
st.markdown("<div class='sec-header'>Part D — Business Insights</div>", unsafe_allow_html=True)

effort_verdict = "strong" if max(corr_calls,corr_meet)>0.6 else \
                 "moderate" if max(corr_calls,corr_meet)>0.3 else "weak"
effort_color   = {"strong":"#34d399","moderate":"#fb923c","weak":"#f87171"}[effort_verdict]
bot_names      = ", ".join(bottom3["Salesperson_Name"].tolist())

d1, d2 = st.columns(2)

with d1:
    # Q1
    st.markdown(f"""
    <div class='insight-card'>
      <div class='insight-icon'>🏆</div>
      <div class='insight-title'>Which salesperson performs best?</div>
      <div class='insight-body'>
        <b>{top3.iloc[0]['Salesperson_Name']}</b> is the top performer with a score of
        <b>{top3.iloc[0]['Avg_Perf']:.1f}/100</b> and
        <b>{top3.iloc[0]['Achievement_%']:.1f}%</b> target achievement.<br><br>
        🥇 <b>{top3.iloc[0]['Salesperson_Name']}</b> — {top3.iloc[0]['Avg_Perf']:.0f} pts &nbsp;|&nbsp;
        🥈 <b>{top3.iloc[1]['Salesperson_Name']}</b> — {top3.iloc[1]['Avg_Perf']:.0f} pts &nbsp;|&nbsp;
        🥉 <b>{top3.iloc[2]['Salesperson_Name']}</b> — {top3.iloc[2]['Avg_Perf']:.0f} pts
      </div>
    </div>""", unsafe_allow_html=True)

    # Q3
    st.markdown(f"""
    <div class='insight-card'>
      <div class='insight-icon'>📞</div>
      <div class='insight-title'>Is effort linked to performance?</div>
      <div class='insight-body'>
        The effort–revenue relationship is
        <b style='color:{effort_color};'>{effort_verdict}</b>.<br><br>
        • <b>Calls Made ↔ Revenue:</b> {corr_calls:.2f}<br>
        • <b>Meetings ↔ Revenue:</b> {corr_meet:.2f}<br><br>
        {"📌 Meetings drive revenue more than calls — prioritise <b>quality conversations</b> over call volume."
         if corr_meet > corr_calls
         else "📌 Both calls and meetings show similar impact on revenue."}
      </div>
    </div>""", unsafe_allow_html=True)

with d2:
    # Q2
    region_rows = "".join(
        f"• <b>{r}</b>: Rs {row['Total_Revenue']/1e5:.1f}L "
        f"({row['Avg_Achievement']:.1f}% avg achievement)<br>"
        for r, row in reg_table.iterrows()
    )
    st.markdown(f"""
    <div class='insight-card'>
      <div class='insight-icon'>🌍</div>
      <div class='insight-title'>Which region has the highest revenue?</div>
      <div class='insight-body'>
        <b>{reg_table.index[0]}</b> leads all regions with
        <b>Rs {reg_table.iloc[0]['Total_Revenue']/1e5:.1f}L</b> total revenue
        and <b>{reg_table.iloc[0]['Avg_Achievement']:.1f}%</b> avg achievement.<br><br>
        {region_rows}
      </div>
    </div>""", unsafe_allow_html=True)

    # Q4: 3 improvements
    st.markdown(f"""
    <div class='insight-card'>
      <div class='insight-icon'>💡</div>
      <div class='insight-title'>Suggest 3 Improvements</div>
      <div class='insight-body'>
        <div class='improve-pill'>
          <b>① Coach Low Performers</b><br>
          {bot_names} are underperforming. Pair each with a top-3 performer for bi-weekly mentoring sessions.
        </div>
        <div class='improve-pill'>
          <b>② Prioritise Meetings Over Calls</b><br>
          Meetings↔Revenue = {corr_meet:.2f} vs Calls↔Revenue = {corr_calls:.2f}.
          Set a minimum of 3 quality meetings/week per rep.
        </div>
        <div class='improve-pill'>
          <b>③ Replicate {reg_table.index[0]} Region Strategy</b><br>
          Roll out {reg_table.index[0]}'s pitch scripts, territory plans and follow-up cadence
          to the lowest-performing region ({reg_table.index[-1]}).
        </div>
      </div>
    </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════
# AI RECOMMENDATIONS
# ════════════════════════════════════════
st.markdown("<div class='sec-header'>✨ AI-Powered Performance Recommendations</div>",
            unsafe_allow_html=True)

ai_context = f"""You are a senior B2B sales strategist. Analyse this data and give sharp, 
actionable recommendations using the actual names and numbers provided. Be direct.

DATA SUMMARY ({len(dff):,} records · {sp.shape[0]} reps · {dff['Region'].nunique()} regions):
- Total Revenue: Rs {total_revenue:,.0f}
- Avg Target Achievement: {avg_achievement:.1f}%
- Total Deals Closed: {total_deals:,}
- Avg Performance Score: {avg_perf:.1f}/100
- Best Performer: {best_performer} (score {sp.loc[sp['Avg_Perf'].idxmax(),'Avg_Perf']:.1f})
- Worst 3 Achievers: {', '.join(f"{n} ({a:.1f}%)" for n,a in zip(bottom3['Salesperson_Name'], bottom3['Achievement_%']))}
- Top 3 Performers: {', '.join(f"{n} ({s:.1f}pts)" for n,s in zip(top3['Salesperson_Name'], top3['Avg_Perf']))}
- Calls↔Revenue Correlation: {corr_calls:.2f}
- Meetings↔Revenue Correlation: {corr_meet:.2f}
- Top Revenue Region: {top_region} (Rs {reg_table.iloc[0]['Total_Revenue']/1e5:.1f}L)
- Bottom Region: {reg_table.index[-1]} (Rs {reg_table.iloc[-1]['Total_Revenue']/1e5:.1f}L)
- Region breakdown: {'; '.join(f"{r}: Rs {row['Total_Revenue']/1e5:.1f}L" for r,row in reg_table.iterrows())}

Provide a structured analysis with these 5 sections:
1. TEAM HEALTH DIAGNOSIS (2-3 sentences on overall performance)
2. TOP PERFORMER ACTIONS (how to maintain/grow {top3.iloc[0]['Salesperson_Name']}, {top3.iloc[1]['Salesperson_Name']}, {top3.iloc[2]['Salesperson_Name']})
3. RESCUE PLAN FOR LOW ACHIEVERS (specific steps for {', '.join(bottom3['Salesperson_Name'].tolist())})
4. REGIONAL INVESTMENT STRATEGY (where to focus and why, using the actual region data)
5. EFFORT OPTIMISATION (based on correlation data, what reps should do differently this week)

Be specific. Use names. Give concrete actions, not generic advice.
"""

col_btn1, col_btn2, col_btn3 = st.columns([2,1,2])
with col_btn2:
    run_ai = st.button("✨ Generate AI Insights", use_container_width=True)

if run_ai:
    with st.spinner("Analysing your data with Claude AI..."):
        ai_text = call_claude(ai_context)
    import re
    formatted = re.sub(r'\*\*(.*?)\*\*', r'<b style="color:#38bdf8;">\1</b>', ai_text)
    formatted = re.sub(r'^\* ', '✦ ', formatted, flags=re.MULTILINE)
    formatted = formatted.replace('\n\n', '<br><br>').replace('\n', '<br>')
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#0c1a30 0%,#0e1e38 60%,#071426 100%);
                border:1px solid rgba(167,139,250,0.35);border-radius:20px;padding:32px;margin-top:8px;'>
      <div style='display:flex;align-items:center;gap:10px;margin-bottom:20px;'>
        <div style='font-size:28px;'>🤖</div>
        <div>
          <div style='font-family:Syne,sans-serif;font-size:18px;font-weight:800;
                      background:linear-gradient(90deg,#a78bfa,#38bdf8);
                      -webkit-background-clip:text;-webkit-text-fill-color:transparent;'>
            AI Sales Intelligence Report</div>
          <div style='font-size:11px;color:#475569;margin-top:2px;'>
            ✦ {len(dff):,} Records Analysed &nbsp;·&nbsp; Powered by Groq LLaMA</div>
        </div>
      </div>
      <div style='height:1px;background:linear-gradient(90deg,#a78bfa33,#38bdf833,transparent);margin-bottom:22px;'></div>
      <div style='font-size:14px;color:#cbd5e1;line-height:2;white-space:pre-wrap;'>{formatted}</div>
      <div style='height:1px;background:linear-gradient(90deg,transparent,#38bdf833,#a78bfa33);margin-top:22px;'></div>
      <div style='text-align:right;font-size:11px;color:#334155;margin-top:10px;'>
        Generated by LLaMA 3.3 · Groq Infrastructure</div>
    </div>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <div class='ai-wrap' style='text-align:center;padding:40px 20px;'>
      <div style='font-size:44px;margin-bottom:14px;'>🤖</div>
      <div style='font-family:Syne,sans-serif;font-size:15px;font-weight:700;color:#1e3a5f;'>
        AI Recommendations Ready</div>
      <div style='font-size:13px;color:#334155;margin-top:8px;line-height:1.6;'>
        Click <b style='color:#a78bfa;'>Generate AI Insights</b> above to get<br>
        personalised, data-driven coaching for your team.
      </div>
    </div>""", unsafe_allow_html=True)


# ════════════════════════════════════════
# LEADERBOARD
# ════════════════════════════════════════
st.markdown("<div class='sec-header'>Full Salesperson Leaderboard</div>", unsafe_allow_html=True)

lb = sp.sort_values("Avg_Perf", ascending=False).reset_index(drop=True)
lb.index += 1
lb["Status"] = lb["Achievement_%"].apply(
    lambda x: "✅ On Target" if x>=100 else "⚠️ Near Target" if x>=70 else "❌ Below Target")
lb_show = lb[["Salesperson_Name","Region","Total_Revenue","Achievement_%",
              "Deals_Closed","Calls_Made","Meetings","Avg_Perf","Status"]].rename(columns={
    "Salesperson_Name":"Name","Total_Revenue":"Revenue (Rs)",
    "Achievement_%":"Achievement %","Deals_Closed":"Deals",
    "Calls_Made":"Calls","Avg_Perf":"Perf Score"})
lb_show["Revenue (Rs)"]  = lb_show["Revenue (Rs)"].apply(lambda x: f"Rs {x/1e5:.1f}L")
lb_show["Perf Score"]    = lb_show["Perf Score"].apply(lambda x: f"{x:.1f}")
lb_show["Achievement %"] = lb_show["Achievement %"].apply(lambda x: f"{x:.1f}%")
st.dataframe(lb_show, use_container_width=True, height=400)

with st.expander("📋 Raw Filtered Data"):
    st.dataframe(dff, use_container_width=True, height=300)

st.markdown(f"""
<hr style='border:none;border-top:1px solid rgba(56,189,248,0.07);margin:30px 0 14px;'>
<div style='text-align:center;font-size:11px;color:#1e3a5f;padding-bottom:20px;'>
  B2B Sales Intelligence Dashboard &nbsp;·&nbsp; {len(dff):,} records &nbsp;·&nbsp;
  {sp.shape[0]} salespersons &nbsp;·&nbsp; {dff['Region'].nunique()} regions
</div>""", unsafe_allow_html=True)
