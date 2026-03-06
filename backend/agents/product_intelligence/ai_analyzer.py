"""
AI-Powered Product Analysis Module.

When LLM_ENABLED is True in config, uses an LLM API for deep insights.
When disabled (default), uses intelligent rule-based mock analysis
that still produces useful, human-readable recommendations.
"""

import logging
from typing import Optional

from .models import StoreAnalysis, PerformanceTier
from . import config

logger = logging.getLogger("product_intelligence.ai_analyzer")


def generate_ai_insights(analysis: StoreAnalysis) -> str:
    """
    Generate AI-powered insights about the store's product performance.

    If LLM is enabled and configured, sends data to the LLM API.
    Otherwise, uses a rule-based engine to produce detailed insights.
    """
    if config.LLM_ENABLED and config.LLM_API_KEY:
        return _call_llm(analysis)
    else:
        logger.info("🤖 LLM disabled — generating rule-based insights")
        return _generate_mock_insights(analysis)


def _build_llm_prompt(analysis: StoreAnalysis) -> str:
    """Build the prompt to send to the LLM."""
    product_lines = []
    all_products = (
        analysis.high_performing
        + analysis.average_products
        + analysis.underperforming_products
    )

    for pp in all_products:
        p = pp.product
        product_lines.append(
            f"- {p.name} | Price: ${p.price:.2f} | Rating: {p.rating}/5 | "
            f"Reviews: {p.reviews} | Classification: {pp.classification.value}"
        )

    products_text = "\n".join(product_lines)

    return f"""You are an expert e-commerce product analyst. Analyze the following product performance data 
from a seller's store and provide actionable insights.

STORE SUMMARY:
{analysis.summary}

PRODUCT DATA:
{products_text}

Please provide:
1. A brief overall assessment of the store's product portfolio health
2. For each UNDERPERFORMING product, explain likely reasons for poor performance
3. For AVERAGE products, explain what could push them to HIGH performance
4. Specific, actionable recommendations to improve sales
5. Suggestions for marketing or promotional strategies

Keep your analysis concise but insightful. Focus on actionable advice."""


def _call_llm(analysis: StoreAnalysis) -> str:
    """Call the configured LLM API for analysis."""
    try:
        import openai

        client = openai.OpenAI(api_key=config.LLM_API_KEY)
        prompt = _build_llm_prompt(analysis)

        logger.info(f"🧠 Calling LLM ({config.LLM_MODEL}) for analysis...")
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[
                {"role": "system", "content": "You are an expert e-commerce product performance analyst."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=1500,
        )

        result = response.choices[0].message.content
        logger.info("✅ LLM analysis complete")
        return result

    except ImportError:
        logger.warning("⚠️ openai library not installed. Falling back to mock analysis.")
        return _generate_mock_insights(analysis)
    except Exception as e:
        logger.error(f"❌ LLM call failed: {e}. Falling back to mock analysis.")
        return _generate_mock_insights(analysis)


def _generate_mock_insights(analysis: StoreAnalysis) -> str:
    """
    Generate detailed, human-readable insights using rule-based logic.
    This serves as both a fallback and a fully functional demo mode.
    """
    lines = []
    lines.append("═══ PRODUCT INTELLIGENCE REPORT ═══\n")

    # Overall health
    total = analysis.total_products
    high_count = len(analysis.high_performing)
    avg_count = len(analysis.average_products)
    under_count = len(analysis.underperforming_products)

    health_pct = (high_count / total * 100) if total > 0 else 0

    if health_pct >= 50:
        health_label = "STRONG 💪"
    elif health_pct >= 25:
        health_label = "MODERATE ⚡"
    else:
        health_label = "NEEDS ATTENTION ⚠️"

    lines.append(f"📊 OVERALL STORE HEALTH: {health_label}")
    lines.append(f"   {total} products analyzed | {high_count} high | {avg_count} avg | {under_count} underperforming\n")

    # Revenue concentration analysis
    if analysis.high_performing:
        top_prices = sorted(
            [p.product.price for p in analysis.high_performing], reverse=True
        )
        avg_high_price = sum(top_prices) / len(top_prices)
        lines.append(f"💰 REVENUE ANALYSIS:")
        lines.append(f"   Top performers average price: ${avg_high_price:.2f}")
        lines.append(f"   Best rated: {analysis.high_performing[0].product.name} "
                      f"({analysis.high_performing[0].product.rating}/5 with "
                      f"{analysis.high_performing[0].product.reviews} reviews)\n")

    # Underperforming products deep dive
    if analysis.underperforming_products:
        lines.append("🔴 UNDERPERFORMING PRODUCTS — DEEP DIVE:")
        for pp in analysis.underperforming_products:
            p = pp.product
            lines.append(f"\n   ▸ {p.name} (${p.price:.2f})")
            lines.append(f"     Rating: {p.rating}/5 | Reviews: {p.reviews}")

            # Diagnose issues
            issues = []
            if p.rating < 3.0:
                issues.append("Very low rating suggests significant quality or expectation issues")
            elif p.rating < 3.8:
                issues.append("Below-average rating indicates room for product improvement")

            if p.reviews < 10:
                issues.append("Extremely low review count — product may lack visibility")
            elif p.reviews < 30:
                issues.append("Low engagement — customers aren't motivated to leave reviews")

            if p.price > 100 and p.rating < 3.5:
                issues.append("High price point with low satisfaction is a dangerous combination")

            if not p.description or len(p.description) < 20:
                issues.append("Product description is too short — may not convert browsers to buyers")

            for issue in issues:
                lines.append(f"     ⮕ {issue}")

        lines.append("")

    # Average products — opportunity zone
    if analysis.average_products:
        lines.append("🟡 AVERAGE PRODUCTS — GROWTH OPPORTUNITIES:")
        for pp in analysis.average_products:
            p = pp.product
            lines.append(f"   ▸ {p.name}: ", )
            if p.rating >= config.HIGH_PERFORMING["min_rating"]:
                lines.append(f"     Great rating ({p.rating}) — needs more reviews to reach top tier")
            elif p.reviews >= config.HIGH_PERFORMING["min_reviews"]:
                lines.append(f"     Strong engagement ({p.reviews} reviews) — focus on improving product quality")
            else:
                lines.append(f"     Solid performer — boost both visibility and satisfaction")
        lines.append("")

    # Strategic recommendations
    lines.append("📋 STRATEGIC RECOMMENDATIONS:")
    lines.append("   1. Run targeted ad campaigns for underperforming products with low visibility")
    lines.append("   2. Create product bundles pairing top sellers with underperformers")
    lines.append("   3. Implement a post-purchase review request system")

    if under_count > high_count:
        lines.append("   4. ⚠️ Consider discontinuing or overhauling consistently poor performers")
        lines.append("   5. Invest in product photography and description copywriting")
    else:
        lines.append("   4. Double down on marketing for top performers")
        lines.append("   5. Use A/B testing on product descriptions for average-tier items")

    lines.append("\n═══ END OF REPORT ═══")

    return "\n".join(lines)
