"""
Rule-Based Product Performance Analyzer.

Classifies products into HIGH_PERFORMING, AVERAGE, or UNDERPERFORMING
based on configurable thresholds from config.py.
"""

import logging
from typing import List

from .models import Product, ProductPerformance, StoreAnalysis, PerformanceTier
from . import config

logger = logging.getLogger("product_intelligence.analyzer")


def classify_product(product: Product) -> ProductPerformance:
    """
    Classify a single product into a performance tier.

    Logic (configurable via config.py):
      HIGH:    rating >= 4.3 AND reviews >= 100
      AVERAGE: rating in [3.8, 4.3) OR reviews in [30, 100)
      UNDER:   everything else (rating < 3.8 AND reviews < 30)

    The classification uses an AND for HIGH (must meet BOTH criteria),
    but uses a weighted approach for AVERAGE — a product only needs
    to meet the rating OR review threshold to qualify.
    """
    reasons = []

    high = config.HIGH_PERFORMING
    avg = config.AVERAGE_PERFORMING

    # Check HIGH PERFORMING
    is_high_rating = product.rating >= high["min_rating"]
    is_high_reviews = product.reviews >= high["min_reviews"]

    if is_high_rating and is_high_reviews:
        reasons.append(f"Rating {product.rating} ≥ {high['min_rating']}")
        reasons.append(f"Reviews {product.reviews} ≥ {high['min_reviews']}")
        return ProductPerformance(
            product=product,
            classification=PerformanceTier.HIGH_PERFORMING,
            classification_reasons=reasons,
        )

    # Check AVERAGE
    is_avg_rating = avg["min_rating"] <= product.rating < avg["max_rating"]
    is_avg_reviews = avg["min_reviews"] <= product.reviews < avg["max_reviews"]

    # Also consider: high rating but low reviews (or vice versa) as AVERAGE
    if is_avg_rating or is_avg_reviews or (is_high_rating and not is_high_reviews) or (is_high_reviews and not is_high_rating):
        if is_avg_rating or is_high_rating:
            reasons.append(f"Rating {product.rating} is in acceptable range")
        if is_avg_reviews or is_high_reviews:
            reasons.append(f"Reviews {product.reviews} is in acceptable range")
        if is_high_rating and not is_high_reviews:
            reasons.append(f"High rating but only {product.reviews} reviews (needs ≥ {high['min_reviews']})")
        if is_high_reviews and not is_high_rating:
            reasons.append(f"Many reviews but rating {product.rating} below {high['min_rating']}")

        return ProductPerformance(
            product=product,
            classification=PerformanceTier.AVERAGE,
            classification_reasons=reasons,
        )

    # UNDERPERFORMING
    if product.rating < avg["min_rating"]:
        reasons.append(f"Rating {product.rating} < {avg['min_rating']}")
    if product.reviews < avg["min_reviews"]:
        reasons.append(f"Reviews {product.reviews} < {avg['min_reviews']}")
    if product.rating == 0 and product.reviews == 0:
        reasons.append("No ratings or reviews available")

    return ProductPerformance(
        product=product,
        classification=PerformanceTier.UNDERPERFORMING,
        classification_reasons=reasons,
    )


def analyze_products(products: List[Product]) -> StoreAnalysis:
    """
    Analyze a list of products and produce a complete StoreAnalysis.
    Classifies each product and groups them into performance tiers.
    """
    if not products:
        return StoreAnalysis(
            summary="No products to analyze.",
            total_products=0,
        )

    high = []
    average = []
    under = []

    for product in products:
        perf = classify_product(product)
        logger.info(
            f"  {'🟢' if perf.classification == PerformanceTier.HIGH_PERFORMING else '🟡' if perf.classification == PerformanceTier.AVERAGE else '🔴'} "
            f"{product.name}: {perf.classification.value}"
        )

        if perf.classification == PerformanceTier.HIGH_PERFORMING:
            high.append(perf)
        elif perf.classification == PerformanceTier.AVERAGE:
            average.append(perf)
        else:
            under.append(perf)

    # Build summary text
    total = len(products)
    summary = (
        f"The store has {total} product{'s' if total != 1 else ''}. "
        f"{len(high)} {'are' if len(high) != 1 else 'is'} high performing, "
        f"{len(average)} {'are' if len(average) != 1 else 'is'} average, "
        f"and {len(under)} {'are' if len(under) != 1 else 'is'} underperforming."
    )

    # Generate rule-based recommendations
    recommendations = _generate_recommendations(high, average, under)

    return StoreAnalysis(
        summary=summary,
        total_products=total,
        high_performing=high,
        average_products=average,
        underperforming_products=under,
        recommendations=recommendations,
    )


def _generate_recommendations(
    high: List[ProductPerformance],
    average: List[ProductPerformance],
    under: List[ProductPerformance],
) -> List[str]:
    """Generate rule-based recommendations based on classification results."""
    recs = []

    # Underperforming product recommendations
    for p in under:
        name = p.product.name
        if p.product.rating < 3.0:
            recs.append(
                f"🔴 '{name}' has a very low rating ({p.product.rating}). "
                f"Investigate negative reviews and address product quality issues."
            )
        elif p.product.rating < config.AVERAGE_PERFORMING["min_rating"]:
            recs.append(
                f"🟠 '{name}' has a below-average rating ({p.product.rating}). "
                f"Consider improving the product description and addressing common complaints."
            )
        if p.product.reviews < 10:
            recs.append(
                f"📢 '{name}' has very few reviews ({p.product.reviews}). "
                f"Run a review-generation campaign or offer post-purchase incentives."
            )
        elif p.product.reviews < config.AVERAGE_PERFORMING["min_reviews"]:
            recs.append(
                f"📣 '{name}' needs more visibility ({p.product.reviews} reviews). "
                f"Consider running targeted ads or promotions."
            )

    # Average product recommendations — nudge them to high
    for p in average:
        name = p.product.name
        if p.product.rating >= config.HIGH_PERFORMING["min_rating"]:
            recs.append(
                f"⬆️ '{name}' has a great rating ({p.product.rating}) but needs more reviews. "
                f"Promote this product to convert it to a top performer."
            )
        elif p.product.reviews >= config.HIGH_PERFORMING["min_reviews"]:
            recs.append(
                f"⬆️ '{name}' has strong engagement ({p.product.reviews} reviews) but its rating "
                f"({p.product.rating}) could be improved. Look into product quality or packaging."
            )

    # High performing product recommendations
    if high:
        top_names = ", ".join(f"'{p.product.name}'" for p in high[:3])
        recs.append(
            f"🌟 Top performers ({top_names}) are doing well. "
            f"Consider featuring them prominently and creating bundles with weaker products."
        )

    # General recommendations
    if under and len(under) > len(high):
        recs.append(
            "⚠️ More products are underperforming than excelling. "
            "Consider a store-wide review of product quality and customer feedback."
        )

    if not recs:
        recs.append("✅ All products are performing well! Keep up the good work.")

    return recs
