from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from app.config import get_settings


def append_associate_tag(product_url: str) -> str:
    tag = get_settings().amazon_associate_tag.strip()
    if not tag or not product_url:
        return product_url
    parsed = urlparse(product_url)
    query_pairs = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query_pairs["tag"] = tag
    new_query = urlencode(query_pairs)
    return urlunparse(
        (
            parsed.scheme or "https",
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            parsed.fragment,
        )
    )
