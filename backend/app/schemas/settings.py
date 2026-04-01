from pydantic import BaseModel, Field


class AppSettingsOut(BaseModel):
    niche_keyword: str
    posting_mode: str
    posting_interval_minutes: int
    daily_post_limit: int
    scheduler_enabled: bool
    posts_today_count: int
    posts_today_date: str | None


class AppSettingsUpdate(BaseModel):
    niche_keyword: str | None = Field(None, max_length=512)
    posting_mode: str | None = None
    posting_interval_minutes: int | None = Field(None, ge=1, le=1440)
    daily_post_limit: int | None = Field(None, ge=1, le=500)
    scheduler_enabled: bool | None = None
