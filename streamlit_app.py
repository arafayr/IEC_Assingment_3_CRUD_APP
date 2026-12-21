"""
streamlit_app.py — Simple Streamlit frontend for the Event Management API.

This UI is only a thin client: every action sends an HTTP request to the
FastAPI backend (which must be running) and displays the response. It lets us
demonstrate the API without using Swagger.

Run order:
    1. Start the backend:  uvicorn app.main:app --reload
    2. Start this UI:      streamlit run streamlit_app.py
"""

import requests
import streamlit as st

# Base URL of the running FastAPI backend.
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Event Management", page_icon="📅")
st.title("📅 Corporate Event Management")

# Sidebar menu to switch between the different screens.
page = st.sidebar.radio(
    "Menu",
    ["View Events", "Create Event", "Update / Delete Event", "Registrations"],
)


def get_events() -> list[dict]:
    """Fetch all events from the backend (returns an empty list on failure)."""
    try:
        response = requests.get(f"{API_URL}/events", timeout=15)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error(f"Could not reach the API: {error}")
        return []


# ------------------------------ View Events ------------------------------- #
if page == "View Events":
    st.header("All Events")
    events = get_events()
    if not events:
        st.info("No events found.")
    for event in events:
        with st.expander(f"#{event['id']} — {event['title']}"):
            st.write(f"**Description:** {event.get('description') or '-'}")
            st.write(f"**Date:** {event['event_date']}")
            st.write(f"**Location:** {event['location']}")
            st.write(f"**Max capacity:** {event['max_capacity']}")


# ------------------------------ Create Event ------------------------------ #
elif page == "Create Event":
    st.header("Create a New Event")

    # `st.form` groups inputs and submits them together on button click.
    with st.form("create_event"):
        title = st.text_input("Title")
        description = st.text_area("Description")
        event_date = st.date_input("Event date")
        event_time = st.time_input("Event time")
        location = st.text_input("Location")
        max_capacity = st.number_input("Max capacity", min_value=1, value=50)
        submitted = st.form_submit_button("Create")

    if submitted:
        payload = {
            "title": title,
            "description": description,
            # Combine date + time into one ISO datetime string for the API.
            "event_date": f"{event_date}T{event_time}",
            "location": location,
            "max_capacity": int(max_capacity),
        }
        response = requests.post(f"{API_URL}/events", json=payload, timeout=15)
        if response.status_code == 201:
            st.success(f"Event created with id {response.json()['id']}")
        else:
            # Show the validation / error message returned by the API.
            st.error(response.json())


# -------------------------- Update / Delete Event ------------------------- #
elif page == "Update / Delete Event":
    st.header("Update or Delete an Event")

    events = get_events()
    if not events:
        st.info("No events available.")
    else:
        # Let the user pick an event by its id + title.
        options = {f"#{e['id']} — {e['title']}": e for e in events}
        choice = st.selectbox("Select an event", list(options.keys()))
        selected = options[choice]

        with st.form("update_event"):
            title = st.text_input("Title", value=selected["title"])
            description = st.text_area(
                "Description", value=selected.get("description") or ""
            )
            location = st.text_input("Location", value=selected["location"])
            max_capacity = st.number_input(
                "Max capacity", min_value=1, value=selected["max_capacity"]
            )
            update_clicked = st.form_submit_button("Update event")

        if update_clicked:
            payload = {
                "title": title,
                "description": description,
                "event_date": selected["event_date"],
                "location": location,
                "max_capacity": int(max_capacity),
            }
            response = requests.put(
                f"{API_URL}/events/{selected['id']}", json=payload, timeout=15
            )
            if response.status_code == 200:
                st.success("Event updated.")
            else:
                st.error(response.json())

        # Delete button sits outside the form so it acts independently.
        if st.button("🗑️ Delete this event"):
            response = requests.delete(
                f"{API_URL}/events/{selected['id']}", timeout=15
            )
            if response.status_code == 204:
                st.success("Event deleted.")
            else:
                st.error(response.json())


# ------------------------------ Registrations ----------------------------- #
elif page == "Registrations":
    st.header("Event Registrations")

    events = get_events()
    if not events:
        st.info("No events available.")
    else:
        options = {f"#{e['id']} — {e['title']}": e for e in events}
        choice = st.selectbox("Select an event", list(options.keys()))
        selected = options[choice]
        event_id = selected["id"]

        # --- Register a new attendee ---
        st.subheader("Register an attendee")
        with st.form("register"):
            name = st.text_input("Attendee name")
            email = st.text_input("Attendee email")
            register_clicked = st.form_submit_button("Register")

        if register_clicked:
            payload = {"attendee_name": name, "attendee_email": email}
            response = requests.post(
                f"{API_URL}/events/{event_id}/registrations", json=payload, timeout=15
            )
            if response.status_code == 201:
                st.success("Registered successfully.")
            else:
                # Shows 409 (duplicate / full) and 422 (invalid) messages.
                st.error(response.json())

        # --- List current registrations ---
        st.subheader("Current registrations")
        regs = requests.get(
            f"{API_URL}/events/{event_id}/registrations", timeout=15
        ).json()
        if not regs:
            st.info("No registrations yet.")
        for reg in regs:
            col1, col2 = st.columns([4, 1])
            col1.write(f"**{reg['attendee_name']}** — {reg['attendee_email']}")
            # Each attendee gets a cancel button keyed by registration id.
            if col2.button("Cancel", key=f"cancel_{reg['id']}"):
                requests.delete(f"{API_URL}/registrations/{reg['id']}", timeout=15)
                st.rerun()
