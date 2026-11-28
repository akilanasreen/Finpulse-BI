# FinPulse BI — End-to-End FinTech Analytics Project

FinPulse BI is a full-stack FinTech executive analytics project covering data modeling, transformation, BI metric definitions, and interactive visualization. It pairs a SQL star schema (dim_merchants, fact_fintech_transactions, and executive KPI views) and a pandas/numpy ETL pipeline with Power BI DAX measures, Tableau calculated/LOD fields, pre-generated sample payment telemetry, and a dual-theme HTML dashboard demo featuring live slicers and an embedded code viewer.   
## Project Structure

```text
finpulse_bi_project/
├── README.md
├── requirements.txt
├── sql/
│   └── 01_fintech_warehouse_schema.sql      # Star schema DDL (dim_merchants, fact_fintech_transactions) & executive KPI view
├── python/
│   ├── generate_sample_data.py             # Generates realistic raw FinTech transaction telemetry
│   └── etl_fintech_pipeline.py             # Cleans, aggregates, and exports BI-ready CSV/Parquet extracts
├── bi_formulas/
│   ├── powerbi_dax_measures.dax            # Power BI DAX measures (TPV, Net Revenue, Take Rate, Fraud BPS, YoY)
│   └── tableau_calculated_fields.txt       # Tableau calculated fields & Level of Detail (LOD) expressions
├── data/
│   └── sample_fintech_kpis.csv             # Pre-generated sample dataset ready for Power BI / Tableau import
└── web_demo/
    └── finpulse_bi_dashboard.html          # Interactive dual-theme (Power BI & Tableau) executive dashboard + code viewer
```

## Quickstart

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the ETL pipeline:**
   ```bash
   python python/generate_sample_data.py
   python python/etl_fintech_pipeline.py
   ```
3. **Open the Interactive Web Dashboard:**
   Open `web_demo/finpulse_bi_dashboard.html` in any modern browser to explore live slicers, switch between Power BI and Tableau themes, and inspect all SQL, Python, DAX, and Tableau formulas.
