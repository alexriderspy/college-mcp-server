"""Use the online server like another laptop would: once without the token, once with it."""
import asyncio
import os

import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client

URL = os.environ.get("COLLEGE_URL", "http://127.0.0.1:8000/mcp")


async def main():
    async with httpx2.AsyncClient() as web:
        print("no token:", (await web.post(URL, json={})).status_code)
    headers = {"Authorization": f"Bearer {os.environ['COLLEGE_TOKEN']}"}
    async with httpx2.AsyncClient(headers=headers) as web:
        async with Client(streamable_http_client(URL, http_client=web)) as client:
            print("with token:", [t.name for t in (await client.list_tools()).tools])
            day = {"days": ["Thursday"], "subject": "Machine Learning"}
            print((await client.call_tool("can_i_skip", day)).content[0].text)


asyncio.run(main())
