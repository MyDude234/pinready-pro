from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.models.app_settings import AppSettings, PostingMode


def get_or_create_settings(db: Session) -> AppSettings:
    row = db.get(AppSettings, 1)
    if row is None:
        row = AppSettings(
            id=1,
            niche_keyword="",
            posting_mode=PostingMode.SEMI_AUTO,
            posting_interval_minutes=60,
            daily_post_limit=10,
            scheduler_enabled=False,
            posts_today_count=0,
            posts_today_date=None,
            last_scheduler_run_at=None,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


def today_utc_str() -> str:
    return date.today().isoformat()


def reset_daily_counter_if_needed(db: Session, settings: AppSettings) -> AppSettings:
    today = today_utc_str()
    if settings.posts_today_date != today:
        settings.posts_today_date = today
        settings.posts_today_count = 0
        db.commit()
        db.refresh(settings)
    return settings


def can_post_today(db: Session, settings: AppSettings) -> bool:
    settings = reset_daily_counter_if_needed(db, settings)
    return settings.posts_today_count < settings.daily_post_limit


def increment_posts_today(db: Session, settings: AppSettings) -> None:
    settings = reset_daily_counter_if_needed(db, settings)
    settings.posts_today_count += 1
    settings.posts_today_date = today_utc_str()
    db.commit()
