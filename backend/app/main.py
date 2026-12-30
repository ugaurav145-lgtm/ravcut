import logging
from uuid import UUID
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from .auth import current_user
from .db import query
from .ratelimit import client, wait_seconds

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("ravcut")
app = FastAPI(title="RAVCUT API")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        log.exception("Server error on %s", request.url.path)
        return JSONResponse({"detail": "Server error"}, status_code=500)
    log.info("%s %s %s", request.method, request.url.path, response.status_code)
    return response


class NewConversation(BaseModel):
    story_id: str


class NewMessage(BaseModel):
    client_id: UUID
    text: str = Field(min_length=1, max_length=2000)


def check_owner(conversation_id: UUID, user: str):
    if not query(
        "SELECT 1 FROM conversations WHERE id=:c AND user_id=:u",
        c=conversation_id,
        u=user,
    ):
        raise HTTPException(404, "Conversation not found")


@app.get("/health")
def health():
    query("SELECT 1")
    client.ping()
    return {"status": "ok"}


@app.post("/v1/conversations")
def open_conversation(body: NewConversation, user: str = Depends(current_user)):
    if not query("SELECT 1 FROM stories WHERE id=:s", s=body.story_id):
        raise HTTPException(404, "Story not found")
    row = query(
        """INSERT INTO conversations (user_id, story_id) VALUES (:u, :s)
        ON CONFLICT (user_id, story_id) DO UPDATE SET story_id=excluded.story_id
        RETURNING id""",
        u=user,
        s=body.story_id,
    )[0]
    query(
        """INSERT INTO story_progress (conversation_id) VALUES (:c)
        ON CONFLICT DO NOTHING""",
        c=row["id"],
    )
    return row


@app.get("/v1/conversations/{conversation_id}/messages")
def list_messages(conversation_id: UUID, user: str = Depends(current_user)):
    check_owner(conversation_id, user)
    rows = query(
        """SELECT id, role, content, created_at FROM messages
        WHERE conversation_id=:c ORDER BY id DESC LIMIT 100""",
        c=conversation_id,
    )
    return rows[::-1]


@app.post("/v1/conversations/{conversation_id}/messages")
def send_message(conversation_id: UUID, body: NewMessage, user: str = Depends(current_user)):
    check_owner(conversation_id, user)
    find = """SELECT id, role, content FROM messages
    WHERE conversation_id=:c AND client_id=:k"""
    saved = query(find, c=conversation_id, k=body.client_id)
    if saved:  # retry of a saved message uses no new slot
        return saved[0]
    wait = wait_seconds(user)
    if wait:
        raise HTTPException(429, "Slow down", headers={"Retry-After": str(wait)})
    query(
        """INSERT INTO messages (conversation_id, client_id, role, content)
        VALUES (:c, :k, 'user', :t) ON CONFLICT DO NOTHING""",
        c=conversation_id,
        k=body.client_id,
        t=body.text,
    )
    return query(find, c=conversation_id, k=body.client_id)[0]


@app.get("/v1/memories")
def list_memories(user: str = Depends(current_user)):
    return query(
        """SELECT m.id, m.fact FROM memory_facts m
        JOIN conversations c ON c.id=m.conversation_id
        WHERE c.user_id=:u ORDER BY m.id""",
        u=user,
    )


@app.delete("/v1/memories/{memory_id}", status_code=204)
def delete_memory(memory_id: int, user: str = Depends(current_user)):
    query(
        """DELETE FROM memory_facts WHERE id=:m
        AND conversation_id IN (SELECT id FROM conversations WHERE user_id=:u)""",
        m=memory_id,
        u=user,
    )


@app.get("/v1/account/export")
def export_account(user: str = Depends(current_user)):
    mine = "(SELECT id FROM conversations WHERE user_id=:u)"
    data = {
        "user_id": user,
        "conversations": query("SELECT * FROM conversations WHERE user_id=:u", u=user),
    }
    for table in ("messages", "story_progress", "memory_facts", "story_events", "relationships"):
        data[table] = query(f"SELECT * FROM {table} WHERE conversation_id IN {mine}", u=user)
    data["character_knowledge"] = query(
        f"""SELECT * FROM character_knowledge WHERE memory_id IN
        (SELECT id FROM memory_facts WHERE conversation_id IN {mine})""",
        u=user,
    )
        data["usage_log"] = query("SELECT * FROM usage_log WHERE user_id=:u", u=user)
    return data


@app.delete("/v1/account", status_code=204)
def delete_account(user: str = Depends(current_user)):
    query("DELETE FROM users WHERE id=:u", u=user)
