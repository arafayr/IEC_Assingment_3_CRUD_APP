"""
schemas.py — Pydantic schemas (the VIEW layer: request validation + responses).

We keep SEPARATE schemas for create, update and response so the API only
accepts the fields it should and only returns what the client needs.
Pydantic validators enforce the assignment's rules (non-empty title,
capacity greater than zero, etc.) and automatically return a 422 error
when the data is invalid.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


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


# -------------------------- Registration schemas -------------------------- #


class RegistrationCreate(BaseModel):
    """Schema for registering an attendee (POST /events/{id}/registrations)."""

    attendee_name: str = Field(..., min_length=1, max_length=200, examples=["Ali Khan"])
    # EmailStr makes Pydantic validate the email format for us.
    attendee_email: EmailStr = Field(..., examples=["ali@acme.com"])

    @field_validator("attendee_name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        """Reject a name that is only whitespace."""
        if not value.strip():
            raise ValueError("Attendee name cannot be empty")
        return value.strip()

    @field_validator("attendee_email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """
        Store emails in a canonical form (trimmed + lowercase).

        This makes the "no duplicate registration" check reliable, so that
        'Ali@acme.com' and 'ali@acme.com' count as the same attendee.
        """
        return str(value).strip().lower()


class RegistrationResponse(BaseModel):
    """Schema for returning a registration to the client."""

    id: int
    event_id: int
    attendee_name: str
    attendee_email: EmailStr

    model_config = ConfigDict(from_attributes=True)
