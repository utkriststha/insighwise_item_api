"""
Generic CRUD repository.
By making this generic (typed with T), the same pattern works for any model.
New models (e.g., Order, User) get CRUD for free by instantiating CRUDBase(Model).
"""

import logging
from typing import Generic, TypeVar, Type, Optional, Any
from sqlalchemy.orm import Session
from app.core.database import Base

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=Base)


class CRUDBase(Generic[T]):
    def __init__(self, model: Type[T]):
        self.model = model

    def get(self, db: Session, record_id: int) -> Optional[T]:
        logger.debug("DB GET %s id=%s", self.model.__name__, record_id)
        return db.query(self.model).filter(self.model.id == record_id).first()

    def list(self, db: Session) -> list[T]:
        logger.debug("DB LIST %s", self.model.__name__)
        return db.query(self.model).all()

    def create(self, db: Session, data: dict[str, Any]) -> T:
        logger.info("DB CREATE %s data=%s", self.model.__name__, data)
        obj = self.model(**data)
        db.add(obj)
        db.commit()
        db.refresh(obj)
        return obj

    def update(self, db: Session, obj: T, data: dict[str, Any]) -> T:
        logger.info("DB UPDATE %s id=%s data=%s", self.model.__name__, obj.id, data)
        for field, value in data.items():
            setattr(obj, field, value)
        db.commit()
        db.refresh(obj)
        return obj

    def delete(self, db: Session, obj: T) -> None:
        logger.info("DB DELETE %s id=%s", self.model.__name__, obj.id)
        db.delete(obj)
        db.commit()
