# Corporate Event Management API

A backend REST API for **Acme Corp's** internal Event Management System, built with
**FastAPI** and **PostgreSQL** (hosted on [Neon](https://neon.tech)). Employees can
create and manage events and register attendees, with business rules enforced on
registrations.

A simple **Streamlit** frontend is included to demonstrate the API.

---

## Features

- Full **CRUD** for events (create, list, get one, update, delete).
- **Event registrations** with business rules:
  - An employee cannot register for the same event twice (**409**).
  - An event cannot accept registrations beyond its maximum capacity (**409**).
  - You cannot register for a non-existent event (**404**).
- **Pydantic validation** (non-empty title, valid date, capacity > 0, valid email).
- Correct **HTTP status codes** (200, 201, 204, 404, 409, 422).
- Auto-generated **Swagger / OpenAPI docs** at `/docs`.
- **Asynchronous** database access using SQLAlchemy 2.0 async engine + `asyncpg`.
- A **Streamlit** UI client.

---

## Project Structure (Model–View–Controller)

The app is organised using the **MVC** pattern:

```
app/
├── __init__.py
├── db.py                     # Database connection & async engine config
├── models/                   # MODEL layer
│   ├── __init__.py
│   └── models.py             # SQLAlchemy ORM models (Event, Registration)
├── views/                    # VIEW layer
│   ├── __init__.py
│   └── schemas.py            # Pydantic schemas (request/response shapes)
├── controllers/              # CONTROLLER layer
│   ├── __init__.py
│   └── services.py           # Business logic & database operations
└── main.py                   # API routes + application entry point

streamlit_app.py              # Streamlit frontend (thin API client)
requirements.txt              # Python dependencies
.env                          # Database connection string (not committed)
```

| MVC role       | File                       | Responsibility                               |
|----------------|----------------------------|----------------------------------------------|
| **Model**      | `app/models/models.py`     | Database tables (SQLAlchemy ORM)             |
| **View**       | `app/views/schemas.py`     | Validate requests, shape responses (Pydantic)|
| **Controller** | `app/controllers/services.py` | Business logic & DB operations            |
| Routing        | `app/main.py`              | Thin HTTP endpoints that call the controller |

Routes stay **thin** — all business logic lives in the controller (`services.py`).

---

## API Endpoints

### Events

| Method | Endpoint               | Description               |
|--------|------------------------|---------------------------|
| POST   | `/events`              | Create a new event        |
| GET    | `/events`              | List all events           |
| GET    | `/events/{id}`         | Get a specific event      |
| PUT    | `/events/{id}`         | Update an event           |
| DELETE | `/events/{id}`         | Delete an event           |

### Registrations

| Method | Endpoint                        | Description                        |
|--------|---------------------------------|------------------------------------|
| POST   | `/events/{id}/registrations`    | Register an attendee for an event  |
| GET    | `/events/{id}/registrations`    | List all registrations for an event|
| DELETE | `/registrations/{id}`           | Cancel a registration              |

---

## Setup & Installation

### 1. Prerequisites
- Python 3.11+
- A PostgreSQL database (this project uses a free [Neon](https://neon.tech) database).

### 2. Clone and enter the project
```bash
git clone https://github.com/arafayr/IEC_Assingment_3_CRUD_APP.git
cd IEC_Assingment_3_CRUD_APP
```

### 3. Create a virtual environment and install dependencies
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Configure the database
Create a file named `.env` in the project root with your PostgreSQL
connection string:

```
db_conn_str = 'postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require'
```

> The app automatically converts this URL to the async driver
> (`postgresql+asyncpg://`) and enables SSL, so you can paste a standard Neon
> connection string directly. Database tables are created automatically on
> startup.

---

## Running the Application

### Start the backend (FastAPI)
```bash
uvicorn app.main:app --reload
```
- API base URL: <http://127.0.0.1:8000>
- **Swagger UI (interactive docs):** <http://127.0.0.1:8000/docs>

### Start the frontend (Streamlit) — optional
In a second terminal (with the backend still running):
```bash
streamlit run streamlit_app.py
```

---

## HTTP Status Codes Used

| Code | Meaning                                              |
|------|------------------------------------------------------|
| 200  | Successful retrieval or update                       |
| 201  | Resource created                                     |
| 204  | Successful deletion (no content)                     |
| 404  | Event or registration not found                      |
| 409  | Duplicate registration or capacity reached           |
| 422  | Invalid request data (validation error)              |

---

## Git Workflow

This project follows a Git-Flow style branching model:

- `main` — stable branch.
- `dev` — integration branch.
- `feature/*` — one branch per feature (`feature/project-setup`,
  `feature/event-crud`, `feature/registrations`, `feature/streamlit-ui`,
  `feature/docs`).

Each feature branch was merged into `dev`, and `dev` was finally merged into `main`.

---

## Known Limitations / Scope Notes

- **No authentication (JWT):** this was an optional/bonus feature and is
  intentionally not implemented, so all event endpoints are open. In a
  production system, the write operations (POST/PUT/DELETE) would be protected
  behind authentication and authorization.
- The capacity check is not hardened against highly concurrent writes (a
  database-level lock would be needed under heavy load); it is sufficient for
  this assignment's internal, low-traffic use case.

---

## AI Usage

AI assistance was used during development — see [`AI_USAGE.md`](AI_USAGE.md) for details.
