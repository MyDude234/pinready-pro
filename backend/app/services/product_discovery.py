import re
from dataclasses import dataclass
from urllib.parse import quote_plus, urljoin

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

AMAZON_SEARCH = "https://www.amazon.com/s?k="


@dataclass
class ScrapedProduct:
    name: str
    price: str | None
    rating: float | None
    product_url: str
    image_url: str | None


def _parse_rating(text: str | None) -> float | None:
    if not text:
        return None
    m = re.search(r"([\d.]+)\s+out of", text.replace(",", "."))
    if m:
        try:
            return float(m.group(1))
        except ValueError:
            return None
    m2 = re.search(r"([\d.]+)", text)
    if m2:
        try:
            return float(m2.group(1))
        except ValueError:
            return None
    return None


def discover_products_amazon(keyword: str, max_results: int = 12) -> list[ScrapedProduct]:
    """Fetch Amazon search results for a keyword using Playwright + BeautifulSoup."""
    q = quote_plus(keyword.strip())
    url = f"{AMAZON_SEARCH}{q}"
    out: list[ScrapedProduct] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
            )
            page.goto(url, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_timeout(2000)
            html = page.content()
        finally:
            browser.close()

    soup = BeautifulSoup(html, "lxml")
    results = soup.select('div[data-component-type="s-search-result"]')
    for block in results:
        if len(out) >= max_results:
            break
        h2 = block.select_one("h2 a span") or block.select_one("h2 span")
        name = h2.get_text(strip=True) if h2 else ""
        if not name or len(name) < 3:
            continue
        link_el = block.select_one("h2 a") or block.select_one('a.a-link-normal[href*="/dp/"]')
        href = link_el.get("href") if link_el else None
        if not href:
            continue
        product_url = urljoin("https://www.amazon.com", href.split("?")[0].split("/ref")[0])
        img = block.select_one("img.s-image") or block.select_one("img")
        image_url = img.get("src") if img else None
        price_el = block.select_one("span.a-price .a-offscreen") or block.select_one(
            "span.a-color-base"
        )
        price = price_el.get_text(strip=True) if price_el else None
        rating_el = block.select_one("span.a-icon-alt") or block.select_one(
            'span[aria-label*="stars"]'
        )
        rating = _parse_rating(rating_el.get_text(strip=True) if rating_el else None)
        out.append(
            ScrapedProduct(
                name=name[:1000],
                price=price,
                rating=rating,
                product_url=product_url,
                image_url=image_url,
            )
        )
    return out
