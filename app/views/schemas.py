"""
schemas.py — Pydantic schemas (the VIEW layer: request validation + responses).

We keep SEPARATE schemas for create, update and response so the API only
accepts the fields it should and only returns what the client needs.
Pydantic validators enforce the assignment's rules (non-empty title,
capacity greater than zero, etc.) and automatically return a 422 error
when the data is invalid.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ----------------------------- Event schemas ------------------------------ #


class EventBase(BaseModel):
    """Fields shared by event create and update requests."""

    # `min_length=1` rejects an empty title with a 422 error.
    title: str = Field(..., min_length=1, max_length=200, examples=["Python Workshop"])
    description: str | None = Field(
        default=None, max_length=1000, examples=["Hands-on intro to FastAPI"]
    )
    event_date: datetime = Field(..., examples=["2026-11-20T10:00:00"])
    location: str = Field(..., min_length=1, max_length=200, examples=["Main Hall"])
    # `gt=0` enforces "maximum capacity must be greater than zero".
    max_capacity: int = Field(..., gt=0, examples=[50])

    @field_validator("title", "location")
    @classmethod
    def not_blank(cls, value: str) -> str:
        """Reject strings that are only whitespace (e.g. '   ')."""
        if not value.strip():
            raise ValueError("Field cannot be empty or only whitespace")
        return value.strip()


class EventCreate(EventBase):
    """Schema for creating a new event (POST /events)."""
    pass


class EventUpdate(EventBase):
    """Schema for fully updating an existing event (PUT /events/{id})."""
    pass


class EventResponse(EventBase):
    """Schema for returning an event to the client."""

    id: int

    # Allow building this schema directly from a SQLAlchemy model object.
    model_config = ConfigDict(from_attributes=True)
