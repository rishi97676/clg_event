import os
import html
from datetime import datetime

import streamlit as st

CSS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.css")


def load_css():
    with open(CSS_PATH, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def login_header():
    st.markdown(
        "<h1 class='login-title'>🎓 College Event Management</h1>"
        "<p class='login-sub'>Find campus events and register in one click.</p>",
        unsafe_allow_html=True,
    )


def page_header(title, subtitle=""):
    st.markdown(
        f"<div class='page-head'><h1>{html.escape(title)}</h1>"
        f"<p>{html.escape(subtitle)}</p></div>",
        unsafe_allow_html=True,
    )


def sidebar_user(user, role_label):
    name = user["name"] or "User"
    st.sidebar.markdown(
        f"<div class='user-box'>"
        f"<div class='avatar'>{html.escape(name[0].upper())}</div>"
        f"<div><div class='name'>{html.escape(name)}</div>"
        f"<div class='role'>{html.escape(role_label)}</div></div>"
        f"</div>",
        unsafe_allow_html=True,
    )


def _to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def event_card_html(e, taken, extra=""):
    """Return the HTML for one event card. Buttons are added by the caller."""
    capacity = _to_int(e["capacity"])

    try:
        d = datetime.strptime(e["event_date"], "%Y-%m-%d")
        day, mon = d.strftime("%d"), d.strftime("%b")
    except ValueError:
        day, mon = "--", ""

    chips = []
    if e["category"]:
        chips.append(f"<span class='chip chip-cat'>{html.escape(e['category'])}</span>")
    if e["event_time"]:
        chips.append(f"<span class='chip'>🕒 {html.escape(e['event_time'])}</span>")
    if e["venue"]:
        chips.append(f"<span class='chip'>📍 {html.escape(e['venue'])}</span>")

    if capacity:
        pct = min(taken / capacity * 100, 100)
        state = "full" if taken >= capacity else ("low" if pct >= 80 else "")
        label = f"{taken} of {capacity} seats taken"
    else:
        pct, state, label = 0, "", f"{taken} registered"

    desc = f"<div class='ev-desc'>{html.escape(e['description'])}</div>" if e["description"] else ""
    extra_html = f"<div class='ev-extra'>{html.escape(extra)}</div>" if extra else ""

    return (
        "<div class='ev'>"
        f"<div class='ev-date'><div class='d'>{day}</div><div class='m'>{mon}</div></div>"
        "<div class='ev-body'>"
        f"<div class='ev-title'>{html.escape(e['title'])}</div>"
        f"<div class='ev-meta'>{''.join(chips)}</div>"
        f"{desc}"
        f"<div class='seats-track'><div class='seats-fill {state}' style='width:{pct:.0f}%'></div></div>"
        f"<div class='seats-label'>{label}</div>"
        f"{extra_html}"
        "</div></div>"
    )
