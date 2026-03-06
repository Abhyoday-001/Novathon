"""
Agent 2: The Review Sentiment Miner (Scraper Agent)
Simulates scraping product reviews and analyzing sentiment.
Flags Whale customers with negative reviews for "Immediate Intervention."
"""

import random
from datetime import datetime, timedelta

# Simulated review database — realistic product reviews
REVIEW_TEMPLATES = {
    "positive": [
        {"text": "Absolutely love the quality! Will buy again.", "rating": 5, "aspect": "quality"},
        {"text": "Fast shipping and great packaging. Very impressed!", "rating": 5, "aspect": "shipping"},
        {"text": "Customer service was incredibly helpful and responsive.", "rating": 4, "aspect": "support"},
        {"text": "Best purchase I've made this year. Premium feel.", "rating": 5, "aspect": "quality"},
        {"text": "The product exceeded my expectations. Worth every penny.", "rating": 5, "aspect": "value"},
        {"text": "Delivery was super quick, arrived a day early.", "rating": 4, "aspect": "shipping"},
        {"text": "Great value for money. Highly recommend to everyone.", "rating": 4, "aspect": "value"},
        {"text": "The design is sleek and modern. Love the attention to detail.", "rating": 5, "aspect": "design"},
    ],
    "negative": [
        {"text": "Shipping was extremely slow. Took 3 weeks to arrive.", "rating": 1, "aspect": "shipping", "pain_point": "Shipping was slow"},
        {"text": "Quality has dropped significantly compared to last year.", "rating": 2, "aspect": "quality", "pain_point": "Quality dropped"},
        {"text": "Customer support never responded to my complaint.", "rating": 1, "aspect": "support", "pain_point": "Poor customer support"},
        {"text": "The product broke after just 2 weeks of use.", "rating": 1, "aspect": "quality", "pain_point": "Product durability issues"},
        {"text": "Price increased but quality remained the same. Disappointed.", "rating": 2, "aspect": "value", "pain_point": "Price-value mismatch"},
        {"text": "Received a damaged item and return process was painful.", "rating": 1, "aspect": "shipping", "pain_point": "Damaged item on delivery"},
        {"text": "App keeps crashing when I try to track my order.", "rating": 2, "aspect": "tech", "pain_point": "Technical issues with app"},
        {"text": "Wrong size delivered, and exchange took forever.", "rating": 1, "aspect": "fulfillment", "pain_point": "Order fulfillment errors"},
    ],
    "neutral": [
        {"text": "Product is okay, nothing special but does the job.", "rating": 3, "aspect": "quality"},
        {"text": "Average experience. Shipping was on time.", "rating": 3, "aspect": "shipping"},
        {"text": "Decent quality for the price point.", "rating": 3, "aspect": "value"},
    ],
}


def generate_reviews_for_customer(customer: dict) -> list:
    """Generate simulated reviews for a customer based on their profile."""
    random.seed(customer["id"] * 42)  # Deterministic per customer

    num_reviews = min(max(customer["total_orders"] // 5, 1), 5)
    reviews = []

    # At-risk and low-engagement customers get more negative reviews
    if customer.get("segment") == "at_risk":
        neg_weight, pos_weight, neu_weight = 0.6, 0.2, 0.2
    elif customer.get("segment") == "whale":
        neg_weight, pos_weight, neu_weight = 0.25, 0.6, 0.15
    else:
        neg_weight, pos_weight, neu_weight = 0.3, 0.4, 0.3

    for i in range(num_reviews):
        roll = random.random()
        if roll < neg_weight:
            template = random.choice(REVIEW_TEMPLATES["negative"])
            sentiment = "negative"
        elif roll < neg_weight + pos_weight:
            template = random.choice(REVIEW_TEMPLATES["positive"])
            sentiment = "positive"
        else:
            template = random.choice(REVIEW_TEMPLATES["neutral"])
            sentiment = "neutral"

        days_ago = random.randint(7, 180)
        review_date = datetime(2026, 3, 6) - timedelta(days=days_ago)

        review = {
            "review_id": f"REV-{customer['id']}-{i+1}",
            "customer_id": customer["id"],
            "customer_name": customer["name"],
            "text": template["text"],
            "rating": template["rating"],
            "sentiment": sentiment,
            "aspect": template["aspect"],
            "date": review_date.strftime("%Y-%m-%d"),
        }

        if "pain_point" in template:
            review["pain_point"] = template["pain_point"]

        reviews.append(review)

    return reviews


def analyze_sentiment(customers: list) -> dict:
    """
    Run sentiment analysis across all customers.
    Returns flagged customers and aggregated pain points.
    """
    all_reviews = []
    flagged_customers = []
    pain_points_aggregate = {}

    for customer in customers:
        reviews = generate_reviews_for_customer(customer)
        all_reviews.extend(reviews)

        negative_reviews = [r for r in reviews if r["sentiment"] == "negative"]
        pain_points = [r["pain_point"] for r in negative_reviews if "pain_point" in r]

        # Aggregate pain points
        for pp in pain_points:
            pain_points_aggregate[pp] = pain_points_aggregate.get(pp, 0) + 1

        # Flag whale/at-risk customers with negative sentiment
        if negative_reviews and customer.get("segment") in ("whale", "at_risk"):
            flagged_customers.append({
                "customer_id": customer["id"],
                "customer_name": customer["name"],
                "segment": customer.get("segment", "unknown"),
                "clv": customer["clv"],
                "negative_review_count": len(negative_reviews),
                "pain_points": pain_points,
                "worst_review": min(negative_reviews, key=lambda r: r["rating"]),
                "intervention_priority": "🔴 IMMEDIATE" if customer.get("segment") == "whale" else "🟡 HIGH",
                "needs_intervention": True,
            })

    # Sort pain points by frequency
    sorted_pain_points = sorted(pain_points_aggregate.items(), key=lambda x: x[1], reverse=True)

    return {
        "total_reviews_analyzed": len(all_reviews),
        "total_negative": len([r for r in all_reviews if r["sentiment"] == "negative"]),
        "total_positive": len([r for r in all_reviews if r["sentiment"] == "positive"]),
        "total_neutral": len([r for r in all_reviews if r["sentiment"] == "neutral"]),
        "flagged_customers": sorted(flagged_customers, key=lambda x: x["clv"], reverse=True),
        "pain_points": [{"issue": pp, "frequency": freq} for pp, freq in sorted_pain_points],
        "all_reviews": all_reviews,
    }


def run(segmented_data: dict) -> dict:
    """Main entry point for Agent 2."""
    all_customers = segmented_data.get("all_customers", [])
    return analyze_sentiment(all_customers)
