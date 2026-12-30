# API (all /v1 routes need a Firebase ID token)
- GET /health
- POST /v1/conversations
- GET, POST /v1/conversations/{id}/messages (10 per 100 seconds)
- GET /v1/memories, DELETE /v1/memories/{id}
- GET /v1/account/export, DELETE /v1/account

Full interactive docs: /docs on a running server.
No AI reply yet. Account delete does not yet remove the Firebase login.
