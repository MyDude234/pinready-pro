from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.pinterest_account import PinterestAccount
from app.schemas.pinterest import BoardOut, PinterestAccountOut
from app.services.pinterest_api import ensure_fresh_token, list_boards

router = APIRouter()

class BoardUpdate(BaseModel):
    default_board_id: str | None = Field(None, max_length=64)


@router.get("/accounts", response_model=list[PinterestAccountOut])
def list_accounts(db: Session = Depends(get_db)) -> list[PinterestAccount]:
    return db.query(PinterestAccount).order_by(PinterestAccount.id.asc()).all()


@router.post("/accounts/{account_id}/activate", response_model=PinterestAccountOut)
def activate_account(account_id: int, db: Session = Depends(get_db)) -> PinterestAccount:
    acc = db.get(PinterestAccount, account_id)
    if not acc:
        raise HTTPException(404, "Account not found")
    for a in db.query(PinterestAccount).all():
        a.is_active = a.id == account_id
    db.commit()
    db.refresh(acc)
    return acc


@router.patch("/accounts/{account_id}", response_model=PinterestAccountOut)
def update_account(
    account_id: int, body: BoardUpdate, db: Session = Depends(get_db)
) -> PinterestAccount:
    acc = db.get(PinterestAccount, account_id)
    if not acc:
        raise HTTPException(404, "Account not found")
    if body.default_board_id is not None:
        acc.default_board_id = body.default_board_id or None
    db.commit()
    db.refresh(acc)
    return acc


@router.get("/boards", response_model=list[BoardOut])
def fetch_boards(db: Session = Depends(get_db)) -> list[BoardOut]:
    acc = db.query(PinterestAccount).filter(PinterestAccount.is_active.is_(True)).first()
    if not acc or not acc.access_token:
        raise HTTPException(400, "No active Pinterest account with tokens")
    acc = ensure_fresh_token(db, acc)
    raw = list_boards(acc.access_token)
    boards: list[BoardOut] = []
    for b in raw:
        bid = b.get("id") or b.get("board_id")
        if not bid:
            continue
        boards.append(
            BoardOut(
                id=str(bid),
                name=str(b.get("name") or "Board"),
                description=b.get("description"),
            )
        )
    return boards

