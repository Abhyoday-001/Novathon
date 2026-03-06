"""
Agent 3: The GenAI Creative Director (Marketing Agent)
Generates hyper-personalized recovery campaigns using customer data + pain points.
Produces: Email Copy, Instagram Caption, WhatsApp Notification.
"""

import random
from datetime import datetime

# Coupon generation
COUPON_TIERS = {
    "whale": {"discount": "25%", "code_prefix": "VIP", "validity": "30 days"},
    "at_risk": {"discount": "35%", "code_prefix": "COMEBACK", "validity": "14 days"},
    "low_potential": {"discount": "15%", "code_prefix": "WELCOME", "validity": "7 days"},
}

# Pain point → solution mapping
PAIN_SOLUTIONS = {
    "Shipping was slow": {
        "solution": "priority express shipping at no extra cost",
        "emoji": "🚀",
        "offer": "FREE Priority Express Shipping on your next 3 orders",
    },
    "Quality dropped": {
        "solution": "our new Premium Collection crafted with upgraded materials",
        "emoji": "✨",
        "offer": "Exclusive access to our Premium Collection + quality guarantee",
    },
    "Poor customer support": {
        "solution": "a dedicated Personal Account Manager",
        "emoji": "🤝",
        "offer": "Your own Personal Account Manager + priority support line",
    },
    "Product durability issues": {
        "solution": "our enhanced durability line with a 2-year warranty",
        "emoji": "🛡️",
        "offer": "Extended 2-Year Warranty + free replacement guarantee",
    },
    "Price-value mismatch": {
        "solution": "an exclusive loyalty pricing tier just for valued customers like you",
        "emoji": "💎",
        "offer": "Permanent Loyalty Tier pricing (up to 20% off always)",
    },
    "Damaged item on delivery": {
        "solution": "our new Premium Packaging initiative with insurance",
        "emoji": "📦",
        "offer": "Premium insured packaging + instant replacement policy",
    },
    "Technical issues with app": {
        "solution": "our completely redesigned app experience",
        "emoji": "📱",
        "offer": "Early access to our new app + a tech support concierge",
    },
    "Order fulfillment errors": {
        "solution": "our new AI-powered order verification system",
        "emoji": "✅",
        "offer": "Double-verified orders + instant correction guarantee",
    },
}

DEFAULT_SOLUTION = {
    "solution": "exclusive benefits tailored just for you",
    "emoji": "🎁",
    "offer": "A personalized surprise package with your next order",
}


def generate_coupon_code(customer: dict) -> str:
    """Generate a unique coupon code."""
    segment = customer.get("segment", "low_potential")
    tier = COUPON_TIERS.get(segment, COUPON_TIERS["low_potential"])
    return f"{tier['code_prefix']}{customer['id']:03d}X{random.randint(100, 999)}"


def generate_email_copy(customer: dict, pain_points: list, coupon_code: str) -> dict:
    """Generate personalized email recovery campaign."""
    segment = customer.get("segment", "low_potential")
    tier = COUPON_TIERS.get(segment, COUPON_TIERS["low_potential"])
    first_name = customer["name"].split()[0]

    # Get solution for primary pain point
    primary_pain = pain_points[0] if pain_points else None
    solution_data = PAIN_SOLUTIONS.get(primary_pain, DEFAULT_SOLUTION) if primary_pain else DEFAULT_SOLUTION

    if primary_pain:
        subject = f"{first_name}, we heard you — and we've fixed it {solution_data['emoji']}"
        opening = (
            f"Dear {first_name},\n\n"
            f"We noticed your recent feedback about \"{primary_pain.lower()}\" and we want you to know — "
            f"we took it personally. Your satisfaction isn't just a metric for us; it's our mission."
        )
        body = (
            f"\n\nHere's what we've done specifically for you:\n\n"
            f"🎯 **Your Fix:** We're offering you {solution_data['solution']}.\n"
            f"🎟️ **Your Exclusive Offer:** {solution_data['offer']}\n"
            f"💰 **Bonus Discount:** Use code **{coupon_code}** for {tier['discount']} OFF "
            f"(valid for {tier['validity']})\n"
        )
    else:
        subject = f"{first_name}, we miss you! Here's something special 💫"
        opening = (
            f"Dear {first_name},\n\n"
            f"It's been a while since your last visit, and honestly? We miss having you around. "
            f"As one of our valued customers, you deserve something extraordinary."
        )
        body = (
            f"\n\n🎟️ **Exclusive Offer:** {solution_data['offer']}\n"
            f"💰 **Your Discount:** Use code **{coupon_code}** for {tier['discount']} OFF "
            f"(valid for {tier['validity']})\n"
        )

    closing = (
        f"\n\nThis isn't a mass email, {first_name}. This was crafted by our AI specifically "
        f"for you, because customers like you are the reason we do what we do.\n\n"
        f"With gratitude,\n"
        f"The LTV-Genius Team 🚀"
    )

    return {
        "type": "email",
        "subject": subject,
        "body": opening + body + closing,
        "coupon_code": coupon_code,
        "discount": tier["discount"],
    }


def generate_instagram_caption(customer: dict, pain_points: list, coupon_code: str) -> dict:
    """Generate Instagram caption for recovery campaign."""
    first_name = customer["name"].split()[0]
    primary_pain = pain_points[0] if pain_points else None
    solution_data = PAIN_SOLUTIONS.get(primary_pain, DEFAULT_SOLUTION) if primary_pain else DEFAULT_SOLUTION

    if primary_pain:
        caption = (
            f"We listened. We learned. We leveled up. {solution_data['emoji']}\n\n"
            f"When our community speaks, we don't just hear — we ACT. 💪\n\n"
            f"Introducing: {solution_data['offer']} 🎉\n\n"
            f"Because you deserve better than \"{primary_pain.lower()}\".\n\n"
            f"🔥 Use code {coupon_code} for an exclusive discount!\n\n"
            f"#CustomerFirst #WeListened #LTVGenius #QualityMatters #ComebackStronger"
        )
    else:
        caption = (
            f"Some customers aren't just buyers — they're family. 💙\n\n"
            f"That's why we're rolling out exclusive perks for our VIP community! ✨\n\n"
            f"🎟️ {solution_data['offer']}\n"
            f"💰 VIP code: {coupon_code}\n\n"
            f"Because loyalty should always be rewarded. 🏆\n\n"
            f"#VIPTreatment #LoyaltyRewards #LTVGenius #ExclusiveOffer"
        )

    return {
        "type": "instagram",
        "caption": caption,
        "suggested_visual": "Split image: Before (old experience) → After (new premium experience)",
        "best_posting_time": "6:00 PM IST / 12:30 PM UTC",
    }


def generate_whatsapp_message(customer: dict, pain_points: list, coupon_code: str) -> dict:
    """Generate WhatsApp notification for recovery campaign."""
    segment = customer.get("segment", "low_potential")
    tier = COUPON_TIERS.get(segment, COUPON_TIERS["low_potential"])
    first_name = customer["name"].split()[0]
    primary_pain = pain_points[0] if pain_points else None
    solution_data = PAIN_SOLUTIONS.get(primary_pain, DEFAULT_SOLUTION) if primary_pain else DEFAULT_SOLUTION

    if primary_pain:
        message = (
            f"Hey {first_name}! 👋\n\n"
            f"We saw your feedback about \"{primary_pain.lower()}\" and we've made changes just for you:\n\n"
            f"{solution_data['emoji']} {solution_data['offer']}\n\n"
            f"Plus, here's your personal code: *{coupon_code}* for *{tier['discount']} OFF*! "
            f"Valid for {tier['validity']}.\n\n"
            f"Tap here to shop → [link]\n\n"
            f"— Team LTV-Genius 💜"
        )
    else:
        message = (
            f"Hey {first_name}! 👋\n\n"
            f"We miss you! 🥺 Here's a little something to welcome you back:\n\n"
            f"🎁 {solution_data['offer']}\n"
            f"💰 Code: *{coupon_code}* for *{tier['discount']} OFF*\n\n"
            f"This offer is exclusive to you. Don't miss it!\n\n"
            f"Shop now → [link]\n\n"
            f"— Team LTV-Genius 💜"
        )

    return {
        "type": "whatsapp",
        "message": message,
        "coupon_code": coupon_code,
    }


def generate_campaign(customer: dict, pain_points: list = None) -> dict:
    """Generate a complete multi-channel recovery campaign for a customer."""
    random.seed(customer["id"] * 7)
    if pain_points is None:
        pain_points = []

    coupon_code = generate_coupon_code(customer)

    email = generate_email_copy(customer, pain_points, coupon_code)
    instagram = generate_instagram_caption(customer, pain_points, coupon_code)
    whatsapp = generate_whatsapp_message(customer, pain_points, coupon_code)

    return {
        "customer_id": customer["id"],
        "customer_name": customer["name"],
        "segment": customer.get("segment", "unknown"),
        "pain_points_addressed": pain_points,
        "coupon_code": coupon_code,
        "campaign_generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "channels": {
            "email": email,
            "instagram": instagram,
            "whatsapp": whatsapp,
        },
    }


def run(customer: dict, pain_points: list = None) -> dict:
    """Main entry point for Agent 3."""
    return generate_campaign(customer, pain_points)
