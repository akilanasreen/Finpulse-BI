-- ============================================================================
-- FinPulse BI: FinTech Warehouse Star Schema & Executive KPI Views
-- Compatible with PostgreSQL / Snowflake / BigQuery / Redshift
-- ============================================================================

CREATE TABLE IF NOT EXISTS dim_merchants (
    merchant_id      VARCHAR(32) PRIMARY KEY,
    merchant_name    VARCHAR(120) NOT NULL,
    product_line     VARCHAR(40) NOT NULL, -- 'Payment Gateway', 'Neobank & Cards', 'Wealth & Lending'
    region           VARCHAR(30) NOT NULL, -- 'North America', 'Europe', 'APAC'
    tier             VARCHAR(20) NOT NULL, -- 'Enterprise', 'Mid-Market', 'Growth'
    onboarding_date  DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_fintech_transactions (
    txn_date         DATE NOT NULL,
    fiscal_period    VARCHAR(10) NOT NULL, -- 'Q1', 'Q2', 'Q3', 'Q4'
    merchant_id      VARCHAR(32) NOT NULL REFERENCES dim_merchants(merchant_id),
    payment_rail     VARCHAR(40) NOT NULL, -- 'Card Network', 'ACH / Bank Transfer', 'Instant / Real-Time', 'Wire / Cross-Border'
    txn_count        BIGINT NOT NULL,
    approved_count   BIGINT NOT NULL,
    tpv_usd          NUMERIC(18, 2) NOT NULL, -- Total Payment Volume
    take_rate_bps    NUMERIC(8, 2) NOT NULL,  -- Basis points
    interchange_usd  NUMERIC(18, 2) NOT NULL,
    fx_spread_usd    NUMERIC(18, 2) NOT NULL,
    fraud_loss_usd   NUMERIC(18, 2) NOT NULL,
    chargeback_usd   NUMERIC(18, 2) NOT NULL
);

CREATE OR REPLACE VIEW vw_fintech_executive_kpis AS
SELECT
    f.txn_date,
    f.fiscal_period,
    m.merchant_id,
    m.merchant_name,
    m.product_line,
    m.region,
    m.tier,
    f.payment_rail,
    SUM(f.txn_count) AS txn_count,
    SUM(f.approved_count) AS approved_count,
    SUM(f.tpv_usd) AS gross_tpv_usd,
    SUM(f.tpv_usd * (f.take_rate_bps / 10000.0)) AS fee_revenue_usd,
    SUM(f.interchange_usd) AS interchange_usd,
    SUM(f.fx_spread_usd) AS fx_spread_usd,
    SUM(f.tpv_usd * (f.take_rate_bps / 10000.0) + f.interchange_usd + f.fx_spread_usd) AS gross_revenue_usd,
    SUM(f.fraud_loss_usd + f.chargeback_usd) AS risk_losses_usd,
    SUM(f.tpv_usd * (f.take_rate_bps / 10000.0) + f.interchange_usd + f.fx_spread_usd)
        - SUM(f.fraud_loss_usd + f.chargeback_usd) AS net_revenue_usd,
    CASE
        WHEN SUM(f.txn_count) > 0 THEN ROUND((SUM(f.approved_count)::NUMERIC / SUM(f.txn_count)) * 100, 2)
        ELSE 0
    END AS approval_rate_pct,
    CASE
        WHEN SUM(f.tpv_usd) > 0 THEN ROUND((SUM(f.fraud_loss_usd) / SUM(f.tpv_usd)) * 10000, 2)
        ELSE 0
    END AS fraud_bps
FROM fact_fintech_transactions f
JOIN dim_merchants m ON f.merchant_id = m.merchant_id
GROUP BY 1, 2, 3, 4, 5, 6, 7, 8;
