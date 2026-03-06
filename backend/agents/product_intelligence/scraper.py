"""
Product Data Scraper Module.

Scrapes product data from e-commerce pages using BeautifulSoup.
Supports:
  - Direct URL scraping (store page or individual product pages)
  - Raw HTML parsing
  - Sample/demo data loading

Includes retry logic, error handling, and user-agent rotation.
"""

import os
import re
import json
import time
import random
import logging
from typing import List, Optional
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    requests = None
    BeautifulSoup = None

from .models import Product, Review
from . import config

logger = logging.getLogger("product_intelligence.scraper")


# ─── HTTP Fetching ────────────────────────────────────────────────────────────

def _get_random_user_agent() -> str:
    """Return a random user-agent string to reduce blocking chance."""
    return random.choice(config.USER_AGENTS)


def fetch_url(url: str) -> Optional[str]:
    """
    Fetch HTML content from a URL with retry logic.
    Returns the HTML string or None on failure.
    """
    if requests is None:
        logger.error("'requests' library not installed. Run: pip install requests")
        return None

    for attempt in range(1, config.MAX_RETRIES + 1):
        try:
            headers = {"User-Agent": _get_random_user_agent()}
            logger.info(f"[Attempt {attempt}/{config.MAX_RETRIES}] Fetching: {url}")

            response = requests.get(
                url,
                headers=headers,
                timeout=config.REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            logger.info(f"✅ Successfully fetched {url} ({len(response.text)} chars)")
            return response.text

        except requests.exceptions.RequestException as e:
            logger.warning(f"⚠️ Attempt {attempt} failed for {url}: {e}")
            if attempt < config.MAX_RETRIES:
                delay = config.RETRY_DELAY * (2 ** (attempt - 1))  # Exponential backoff
                logger.info(f"   Retrying in {delay}s...")
                time.sleep(delay)

    logger.error(f"❌ All {config.MAX_RETRIES} attempts failed for {url}")
    return None


# ─── HTML Parsing ─────────────────────────────────────────────────────────────

def _parse_price(price_str: str) -> float:
    """Extract a float price from a string like '$49.99' or '₹1,299'."""
    if not price_str:
        return 0.0
    # Remove currency symbols and commas, keep digits and dots
    cleaned = re.sub(r'[^\d.]', '', price_str)
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _parse_rating(rating_str: str) -> float:
    """Extract a float rating from a string like '4.2 out of 5' or '4.2'."""
    if not rating_str:
        return 0.0
    match = re.search(r'(\d+\.?\d*)', str(rating_str))
    return float(match.group(1)) if match else 0.0


def _parse_review_count(review_str: str) -> int:
    """Extract review count from strings like '120 reviews' or '(120)'."""
    if not review_str:
        return 0
    # Remove commas in numbers like "1,200"
    cleaned = review_str.replace(',', '')
    match = re.search(r'(\d+)', cleaned)
    return int(match.group(1)) if match else 0


def extract_products_from_html(html: str, base_url: str = "") -> List[Product]:
    """
    Parse HTML and extract product data.

    Strategy (in priority order):
      1. Look for JSON-LD structured data (schema.org Product)
      2. Look for product cards with common CSS class patterns
      3. Fallback: look for any identifiable product-like elements
    """
    if BeautifulSoup is None:
        logger.error("'beautifulsoup4' library not installed. Run: pip install beautifulsoup4")
        return []

    soup = BeautifulSoup(html, "html.parser")
    products = []

    # Strategy 1: JSON-LD structured data
    json_ld_products = _extract_from_json_ld(soup, base_url)
    if json_ld_products:
        logger.info(f"📦 Found {len(json_ld_products)} products via JSON-LD")
        products.extend(json_ld_products)
        return products

    # Strategy 2: Common product card patterns
    card_products = _extract_from_product_cards(soup, base_url)
    if card_products:
        logger.info(f"📦 Found {len(card_products)} products via product cards")
        products.extend(card_products)
        return products

    logger.warning("⚠️ No products could be extracted from the HTML")
    return products


def _extract_from_json_ld(soup: "BeautifulSoup", base_url: str) -> List[Product]:
    """Extract products from JSON-LD (schema.org) structured data."""
    products = []

    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
            items = []

            # Handle single product
            if isinstance(data, dict):
                if data.get("@type") == "Product":
                    items.append(data)
                elif data.get("@type") == "ItemList":
                    items.extend(data.get("itemListElement", []))

            # Handle array of products
            elif isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and item.get("@type") == "Product":
                        items.append(item)

            for item in items:
                product_data = item.get("item", item) if "item" in item else item
                if product_data.get("@type") != "Product":
                    continue

                # Extract aggregate rating
                rating = 0.0
                review_count = 0
                agg = product_data.get("aggregateRating", {})
                if agg:
                    rating = float(agg.get("ratingValue", 0))
                    review_count = int(agg.get("reviewCount", 0))

                # Extract price
                price = 0.0
                offers = product_data.get("offers", {})
                if isinstance(offers, dict):
                    price = _parse_price(str(offers.get("price", "0")))
                elif isinstance(offers, list) and offers:
                    price = _parse_price(str(offers[0].get("price", "0")))

                # Extract image
                image = product_data.get("image", None)
                if isinstance(image, list):
                    image = image[0] if image else None

                products.append(Product(
                    name=product_data.get("name", "Unknown Product"),
                    price=price,
                    rating=rating,
                    reviews=review_count,
                    description=product_data.get("description", ""),
                    url=product_data.get("url", base_url),
                    image=image,
                    category=product_data.get("category", None),
                ))
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            logger.debug(f"Failed to parse JSON-LD block: {e}")
            continue

    return products


def _extract_from_product_cards(soup: "BeautifulSoup", base_url: str) -> List[Product]:
    """
    Extract products from common HTML product card patterns.
    Looks for elements with class names containing 'product', 'item', 'card', etc.
    """
    products = []

    # Common CSS selector patterns for product cards
    card_selectors = [
        {"class_": re.compile(r"product[-_]?card", re.I)},
        {"class_": re.compile(r"product[-_]?item", re.I)},
        {"class_": re.compile(r"product[-_]?listing", re.I)},
        {"class_": "product"},
        {"attrs": {"data-product": True}},
    ]

    cards = []
    for selector in card_selectors:
        found = soup.find_all(["div", "li", "article", "section"], **selector)
        if found:
            cards = found
            break

    for card in cards:
        try:
            # Product name
            name_el = (
                card.find(["h2", "h3", "h4", "a"], class_=re.compile(r"product[-_]?name|title", re.I))
                or card.find(["h2", "h3", "h4"])
            )
            name = name_el.get_text(strip=True) if name_el else None
            if not name:
                continue  # Skip cards without a name

            # Price
            price_el = card.find(class_=re.compile(r"price", re.I))
            price = _parse_price(price_el.get_text(strip=True)) if price_el else 0.0

            # Rating (direct child, not inside review items)
            rating_el = card.find("span", class_=re.compile(r"^rating$|^stars$", re.I))
            rating = _parse_rating(rating_el.get_text(strip=True)) if rating_el else 0.0

            # Review count (the "X reviews" span, not the reviews container)
            review_el = card.find("span", class_=re.compile(r"^reviews?$", re.I))
            reviews = _parse_review_count(review_el.get_text(strip=True)) if review_el else 0

            # Description
            desc_el = card.find(class_=re.compile(r"desc|description|summary", re.I))
            description = desc_el.get_text(strip=True) if desc_el else ""

            # URL
            link_el = card.find("a", href=True)
            url = urljoin(base_url, link_el["href"]) if link_el else ""

            # Image
            img_el = card.find("img")
            image = None
            if img_el:
                image = img_el.get("src") or img_el.get("data-src")
                if image and not image.startswith("http"):
                    image = urljoin(base_url, image)

            # Stock status
            stock_el = card.find(class_=re.compile(r"stock|availability", re.I))
            stock_status = stock_el.get_text(strip=True) if stock_el else None

            # Category
            cat_el = card.find(class_=re.compile(r"category|cat", re.I))
            category = cat_el.get_text(strip=True) if cat_el else None

            # Individual reviews
            reviews_data = _extract_reviews_from_card(card)

            products.append(Product(
                name=name,
                price=price,
                rating=rating,
                reviews=reviews,
                description=description,
                url=url,
                image=image,
                stock_status=stock_status,
                category=category,
                reviews_data=reviews_data,
            ))
        except Exception as e:
            logger.debug(f"Failed to parse a product card: {e}")
            continue

    return products


def _extract_reviews_from_card(card) -> List[Review]:
    """
    Extract individual review items from within a product card.
    Looks for elements with 'review-item' or similar class patterns.
    """
    reviews = []

    # Find the reviews container
    reviews_container = card.find(class_=re.compile(r"product[-_]?reviews|review[-_]?list", re.I))
    if not reviews_container:
        return reviews

    # Find individual review items
    review_items = reviews_container.find_all(
        ["div", "li", "article"],
        class_=re.compile(r"review[-_]?item|single[-_]?review|review[-_]?entry", re.I)
    )

    for item in review_items:
        try:
            # Author
            author_el = item.find(class_=re.compile(r"review[-_]?author|reviewer|author", re.I))
            author = author_el.get_text(strip=True) if author_el else "Anonymous"

            # Rating
            rating_el = item.find(class_=re.compile(r"review[-_]?rating", re.I))
            rating = _parse_rating(rating_el.get_text(strip=True)) if rating_el else 0.0

            # Title
            title_el = item.find(class_=re.compile(r"review[-_]?title", re.I))
            title = title_el.get_text(strip=True) if title_el else ""

            # Text
            text_el = item.find(class_=re.compile(r"review[-_]?text|review[-_]?body|review[-_]?content", re.I))
            text = text_el.get_text(strip=True) if text_el else ""

            # Date
            date_el = item.find(class_=re.compile(r"review[-_]?date", re.I))
            date = date_el.get_text(strip=True) if date_el else None

            # Verified purchase
            verified_el = item.find(class_=re.compile(r"review[-_]?verified|verified", re.I))
            verified = bool(verified_el)

            # Helpful count
            helpful_el = item.find(class_=re.compile(r"review[-_]?helpful|helpful", re.I))
            helpful_count = 0
            if helpful_el:
                helpful_text = helpful_el.get_text(strip=True)
                match = re.search(r'(\d+)', helpful_text)
                helpful_count = int(match.group(1)) if match else 0

            reviews.append(Review(
                author=author,
                rating=rating,
                title=title,
                text=text,
                date=date,
                verified_purchase=verified,
                helpful_count=helpful_count,
            ))
        except Exception as e:
            logger.debug(f"Failed to parse a review item: {e}")
            continue

    return reviews


# ─── Public API ───────────────────────────────────────────────────────────────

def scrape_url(url: str) -> List[Product]:
    """Scrape a single URL and extract products from it."""
    html = fetch_url(url)
    if not html:
        return []
    return extract_products_from_html(html, base_url=url)


def scrape_multiple_urls(urls: List[str]) -> List[Product]:
    """Scrape multiple product page URLs and combine results."""
    all_products = []
    for url in urls:
        products = scrape_url(url)
        all_products.extend(products)
    return all_products


def scrape_from_raw_html(html: str, base_url: str = "") -> List[Product]:
    """Extract products directly from provided HTML content."""
    return extract_products_from_html(html, base_url=base_url)


def load_sample_data() -> List[Product]:
    """
    Load products from the built-in sample HTML file.
    Used for demos and testing.
    """
    sample_path = os.path.join(
        os.path.dirname(__file__), "sample_data", "sample_store.html"
    )
    if not os.path.exists(sample_path):
        logger.error(f"Sample data not found at {sample_path}")
        return []

    with open(sample_path, "r", encoding="utf-8") as f:
        html = f.read()

    logger.info(f"📂 Loading sample data from {sample_path}")
    return extract_products_from_html(html, base_url="https://demo-store.example.com")
