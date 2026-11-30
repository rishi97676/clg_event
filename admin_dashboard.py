from datetime import datetime, date

import pandas as pd
import streamlit as st

import event_storage as storage
import ui


def create_event():
    with st.form("create_event_form", clear_on_submit=True):
        title = st.text_input("Event Title")
        c1, c2 = st.columns(2)
        category = c1.text_input("Category")
        venue = c2.text_input("Venue")
        description = st.text_area("Description")
        c3, c4, c5 = st.columns(3)
        event_date = c3.date_input("Date", value=date.today())
        event_time = c4.time_input("Time")
        capacity = c5.number_input("Capacity", min_value=1, value=50, step=1)
        submitted = st.form_submit_button("Save event", use_container_width=True)

    if not submitted:
        return
    if not title.strip():
        st.error("Event title is required.")
        return

    events = storage.load_events()
    new_row = pd.DataFrame([{
        "event_id": storage.next_id(events, "event_id"),
        "title": title.strip(),
        "category": category.strip(),
        "description": description.strip(),
        "event_date": str(event_date),
        "event_time": event_time.strftime("%H:%M"),
        "venue": venue.strip(),
        "capacity": str(int(capacity)),
    }])
    storage.save(pd.concat([events, new_row], ignore_index=True), storage.EVENTS_FILE)
    st.success("Event created.")


def edit_event():
    events = storage.load_events()
    if events.empty:
        st.info("No events to edit yet. Create one from the menu.")
        return

    labels = {storage.event_label(r): r["event_id"] for _, r in events.iterrows()}
    choice = st.selectbox("Select event", list(labels.keys()))
    event_id = labels[choice]
    current = events[events["event_id"] == event_id].iloc[0]

    with st.form(f"edit_form_{event_id}"):
        title = st.text_input("Event Title", value=current["title"])
        c1, c2 = st.columns(2)
        category = c1.text_input("Category", value=current["category"])
        venue = c2.text_input("Venue", value=current["venue"])
        description = st.text_area("Description", value=current["description"])
        c3, c4, c5 = st.columns(3)
        event_date = c3.date_input("Date", value=datetime.strptime(current["event_date"], "%Y-%m-%d").date())
        event_time = c4.time_input("Time", value=datetime.strptime(current["event_time"], "%H:%M").time())
        capacity = c5.number_input("Capacity", min_value=1, value=int(current["capacity"] or 1), step=1)
        update = st.form_submit_button("Update event", use_container_width=True)

    if update:
        if not title.strip():
            st.error("Event title is required.")
            return
        idx = events.index[events["event_id"] == event_id][0]
        events.loc[idx, ["title", "category", "description", "event_date", "event_time", "venue", "capacity"]] = [
            title.strip(), category.strip(), description.strip(), str(event_date),
            event_time.strftime("%H:%M"), venue.strip(), str(int(capacity)),
        ]
        storage.save(events, storage.EVENTS_FILE)
        st.success("Event updated.")
        st.rerun()

    if st.button("Delete this event"):
        regs = storage.load_regs()
        storage.save(events[events["event_id"] != event_id], storage.EVENTS_FILE)
        storage.save(regs[regs["event_id"] != event_id], storage.REG_FILE)
        st.warning("Event deleted.")
        st.rerun()


def view_events():
    events = storage.load_events()
    if events.empty:
        st.info("No events yet. Create the first one from the menu.")
        return

    for _, e in events.iterrows():
        taken = storage.seats_taken(e["event_id"])
        with st.container(border=True):
            st.markdown(ui.event_card_html(e, taken), unsafe_allow_html=True)


def register_participants():
    events = storage.load_events()
    students = storage.load_students()
    if events.empty:
        st.info("Create an event first.")
        return
    if students.empty:
        st.info("No students have signed up yet.")
        return

    event_map = {storage.event_label(r): r["event_id"] for _, r in events.iterrows()}
    student_map = {f"{r['full_name']} ({r['reg_no']})": r["reg_no"] for _, r in students.iterrows()}

    with st.container(border=True):
        event_choice = st.selectbox("Event", list(event_map.keys()))
        student_choice = st.selectbox("Student", list(student_map.keys()))

        if st.button("Register participant"):
            ok, msg = storage.add_registration(event_map[event_choice], student_map[student_choice])
            if ok:
                st.success(msg)
            else:
                st.warning(msg)


def view_participants():
    events = storage.load_events()
    if events.empty:
        st.info("No events yet.")
        return

    event_map = {storage.event_label(r): r["event_id"] for _, r in events.iterrows()}
    choice = st.selectbox("Select event", list(event_map.keys()))
    event_id = event_map[choice]

    regs = storage.load_regs()
    regs = regs[regs["event_id"] == event_id]
    table = regs.merge(storage.load_students(), on="reg_no", how="left")

    if table.empty:
        st.info("No participants registered for this event yet.")
        return

    show = table[["full_name", "reg_no", "department", "email", "registered_at"]]
    show.columns = ["Name", "Registration No", "Department", "E-mail", "Registered At"]
    st.dataframe(show, use_container_width=True, hide_index=True)
    st.caption(f"Total participants: {len(show)}")

    st.download_button(
        "Download CSV",
        data=show.to_csv(index=False),
        file_name="participants.csv",
        mime="text/csv",
    )


PAGES = {
    "Create Event": ("Create Event", "Add a new event for students to join.", create_event),
    "Edit Event": ("Edit Event", "Change details or delete an event.", edit_event),
    "View Events": ("All Events", "Everything scheduled on campus.", view_events),
    "Register Participants": ("Register Participants", "Add a student to an event.", register_participants),
    "View Participants": ("Participants", "See who has registered for each event.", view_participants),
}


def admin_dashboard(user):
    ui.sidebar_user(user, "Admin")
    page = st.sidebar.radio("Menu", list(PAGES.keys()), label_visibility="collapsed")
    st.sidebar.divider()
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    title, subtitle, render = PAGES[page]
    ui.page_header(title, subtitle)
    render()
