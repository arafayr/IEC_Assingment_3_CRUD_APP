"""
main.py — API endpoints and application entry point (routing layer).

This file wires the HTTP routes to the controller (service) functions. The
routes are intentionally THIN: they validate input via Pydantic schemas, call
a controller function, and return the result. All business logic lives in
app/controllers/services.py.

Run the API with:
    uvicorn app.main:app --reload
Then open the Swagger docs at:
    http://127.0.0.1:8000/docs
"""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers import services
from app.db import get_session, init_db
from app.views import schemas


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup (runs once when the app boots)."""
    await init_db()
    yield


# Create the FastAPI application with metadata shown in the Swagger UI.
app = FastAPI(
    title="Corporate Event Management API",
    description=(
        "Backend API for Acme Corp's internal event system. "
        "Create and manage events and register attendees."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Health"], summary="Health check")
async def root() -> dict:
    """Simple endpoint to confirm the API is running."""
    return {"message": "Corporate Event Management API is running"}


# ============================== Event routes ============================== #


@app.post(
    "/events",
    response_model=schemas.EventResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Events"],
    summary="Create a new event",
)
async def create_event(
    data: schemas.EventCreate,
    session: AsyncSession = Depends(get_session),
) -> schemas.EventResponse:
    """Create a new event and return it with a 201 Created status."""
    return await services.create_event(session, data)


@app.get(
    "/events",
    response_model=list[schemas.EventResponse],
    tags=["Events"],
    summary="List all events",
)
async def list_events(
    session: AsyncSession = Depends(get_session),
) -> list[schemas.EventResponse]:
    """Return all events."""
    return await services.get_events(session)


@app.get(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    tags=["Events"],
    summary="Get a single event by id",
)
async def get_event(
    event_id: int,
    session: AsyncSession = Depends(get_session),
) -> schemas.EventResponse:
    """Return one event, or 404 if it does not exist."""
    return await services.get_event_or_404(session, event_id)


@app.put(
    "/events/{event_id}",
    response_model=schemas.EventResponse,
    tags=["Events"],
    summary="Update an existing event",
)
async def update_event(
    event_id: int,
    data: schemas.EventUpdate,
    session: AsyncSession = Depends(get_session),
) -> schemas.EventResponse:
    """Update an event's details, or 404 if it does not exist."""
    return await services.update_event(session, event_id, data)


@app.delete(
    "/events/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Events"],
    summary="Delete an event",
)
async def delete_event(
    event_id: int,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Delete an event (returns 204 No Content), or 404 if it does not exist."""
    await services.delete_event(session, event_id)


# ========================== Registration routes ========================== #


@app.post(
    "/events/{event_id}/registrations",
    response_model=schemas.RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Registrations"],
    summary="Register an attendee for an event",
)
async def register(
    event_id: int,
    data: schemas.RegistrationCreate,
    session: AsyncSession = Depends(get_session),
) -> schemas.RegistrationResponse:
    """
    Register an attendee for an event.

    Returns 404 if the event is missing, or 409 if the attendee already
    registered or the event is full.
    """
    return await services.register_for_event(session, event_id, data)


@app.get(
    "/events/{event_id}/registrations",
    response_model=list[schemas.RegistrationResponse],
    tags=["Registrations"],
    summary="List all registrations for an event",
)
async def list_registrations(
    event_id: int,
    session: AsyncSession = Depends(get_session),
) -> list[schemas.RegistrationResponse]:
    """Return every registration for a given event (404 if event missing)."""
    return await services.get_registrations(session, event_id)


@app.delete(
    "/registrations/{registration_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Registrations"],
    summary="Cancel a registration",
)
async def cancel_registration(
    registration_id: int,
    session: AsyncSession = Depends(get_session),
) -> None:
    """Cancel (delete) a registration; returns 204, or 404 if it is missing."""
    await services.cancel_registration(session, registration_id)
