from enum import StrEnum

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class PostingMode(StrEnum):
    SEMI_AUTO = "semi_auto"
    FULL_AUTO = "full_auto"


class AppSettings(Base):
    __tablename__ = "app_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    niche_keyword: Mapped[str] = mapped_column(String(512), default="")
    posting_mode: Mapped[str] = mapped_column(String(32), default=PostingMode.SEMI_AUTO)
    posting_interval_minutes: Mapped[int] = mapped_column(Integer, default=60)
    daily_post_limit: Mapped[int] = mapped_column(Integer, default=10)
    scheduler_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    posts_today_count: Mapped[int] = mapped_column(Integer, default=0)
    posts_today_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    last_scheduler_run_at: Mapped[str | None] = mapped_column(String(64), nullable=True)
