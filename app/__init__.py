"""
Corporate Event Management API.

The application follows a Model-View-Controller (MVC) structure:
  * app/models/      -> MODEL      : SQLAlchemy ORM database models.
  * app/views/       -> VIEW       : Pydantic schemas (request/response shapes).
  * app/controllers/ -> CONTROLLER : business logic and database operations.
  * app/main.py                    : API routes + application entry point.
  * app/db.py                      : database connection and configuration.
"""
