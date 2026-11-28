import numpy as np
import pandas as pd
from pathlib import Path


def generate_raw_fintech_data(output_path: str = "data/raw_fintech_txns.csv", seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2026-01-01", "2026-12-31", freq="W-MON")

    merchants = [
        ("M-101", "ApexCloud Commerce", "Payment Gateway", "North America", "Enterprise"),
        ("M-102", "VeloPay Europe", "Neobank & Cards", "Europe", "Enterprise"),
        ("M-103", "KoboPay Asia", "Payment Gateway", "APAC", "Enterprise"),
        ("M-104", "NovaVault Capital", "Wealth & Lending", "North America", "Enterprise"),
        ("M-105", "NordicLedger AB", "Wealth & Lending", "Europe", "Mid-Market"),
        ("M-106", "StrataCard Inc", "Neobank & Cards", "North America", "Mid-Market"),
        ("M-107", "PacificSwift FX", "Payment Gateway", "APAC", "Mid-Market"),
        ("M-108", "AuraWealth SG", "Wealth & Lending", "APAC", "Growth"),
    ]
    rails = [
        ("Card Network", 0.962, 185, 11.5),
        ("ACH / Bank Transfer", 0.988, 65, 2.8),
        ("Instant / Real-Time", 0.976, 120, 6.2),
        ("Wire / Cross-Border", 0.945, 240, 14.0),
    ]

    rows = []
    for d in dates:
        for m_id, m_name, prod, reg, tier in merchants:
            rail, base_app, base_bps, base_fraud_bps = rails[rng.integers(0, len(rails))]
            tier_mult = {"Enterprise": 2.4, "Mid-Market": 1.2, "Growth": 0.6}[tier]
            tpv = round(float(rng.uniform(450_000, 1_450_000) * tier_mult), 2)
            txn_count = int(tpv / rng.uniform(65, 140))
            app_rate = np.clip(base_app + rng.normal(0, 0.008), 0.88, 0.998)
            approved_count = int(txn_count * app_rate)
            take_rate_bps = round(base_bps + rng.normal(0, 12), 2)
            interchange = round(tpv * rng.uniform(0.0025, 0.0055), 2)
            fx_spread = round(tpv * (0.0042 if reg != "North America" else 0.0015), 2)
            fraud_loss = round(tpv * ((base_fraud_bps + rng.normal(0, 1.5)) / 10_000.0), 2)
            chargeback = round(fraud_loss * rng.uniform(0.25, 0.45), 2)

            rows.append({
                "txn_date": d.strftime("%Y-%m-%d"),
                "merchant_id": m_id,
                "merchant_name": m_name,
                "product_line": prod,
                "region": reg,
                "tier": tier,
                "payment_rail": rail,
                "txn_count": txn_count,
                "approved_count": approved_count,
                "tpv_usd": tpv,
                "take_rate_bps": take_rate_bps,
                "interchange_usd": interchange,
                "fx_spread_usd": fx_spread,
                "fraud_loss_usd": max(0.0, fraud_loss),
                "chargeback_usd": max(0.0, chargeback),
            })

    df = pd.DataFrame(rows)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    out = generate_raw_fintech_data()
    print(f"Generated {len(out)} raw FinTech rows.")
