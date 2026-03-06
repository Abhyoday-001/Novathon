"""
Utility functions for the Product Intelligence Agent.

Includes:
  - Logger setup with file + console output
  - JSON / CSV export
  - Pretty printing helpers
"""

import os
import csv
import json
import logging
from datetime import datetime
from typing import Optional

from .models import StoreAnalysis


def setup_logger(
    name: str = "product_intelligence",
    log_file: Optional[str] = None,
    level: int = logging.INFO,
) -> logging.Logger:
    """
    Set up a logger with both console and optional file handlers.

    Args:
        name: Logger name
        log_file: Optional path for file logging
        level: Logging level (default INFO)

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    # Avoid adding duplicate handlers if called multiple times
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # Console handler with colored formatting
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_fmt = logging.Formatter(
        "%(asctime)s │ %(name)s │ %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler.setFormatter(console_fmt)
    logger.addHandler(console_handler)

    # File handler (optional)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_fmt = logging.Formatter(
            "%(asctime)s | %(name)s | %(levelname)s | %(message)s",
        )
        file_handler.setFormatter(file_fmt)
        logger.addHandler(file_handler)

    return logger


def export_to_json(analysis: StoreAnalysis, filepath: str) -> str:
    """
    Export a StoreAnalysis to a JSON file.

    Args:
        analysis: The completed store analysis
        filepath: Output file path

    Returns:
        Absolute path to the written file
    """
    os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)

    data = {
        "export_timestamp": datetime.now().isoformat(),
        "summary": analysis.summary,
        "total_products": analysis.total_products,
        "high_performing": [
            {**pp.product.model_dump(), "classification": pp.classification.value, "reasons": pp.classification_reasons}
            for pp in analysis.high_performing
        ],
        "average_products": [
            {**pp.product.model_dump(), "classification": pp.classification.value, "reasons": pp.classification_reasons}
            for pp in analysis.average_products
        ],
        "underperforming_products": [
            {**pp.product.model_dump(), "classification": pp.classification.value, "reasons": pp.classification_reasons}
            for pp in analysis.underperforming_products
        ],
        "recommendations": analysis.recommendations,
        "ai_insights": analysis.ai_insights,
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return os.path.abspath(filepath)


def export_to_csv(analysis: StoreAnalysis, filepath: str) -> str:
    """
    Export product data from a StoreAnalysis to a CSV file.

    Args:
        analysis: The completed store analysis
        filepath: Output file path

    Returns:
        Absolute path to the written file
    """
    os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)

    all_products = (
        analysis.high_performing
        + analysis.average_products
        + analysis.underperforming_products
    )

    fieldnames = [
        "name", "price", "rating", "reviews", "classification",
        "description", "url", "image", "sales_count", "stock_status",
        "category", "classification_reasons",
    ]

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for pp in all_products:
            row = pp.product.model_dump()
            row["classification"] = pp.classification.value
            row["classification_reasons"] = "; ".join(pp.classification_reasons)
            # Only keep fields that are in fieldnames (skip nested/complex fields)
            row = {k: v for k, v in row.items() if k in fieldnames}
            writer.writerow(row)

    return os.path.abspath(filepath)


def print_analysis_report(analysis: StoreAnalysis) -> None:
    """Pretty-print a StoreAnalysis to the console."""
    print("\n" + "=" * 70)
    print("  🏪 PRODUCT INTELLIGENCE AGENT — ANALYSIS REPORT")
    print("=" * 70)
    print(f"\n  📝 {analysis.summary}\n")

    def _print_tier(label: str, emoji: str, products):
        if not products:
            return
        print(f"  {emoji} {label} ({len(products)}):")
        print(f"  {'─' * 50}")
        for pp in products:
            p = pp.product
            print(f"    ▸ {p.name}")
            print(f"      💲 ${p.price:.2f}  ⭐ {p.rating}/5  💬 {p.reviews} reviews")
            if pp.classification_reasons:
                print(f"      📌 {', '.join(pp.classification_reasons)}")
            print()

    _print_tier("HIGH PERFORMING", "🟢", analysis.high_performing)
    _print_tier("AVERAGE", "🟡", analysis.average_products)
    _print_tier("UNDERPERFORMING", "🔴", analysis.underperforming_products)

    if analysis.recommendations:
        print(f"  📋 RECOMMENDATIONS:")
        print(f"  {'─' * 50}")
        for rec in analysis.recommendations:
            print(f"    {rec}")
        print()

    if analysis.ai_insights:
        print(f"  🤖 AI INSIGHTS:")
        print(f"  {'─' * 50}")
        for line in analysis.ai_insights.split("\n"):
            print(f"    {line}")
        print()

    print("=" * 70 + "\n")
