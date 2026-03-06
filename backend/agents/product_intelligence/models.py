"""
Data models for the Product Intelligence Agent.
Uses Pydantic for structured data validation and serialization.

The output of this agent is designed to be directly consumable by
the Review Analysis Agent via the `review_analysis_input` field.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class PerformanceTier(str, Enum):
    """Product performance classification tiers."""
    HIGH_PERFORMING = "HIGH_PERFORMING"
    AVERAGE = "AVERAGE"
    UNDERPERFORMING = "UNDERPERFORMING"


class Review(BaseModel):
    """A single customer review for a product."""
    author: str = Field("Anonymous", description="Reviewer name")
    rating: float = Field(..., description="Individual review rating (1-5)")
    title: str = Field("", description="Review headline/title")
    text: str = Field("", description="Full review text")
    date: Optional[str] = Field(None, description="Review date (ISO or human-readable)")
    verified_purchase: bool = Field(False, description="Whether this is a verified purchase")
    helpful_count: int = Field(0, description="Number of 'helpful' votes")


class Product(BaseModel):
    """Represents a single product extracted from a listing page."""
    name: str = Field(..., description="Product name/title")
    price: float = Field(..., description="Product price in USD")
    rating: float = Field(0.0, description="Average product rating (0-5)")
    reviews: int = Field(0, description="Total number of customer reviews")
    description: str = Field("", description="Product description text")
    url: str = Field("", description="Direct URL to the product page")
    image: Optional[str] = Field(None, description="URL of the product image")
    sales_count: Optional[int] = Field(None, description="Total units sold, if available")
    stock_status: Optional[str] = Field(None, description="In Stock / Out of Stock / Limited")
    category: Optional[str] = Field(None, description="Product category")
    reviews_data: List[Review] = Field(
        default_factory=list,
        description="Individual customer reviews scraped for this product"
    )


class ProductPerformance(BaseModel):
    """A product with its performance classification attached."""
    product: Product
    classification: PerformanceTier
    classification_reasons: List[str] = Field(
        default_factory=list,
        description="Reasons why this classification was assigned"
    )


# ─── Pipeline Handoff Models ────────────────────────────────────────────────
# These models package the Product Intelligence Agent output so the
# Review Analysis Agent can consume it directly without transformation.


class ProductReviewBundle(BaseModel):
    """
    A single product + its reviews + performance context,
    packaged for the Review Analysis Agent to consume.
    """
    product_name: str
    product_url: str
    product_price: float
    product_category: Optional[str] = None
    aggregate_rating: float
    total_review_count: int
    performance_tier: str = Field(
        ..., description="HIGH_PERFORMING / AVERAGE / UNDERPERFORMING"
    )
    reviews: List[Review] = Field(
        default_factory=list,
        description="Individual reviews for sentiment analysis"
    )


class ReviewAnalysisInput(BaseModel):
    """
    Complete input payload for the Review Analysis Agent.
    Built automatically from the Product Intelligence Agent output.
    """
    store_summary: str = Field(..., description="Summary from Product Intelligence Agent")
    total_products: int = Field(0)
    total_reviews: int = Field(0, description="Total individual reviews across all products")
    products: List[ProductReviewBundle] = Field(
        default_factory=list,
        description="All products with their reviews, ready for analysis"
    )
    priority_products: List[str] = Field(
        default_factory=list,
        description="Names of underperforming/average products that need review analysis most"
    )


class StoreAnalysis(BaseModel):
    """Complete analysis output from the Product Intelligence Agent."""
    summary: str = Field(..., description="Human-readable summary of store performance")
    total_products: int = Field(0, description="Total number of products analyzed")
    high_performing: List[ProductPerformance] = Field(default_factory=list)
    average_products: List[ProductPerformance] = Field(default_factory=list)
    underperforming_products: List[ProductPerformance] = Field(default_factory=list)
    recommendations: List[str] = Field(
        default_factory=list,
        description="AI-generated or rule-based recommendations"
    )
    ai_insights: Optional[str] = Field(
        None,
        description="Detailed AI-generated analysis text"
    )
    review_analysis_input: Optional[ReviewAnalysisInput] = Field(
        None,
        description="Pre-packaged output for the Review Analysis Agent pipeline"
    )


class AgentInput(BaseModel):
    """Input model for the Product Intelligence Agent API."""
    store_url: Optional[str] = Field(None, description="URL of the seller's store page")
    product_urls: Optional[List[str]] = Field(None, description="List of individual product page URLs")
    raw_html: Optional[str] = Field(None, description="Raw HTML content of a product listing page")

