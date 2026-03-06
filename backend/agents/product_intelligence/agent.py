"""
Product Intelligence Agent — Main Orchestrator.

This is the central module that coordinates:
  1. Product data collection (scraping)
  2. Performance classification (analysis)
  3. AI-powered insight generation

Usage:
    from agents.product_intelligence import run, run_from_url, run_from_html

    # Demo mode (uses sample data)
    result = run()

    # From a URL
    result = run_from_url("https://example.com/products")

    # From raw HTML
    result = run_from_html("<html>...</html>")
"""

import json
import logging
from typing import List, Optional, Union

from .models import Product, StoreAnalysis, AgentInput, ProductReviewBundle, ReviewAnalysisInput
from . import scraper, analyzer, ai_analyzer, config
from .utils import setup_logger

# Initialize module logger
logger = setup_logger("product_intelligence")


def _build_review_analysis_input(analysis: StoreAnalysis) -> ReviewAnalysisInput:
    """
    Package the agent's output into a format the Review Analysis Agent
    can consume directly — each product bundled with its reviews and
    performance classification.
    """
    all_classified = (
        analysis.high_performing
        + analysis.average_products
        + analysis.underperforming_products
    )

    bundles = []
    total_reviews = 0
    priority_products = []

    for pp in all_classified:
        p = pp.product
        bundle = ProductReviewBundle(
            product_name=p.name,
            product_url=p.url,
            product_price=p.price,
            product_category=p.category,
            aggregate_rating=p.rating,
            total_review_count=p.reviews,
            performance_tier=pp.classification.value,
            reviews=p.reviews_data,
        )
        bundles.append(bundle)
        total_reviews += len(p.reviews_data)

        # Underperforming and average products need review analysis most
        if pp.classification.value in ("UNDERPERFORMING", "AVERAGE"):
            priority_products.append(p.name)

    return ReviewAnalysisInput(
        store_summary=analysis.summary,
        total_products=analysis.total_products,
        total_reviews=total_reviews,
        products=bundles,
        priority_products=priority_products,
    )


def run(input_data: Optional[AgentInput] = None) -> StoreAnalysis:
    """
    Run the full Product Intelligence Agent pipeline.

    Pipeline:
      1. SCRAPE — Collect product data from the given source
      2. ANALYZE — Classify products into performance tiers
      3. AI INSIGHTS — Generate actionable recommendations
      4. HANDOFF — Package output for Review Analysis Agent

    Args:
        input_data: AgentInput with store_url, product_urls, or raw_html.
                    If None, runs in demo mode with sample data.

    Returns:
        StoreAnalysis with classified products, recommendations, and
        review_analysis_input ready for the next agent in the pipeline.
    """
    logger.info("=" * 60)
    logger.info("🚀 PRODUCT INTELLIGENCE AGENT — STARTING")
    logger.info("=" * 60)

    # ── Step 1: Scrape / Collect Products ─────────────────────────────────
    logger.info("\n📡 STEP 1: Product Data Collection")
    logger.info("─" * 40)

    products: List[Product] = []

    if input_data is None:
        # Demo mode
        logger.info("🎯 Running in DEMO mode with sample data")
        products = scraper.load_sample_data()

    elif input_data.raw_html:
        logger.info("📄 Parsing raw HTML input...")
        products = scraper.scrape_from_raw_html(input_data.raw_html)

    elif input_data.store_url:
        logger.info(f"🌐 Scraping store URL: {input_data.store_url}")
        products = scraper.scrape_url(input_data.store_url)

    elif input_data.product_urls:
        logger.info(f"🔗 Scraping {len(input_data.product_urls)} product URLs...")
        products = scraper.scrape_multiple_urls(input_data.product_urls)

    else:
        logger.warning("⚠️ No input provided — falling back to demo mode")
        products = scraper.load_sample_data()

    # Log review data stats
    total_reviews_scraped = sum(len(p.reviews_data) for p in products)
    logger.info(f"✅ Collected {len(products)} products with {total_reviews_scraped} individual reviews")

    if not products:
        logger.warning("❌ No products found. Returning empty analysis.")
        return StoreAnalysis(
            summary="No products could be extracted from the provided input.",
            total_products=0,
            recommendations=["Verify the input URL or HTML contains valid product data."],
        )

    # ── Step 2: Classify Products ─────────────────────────────────────────
    logger.info("\n📊 STEP 2: Product Performance Analysis")
    logger.info("─" * 40)

    analysis = analyzer.analyze_products(products)
    logger.info(f"✅ Classification complete: "
                f"{len(analysis.high_performing)} high | "
                f"{len(analysis.average_products)} avg | "
                f"{len(analysis.underperforming_products)} under")

    # ── Step 3: AI Insights ───────────────────────────────────────────────
    logger.info("\n🤖 STEP 3: AI Insight Generation")
    logger.info("─" * 40)

    ai_insights = ai_analyzer.generate_ai_insights(analysis)
    analysis.ai_insights = ai_insights
    logger.info("✅ Insights generated")

    # ── Step 4: Build Pipeline Handoff for Review Analysis Agent ──────────
    logger.info("\n🔗 STEP 4: Building Review Analysis Pipeline Handoff")
    logger.info("─" * 40)

    review_input = _build_review_analysis_input(analysis)
    analysis.review_analysis_input = review_input
    logger.info(f"✅ Pipeline handoff ready: {review_input.total_reviews} reviews across "
                f"{review_input.total_products} products | "
                f"{len(review_input.priority_products)} priority products for review analysis")

    # ── Done ──────────────────────────────────────────────────────────────
    logger.info("\n" + "=" * 60)
    logger.info("🏁 PRODUCT INTELLIGENCE AGENT — COMPLETE")
    logger.info("=" * 60)

    return analysis


def run_from_url(url: str) -> StoreAnalysis:
    """Convenience: Run the agent on a store/product URL."""
    return run(AgentInput(store_url=url))


def run_from_html(html: str) -> StoreAnalysis:
    """Convenience: Run the agent on raw HTML content."""
    return run(AgentInput(raw_html=html))


def run_from_product_urls(urls: List[str]) -> StoreAnalysis:
    """Convenience: Run the agent on a list of individual product page URLs."""
    return run(AgentInput(product_urls=urls))


def run_demo() -> StoreAnalysis:
    """Run with built-in sample data — no input needed."""
    return run(None)


# ─── JSON Output Variants ─────────────────────────────────────────────────────
# These return the agent output as a JSON-serializable dict,
# ready for inter-agent communication or API responses.


def to_json(analysis: StoreAnalysis) -> dict:
    """Convert a StoreAnalysis to a JSON-serializable dict."""
    return analysis.model_dump(mode="json")


def to_json_string(analysis: StoreAnalysis, indent: int = 2) -> str:
    """Convert a StoreAnalysis to a formatted JSON string."""
    return json.dumps(analysis.model_dump(mode="json"), indent=indent, ensure_ascii=False)


def run_json(input_data: Optional[AgentInput] = None) -> dict:
    """Run the full pipeline and return output as a JSON dict."""
    return to_json(run(input_data))


def run_demo_json() -> dict:
    """Run demo mode and return output as a JSON dict."""
    return to_json(run_demo())
