# AI Usage Documentation

As permitted by the assignment's AI usage policy, AI tools were used as a
development assistant for this project. This document is a transparent record
of that usage.

## Tools & Models

- **Tool:** Claude Code (AI coding assistant, CLI)
- **Model:** Claude (Anthropic)

## How AI Was Used

- Scaffolding the FastAPI project in a Model–View–Controller (MVC) structure.
- Writing the SQLAlchemy models, Pydantic schemas, service-layer business
  logic, and API routes.
- Setting up the asynchronous SQLAlchemy engine to connect to the Neon
  PostgreSQL database.
- Building the simple Streamlit frontend.
- Writing documentation (this file and the README).

## Example Prompts Used

- "Build a Corporate Event Management API with FastAPI and PostgreSQL using an
  MVC architecture, with full event CRUD and event registrations."
- "Enforce registration business rules: no duplicate registrations, capacity
  limits, and reject registering for non-existent events, with correct HTTP
  status codes."
- "Use async SQLAlchemy to connect to a Neon PostgreSQL database."
- "Add a simple Streamlit UI to demonstrate the API."
- "Keep the code simple with clear comments and docstrings."

## Understanding of the Code

All generated code was reviewed and is understood by the author. The project
uses a clear separation of concerns (models / schemas / services / routes),
standard FastAPI patterns, and documented business rules, so each part can be
explained during the demo.
