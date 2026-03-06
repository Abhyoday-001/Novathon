"""
LTV-Genius: Agentic CLV Prediction & Recovery System
FastAPI Backend — Main Application
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import json

from agents import orchestrator, data_architect, creative_director
from agents.product_intelligence.agent import run as run_product_agent, run_demo
from agents.product_intelligence.models import AgentInput

app = FastAPI(
    title="LTV-Genius API",
    description="Agentic Customer Lifetime Value Prediction & Recovery System",
    version="1.0.0",
)

# CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Request/Response Models ---

class CampaignRequest(BaseModel):
    customer_id: int

class ApproveCampaignRequest(BaseModel):
    customer_id: int
    campaign: dict

class WhatIfRequest(BaseModel):
    retention_rate: float = 0.80


# --- Cached Pipeline State ---
_pipeline_cache = {}


def get_pipeline_data(retention_rate: float = 0.80) -> dict:
    """Run or retrieve cached pipeline data."""
    cache_key = f"rr_{retention_rate}"
    if cache_key not in _pipeline_cache:
        _pipeline_cache[cache_key] = orchestrator.run_full_pipeline(retention_rate)
    return _pipeline_cache[cache_key]


# --- API Endpoints ---

@app.get("/")
async def root():
    return {
        "name": "LTV-Genius API",
        "version": "1.0.0",
        "status": "operational",
        "agents": [
            "Data Architect (ETL)",
            "Sentiment Miner (Scraper)",
            "Creative Director (Marketing)",
            "Orchestrator (Pipeline)",
            "Product Intelligence Agent"
        ]
    }


@app.get("/api/pipeline")
async def run_pipeline(retention_rate: float = 0.80):
    """Run the full multi-agent pipeline and return all data."""
    data = get_pipeline_data(retention_rate)
    return data


@app.get("/api/customers")
async def get_customers(retention_rate: float = 0.80):
    """Get all customers with CLV data."""
    data = get_pipeline_data(retention_rate)
    return {
        "customers": data["segments"]["all_customers"],
        "summary": data["segments"]["summary"],
    }


@app.get("/api/customers/segments")
async def get_segments(retention_rate: float = 0.80):
    """Get customers segmented into Whales, At-Risk, and Low Potential."""
    data = get_pipeline_data(retention_rate)
    return {
        "summary": data["segments"]["summary"],
        "whales": data["segments"]["whales"],
        "at_risk": data["segments"]["at_risk"],
        "low_potential": data["segments"]["low_potential"],
    }


@app.get("/api/customers/{customer_id}")
async def get_customer(customer_id: int, retention_rate: float = 0.80):
    """Get a specific customer's details."""
    data = get_pipeline_data(retention_rate)
    customer = next(
        (c for c in data["segments"]["all_customers"] if c["id"] == customer_id),
        None
    )
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer {customer_id} not found")

    # Get reviews
    reviews = [r for r in data["sentiment"]["all_reviews"] if r["customer_id"] == customer_id]

    return {
        "customer": customer,
        "reviews": reviews,
    }


@app.get("/api/sentiment")
async def get_sentiment(retention_rate: float = 0.80):
    """Get sentiment analysis results."""
    data = get_pipeline_data(retention_rate)
    return data["sentiment"]


@app.get("/api/at-risk")
async def get_at_risk_customers(retention_rate: float = 0.80):
    """Get at-risk customers with flagging data — the At-Risk Feed."""
    data = get_pipeline_data(retention_rate)

    # Combine at-risk segment + flagged whales
    at_risk_feed = []

    for c in data["segments"]["at_risk"]:
        at_risk_feed.append(c)

    # Also include flagged whales (whale with negative reviews)
    for c in data["segments"]["whales"]:
        if c.get("flagged"):
            at_risk_feed.append(c)

    # Sort by CLV descending (highest value at risk first)
    at_risk_feed.sort(key=lambda x: x["clv"], reverse=True)

    return {
        "count": len(at_risk_feed),
        "customers": at_risk_feed,
        "pain_points": data["sentiment"]["pain_points"],
    }


@app.post("/api/campaigns/generate")
async def generate_campaign(request: CampaignRequest):
    """Generate a recovery campaign for a specific customer."""
    campaign = orchestrator.generate_campaign_for_customer(request.customer_id)
    if "error" in campaign:
        raise HTTPException(status_code=404, detail=campaign["error"])
    return campaign


@app.post("/api/campaigns/approve")
async def approve_campaign(request: ApproveCampaignRequest):
    """Approve and 'send' a campaign — returns simulated SMTP logs."""
    campaign = request.campaign
    campaign["customer_name"] = campaign.get("customer_name", "Customer")
    campaign["coupon_code"] = campaign.get("coupon_code", "N/A")

    logs = orchestrator.simulate_send_campaign(campaign)

    return {
        "status": "sent",
        "customer_id": request.customer_id,
        "message": f"Campaign for {campaign.get('customer_name', 'Customer')} sent successfully across all channels!",
        "logs": logs,
    }


@app.post("/api/whatif")
async def what_if_analysis(request: WhatIfRequest):
    """What-If analysis: recalculate CLV with different retention rate."""
    # Clear cache to force recalculation
    cache_key = f"rr_{request.retention_rate}"
    if cache_key in _pipeline_cache:
        del _pipeline_cache[cache_key]

    data = get_pipeline_data(request.retention_rate)
    return {
        "retention_rate": request.retention_rate,
        "summary": data["segments"]["summary"],
        "customers": data["segments"]["all_customers"],
    }


@app.get("/api/whatif/range")
async def what_if_range():
    """Generate CLV projections across a range of retention rates."""
    results = []
    for rate in [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]:
        segments = data_architect.run(rate)
        results.append({
            "retention_rate": rate,
            "total_clv": segments["summary"]["total_clv"],
            "whale_count": segments["summary"]["whale_count"],
            "at_risk_count": segments["summary"]["at_risk_count"],
        })
    return {"projections": results}


@app.get("/api/logs")
async def get_pipeline_logs(retention_rate: float = 0.80):
    """Get the pipeline execution logs."""
    data = get_pipeline_data(retention_rate)
    return {"logs": data["pipeline_logs"]}


# ─── Product Intelligence Agent Endpoints ─────────────────────────────────────


class AnalyzeURLRequest(BaseModel):
    url: str

class AnalyzeHTMLRequest(BaseModel):
    html: str

class AnalyzeURLsRequest(BaseModel):
    urls: List[str]


@app.post("/api/product-intelligence/analyze-url")
async def pi_analyze_url(request: AnalyzeURLRequest):
    """Scrape a store/product URL and analyze product performance."""
    result = run_product_agent(AgentInput(store_url=request.url))
    return result.model_dump()


@app.post("/api/product-intelligence/analyze-html")
async def pi_analyze_html(request: AnalyzeHTMLRequest):
    """Analyze products from raw HTML content."""
    result = run_product_agent(AgentInput(raw_html=request.html))
    return result.model_dump()


@app.post("/api/product-intelligence/analyze-urls")
async def pi_analyze_urls(request: AnalyzeURLsRequest):
    """Analyze products from a list of individual product page URLs."""
    result = run_product_agent(AgentInput(product_urls=request.urls))
    return result.model_dump()


@app.get("/api/product-intelligence/sample")
async def pi_sample():
    """Run the Product Intelligence Agent on built-in sample data (demo)."""
    result = run_demo()
    return result.model_dump()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
