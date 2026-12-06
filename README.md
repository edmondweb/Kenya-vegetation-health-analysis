# Kenya Vegetation Intelligence

**Satellite-derived vegetation monitoring, rainfall-adjusted trend analysis, soil erosion screening and short-term NDVI forecasting across Kenya.**

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://kenya-vegetation-intelligence.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Geospatial Analysis](https://img.shields.io/badge/Geospatial-Analysis-248A52)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-scikit--learn-F7931E?logo=scikitlearn&logoColor=white)

**[Explore the interactive dashboard](https://kenya-vegetation-intelligence.streamlit.app/)**

![Kenya vegetation monitoring priorities](outputs/figures/kenya_land_degradation_screening.png)

## Project overview

Vegetation health is an important indicator of agricultural productivity, ecosystem resilience and environmental stress. This project integrates satellite-derived Normalized Difference Vegetation Index (NDVI), rainfall observations, administrative boundaries and modelled soil erosion potential to investigate historical vegetation dynamics and identify areas requiring further monitoring.

The end-to-end workflow combines exploratory data analysis, nonparametric statistical tests, geospatial analysis, climate-adjusted regression, machine learning and an interactive Streamlit dashboard.

### Study coverage

| Indicator | Coverage |
|---|---:|
| NDVI observation period | July 2002 – November 2026 |
| Historical trend analysis | 2003–2025 |
| Temporal resolution | Dekadal (approximately 10 days) |
| NDVI observations | 71,118 |
| Administrative units with NDVI | 81 (8 ADM1 and 73 ADM2) |
| ADM2 boundaries assessed for erosion | 290 |
| Regression sensitivity specifications | 486 |
| Regional forecasts | 146 (73 regions × 2 horizons) |

**Coverage is not nationwide for NDVI:** the source dataset contains 73 of the 290 ADM2 units in the boundary dataset. ADM1 and ADM2 observations overlap and are analysed separately; unit counts do not represent percentages of land area.

## Key findings

- **Historical vegetation trends:** 18 of 73 observed ADM2 regions exhibited statistically significant improvement in annual NDVI under the Mann–Kendall trend analysis with false discovery rate correction. No significant declines were detected by that particular test.
- **Climate-adjusted vegetation decline:** five ADM2 regions showed significant negative residual trends after accounting for rainfall and seasonality, remaining significant across all six tested regression specifications.
- **Soil erosion screening:** Tharaka was the only observed region meeting both the robust vegetation decline and elevated relative erosion potential criteria. This is a screening result, not a causal attribution of land degradation.
- **Forecasting:** Ridge Regression and Histogram Gradient Boosting outperformed persistence and seasonal naïve baselines on the retrospective test set.

### Priority monitoring regions

| Region | Rainfall-adjusted NDVI change per decade | Significant decline specifications | Mean erosion potential (native units) |
|---|---:|---:|---:|
| Ganze | −0.03146 | 6/6 | 4.60 |
| Tharaka | −0.02877 | 6/6 | 8.29 |
| Magarini | −0.02765 | 6/6 | 4.21 |
| Kisauni | −0.02726 | 6/6 | 4.72 |
| Kinango | −0.02345 | 6/6 | 4.41 |

Kisauni has only 76.10% valid raster coverage and is excluded from combined erosion screening under the project's 90% coverage criterion. Tharaka exceeds the upper-quartile mean erosion threshold among eligible observed regions (7.7722 in native raster units). The raster's measurement units have not been independently verified.

[Detailed priority hotspot results](outputs/reports/priority_degradation_hotspots.csv)

![Historical vegetation trends](outputs/figures/annual_ndvi_trends.png)

## Data sources

| Dataset | Provider / source | Application |
|---|---|---|
| [Kenya subnational NDVI](https://data.humdata.org/dataset/2d8dac3c-e418-46e4-a4ed-0ca86f51d728) | World Food Programme / HDX | Historical vegetation health and anomalies |
| [Kenya subnational rainfall](https://data.humdata.org/dataset/ken-rainfall-subnational) | World Food Programme / CHIRPS / HDX | Rainfall variability and lagged vegetation responses |
| [Kenya administrative boundaries](https://data.humdata.org/dataset/cod-ab-ken) | Common Operational Datasets / HDX | ADM1/ADM2 spatial joins and maps |
| [Kenya soil erosion potential raster](https://zenodo.org/records/17067540) | RUSLE dataset archived on Zenodo | Regional modelled erosion potential |

Raw source datasets and large rasters are intentionally excluded from Git. The dashboard-ready CSV and GeoJSON outputs are included. Consult the individual source records for attribution, redistribution terms and dataset-specific metadata.

## Analytical methodology

1. **Data exploration and preprocessing** — validate observation dates, regional identifiers, duplicates, missingness and dekadal completeness; derive NDVI anomalies and vegetation condition categories.
2. **Vegetation health analysis** — investigate annual and seasonal trends, stress frequencies and recent conditions.
3. **Statistical trend analysis** — apply Mann–Kendall tests, Sen's slope estimates, autocorrelation sensitivity checks and Benjamini–Hochberg false discovery rate adjustment.
4. **Geospatial integration** — join administrative boundaries by PCODE, validate geometries and map trends, stress and areas without observations.
5. **Rainfall and climate analysis** — evaluate Pearson/Spearman associations and lagged rainfall responses; fit seasonal regression models with heteroskedasticity- and autocorrelation-consistent (HAC) standard errors.
6. **Land degradation screening** — test alternative rainfall and HAC specifications, calculate RUSLE zonal statistics, and integrate vegetation decline with relative erosion potential.
7. **Predictive modelling** — create historical NDVI and delayed rainfall features, compare baseline and machine learning models, evaluate chronological holdouts and generate regional forecasts with historical error bands.

![Rainfall-adjusted vegetation trends](outputs/figures/rainfall_adjusted_vegetation_map.png)

## Predictive modelling

Models were evaluated using chronological partitions: training (2003–2018), validation (2019–2022) and testing (2023–2025). The partitions are based on target dates with forecast-origin separation to reduce look-ahead leakage. Candidate models included Ridge Regression, Histogram Gradient Boosting, XGBoost, persistence and seasonal naïve baselines.

### Held-out test results

| Forecast horizon | Selected model | MAE | RMSE | R² | MAE reduction vs persistence |
|---|---|---:|---:|---:|---:|
| 1 dekad (~10 days) | Ridge Regression | 0.00283 | 0.00426 | 0.99929 | 83.79% |
| 3 dekads (~30 days) | Histogram Gradient Boosting | 0.01500 | 0.02127 | 0.98222 | 70.01% |

These are retrospective performance measures, not percentages of operational forecasting accuracy. Temporal smoothing or revisions in the satellite products may inflate apparent predictability; historical data publication availability has not been independently established.

[Validation metrics](data/processed/ndvi_validation_metrics.csv) · [Test metrics](data/processed/ndvi_test_metrics.csv) · [Regional model performance](data/processed/ndvi_regional_model_performance.csv)

![Model performance comparison](outputs/figures/ndvi_model_performance.png)

### Forecast snapshot

Forecasts originate from the **11 November 2026** NDVI observation. They are fixed research outputs, not a continuously refreshed forecast service.

| Target date | Region | Forecast anomaly | Screening classification |
|---|---|---:|---|
| 21 November 2026 | Langata | −5.77% | Mild Stress |
| 11 December 2026 | Fafi | −15.55% | Moderate Stress |
| 11 December 2026 | Wajir South | −13.68% | Mild Stress |

Forecast anomalies use the 2003–2025 seasonal reference calculated within the project. Historical observed anomalies use the supplied WFP reference; the two references may differ. Error bands are empirical historical residual quantiles rather than independently calibrated prediction intervals.

![Regional vegetation forecasts](outputs/figures/kenya_ndvi_forecast_map.png)

## Interactive dashboard

The deployed Streamlit application provides six analytical sections:

| Section | Features |
|---|---|
| Overview | Coverage, latest conditions and monitoring priorities |
| Vegetation health | Regional historical NDVI, anomalies and date filters |
| Climate & rainfall | Rainfall patterns and vegetation relationships |
| Land degradation | Spatial erosion potential and monitoring priority comparisons |
| Predictive analytics | Forecast horizons, regional forecasts, historical error bands and model evaluation |
| Methodology & data | Data sources, analytical assumptions and limitations |

**[Launch Kenya Vegetation Intelligence](https://kenya-vegetation-intelligence.streamlit.app/)**

## Repository structure

```text
Kenya-vegetation-health-analysis/
├── dashboard/
│   ├── app.py
│   └── requirements.txt
├── data/
│   └── processed/                 # Dashboard-ready CSV files
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_vegetation_health_analysis.ipynb
│   ├── 03_statistical_trend_analysis.ipynb
│   ├── 04_geospatial_analysis.ipynb
│   ├── 05_rainfall_climate_analysis.ipynb
│   ├── 06_land_degradation_assessment.ipynb
│   └── 07_predictive_modelling.ipynb
├── outputs/
│   ├── figures/
│   ├── maps/
│   └── reports/
├── src/                           # Reserved for reusable modules
├── requirements.txt               # Research environment dependencies
└── README.md
```

## Run locally

The dashboard uses precomputed outputs, so no model training or raw raster download is necessary to launch it.

```bash
git clone https://github.com/edmondweb/Kenya-vegetation-health-analysis.git
cd Kenya-vegetation-health-analysis
python -m venv .venv
```

Activate the environment:

```bash
# Windows (Git Bash)
source .venv/Scripts/activate

# macOS / Linux
# source .venv/bin/activate
```

Install the dashboard dependencies and launch:

```bash
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

Open `http://localhost:8501` in your browser. Python 3.13 is the recommended environment used for dashboard development.

### Reproduce the research notebooks

For full reproduction, create the local directories below and obtain the raw inputs from the linked data sources:

| Local path | Expected source |
|---|---|
| `data/raw/ken-ndvi-subnat-full.csv` | WFP NDVI CSV |
| `data/external/kenya_rainfall.csv` | WFP rainfall CSV |
| `data/external/RUSLE.tif` | RUSLE GeoTIFF |
| `data/boundaries/adm1/` | Extracted Kenya ADM1 boundary data |
| `data/boundaries/adm2/` | Extracted Kenya ADM2 boundary data |

The repository-root `requirements.txt` documents the original research environment, which includes Windows-specific dependencies. On Linux/macOS, use compatible package versions and omit Windows-only packages such as `pywinpty`. Run notebooks 01–07 in order to regenerate intermediate files and trained models. Source updates may yield different results; the included outputs reflect the project's November 2026 NDVI snapshot.

## Technology stack

| Area | Libraries |
|---|---|
| Data processing | Python, pandas, NumPy |
| Statistics | SciPy, statsmodels, pymannkendall |
| Geospatial | GeoPandas, Shapely, Rasterio, rasterstats, Folium |
| Machine learning | scikit-learn, XGBoost, joblib |
| Visualisation | Matplotlib, Seaborn, Plotly |
| Application | Streamlit |
| Research environment | Jupyter Notebook, VS Code |

## Limitations and responsible use

- NDVI measures vegetation greenness; it does not independently establish land degradation, soil loss or its causes.
- Spatial coverage is incomplete. Unobserved regions are not assumed to have healthy vegetation or zero degradation.
- RUSLE values represent modelled erosion potential, not measured soil loss. The raster unit metadata is unverified and the 90% coverage rule is a screening choice.
- Regression residual trends may reflect omitted climate variables, land-use changes or other factors; the analysis is not causal.
- Vegetation stress thresholds and the relative erosion cutoff are project-defined screening criteria, not validated operational alert thresholds.
- Historical satellite smoothing, revision timing and forecast error dependence constrain real-time interpretation of the model results.

This project is intended for exploratory environmental research, data science demonstration and prioritisation of further investigation, not as a substitute for field validation or an official early warning system.

## Author

**[Edmond W.](https://github.com/edmondweb)**

Data science · Geospatial analytics · Environmental intelligence

## Data attribution and licensing

Source datasets remain subject to their respective providers' terms. No repository-wide software license has been declared; consult the repository owner before reusing or redistributing code beyond applicable permissions.
