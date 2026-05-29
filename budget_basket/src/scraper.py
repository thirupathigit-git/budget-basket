"""
src/scraper.py
Price scraping utilities using BeautifulSoup4 and requests.
Supports: Flipkart, Amazon India, Croma
"""

import re
import random
import time
import requests
from bs4 import BeautifulSoup


# Rotate user-agents to reduce scraping blocks
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
]

PLATFORM_PATTERNS = {
    "flipkart": "flipkart.com",
    "amazon":   "amazon.in",
    "croma":    "croma.com",
}


def _get_headers() -> dict:
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-IN,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Connection": "keep-alive",
    }


def detect_platform(url: str) -> str:
    """Return the platform name based on URL domain."""
    for name, domain in PLATFORM_PATTERNS.items():
        if domain in url:
            return name
    return "unknown"


def _parse_price(text: str) -> float:
    """Strip currency symbols and commas, return float price."""
    cleaned = re.sub(r"[^\d.]", "", text.replace(",", ""))
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def fetch_flipkart_price(url: str) -> dict:
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        # Product name
        name_tag = soup.find("span", {"class": re.compile(r"B_NuCI|VU-ZEz", re.I)})
        name = name_tag.get_text(strip=True) if name_tag else "N/A"

        # Price selectors (Flipkart uses multiple class patterns)
        price_tag = (
            soup.find("div", {"class": re.compile(r"_30jeq3|Nx9bqj|_16Jk6d", re.I)}) or
            soup.find("div", {"class": "_30jeq3 _16Jk6d"})
        )
        price_text = price_tag.get_text(strip=True) if price_tag else "0"
        price = _parse_price(price_text)

        return {"platform": "Flipkart", "name": name, "price": price, "url": url}
    except Exception as exc:
        return {"platform": "Flipkart", "name": "Error", "price": 0.0, "error": str(exc)}


def fetch_amazon_price(url: str) -> dict:
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        name_tag = soup.find("span", {"id": "productTitle"})
        name = name_tag.get_text(strip=True) if name_tag else "N/A"

        price_tag = (
            soup.find("span", {"class": "a-price-whole"}) or
            soup.find("span", {"id": "priceblock_ourprice"})
        )
        price_text = price_tag.get_text(strip=True) if price_tag else "0"
        price = _parse_price(price_text)

        return {"platform": "Amazon", "name": name, "price": price, "url": url}
    except Exception as exc:
        return {"platform": "Amazon", "name": "Error", "price": 0.0, "error": str(exc)}


def fetch_croma_price(url: str) -> dict:
    try:
        resp = requests.get(url, headers=_get_headers(), timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        name_tag = soup.find("h1", {"class": re.compile(r"pdp-title|product-name", re.I)})
        name = name_tag.get_text(strip=True) if name_tag else "N/A"

        price_tag = soup.find("span", {"class": re.compile(r"pdp-price|amount", re.I)})
        price_text = price_tag.get_text(strip=True) if price_tag else "0"
        price = _parse_price(price_text)

        return {"platform": "Croma", "name": name, "price": price, "url": url}
    except Exception as exc:
        return {"platform": "Croma", "name": "Error", "price": 0.0, "error": str(exc)}


PLATFORM_FETCHERS = {
    "flipkart": fetch_flipkart_price,
    "amazon":   fetch_amazon_price,
    "croma":    fetch_croma_price,
}


def scrape_price(url: str) -> dict:
    """
    Auto-detect platform from URL and return price data.
    Returns: {platform, name, price, url} or error dict.
    """
    platform = detect_platform(url)
    fetcher = PLATFORM_FETCHERS.get(platform)
    if fetcher:
        time.sleep(random.uniform(1.0, 2.5))   # polite delay
        return fetcher(url)
    return {"platform": "Unknown", "name": "N/A", "price": 0.0,
            "error": f"Unsupported URL: {url}"}


def compare_prices(urls: list) -> list:
    """
    Scrape a list of product URLs (same product, different platforms).
    Returns sorted list of results by ascending price.
    """
    results = []
    for url in urls:
        if url and url.strip():
            data = scrape_price(url.strip())
            results.append(data)
    results.sort(key=lambda x: x.get("price", 0) or float("inf"))
    return results
