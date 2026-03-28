"""
SQLAlchemy ORM model for Item.
Kept simple - one table, mapped columns.
"""

from sqlalchemy import Column, Integer, String, Float, Date, JSON
from app.core.database import Base


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    postcode = Column(String(10), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    direction_from_new_york = Column(String(2), nullable=True)
    title = Column(String, nullable=True)
    users = Column(JSON, nullable=False, default=list)  # list of strings
    start_date = Column(Date, nullable=True)
