"""
Pydantic schemas for request/response validation.

Key design decisions:
- model_config with alias_generator converts snake_case <-> camelCase automatically.
  e.g., start_date in Python becomes startDate in JSON (both request and response).
- ItemCreate is for POST (all required fields).
- ItemUpdate is for PATCH (all fields optional - only update what's sent).
- ItemResponse is what the API returns.
"""

from __future__ import annotations
import re
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, field_validator, model_validator
from pydantic.alias_generators import to_camel

# US postcode regex: 5 digits or 5+4 (ZIP+4)
US_POSTCODE_RE = re.compile(r"^\d{5}(-\d{4})?$")
VALID_DIRECTIONS = {"NE", "NW", "SE", "SW"}


class AppBaseModel(BaseModel):
    """
    Base model for all schemas.
    - alias_generator: auto converts snake_case to camelCase for JSON I/O
    - populate_by_name: allows using Python field names internally
    """
    model_config = {
        "alias_generator": to_camel,
        "populate_by_name": True,
    }


class ItemCreate(AppBaseModel):
    name: str = Field(..., max_length=50)
    postcode: str
    title: Optional[str] = None
    users: list[str] = Field(..., min_length=1)
    start_date: date

    @field_validator("postcode")
    @classmethod
    def validate_postcode(cls, v: str) -> str:
        if not US_POSTCODE_RE.match(v):
            raise ValueError("postcode must be a valid US postcode (e.g. 10001)")
        return v

    @field_validator("users")
    @classmethod
    def validate_user_names(cls, v: list[str]) -> list[str]:
        for name in v:
            if len(name) >= 50:
                raise ValueError(f"Each user name must be < 50 characters, got: {name!r}")
        return v
    
    ## UTKRIST NOTE: name must be in the users list? whats the purpose of this?
    @model_validator(mode="after")
    def name_must_be_in_users(self) -> "ItemCreate":
        if self.name not in self.users:
            raise ValueError("'name' must be included in the 'users' list")
        return self

    # NOTE: start_date must be >= 1 week after creation date.
    # We validate this in the service layer (creation date is known at request time).


class ItemUpdate(AppBaseModel):
    """PATCH schema - all fields optional, only mutable fields allowed."""
    name: Optional[str] = Field(None, max_length=50)
    title: Optional[str] = None
    users: Optional[list[str]] = None
    start_date: Optional[date] = None

    @field_validator("users")
    @classmethod
    def validate_user_names(cls, v: Optional[list[str]]) -> Optional[list[str]]:
        if v is None:
            return v
        for name in v:
            if len(name) >= 50:
                raise ValueError(f"Each user name must be < 50 characters, got: {name!r}")
        return v


class ItemResponse(AppBaseModel):
    """Response schema - returned to the client in camelCase."""
    model_config = {
        "alias_generator": to_camel,
        "populate_by_name": True,
        "from_attributes": True,  # allows building from ORM model directly
    }

    id: int
    name: str
    postcode: Optional[str]
    latitude: Optional[float]
    longitude: Optional[float]
    direction_from_new_york: Optional[str]
    title: Optional[str]
    users: list[str]
    start_date: Optional[date]
