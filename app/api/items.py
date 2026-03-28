"""
Items API router.
Routes are intentionally thin — they delegate all logic to the service layer.
Each route declares `_token` as a dependency to enforce auth (token itself unused here).
"""

import logging
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import require_auth
from app.core.database import get_db
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.services import item as item_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
def create_item(
    payload: ItemCreate,
    db: Session = Depends(get_db),
    _token: str = Depends(require_auth),
):
    logger.info("POST /items name=%s", payload.name)
    return item_service.create_item(db, payload)


@router.get("/", response_model=list[ItemResponse])
def list_items(
    db: Session = Depends(get_db),
    _token: str = Depends(require_auth),
):
    logger.info("GET /items")
    return item_service.list_items(db)


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(
    item_id: int,
    db: Session = Depends(get_db),
    _token: str = Depends(require_auth),
):
    logger.info("GET /items/%s", item_id)
    return item_service.get_item(db, item_id)


@router.patch("/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    db: Session = Depends(get_db),
    _token: str = Depends(require_auth),
):
    logger.info("PATCH /items/%s", item_id)
    return item_service.update_item(db, item_id, payload)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(
    item_id: int,
    db: Session = Depends(get_db),
    _token: str = Depends(require_auth),
):
    logger.info("DELETE /items/%s", item_id)
    item_service.delete_item(db, item_id)
