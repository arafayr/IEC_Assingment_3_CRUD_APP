"""
services.py — Business logic and database operations (the CONTROLLER layer).

ALL database access and business rules live here so the API routes in main.py
stay thin (they just call these functions). Every function is async and uses
SQLAlchemy 2.0 style queries.
"""

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import models
from app.views import schemas


# ------------------------------- Events ----------------------------------- #


async def create_event(session: AsyncSession, data: schemas.EventCreate) -> models.Event:
    """Create and persist a new event, then return it."""
    event = models.Event(**data.model_dump())
    session.add(event)
    await session.commit()
    await session.refresh(event)  # reload to get the generated id
    return event


async def get_events(session: AsyncSession) -> list[models.Event]:
    """Return all events ordered by id."""
    result = await session.execute(select(models.Event).order_by(models.Event.id))
    return list(result.scalars().all())


async def get_event_or_404(session: AsyncSession, event_id: int) -> models.Event:
    """
    Fetch a single event by id or raise 404 if it does not exist.

    Reused by several routes so the "not found" handling lives in one place.
    """
    event = await session.get(models.Event, event_id)
    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event with id {event_id} not found",
        )
    return event


async def update_event(
    session: AsyncSession, event_id: int, data: schemas.EventUpdate
) -> models.Event:
    """Update every field of an existing event (404 if it doesn't exist)."""
    event = await get_event_or_404(session, event_id)

    # Copy the validated fields from the request onto the model.
    for field, value in data.model_dump().items():
        setattr(event, field, value)

    await session.commit()
    await session.refresh(event)
    return event


async def delete_event(session: AsyncSession, event_id: int) -> None:
    """Delete an event; 404 if missing."""
    event = await get_event_or_404(session, event_id)
    await session.delete(event)
    await session.commit()
