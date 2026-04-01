from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PinterestAccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    display_name: str
    pinterest_user_id: str | None
    is_active: bool
    default_board_id: str | None
    created_at: datetime


class BoardOut(BaseModel):
    id: str
    name: str
    description: str | None = None
