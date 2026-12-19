import os
from urllib.parse import quote

import httpx
import streamlit as st

API_URL = os.environ.get("API_URL", "http://127.0.0.1:5055")


def call_api(method, path, data=None):
    try:
        response = httpx.request(method, API_URL + path, json=data, timeout=2)
        response.raise_for_status()
        if response.status_code == 204:
            return None
        return response.json()
    except httpx.ConnectError:
        st.error("Kan ikke få forbindelse til API’et. Tjek, at det kører.")
    except httpx.TimeoutException:
        st.error("API’et svarer for langsomt. Prøv igen.")
    except httpx.HTTPStatusError as error:
        try:
            st.error(error.response.json()["error"])
        except (ValueError, KeyError, TypeError):
            st.error("API’et kunne ikke gennemføre din handling.")
    except (httpx.RequestError, ValueError):
        st.error("Kunne ikke læse svaret fra API’et.")
    st.stop()


def refresh(message):
    st.session_state.message = message
    st.rerun()


st.set_page_config(page_title="Fredagsbaren", page_icon="🎟️")
st.title("Fredagsbaren")
st.sidebar.text_input("Mit navn", key="name")
name = st.session_state.name.strip()
st.sidebar.button("Opdater oversigten")

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

events = call_api("GET", "/events")
if events:
    rows = []
    options = {}
    for event in events:
        count = len(event["participants"])
        rows.append(
            {
                "Titel": event["title"],
                "Dato": event["date"],
                "Antal tilmeldte": count,
                "Ledige pladser": event["capacity"] - count,
            }
        )
        label = f"{event['title']} · {event['date']} (#{event['id']})"
        options[label] = event

    st.dataframe(rows, hide_index=True, width="stretch")
    choice = st.selectbox("Vælg event", options.keys())
    selected = options[choice]
    participants = selected["participants"]
    full = len(participants) >= selected["capacity"]
    path = f"/events/{selected['id']}/signups"

    st.text("Deltagere: " + (", ".join(participants) or "Ingen endnu"))
    if full:
        st.info("Eventet er fuldt.")
    if not name:
        st.caption("Skriv dit navn i sidebaren for at tilmelde eller afmelde dig.")

    signup, cancel = st.columns(2)
    if signup.button("Tilmeld", disabled=full or not name, type="primary"):
        call_api("POST", path, {"name": name})
        refresh("Du er tilmeldt.")
    if cancel.button("Afmeld", disabled=not name):
        if "/" in name or name in (".", ".."):
            st.error("Skriv et gyldigt navn uden skråstreg.")
        else:
            call_api("DELETE", path + "/" + quote(name, safe=""))
            refresh("Du er afmeldt.")
else:
    st.info("Der er ingen events endnu. Opret det første herunder.")

with st.form("create", clear_on_submit=False):
    st.subheader("Opret event")
    title = st.text_input("Titel")
    day = st.date_input("Dato")
    capacity = st.number_input("Antal pladser", min_value=1, value=10)
    if st.form_submit_button("Opret event"):
        if not day:
            st.error("Vælg en dato.")
        else:
            call_api(
                "POST",
                "/events",
                {"title": title, "date": day.isoformat(), "capacity": capacity},
            )
            refresh("Eventet er oprettet.")
