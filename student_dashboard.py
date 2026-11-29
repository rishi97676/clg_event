import streamlit as st

import event_storage as storage
import ui


def view_events():
    events = storage.load_events()
    if events.empty:
        st.info("No events yet. Check back soon.")
        return

    for _, e in events.iterrows():
        taken = storage.seats_taken(e["event_id"])
        with st.container(border=True):
            st.markdown(ui.event_card_html(e, taken), unsafe_allow_html=True)


def event_registrations(user):
    events = storage.load_events()
    if events.empty:
        st.info("No events available yet.")
        return

    regs = storage.load_regs()
    mine = set(regs[regs["reg_no"] == user["id"]]["event_id"])

    for _, e in events.iterrows():
        taken = storage.seats_taken(e["event_id"])
        try:
            capacity = int(e["capacity"] or 0)
        except ValueError:
            capacity = 0

        with st.container(border=True):
            st.markdown(ui.event_card_html(e, taken), unsafe_allow_html=True)

            if e["event_id"] in mine:
                st.success("You are registered for this event.")
            elif capacity and taken >= capacity:
                st.error("This event is full.")
            elif st.button("Register", key=f"reg_{e['event_id']}"):
                ok, msg = storage.add_registration(e["event_id"], user["id"])
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.warning(msg)


def my_registrations(user):
    regs = storage.load_regs()
    regs = regs[regs["reg_no"] == user["id"]]
    table = regs.merge(storage.load_events(), on="event_id", how="inner")

    if table.empty:
        st.info("You have not registered for any event yet.")
        return

    for _, r in table.iterrows():
        taken = storage.seats_taken(r["event_id"])
        with st.container(border=True):
            st.markdown(
                ui.event_card_html(r, taken, extra=f"Registered on {r['registered_at']}"),
                unsafe_allow_html=True,
            )
            if st.button("Cancel registration", key=f"cancel_{r['reg_id']}"):
                all_regs = storage.load_regs()
                storage.save(all_regs[all_regs["reg_id"] != r["reg_id"]], storage.REG_FILE)
                st.rerun()


def student_dashboard(user):
    ui.sidebar_user(user, "Student")
    page = st.sidebar.radio(
        "Menu",
        ["View Events", "Event Registrations", "My Registrations"],
        label_visibility="collapsed",
    )
    st.sidebar.divider()
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()

    if page == "View Events":
        ui.page_header("Upcoming Events", "Browse what's happening on campus.")
        view_events()
    elif page == "Event Registrations":
        ui.page_header("Event Registration", "Pick an event and join it.")
        event_registrations(user)
    else:
        ui.page_header("My Registrations", "Events you have signed up for.")
        my_registrations(user)
