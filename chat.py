"""A tiny AI app that speaks MCP: a free LLM on this laptop, plus whatever tools a server offers."""
import asyncio
import json
import os
import sys

import httpx
from mcp import Client, StdioServerParameters

OLLAMA, MODEL = "http://localhost:11434/api/chat", os.environ.get("LLM_MODEL", "qwen2.5:7b")


def local(file: str) -> StdioServerParameters:
    """Start a server on this laptop, and talk to it."""
    return StdioServerParameters(command=sys.executable, args=[file], env=dict(os.environ))


async def ask(question: str, server=None, system="") -> tuple[str, list]:
    if server is None:
        return await loop(question, None, system)
    async with Client(server) as client:
        return await loop(question, client, system + (client.instructions or ""))


async def loop(question: str, client, system: str) -> tuple[str, list]:
    tools = (await client.list_tools()).tools if client else []
    menu = [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.input_schema}}
            for t in tools]
    messages = [{"role": "system", "content": system}, {"role": "user", "content": question}]
    used = []
    async with httpx.AsyncClient(timeout=300) as http:
        for _ in range(6):
            body = {"model": MODEL, "messages": messages, "tools": menu, "stream": False,
                    "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 1500}}
            reply = (await http.post(OLLAMA, json=body)).json()["message"]
            messages.append(reply)
            if not reply.get("tool_calls"):
                break
            for call in reply["tool_calls"]:
                name, args = call["function"]["name"], call["function"]["arguments"]
                result = await client.call_tool(name, args)
                text = "\n".join(c.text for c in result.content)
                used.append([name, args, text[:400]])
                messages.append({"role": "tool", "tool_name": name, "content": text})
    return reply["content"], used


if __name__ == "__main__":
    answer, used = asyncio.run(ask(" ".join(sys.argv[1:]), local("server.py")))
    print(*[f"tool: {name} {json.dumps(args)}" for name, args, _ in used], answer, sep="\n")
