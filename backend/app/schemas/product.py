from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    niche_keyword: str = Field(..., min_length=1, max_length=512)


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    niche_keyword: str
    name: str
    price: str | None
    rating: float | None
    product_url: str
    affiliate_url: str
    image_url: str | None
    created_at: datetime
