import numpy as np
import pandas as pd
from pathlib import Path


def build_fintech_bi_extract(raw_csv_path: str, output_csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(raw_csv_path, parse_dates=["txn_date"])

    # Standardize categorical dimensions
    for col in ["merchant_name", "product_line", "region", "tier", "payment_rail"]:
        df[col] = df[col].astype(str).str.strip()

    # Derive fiscal quarter
    df["fiscal_period"] = "Q" + df["txn_date"].dt.quarter.astype(str)

    # Core FinTech revenue & risk calculations
    df["fee_revenue_usd"] = df["tpv_usd"] * (df["take_rate_bps"] / 10_000.0)
    df["gross_revenue_usd"] = (
        df["fee_revenue_usd"] + df["interchange_usd"] + df["fx_spread_usd"]
    )
    df["risk_losses_usd"] = df["fraud_loss_usd"] + df["chargeback_usd"]
    df["net_revenue_usd"] = df["gross_revenue_usd"] - df["risk_losses_usd"]

    # Aggregate to BI grain
    bi_df = (
        df.groupby(
            [
                "txn_date",
                "fiscal_period",
                "merchant_id",
                "merchant_name",
                "product_line",
                "region",
                "tier",
                "payment_rail",
            ],
            as_index=False,
        )
        .agg(
            txn_count=("txn_count", "sum"),
            approved_count=("approved_count", "sum"),
            tpv_usd=("tpv_usd", "sum"),
            fee_revenue_usd=("fee_revenue_usd", "sum"),
            interchange_usd=("interchange_usd", "sum"),
            fx_spread_usd=("fx_spread_usd", "sum"),
            gross_revenue_usd=("gross_revenue_usd", "sum"),
            risk_losses_usd=("risk_losses_usd", "sum"),
            fraud_loss_usd=("fraud_loss_usd", "sum"),
            net_revenue_usd=("net_revenue_usd", "sum"),
        )
    )

    bi_df["approval_rate_pct"] = np.where(
        bi_df["txn_count"] > 0,
        (bi_df["approved_count"] / bi_df["txn_count"]) * 100.0,
        0.0,
    ).round(2)

    bi_df["fraud_bps"] = np.where(
        bi_df["tpv_usd"] > 0,
        (bi_df["fraud_loss_usd"] / bi_df["tpv_usd"]) * 10_000.0,
        0.0,
    ).round(2)

    bi_df["net_take_rate_bps"] = np.where(
        bi_df["tpv_usd"] > 0,
        (bi_df["net_revenue_usd"] / bi_df["tpv_usd"]) * 10_000.0,
        0.0,
    ).round(2)

    Path(output_csv_path).parent.mkdir(parents=True, exist_ok=True)
    bi_df.to_csv(output_csv_path, index=False)
    return bi_df


if __name__ == "__main__":
    summary = build_fintech_bi_extract(
        "data/raw_fintech_txns.csv",
        "data/sample_fintech_kpis.csv",
    )
    print(f"Exported {len(summary)} BI rows | Net Revenue: ${summary['net_revenue_usd'].sum():,.2f}")
