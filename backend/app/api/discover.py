from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.product import Product
from app.schemas.product import ProductOut
from app.services.amazon import append_associate_tag
from app.services.app_settings_service import get_or_create_settings
from app.services.product_discovery import discover_products_amazon

router = APIRouter()


@router.post("/amazon", response_model=list[ProductOut])
def discover_amazon(db: Session = Depends(get_db), limit: int = 12) -> list[Product]:
    settings = get_or_create_settings(db)
    niche = (settings.niche_keyword or "").strip()
    if not niche:
        raise HTTPException(400, "Set a niche in settings first")
    try:
        scraped = discover_products_amazon(niche, max_results=min(limit, 24))
    except Exception as e:  # noqa: BLE001
        raise HTTPException(502, f"Discovery failed: {e!s}") from e
    if not scraped:
        raise HTTPException(404, "No products found for this niche")
    out: list[Product] = []
    for item in scraped:
        aff = append_associate_tag(item.product_url)
        p = Product(
            niche_keyword=niche,
            name=item.name,
            price=item.price,
            rating=item.rating,
            product_url=item.product_url,
            affiliate_url=aff,
            image_url=item.image_url,
        )
        db.add(p)
        out.append(p)
    db.commit()
    for p in out:
        db.refresh(p)
    return out
