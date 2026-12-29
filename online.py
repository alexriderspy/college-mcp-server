"""The same server on the web, so your phone or another laptop can use it. Nobody gets in without the token."""
import os
import secrets

import uvicorn
from starlette.responses import JSONResponse

from server import mcp

TOKEN = os.environ["COLLEGE_TOKEN"]


class Guard:
    """Looks at every request before the MCP server does."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            sent = dict(scope["headers"]).get(b"authorization", b"").decode("latin-1")
            if not secrets.compare_digest(sent.encode(), f"Bearer {TOKEN}".encode()):
                return await JSONResponse({"error": "wrong or missing token"}, 401)(scope, receive, send)
        await self.app(scope, receive, send)


app = Guard(mcp.streamable_http_app())

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", 8000)))
