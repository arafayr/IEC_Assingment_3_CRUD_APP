"""
models.py — SQLAlchemy database models (the MODEL layer).

Describes the database tables and the relationship between them:
  * Event        -> an event employees can register for.
  * Registration -> one employee registering for one event.
"""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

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

    # One event has many registrations. Deleting an event removes its
    # registrations too (cascade), so we never leave orphan rows behind.
    registrations: Mapped[list["Registration"]] = relationship(
        back_populates="event",
        cascade="all, delete-orphan",
    )


class Registration(Base):
    """One employee's registration for a single event."""

    __tablename__ = "registrations"

    # A given employee (identified by email) can register for a given event
    # only once — this unique constraint enforces the "no duplicates" rule
    # at the database level as a safety net.
    __table_args__ = (
        UniqueConstraint("event_id", "attendee_email", name="uq_event_attendee"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Which event this registration belongs to.
    event_id: Mapped[int] = mapped_column(
        ForeignKey("events.id", ondelete="CASCADE"), nullable=False
    )

    # Who is registering.
    attendee_name: Mapped[str] = mapped_column(String(200), nullable=False)
    attendee_email: Mapped[str] = mapped_column(String(200), nullable=False)

    # Back-reference to the parent event.
    event: Mapped["Event"] = relationship(back_populates="registrations")
