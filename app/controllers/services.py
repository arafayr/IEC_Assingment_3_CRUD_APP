"""
services.py — Business logic and database operations (the CONTROLLER layer).

ALL database access and business rules live here so the API routes in main.py
stay thin (they just call these functions). Every function is async and uses
SQLAlchemy 2.0 style queries.

Registration business rules enforced here:
  * Registering for a non-existent event      -> 404 Not Found
  * An employee registering twice             -> 409 Conflict
  * Registering past the event's max capacity -> 409 Conflict
"""

from fastapi import HTTPException, status
from sqlalchemy import func, select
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
    """Delete an event (and its registrations via cascade); 404 if missing."""
    event = await get_event_or_404(session, event_id)
    await session.delete(event)
    await session.commit()


# ---------------------------- Registrations ------------------------------- #


async def register_for_event(
    session: AsyncSession, event_id: int, data: schemas.RegistrationCreate
) -> models.Registration:
    """
    Register an attendee for an event, enforcing all business rules.

    Raises:
        404 -> the event does not exist.
        409 -> the attendee already registered, or the event is full.
    """
    # Rule: cannot register for a non-existent event.
    event = await get_event_or_404(session, event_id)

    # Rule: an employee cannot register for the same event twice.
    duplicate = await session.execute(
        select(models.Registration).where(
            models.Registration.event_id == event_id,
            models.Registration.attendee_email == data.attendee_email,
        )
    )
    if duplicate.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This attendee is already registered for this event",
        )

    # Rule: cannot exceed the event's maximum capacity.
    count_result = await session.execute(
        select(func.count())
        .select_from(models.Registration)
        .where(models.Registration.event_id == event_id)
    )
    current_count = count_result.scalar_one()
    if current_count >= event.max_capacity:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Event has reached its maximum capacity",
        )

    # All rules passed — create the registration.
    registration = models.Registration(event_id=event_id, **data.model_dump())
    session.add(registration)
    await session.commit()
    await session.refresh(registration)
    return registration


async def get_registrations(
    session: AsyncSession, event_id: int
) -> list[models.Registration]:
    """Return all registrations for an event (404 if the event is missing)."""
    # Make sure the event exists before listing its registrations.
    await get_event_or_404(session, event_id)

    result = await session.execute(
        select(models.Registration)
        .where(models.Registration.event_id == event_id)
        .order_by(models.Registration.id)
    )
    return list(result.scalars().all())


async def cancel_registration(session: AsyncSession, registration_id: int) -> None:
    """Delete a registration by id; 404 if it does not exist."""
    registration = await session.get(models.Registration, registration_id)
    if registration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registration with id {registration_id} not found",
        )
    await session.delete(registration)
    await session.commit()
