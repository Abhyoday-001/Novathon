"""
Agent Orchestrator: Coordinates all 4 agents in pipeline.
Data Architect → Sentiment Miner → Creative Director → Results
Also handles the simulated SMTP "send" with terminal log output.
"""

import time
from datetime import datetime
from agents import data_architect, sentiment_miner, creative_director


def run_full_pipeline(retention_rate: float = 0.80) -> dict:
    """
    Execute the full multi-agent pipeline:
    1. Data Architect: Ingest data & compute CLV
    2. Sentiment Miner: Analyze reviews & flag customers
    3. Prepare combined results
    """
    logs = []

    # Step 1: Data Architect
    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Data Architect",
        "action": "🔄 Ingesting customer data from CSV...",
        "status": "running"
    })

    segmented = data_architect.run(retention_rate)

    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Data Architect",
        "action": f"✅ Processed {segmented['summary']['total_customers']} customers | "
                  f"Whales: {segmented['summary']['whale_count']} | "
                  f"At-Risk: {segmented['summary']['at_risk_count']} | "
                  f"Low: {segmented['summary']['low_potential_count']}",
        "status": "complete"
    })

    # Step 2: Sentiment Miner
    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Sentiment Miner",
        "action": "🔄 Scraping & analyzing product reviews...",
        "status": "running"
    })

    sentiment_data = sentiment_miner.run(segmented)

    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Sentiment Miner",
        "action": f"✅ Analyzed {sentiment_data['total_reviews_analyzed']} reviews | "
                  f"Flagged {len(sentiment_data['flagged_customers'])} customers for intervention",
        "status": "complete"
    })

    # Merge flagged data with segments
    flagged_map = {fc["customer_id"]: fc for fc in sentiment_data["flagged_customers"]}

    for customer in segmented["all_customers"]:
        if customer["id"] in flagged_map:
            customer["flagged"] = True
            customer["pain_points"] = flagged_map[customer["id"]]["pain_points"]
            customer["intervention_priority"] = flagged_map[customer["id"]]["intervention_priority"]
            customer["negative_review_count"] = flagged_map[customer["id"]]["negative_review_count"]
        else:
            customer["flagged"] = False
            customer["pain_points"] = []
            customer["intervention_priority"] = "🟢 NONE"
            customer["negative_review_count"] = 0

    # Also update segment lists
    for segment_key in ["whales", "at_risk", "low_potential"]:
        for customer in segmented[segment_key]:
            if customer["id"] in flagged_map:
                customer["flagged"] = True
                customer["pain_points"] = flagged_map[customer["id"]]["pain_points"]
                customer["intervention_priority"] = flagged_map[customer["id"]]["intervention_priority"]
                customer["negative_review_count"] = flagged_map[customer["id"]]["negative_review_count"]
            else:
                customer["flagged"] = False
                customer["pain_points"] = []
                customer["intervention_priority"] = "🟢 NONE"
                customer["negative_review_count"] = 0

    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Orchestrator",
        "action": "✅ Pipeline complete. Dashboard data ready.",
        "status": "complete"
    })

    return {
        "segments": segmented,
        "sentiment": sentiment_data,
        "pipeline_logs": logs,
    }


def generate_campaign_for_customer(customer_id: int, retention_rate: float = 0.80) -> dict:
    """Generate a recovery campaign for a specific customer."""
    logs = []

    segmented = data_architect.run(retention_rate)
    sentiment_data = sentiment_miner.run(segmented)

    # Find the customer
    customer = None
    for c in segmented["all_customers"]:
        if c["id"] == customer_id:
            customer = c
            break

    if not customer:
        return {"error": f"Customer {customer_id} not found"}

    # Get pain points from sentiment analysis
    flagged = next(
        (fc for fc in sentiment_data["flagged_customers"] if fc["customer_id"] == customer_id),
        None
    )
    pain_points = flagged["pain_points"] if flagged else []

    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Creative Director",
        "action": f"🎨 Generating hyper-personalized campaign for {customer['name']}...",
        "status": "running"
    })

    campaign = creative_director.run(customer, pain_points)

    logs.append({
        "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        "agent": "Creative Director",
        "action": f"✅ Campaign ready: Email + Instagram + WhatsApp | Coupon: {campaign['coupon_code']}",
        "status": "complete"
    })

    campaign["logs"] = logs
    return campaign


def simulate_send_campaign(campaign: dict) -> list:
    """Simulate sending a campaign via SMTP, IG API, and WhatsApp API."""
    logs = []
    customer_name = campaign.get("customer_name", "Unknown")
    coupon = campaign.get("coupon_code", "N/A")

    steps = [
        ("SMTP Gateway", "📧 Connecting to SMTP server smtp.ltvgenius.ai:587...", "📧 TLS handshake successful"),
        ("SMTP Gateway", f"📧 Authenticating as campaigns@ltvgenius.ai...", "📧 Authentication OK"),
        ("SMTP Gateway", f"📧 Composing email for {customer_name}...", f"📧 Email sent successfully to {customer_name}"),
        ("Instagram API", "📸 Authenticating with Instagram Graph API...", "📸 Token validated"),
        ("Instagram API", f"📸 Scheduling post for {customer_name}'s campaign...", "📸 Post scheduled for 6:00 PM IST"),
        ("WhatsApp API", "💬 Connecting to WhatsApp Business API...", "💬 Session established"),
        ("WhatsApp API", f"💬 Sending notification to {customer_name}...", f"💬 WhatsApp message delivered ✓✓"),
        ("Campaign Tracker", f"📊 Recording campaign metrics | Coupon: {coupon}...", "📊 Campaign logged in analytics dashboard"),
        ("Orchestrator", "🏁 All channels dispatched.", f"✅ Recovery campaign for {customer_name} is LIVE!"),
    ]

    for agent, start_msg, end_msg in steps:
        logs.append({
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "agent": agent,
            "action": start_msg,
            "status": "running"
        })
        logs.append({
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
            "agent": agent,
            "action": end_msg,
            "status": "complete"
        })

    return logs
