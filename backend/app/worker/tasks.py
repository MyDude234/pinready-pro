from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.app_settings import AppSettings, PostingMode
from app.models.pin import Pin, PinStatus
from app.models.product import Product
from app.models.pinterest_account import PinterestAccount
from app.services import openai_pins
from app.services.amazon import append_associate_tag
from app.services.app_settings_service import (
    can_post_today,
    get_or_create_settings,
    increment_posts_today,
    reset_daily_counter_if_needed,
)
from app.services.product_discovery import discover_products_amazon
from app.services.pinterest_api import create_pin, ensure_fresh_token
from app.worker.celery_app import celery_app


def _db() -> Session:
    return SessionLocal()


@celery_app.task(name="app.worker.tasks.scheduler_tick")
def scheduler_tick() -> str:
    db = _db()
    try:
        settings = get_or_create_settings(db)
        settings = reset_daily_counter_if_needed(db, settings)
        posted = _post_due_pins(db, settings)
        extra = ""
        if settings.scheduler_enabled and settings.posting_mode == PostingMode.FULL_AUTO:
            extra = _maybe_run_full_auto(db, settings)
        db.commit()
        return f"posted={posted}{extra}"
    finally:
        db.close()


def _active_account(db: Session) -> PinterestAccount | None:
    return db.query(PinterestAccount).filter(PinterestAccount.is_active.is_(True)).first()


def _post_due_pins(db: Session, settings: AppSettings) -> int:
    if not settings.scheduler_enabled:
        return 0
    account = _active_account(db)
    if not account or not account.default_board_id:
        return 0
    if not can_post_today(db, settings):
        return 0
    account = ensure_fresh_token(db, account)
    now = datetime.now(timezone.utc)
    q = (
        db.query(Pin)
        .filter(Pin.status == PinStatus.SCHEDULED)
        .filter(Pin.scheduled_at.isnot(None))
        .filter(Pin.scheduled_at <= now)
        .order_by(Pin.scheduled_at.asc())
    )
    count = 0
    for pin in q.all():
        settings = get_or_create_settings(db)
        if not can_post_today(db, settings):
            break
        prod = db.get(Product, pin.product_id) if pin.product_id else None
        image_url = (prod.image_url if prod else None) or ""
        if not image_url:
            pin.status = PinStatus.FAILED
            pin.error_message = "Missing product image URL"
            continue
        link = prod.affiliate_url if prod else None
        try:
            res = create_pin(
                account.access_token,
                board_id=account.default_board_id,
                image_url=image_url,
                title=pin.title,
                description=pin.description,
                link=link,
            )
            pin.status = PinStatus.POSTED
            pin.posted_at = now
            pin.pinterest_pin_id = str(res.get("id", ""))
            pin.pinterest_account_id = account.id
            increment_posts_today(db, settings)
            count += 1
        except Exception as e:  # noqa: BLE001
            pin.status = PinStatus.FAILED
            pin.error_message = str(e)[:2000]
    db.commit()
    return count


def _maybe_run_full_auto(db: Session, settings: AppSettings) -> str:
    if not can_post_today(db, settings):
        return "|full_auto_skip_limit"
    niche = (settings.niche_keyword or "").strip()
    if not niche:
        return "|full_auto_no_niche"
    last = settings.last_scheduler_run_at
    interval = max(1, settings.posting_interval_minutes)
    now = datetime.now(timezone.utc)
    if last:
        try:
            last_dt = datetime.fromisoformat(last.replace("Z", "+00:00"))
            if last_dt.tzinfo is None:
                last_dt = last_dt.replace(tzinfo=timezone.utc)
            if now - last_dt < timedelta(minutes=interval):
                return "|full_auto_wait_interval"
        except ValueError:
            pass
    account = _active_account(db)
    if not account or not account.default_board_id:
        return "|full_auto_no_account"
    try:
        scraped = discover_products_amazon(niche, max_results=5)
    except Exception as e:  # noqa: BLE001
        settings.last_scheduler_run_at = now.isoformat()
        db.commit()
        return f"|full_auto_scrape_fail:{e!s}"
    if not scraped:
        settings.last_scheduler_run_at = now.isoformat()
        db.commit()
        return "|full_auto_no_products"
    picked = scraped[0]
    affiliate = append_associate_tag(picked.product_url)
    product = Product(
        niche_keyword=niche,
        name=picked.name,
        price=picked.price,
        rating=picked.rating,
        product_url=picked.product_url,
        affiliate_url=affiliate,
        image_url=picked.image_url,
    )
    db.add(product)
    db.flush()
    gen = openai_pins.generate_pin_content(
        niche=niche,
        product_name=picked.name,
        product_url=affiliate,
        image_url=picked.image_url,
    )
    pin = Pin(
        product_id=product.id,
        title=gen["title"],
        description=gen["description"],
        hooks=gen["hooks"],
        image_prompt=gen["image_prompt"],
        hashtags=gen["hashtags"],
        board_suggestions=gen["board_suggestions"],
        seo_score=gen["seo_score"],
        status=PinStatus.SCHEDULED,
        scheduled_at=now,
        pinterest_account_id=account.id,
    )
    db.add(pin)
    settings.last_scheduler_run_at = now.isoformat()
    db.commit()
    return "|full_auto_generated"
