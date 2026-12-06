"""Kenya Vegetation Intelligence — dashboard for notebooks 01–07."""
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Kenya Vegetation Intelligence", page_icon="🌿", layout="wide", initial_sidebar_state="expanded")

# Compact layout, compatible with native Streamlit light and dark themes.
st.markdown("""
<style>
.block-container {padding-top: 2.4rem; padding-bottom: 2rem; max-width: 1600px;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top: .5rem;}
[data-testid="stMetric"] {border: 1px solid rgba(130,150,140,.28); border-radius: 12px; padding: .9rem 1rem;}
[data-testid="stMetricValue"] {font-size: 1.75rem;}
[data-testid="stMetricLabel"] {font-size: .84rem;}
h1 {font-size: clamp(1.8rem, 3vw, 2.65rem) !important; letter-spacing: -.035em; padding-bottom: .25rem !important;}
h2 {letter-spacing: -.025em; font-size: 1.55rem !important;}
[data-testid="stSidebar"] [role="radiogroup"] {gap: .32rem;}
</style>
""", unsafe_allow_html=True)
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
MAPS = ROOT / "outputs" / "maps"
COLORS = {"Severe Stress":"#B91C1C", "Moderate Stress":"#EA580C", "Mild Stress":"#D5A100", "Near Normal":"#84A98C", "Improved":"#4CAF50", "Strongly Above Average":"#166534", "No Data":"#A3A3A3", "No Forecast":"#A3A3A3"}
ORDER = list(COLORS)[:6]
PRIORITY = {"Combined Vegetation and Erosion Priority":"#B91C1C", "Vegetation Decline Priority":"#EA580C", "Elevated Relative Erosion Potential":"#D97706", "Insufficient Erosion Evidence":"#9CA3AF", "Other Observed Regions":"#84A98C", "No Vegetation Data":"#D1D5DB", "No Data":"#D1D5DB"}

@st.cache_data
def csv(path, dates=()):
    df = pd.read_csv(path, parse_dates=list(dates))
    if "PCODE" in df:
        df["PCODE"] = df.PCODE.astype(str).str.strip().str.upper()
    return df

@st.cache_data
def geo(path):
    obj = json.loads(path.read_text(encoding="utf-8"))
    feats = [f for f in obj["features"] if str(f["properties"].get("adm_level")) in {"2", "2.0"}]
    for f in feats:
        f["properties"]["PCODE"] = str(f["properties"]["PCODE"]).strip().upper()
    return {"type":"FeatureCollection", "features":feats}, pd.DataFrame([f["properties"] for f in feats])

required = {"history": DATA / "kenya_ndvi_rainfall_integrated.csv", "forecasts": DATA / "ndvi_regional_forecasts.csv", "metrics": DATA / "ndvi_test_metrics.csv", "validation": DATA / "ndvi_validation_metrics.csv", "performance": DATA / "ndvi_regional_model_performance.csv", "predictions": DATA / "ndvi_test_predictions.csv", "spatial": MAPS / "kenya_integrated_degradation_assessment.geojson"}
missing = [str(p.relative_to(ROOT)) for p in required.values() if not p.exists()]
if missing:
    st.error("Required notebook exports are missing. Check the project directory and rerun the relevant export cells.")
    st.code("\n".join(missing))
    st.stop()

history = csv(required["history"], ("date",))
history = history.loc[history.adm_level.eq(2)].sort_values(["PCODE", "date"])
forecasts = csv(required["forecasts"], ("Forecast_Origin", "Forecast_Date"))
metrics = csv(required["metrics"])
validation = csv(required["validation"])
performance = csv(required["performance"])
predictions = csv(required["predictions"], ("date", "Target_Date"))
geometry, regions = geo(required["spatial"])
if history.duplicated(["PCODE","date"]).any() or forecasts.duplicated(["PCODE","Forecast_Horizon"]).any() or regions.PCODE.duplicated().any():
    st.error("Duplicate regional keys found. Check the notebook exports before continuing.")
    st.stop()
if not set(history.PCODE).issubset(set(regions.PCODE)) or not set(forecasts.PCODE).issubset(set(regions.PCODE)):
    st.error("Some observed or forecasted PCODEs have no matching boundary.")
    st.stop()

names = history[["PCODE","Region_Name"]].drop_duplicates("PCODE").set_index("PCODE")["Region_Name"].to_dict()
latest_date = history.date.max()
latest = history[history.date.eq(latest_date)]

st.title("Kenya Vegetation Intelligence")
st.caption("ENVIRONMENTAL MONITORING  /  KENYA  /  ADM2")
st.caption(f"Satellite vegetation health · Climate variability · Erosion potential · Forecasts | Latest observation: {latest_date:%d %b %Y}")
st.sidebar.title("KVI")
st.sidebar.caption("Kenya Vegetation Intelligence")
st.sidebar.markdown("---")
st.sidebar.subheader("Explore")
page = st.sidebar.radio("Dashboard section", ["Overview", "Vegetation health", "Climate & rainfall", "Land degradation", "Predictive analytics", "Methodology & data"])
st.sidebar.markdown("---")
st.sidebar.subheader("Regional filters")
code = st.sidebar.selectbox("Region", sorted(names, key=lambda k: names[k]), format_func=lambda k: f"{names[k]} ({k})")
lo, hi = int(history.date.dt.year.min()), int(history.date.dt.year.max())
years = st.sidebar.slider("Historical years", lo, hi, (max(lo, hi-5), hi))
region = history[(history.PCODE.eq(code)) & history.date.dt.year.between(*years)]
st.sidebar.caption(f"{history.PCODE.nunique()} observed regions · {len(regions)} mapped boundaries")
st.sidebar.caption("Year filters apply to regional history charts and downloads. Maps and forecast snapshots retain their full geographic coverage.")
st.sidebar.markdown("---")
st.sidebar.caption("Research prototype · NDVI is a vegetation indicator, not direct evidence of land degradation.")
st.divider()


def plot(fig):
    fig.update_layout(
        margin=dict(l=12,r=15,t=86,b=25), legend_title_text="",
        title=dict(x=0.01, font=dict(size=17)),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
        hoverlabel=dict(namelength=-1),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)"
    )
    st.plotly_chart(fig, use_container_width=True, theme="streamlit", config={"displaylogo": False})


def history_lines(frame, columns, title, ylabel, colors):
    fig = px.line(frame.rename(columns=columns), x="date", y=list(columns.values()),
                  labels={"value":ylabel,"date":"Observation date","variable":"Series"},
                  color_discrete_sequence=colors, title=title)
    fig.update_traces(line=dict(width=2))
    fig.update_layout(height=420, hovermode="x unified")
    fig.update_xaxes(rangeslider_visible=True, rangeslider_thickness=.07)
    plot(fig)


def map_categories(frame, column, colors, title, missing_label="No Data"):
    frame = frame.copy()
    frame[column] = frame[column].fillna(missing_label).astype(str)
    fig = px.choropleth(frame, geojson=geometry, locations="PCODE", featureidkey="properties.PCODE", color=column, color_discrete_map=colors, hover_name="Region_Name", hover_data={"PCODE":True}, title=title)
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    fig.update_layout(height=590)
    plot(fig)


def map_numeric(frame, column, title, scale="YlOrRd"):
    # Draw missing regions separately in grey, never assign zero to missing data.
    frame = frame.copy()
    absent = frame[frame[column].isna()]
    present = frame[frame[column].notna()]
    fig = go.Figure()
    if not absent.empty:
        fig.add_trace(go.Choropleth(geojson=geometry, locations=absent.PCODE, featureidkey="properties.PCODE", z=[0]*len(absent), colorscale=[[0,"#D1D5DB"],[1,"#D1D5DB"]], showscale=False, text=absent.Region_Name, hovertemplate="%{text}<br>No data<extra></extra>", marker_line_width=.25))
    if not present.empty:
        fig.add_trace(go.Choropleth(geojson=geometry, locations=present.PCODE, featureidkey="properties.PCODE", z=present[column], colorscale=scale, text=present.Region_Name, hovertemplate="%{text}<br>%{z:.4f}<extra></extra>", marker_line_width=.25, colorbar_title=column))
    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    fig.update_layout(title=title, height=590)
    plot(fig)
    st.caption("Grey regions: no data or excluded by the coverage criterion.")


def download(df, filename, label="Download CSV"):
    st.download_button(label, df.to_csv(index=False).encode("utf-8"), filename, "text/csv", key=filename)


def condition_chart(frame, column, title):
    counts = frame[column].value_counts().reindex(ORDER, fill_value=0).rename_axis("Condition").reset_index(name="Regions")
    plot(px.bar(counts, x="Condition", y="Regions", color="Condition", color_discrete_map=COLORS, title=title))

if page == "Overview":
    c = st.columns(4)
    c[0].metric("Observed ADM2 regions", history.PCODE.nunique())
    c[1].metric("Boundary regions", len(regions))
    c[2].metric("Latest mean NDVI", f"{latest.vim.mean():.3f}")
    c[3].metric("Robust decline regions", int(regions.get("Monitoring_Priority", pd.Series(dtype=str)).eq("High Monitoring Priority").sum()))
    st.caption("Mean NDVI is an unweighted mean of observed regions, not a national area-weighted estimate.")
    st.progress(len(names)/len(regions), text=f"Vegetation observation coverage: {len(names)} of {len(regions)} ADM2 regions ({len(names)/len(regions):.1%} of units, not land area)")
    st.subheader("Latest vegetation observations")
    current = regions[["PCODE","Region_Name"]].merge(latest[["PCODE","vegetation_condition"]], on="PCODE", how="left", validate="one_to_one")
    map_categories(current, "vegetation_condition", COLORS, f"Observed condition: {latest_date:%d %B %Y}")
    condition_chart(latest, "vegetation_condition", "Latest condition counts — observed regions")
    st.subheader("Regional monitoring priorities")
    if "Joint_Monitoring_Priority" in regions:
        st.dataframe(regions["Joint_Monitoring_Priority"].value_counts(dropna=False).rename("Regions"), use_container_width=True)

elif page == "Vegetation health":
    st.subheader(f"Vegetation history — {names[code]}")
    snapshot = latest.loc[latest.PCODE.eq(code)]
    if not snapshot.empty:
        item = snapshot.iloc[0]
        c = st.columns(3)
        c[0].metric("Latest observed NDVI", f"{item.vim:.3f}")
        c[1].metric("Latest relative anomaly", f"{item.ndvi_anomaly_pct:+.2f}%" if pd.notna(item.ndvi_anomaly_pct) else "Unavailable")
        c[2].metric("Latest vegetation condition", str(item.vegetation_condition))
        st.caption(f"Latest snapshot: {latest_date:%d %B %Y}; independent of the historical year filter.")
    history_lines(region, {"vim":"Observed NDVI", "vim_avg":"WFP historical reference"}, "Vegetation index over time", "NDVI", ["#38BFA0", "#8B9DB9"])
    anomaly = px.line(region, x="date", y="ndvi_anomaly_pct", title="Relative vegetation anomaly", labels={"date":"Observation date","ndvi_anomaly_pct":"NDVI anomaly (%)"}, color_discrete_sequence=["#38BFA0"])
    anomaly.add_hline(y=0, line_dash="dot", line_color="#94A3B8")
    anomaly.add_hline(y=-5, line_dash="dash", line_color="#D97706", annotation_text="Stress threshold (−5%)")
    plot(anomaly)
    annual = region[region.date.dt.year.between(2003,2025)].assign(Year=lambda d:d.date.dt.year).groupby("Year",as_index=False).agg(Mean_NDVI=("vim","mean"), Observations=("vim","count"))
    plot(px.line(annual[annual.Observations.eq(36)], x="Year", y="Mean_NDVI", markers=True, title="Complete-year mean NDVI"))
    download(region, "regional_vegetation_history.csv")

elif page == "Climate & rainfall":
    st.subheader(f"Rainfall and vegetation — {names[code]}")
    st.caption("Rainfall version is retained from the source. Historical plots may include preliminary observations; model inputs use lagged finalized rainfall.")
    history_lines(region, {"rfh":"Observed rainfall", "rfh_avg":"Historical rainfall reference"}, "Dekadal rainfall and historical reference", "Rainfall (mm)", ["#38A4E5", "#8B9DB9"])
    plot(px.scatter(region, x="Rainfall_Anomaly_mm", y="ndvi_anomaly", color="version", title="Contemporaneous rainfall and NDVI anomalies", labels={"Rainfall_Anomaly_mm":"Rainfall anomaly (mm)","ndvi_anomaly":"NDVI anomaly"}))
    st.caption("Contemporaneous association is descriptive; rainfall response can be delayed and correlation is not causation.")
    download(region[["PCODE","Region_Name","date","rfh","rfh_avg","Rainfall_Anomaly_mm","ndvi_anomaly","version"]], "regional_rainfall.csv")

elif page == "Land degradation":
    st.subheader("Long-term monitoring and modelled erosion potential")
    st.caption("Erosion units remain unverified; rankings use native raster units. NDVI decline alone does not establish degradation or its cause.")
    if "Joint_Monitoring_Priority" in regions:
        map_categories(regions,"Joint_Monitoring_Priority",PRIORITY,"Combined monitoring priorities")
    if {"Mean_Erosion","Raster_Coverage_Pct"}.issubset(regions.columns):
        eligible = regions.copy()
        eligible.loc[~eligible.Raster_Coverage_Pct.ge(90),"Mean_Erosion"] = None
        map_numeric(eligible,"Mean_Erosion","Mean erosion potential — ≥90% valid raster pixels")
        ranked = eligible.dropna(subset=["Mean_Erosion"]).nlargest(20,"Mean_Erosion").sort_values("Mean_Erosion")
        plot(px.bar(ranked,x="Mean_Erosion",y="Region_Name",orientation="h",title="Top 20 eligible erosion regions"))
    show = [k for k in ["Region_Name","PCODE","Rainfall_Adjusted_Decadal_Trend","FDR_Adjusted_P","Decline_Robustness_Pct","Stress_Frequency_Pct","Mean_Erosion","Raster_Coverage_Pct","Monitoring_Priority","Joint_Monitoring_Priority"] if k in regions]
    st.subheader(f"Selected region — {names[code]}")
    st.dataframe(regions.loc[regions.PCODE.eq(code),show], use_container_width=True, hide_index=True)
    download(regions[show],"regional_degradation_assessment.csv")

elif page == "Predictive analytics":
    st.subheader("NDVI forecasts and historical model evaluation")
    st.warning("Retrospective research forecasts, not a validated real-time early warning system. Forecast origin is the latest dataset date; publication delays and smoothing may affect apparent skill.")
    h = st.radio("Forecast horizon (dekads)", sorted(forecasts.Forecast_Horizon.unique()), horizontal=True)
    f = forecasts[forecasts.Forecast_Horizon.eq(h)].copy()
    origin = f.Forecast_Origin.min(); target = f.Forecast_Date.min()
    st.caption(f"Origin: {origin:%d %B %Y} · Target: {target:%d %B %Y} · Historical reference: 2003–2025")
    if target.date() < pd.Timestamp.now(tz="Africa/Nairobi").date():
        st.info("The target date has passed; this is an archived forecast, not an observed outcome.")
    c=st.columns(3)
    c[0].metric("Forecasted regions",len(f))
    c[1].metric("Forecast stress regions",int(f.Forecast_Condition.isin(ORDER[:3]).sum()))
    c[2].metric("Mean predicted NDVI",f"{f.Forecast_NDVI.mean():.3f}")
    joined=regions[["PCODE","Region_Name"]].merge(f.drop(columns=["Region_Name"],errors="ignore"),on="PCODE",how="left",validate="one_to_one")
    map_categories(joined,"Forecast_Condition",COLORS,f"Predicted conditions: {target:%d %b %Y}","No Forecast")
    condition_chart(f,"Forecast_Condition","Forecast condition counts")
    show=["Region_Name","Forecast_Date","Forecast_Model","Forecast_NDVI","Historical_NDVI","Forecast_Anomaly_Pct","Forecast_Condition","Forecast_Lower","Forecast_Upper"]
    st.subheader("Forecast stress watchlist")
    st.dataframe(f.loc[f.Forecast_Condition.isin(ORDER[:3]),show].sort_values("Forecast_Anomaly_Pct"),use_container_width=True,hide_index=True)
    st.subheader(f"Forecast — {names[code]}")
    st.dataframe(f.loc[f.PCODE.eq(code),show],use_container_width=True,hide_index=True)
    st.caption("Lower and upper values use historical regional 5th/95th percentile residuals; they are not guaranteed 90% prediction intervals.")
    st.subheader("Historical test performance")
    st.dataframe(metrics[metrics.Horizon.eq(h)],hide_index=True,use_container_width=True)
    plot(px.bar(validation[validation.Horizon.eq(h)].sort_values("MAE"),x="Model",y="MAE",title="Validation MAE — lower is better"))
    sample=predictions[(predictions.PCODE.eq(code)) & predictions.Horizon.eq(h)].sort_values("Target_Date")
    history_lines(sample.rename(columns={"date":"Origin_Date", "Target_Date":"date"}), {"Target_NDVI":"Observed NDVI", "Predicted_NDVI":"Predicted NDVI"}, f"Historical test predictions — {names[code]}", "NDVI", ["#38BFA0", "#F59E0B"])
    st.dataframe(performance[(performance.PCODE.eq(code)) & performance.Horizon.eq(h)],hide_index=True,use_container_width=True)
    download(f,"regional_ndvi_forecasts.csv")

else:
    st.subheader("Sources, methodology and limitations")
    st.markdown("""
- **NDVI:** WFP subnational vegetation observations, July 2002–November 2026; 73 observed ADM2 regions. [Source](https://data.humdata.org/dataset/2d8dac3c-e418-46e4-a4ed-0ca86f51d728)
- **Boundaries:** OCHA Kenya administrative boundaries. [Source](https://data.humdata.org/dataset/cod-ab-ken)
- **Rainfall:** CHIRPS/WFP dekadal rainfall; lagged final rainfall inputs used in forecasting.
- **Erosion:** ISRIC RUSLE modelled soil loss potential. [Source](https://zenodo.org/records/17067540). Raster units not independently confirmed.
- **Trend assessment:** rainfall-adjusted trends, sensitivity analysis and relative erosion screening. Not evidence of causation.
- **Forecasting:** Ridge Regression (one dekad), Histogram Gradient Boosting (three dekads); historical train/validation/test partitions 2003–2018 / 2019–2022 / 2023–2025.
- **Uncertainty:** historical residual bands, possible retrospective NDVI smoothing/revision, no verified live publication-time backtest.
- **Coverage:** grey denotes missing observations/forecasts or inadequate erosion coverage, not healthy vegetation. Monitoring priorities are research screening categories, not confirmed degradation diagnoses.
    """)
    st.dataframe(pd.DataFrame({"Input":[str(p.relative_to(ROOT)) for p in required.values()]}),hide_index=True,use_container_width=True)
