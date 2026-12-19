from datetime import date

from flask import Flask, request

app = Flask(__name__)

events = [
    {
        "id": 1,
        "title": "Quizaften",
        "date": "2027-01-08",
        "capacity": 3,
        "participants": ["Anna", "Bo"],
    },
    {
        "id": 2,
        "title": "Brætspilsaften",
        "date": "2027-01-15",
        "capacity": 8,
        "participants": [],
    },
]
next_id = 3


def find_event(event_id):
    for event in events:
        if event["id"] == event_id:
            return event
    return None


def read_text(data, key):
    value = data.get(key)
    if isinstance(value, str):
        return value.strip()
    return ""


@app.get("/events")
def list_events():
    return events


@app.get("/events/<int:event_id>")
def get_event(event_id):
    event = find_event(event_id)
    if not event:
        return {"error": "Eventet findes ikke."}, 404
    return event


@app.post("/events")
def create_event():
    global next_id
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return {"error": "Send et JSON-objekt."}, 400

    title = read_text(data, "title")
    day = read_text(data, "date")
    capacity = data.get("capacity")
    if not title:
        return {"error": "Skriv en titel."}, 400
    try:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError
    except ValueError:
        return {"error": "Brug en gyldig dato i formatet ÅÅÅÅ-MM-DD."}, 400
    if type(capacity) is not int or capacity < 1:
        return {"error": "Antal pladser skal være et positivt heltal."}, 400

    event = {
        "id": next_id,
        "title": title,
        "date": day,
        "capacity": capacity,
        "participants": [],
    }
    next_id += 1
    events.append(event)
    return event, 201


@app.post("/events/<int:event_id>/signups")
def sign_up(event_id):
    event = find_event(event_id)
    if not event:
        return {"error": "Eventet findes ikke."}, 404

    data = request.get_json(silent=True)
    name = read_text(data, "name") if isinstance(data, dict) else ""
    if not name or "/" in name or name in (".", ".."):
        return {"error": "Skriv et gyldigt navn uden skråstreg."}, 400

    participants = event["participants"]
    if name in participants:
        return {"error": "Du er allerede tilmeldt."}, 409
    if len(participants) >= event["capacity"]:
        return {"error": "Eventet er fuldt."}, 409
    participants.append(name)
    return event, 201


@app.delete("/events/<int:event_id>/signups/<name>")
def cancel_signup(event_id, name):
    event = find_event(event_id)
    if not event:
        return {"error": "Eventet findes ikke."}, 404
    if name not in event["participants"]:
        return {"error": "Du er ikke tilmeldt."}, 404
    event["participants"].remove(name)
    return "", 204


@app.delete("/events/<int:event_id>")
def delete_event(event_id):
    event = find_event(event_id)
    if not event:
        return {"error": "Eventet findes ikke."}, 404
    events.remove(event)
    return "", 204


if __name__ == "__main__":
    # Behandl ét kald ad gangen, så to personer ikke får samme sidste plads.
    app.run(host="0.0.0.0", port=5055, threaded=False)
