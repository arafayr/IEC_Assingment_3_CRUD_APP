"""
models.py — SQLAlchemy database models (the MODEL layer).

Describes the database tables. For now we have the Event table; the
Registration table is added together with the registration feature.
"""

from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Event(Base):
    """A corporate event (product launch, workshop, conference, ...)."""

    __tablename__ = "events"

    # Primary key — unique id for every event.
    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Core event details required by the assignment.
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=True)
    event_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    location: Mapped[str] = mapped_column(String(200), nullable=False)
    max_capacity: Mapped[int] = mapped_column(Integer, nullable=False)
