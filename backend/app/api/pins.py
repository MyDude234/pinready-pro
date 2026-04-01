from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.pin import Pin, PinStatus
from app.models.product import Product
from app.models.pinterest_account import PinterestAccount
from app.schemas.pin import PinOut, PinUpdate
from app.services import openai_pins
from app.services.app_settings_service import get_or_create_settings

router = APIRouter()


class GenerateBody(BaseModel):
    product_id: int = Field(..., ge=1)
    semi_auto: bool = True


class ScheduleBody(BaseModel):
    scheduled_at: datetime | None = None


@router.get("", response_model=list[PinOut])
def list_pins(
    db: Session = Depends(get_db),
    status: str | None = None,
    limit: int = 100,
) -> list[Pin]:
    q = db.query(Pin).order_by(desc(Pin.created_at))
    if status:
        q = q.filter(Pin.status == status)
    return q.limit(min(limit, 500)).all()


@router.get("/{pin_id}", response_model=PinOut)
def get_pin(pin_id: int, db: Session = Depends(get_db)) -> Pin:
    p = db.get(Pin, pin_id)
    if not p:
        raise HTTPException(404, "Pin not found")
    return p


@router.patch("/{pin_id}", response_model=PinOut)
def update_pin(pin_id: int, body: PinUpdate, db: Session = Depends(get_db)) -> Pin:
    p = db.get(Pin, pin_id)
    if not p:
        raise HTTPException(404, "Pin not found")
    if body.title is not None:
        p.title = body.title
    if body.description is not None:
        p.description = body.description
    if body.status is not None:
        p.status = body.status
    db.commit()
    db.refresh(p)
    return p


@router.post("/generate", response_model=PinOut)
def generate_pin(body: GenerateBody, db: Session = Depends(get_db)) -> Pin:
    prod = db.get(Product, body.product_id)
    if not prod:
        raise HTTPException(404, "Product not found")
    settings = get_or_create_settings(db)
    niche = (settings.niche_keyword or prod.niche_keyword or "general").strip()
    gen = openai_pins.generate_pin_content(
        niche=niche,
        product_name=prod.name,
        product_url=prod.affiliate_url or prod.product_url,
        image_url=prod.image_url,
    )
    status = PinStatus.PENDING_APPROVAL if body.semi_auto else PinStatus.SCHEDULED
    sched = None if body.semi_auto else datetime.now(timezone.utc)
    acc = db.query(PinterestAccount).filter(PinterestAccount.is_active.is_(True)).first()
    pin = Pin(
        product_id=prod.id,
        pinterest_account_id=acc.id if acc else None,
        title=gen["title"],
        description=gen["description"],
        hooks=gen["hooks"],
        image_prompt=gen["image_prompt"],
        hashtags=gen["hashtags"],
        board_suggestions=gen["board_suggestions"],
        seo_score=gen["seo_score"],
        status=status,
        scheduled_at=sched,
    )
    db.add(pin)
    db.commit()
    db.refresh(pin)
    return pin


@router.post("/{pin_id}/approve", response_model=PinOut)
def approve_pin(pin_id: int, db: Session = Depends(get_db)) -> Pin:
    p = db.get(Pin, pin_id)
    if not p:
        raise HTTPException(404, "Pin not found")
    if p.status != PinStatus.PENDING_APPROVAL:
        raise HTTPException(400, "Pin is not pending approval")
    p.status = PinStatus.APPROVED
    db.commit()
    db.refresh(p)
    return p


@router.post("/{pin_id}/schedule", response_model=PinOut)
def schedule_pin(pin_id: int, body: ScheduleBody, db: Session = Depends(get_db)) -> Pin:
    p = db.get(Pin, pin_id)
    if not p:
        raise HTTPException(404, "Pin not found")
    if p.status not in (PinStatus.APPROVED, PinStatus.PENDING_APPROVAL):
        raise HTTPException(400, "Pin must be approved or pending to schedule")
    when = body.scheduled_at or datetime.now(timezone.utc)
    p.status = PinStatus.SCHEDULED
    p.scheduled_at = when
    db.commit()
    db.refresh(p)
    return p
