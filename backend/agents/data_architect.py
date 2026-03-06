"""
Agent 1: The Data Architect (ETL Agent)
Ingests customer data, computes CLV, and segments customers.
CLV = (Avg Order Value × Purchase Frequency) × Customer Lifespan
"""

import pandas as pd
from datetime import datetime, timedelta
import os
import json

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "customers.csv")

# Reference date for calculations
REFERENCE_DATE = datetime(2026, 3, 6)

# Segmentation thresholds
CHURN_DAYS_THRESHOLD = 180  # No purchase in 180 days = at-risk
WHALE_PERCENTILE = 70       # Top 30% by CLV


def load_customers() -> pd.DataFrame:
    """Load and return raw customer dataframe."""
    df = pd.read_csv(DATA_PATH)
    df["first_purchase_date"] = pd.to_datetime(df["first_purchase_date"])
    df["last_purchase_date"] = pd.to_datetime(df["last_purchase_date"])
    return df


def compute_clv(df: pd.DataFrame, retention_rate: float = 0.80) -> pd.DataFrame:
    """
    Compute Customer Lifetime Value for each customer.
    CLV = (Avg Order Value × Purchase Frequency per Year) × Customer Lifespan in Years × Retention Multiplier
    """
    results = []

    for _, row in df.iterrows():
        lifespan_days = (row["last_purchase_date"] - row["first_purchase_date"]).days
        lifespan_years = max(lifespan_days / 365.25, 0.25)  # Minimum 3 months

        purchase_frequency = row["total_orders"] / lifespan_years
        avg_order_value = row["avg_order_value"]

        # Retention multiplier: higher retention = longer projected future value
        retention_multiplier = 1 / (1 - retention_rate) if retention_rate < 1 else 10

        clv = (avg_order_value * purchase_frequency) * lifespan_years
        projected_clv = clv * (retention_rate * 1.5)

        days_since_last = (REFERENCE_DATE - row["last_purchase_date"]).days

        results.append({
            "id": int(row["id"]),
            "name": row["name"],
            "email": row["email"],
            "total_orders": int(row["total_orders"]),
            "total_spent": float(row["total_spent"]),
            "avg_order_value": float(avg_order_value),
            "purchase_frequency_per_year": round(purchase_frequency, 2),
            "lifespan_years": round(lifespan_years, 2),
            "clv": round(clv, 2),
            "projected_clv": round(projected_clv, 2),
            "days_since_last_purchase": days_since_last,
            "first_purchase_date": row["first_purchase_date"].strftime("%Y-%m-%d"),
            "last_purchase_date": row["last_purchase_date"].strftime("%Y-%m-%d"),
            "retention_multiplier": round(retention_multiplier, 2),
        })

    return results


def segment_customers(customers: list, retention_rate: float = 0.80) -> dict:
    """
    Segment customers into three groups:
    - High Value (Whales): Top 30% by CLV
    - At-Risk (Churning): No purchase in 180+ days OR declining frequency
    - Low Potential: Remainder
    """
    clv_values = [c["clv"] for c in customers]
    clv_values.sort()
    whale_threshold = clv_values[int(len(clv_values) * WHALE_PERCENTILE / 100)] if clv_values else 0

    whales = []
    at_risk = []
    low_potential = []

    for c in customers:
        is_whale = c["clv"] >= whale_threshold
        is_churning = c["days_since_last_purchase"] > CHURN_DAYS_THRESHOLD

        if is_whale and not is_churning:
            c["segment"] = "whale"
            c["segment_label"] = "🐋 High Value (Whale)"
            whales.append(c)
        elif is_churning or (is_whale and is_churning):
            c["segment"] = "at_risk"
            c["segment_label"] = "⚠️ At-Risk (Churning)"
            c["risk_reason"] = f"No purchase in {c['days_since_last_purchase']} days"
            at_risk.append(c)
        else:
            c["segment"] = "low_potential"
            c["segment_label"] = "📊 Low Potential"
            low_potential.append(c)

    total_clv = sum(c["clv"] for c in customers)
    total_revenue = sum(c["total_spent"] for c in customers)

    return {
        "summary": {
            "total_customers": len(customers),
            "total_clv": round(total_clv, 2),
            "total_revenue": round(total_revenue, 2),
            "whale_count": len(whales),
            "at_risk_count": len(at_risk),
            "low_potential_count": len(low_potential),
            "retention_rate": retention_rate,
        },
        "whales": sorted(whales, key=lambda x: x["clv"], reverse=True),
        "at_risk": sorted(at_risk, key=lambda x: x["clv"], reverse=True),
        "low_potential": sorted(low_potential, key=lambda x: x["clv"], reverse=True),
        "all_customers": sorted(customers, key=lambda x: x["clv"], reverse=True),
    }


def run(retention_rate: float = 0.80) -> dict:
    """Main entry point for Agent 1."""
    df = load_customers()
    customers = compute_clv(df, retention_rate)
    segments = segment_customers(customers, retention_rate)
    return segments
