import uuid
from fastapi.testclient import TestClient
from app.auth import verify_uid
from app.main import app

api = TestClient(app)


def login(uid=None):
    uid = uid or str(uuid.uuid4())
    app.dependency_overrides[verify_uid] = lambda: uid
    return uid


def open_chat():
    return api.post("/v1/conversations", json={"story_id": "she-hates-me"}).json()["id"]


def send(chat, key=None):
    body = {"client_id": key or str(uuid.uuid4()), "text": "hi"}
    return api.post(f"/v1/conversations/{chat}/messages", json=body)


def test_health():
    assert api.get("/health").status_code == 200


def test_login_required():
    app.dependency_overrides.clear()
    assert api.get("/v1/memories").status_code == 401


def test_rate_limit_and_retry():
    login()
    chat = open_chat()
    first = str(uuid.uuid4())
    assert send(chat, first).status_code == 200
    for _ in range(9):
        assert send(chat).status_code == 200
    blocked = send(chat)
    assert blocked.status_code == 429
    assert 0 < int(blocked.headers["Retry-After"]) <= 100
    assert send(chat, first).status_code == 200


def test_users_cannot_read_each_other():
    login()
    chat = open_chat()
    login()
    assert api.get(f"/v1/conversations/{chat}/messages").status_code == 404


def test_export_and_delete():
    uid = login()
    chat = open_chat()
    send(chat)
    assert len(api.get("/v1/account/export").json()["messages"]) == 1
    assert api.delete("/v1/account").status_code == 204
    login(uid)
    assert api.get("/v1/account/export").json()["conversations"] == []
