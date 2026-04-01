import json
from typing import Any

from openai import OpenAI

from app.config import get_settings


def generate_pin_content(
    *,
    niche: str,
    product_name: str,
    product_url: str,
    image_url: str | None,
) -> dict[str, Any]:
    key = get_settings().openai_api_key.strip()
    if not key:
        raise ValueError("OPENAI_API_KEY is not set")

    client = OpenAI(api_key=key)
    img = image_url or "not provided"
    prompt = f"""You are a Pinterest SEO expert. Create pin content for this affiliate product.

Niche/theme: {niche}
Product name: {product_name}
Product URL: {product_url}
Product image URL: {img}

Return a single JSON object with these keys only:
- title: string, max 95 characters, catchy and keyword-rich
- description: string, max 450 characters, helpful with natural keywords and a soft CTA
- hooks: array of 3 short hook phrases (strings) for alternate titles or A/B ideas
- image_prompt: string, detailed prompt to illustrate the pin image style (not the product photo itself)
- hashtags: array of 8-12 relevant hashtags without # symbol
- board_suggestions: array of 3 Pinterest board name ideas
- seo_score: number from 0-100 estimating Pinterest SEO strength

Output valid JSON only, no markdown."""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": "You output only compact JSON."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )
    raw = resp.choices[0].message.content or "{}"
    data = json.loads(raw)
    hooks = data.get("hooks") or []
    hashtags = data.get("hashtags") or []
    boards = data.get("board_suggestions") or []
    return {
        "title": str(data.get("title", product_name))[:500],
        "description": str(data.get("description", ""))[:2000],
        "hooks": "\n".join(str(h) for h in hooks[:5]),
        "image_prompt": str(data.get("image_prompt", ""))[:2000],
        "hashtags": " ".join(f"#{str(h).lstrip('#')}" for h in hashtags[:15]),
        "board_suggestions": "\n".join(str(b) for b in boards[:5]),
        "seo_score": float(data.get("seo_score", 0) or 0),
    }
