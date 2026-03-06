#!/usr/bin/env python3
"""
Product Intelligence Agent — Standalone CLI Runner.

Usage:
    python run_product_agent.py --demo                          # Run with sample data (JSON output)
    python run_product_agent.py --url "https://example.com"     # Scrape a URL
    python run_product_agent.py --html path/to/file.html        # Parse local HTML
    python run_product_agent.py --demo --format pretty          # Human-readable report
    python run_product_agent.py --demo --export both            # Export JSON + CSV files
"""

import argparse
import sys
import os
import json

# Add parent dir to path so we can import the agents package
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.product_intelligence.agent import (
    run, run_demo, run_from_url, run_from_html, to_json_string,
)
from agents.product_intelligence.models import AgentInput
from agents.product_intelligence.utils import (
    export_to_json,
    export_to_csv,
    print_analysis_report,
)


def main():
    parser = argparse.ArgumentParser(
        description="🏪 Product Intelligence Agent — Analyze e-commerce product performance",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true", help="Run with built-in sample data")
    group.add_argument("--url", type=str, help="URL of the store or product page to scrape")
    group.add_argument("--html", type=str, help="Path to a local HTML file to parse")
    group.add_argument("--urls", nargs="+", help="List of product page URLs to scrape")

    parser.add_argument(
        "--format", choices=["json", "pretty"], default="json",
        help="Output format: json (default) or pretty (human-readable report)",
    )
    parser.add_argument(
        "--export", choices=["json", "csv", "both"],
        help="Export results to file (JSON and/or CSV)",
    )
    parser.add_argument(
        "--output-dir", type=str, default="./exports",
        help="Directory for exported files (default: ./exports)",
    )

    args = parser.parse_args()

    # Run the agent
    if args.demo:
        analysis = run_demo()
    elif args.url:
        analysis = run_from_url(args.url)
    elif args.html:
        if not os.path.exists(args.html):
            print(f"❌ File not found: {args.html}")
            sys.exit(1)
        with open(args.html, "r", encoding="utf-8") as f:
            html = f.read()
        analysis = run_from_html(html)
    elif args.urls:
        from agents.product_intelligence.agent import run_from_product_urls
        analysis = run_from_product_urls(args.urls)

    # Output the results
    if args.format == "json":
        print(to_json_string(analysis))
    else:
        print_analysis_report(analysis)

    # Export if requested
    if args.export:
        os.makedirs(args.output_dir, exist_ok=True)

        if args.export in ("json", "both"):
            json_path = os.path.join(args.output_dir, "product_analysis.json")
            path = export_to_json(analysis, json_path)
            print(f"\n📁 JSON exported: {path}", file=sys.stderr)

        if args.export in ("csv", "both"):
            csv_path = os.path.join(args.output_dir, "product_analysis.csv")
            path = export_to_csv(analysis, csv_path)
            print(f"📁 CSV exported: {path}", file=sys.stderr)


if __name__ == "__main__":
    main()

