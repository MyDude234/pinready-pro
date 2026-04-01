from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.app_settings import PostingMode
from app.schemas.settings import AppSettingsOut, AppSettingsUpdate
from app.services.app_settings_service import get_or_create_settings

router = APIRouter()


@router.get("", response_model=AppSettingsOut)
def read_settings(db: Session = Depends(get_db)) -> AppSettingsOut:
    s = get_or_create_settings(db)
    return AppSettingsOut(
        niche_keyword=s.niche_keyword,
        posting_mode=s.posting_mode,
        posting_interval_minutes=s.posting_interval_minutes,
        daily_post_limit=s.daily_post_limit,
        scheduler_enabled=s.scheduler_enabled,
        posts_today_count=s.posts_today_count,
        posts_today_date=s.posts_today_date,
    )


@router.patch("", response_model=AppSettingsOut)
def update_settings(body: AppSettingsUpdate, db: Session = Depends(get_db)) -> AppSettingsOut:
    s = get_or_create_settings(db)
    if body.niche_keyword is not None:
        s.niche_keyword = body.niche_keyword
    if body.posting_mode is not None:
        if body.posting_mode not in (PostingMode.SEMI_AUTO, PostingMode.FULL_AUTO):
            from fastapi import HTTPException

            raise HTTPException(400, "Invalid posting_mode")
        s.posting_mode = body.posting_mode
    if body.posting_interval_minutes is not None:
        s.posting_interval_minutes = body.posting_interval_minutes
    if body.daily_post_limit is not None:
        s.daily_post_limit = body.daily_post_limit
    if body.scheduler_enabled is not None:
        s.scheduler_enabled = body.scheduler_enabled
    db.commit()
    db.refresh(s)
    return read_settings(db)
