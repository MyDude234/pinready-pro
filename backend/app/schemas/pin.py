from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PinCreate(BaseModel):
    product_id: int | None = None
    title: str | None = None


class PinUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None


class PinOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int | None
    pinterest_account_id: int | None
    title: str
    description: str
    hooks: str
    image_prompt: str
    hashtags: str
    board_suggestions: str
    seo_score: float | None
    status: str
    scheduled_at: datetime | None
    posted_at: datetime | None
    pinterest_pin_id: str | None
    error_message: str | None
    created_at: datetime
