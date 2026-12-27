"""Round-trip real streaming browser chats. Bearers must never read transcripts."""

import json
import uuid

from sqlalchemy import select

from app.db import ChatTurn, Conversation, transaction


def register(http):
    login = dict(email=f"{uuid.uuid4()}@example.com", password=uuid.uuid4().hex)
    profile = dict(city="Mumbai", diet="veg", address="Private test apartment")
    http.post("/api/signup", json=dict(**login, profile=profile, name="Tester")).raise_for_status()
    return login


def send(http, text, **kw):
    data = http.post("/api/chat", json=dict(message=text, **kw)).raise_for_status()
    return [json.loads(line) for line in data.text.splitlines()]


def test_private_history(http):
    owner = register(http)
    assert http.get("/api/chats/current").json() is None
    first = send(http, "paneer under 500")[-1]
    cid = first["chat_id"]
    assert first["chat_version"] == 1
    token = http.post("/api/token").json()["token"]
    headers = {"Authorization": "Bearer " + token}
    assert http.get("/api/chats", headers=headers).status_code == 403
    assert http.post(f"/api/chats/{cid}/open", headers=headers).status_code == 403
    http.post("/api/logout")
    register(http)
    assert http.get("/api/chats").json()["chats"] == []
    assert http.get(f"/api/chats/{cid}?before=2").status_code == 404
    assert http.post(f"/api/chats/{cid}/open").status_code == 404
    assert http.delete(f"/api/chats/{cid}").status_code == 404
    http.post("/api/logout")
    http.post("/api/login", json=owner).raise_for_status()
    assert len(http.get("/api/chats?q=Paneer").json()["chats"]) == 1
    saved = http.post(f"/api/chats/{cid}/open").json()
    assert saved["turns"][0]["message"] == "paneer under 500"
    assert "Paneer roll" in str(saved["turns"][0]["notes"])
    assert send(http, "add first", chat_id=cid, chat_version=0)[0]["code"] == "CHAT_CHANGED"
    assert http.get("/api/cart").json()["total"] == 0
    assert send(http, "add first", chat_id=cid, chat_version=1)[-1]["success"]
    assert http.get("/api/cart").json()["total"] == 100
    send(http, "preview")
    transcript = http.get("/api/chats/current").json()
    assert transcript["version"] == 3
    for private in [
        "Private test apartment",
        "confirmation_id",
        "preview_ref",
        "challenge",
        "cart_id",
    ]:
        assert private not in str(transcript)
    http.post(f"/api/chats/{cid}/open").raise_for_status()
    send(http, "confirm")
    assert http.get("/api/orders").json() == []
    assert http.delete(f"/api/chats/{cid}").is_success
    assert http.get("/api/chats/current").json() is None
    assert http.get("/api/cart").json()["total"] == 100
    with transaction() as db:
        assert not db.get(Conversation, cid)
        assert not db.scalar(select(ChatTurn).filter_by(conversation=cid))


def test_reset_and_paging(http, monkeypatch):
    from app import conversations

    monkeypatch.setattr(conversations, "PAGE", 1)
    register(http)
    first = send(http, "show my cart")[-1]["chat_id"]
    send(http, "मेरा कार्ट")
    assert http.get("/api/chats/current").json()["before"] == 2
    assert http.get(f"/api/chats/{first}?before=2").json()["turns"][0]["message"] == "show my cart"
    send(http, "new chat", reset=True)
    assert http.get("/api/chats/current").json() is None
    latest = send(http, "cart")[-1]["chat_id"]
    assert first != latest
    assert http.get("/api/chats").json()["more"]
    assert len(http.get("/api/chats?offset=1").json()["chats"]) == 1
    http.delete("/api/chats/" + first).raise_for_status()
    assert http.get("/api/chats/current").json()["id"] == latest
