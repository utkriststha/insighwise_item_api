"""
Item service: orchestrates business logic between the API layer and DB/external services.
Keeping business logic here (not in the route) keeps routes thin and testable.
"""

import logging
from datetime import date, timedelta
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.crud import CRUDBase
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemUpdate
from app.services.geo import fetch_geo_data
from app.core.events import emitter, EVENT_ITEM_CREATED, EVENT_ITEM_UPDATED, EVENT_ITEM_DELETED

logger = logging.getLogger(__name__)

crud_item = CRUDBase(Item)


def create_item(db: Session, payload: ItemCreate) -> Item:
    today = date.today()
    min_start = today + timedelta(weeks=1)
    if payload.start_date < min_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"startDate must be at least 1 week from today ({min_start})",
        )

    geo = fetch_geo_data(payload.postcode)

    data = payload.model_dump()
    data.update(geo)

    item = crud_item.create(db, data)
    emitter.emit(EVENT_ITEM_CREATED, item_id=item.id, name=item.name)
    return item


def list_items(db: Session) -> list[Item]:
    return crud_item.list(db)


def get_item(db: Session, item_id: int) -> Item:
    item = crud_item.get(db, item_id)
    if not item:
        logger.warning("Item not found: id=%s", item_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
    return item


def update_item(db: Session, item_id: int, payload: ItemUpdate) -> Item:
    item = get_item(db, item_id)

    # Only update fields that were explicitly sent (exclude_unset drops fields not in request body)
    updates = payload.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No updatable fields provided",
        )

    # If name is updated, ensure it's still in users list
    new_name = updates.get("name", item.name)
    new_users = updates.get("users", item.users)
    if new_name not in new_users:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="'name' must be included in 'users' list",
        )

    if "start_date" in updates:
        min_start = date.today() + timedelta(weeks=1)
        if updates["start_date"] < min_start:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"startDate must be at least 1 week from today ({min_start})",
            )

    item = crud_item.update(db, item, updates)
    emitter.emit(EVENT_ITEM_UPDATED, item_id=item.id)
    return item


def delete_item(db: Session, item_id: int) -> None:
    item = get_item(db, item_id)
    crud_item.delete(db, item)
    emitter.emit(EVENT_ITEM_DELETED, item_id=item_id)
