#!/usr/bin/env python3
"""Generate a picture through the MCP server, like an AI agent does.

Needs ENABLE_MCP=1 and the z-image models. Run it inside the container:
  docker exec -i comfyui-rocm /opt/mcp/bin/python - < tests/mcp_test.py
"""
import asyncio
import base64
import json
import sys
import time

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765/mcp"
PROMPT = 'a colorful wide banner with the text "Hello from MCP", flat design'


def field(obj, *names):
    return next((getattr(obj, n) for n in names if getattr(obj, n, None) is not None), None)


async def call(session, tool, **arguments):
    start = time.monotonic()
    result = await session.call_tool(tool, arguments)
    text = " ".join(c.text for c in result.content if c.type == "text")
    if field(result, "isError", "is_error"):
        sys.exit(f"FAIL {tool}: {text[:1500]}")
    print(f"PASS {tool}: {time.monotonic() - start:.1f} s", flush=True)
    return result, text


def find(data, key):
    if isinstance(data, dict):
        if data.get(key):
            return data[key]
        data = list(data.values())
    if isinstance(data, list):
        return next((v for v in (find(d, key) for d in data) if v), None)
    return None


async def main():
    async with streamable_http_client(URL) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            print(f"PASS connect: {len(tools)} tools", flush=True)
            await call(session, "server_info")
            _, text = await call(session, "generate_image", prompt=PROMPT, timeout_seconds=300)
            prompt_id = find(json.loads(text), "prompt_id")
            if not prompt_id:
                sys.exit(f"FAIL: no prompt_id in {text[:1500]}")
            result, text = await call(session, "fetch_outputs", prompt_id=prompt_id,
                                      out_dir="/tmp/mcp-test", inline_images=True)
            images = [c for c in result.content if c.type == "image"]
            if not images:
                sys.exit(f"FAIL: no picture came back: {text[:1500]}")
            print(f"PASS picture received: {len(base64.b64decode(images[0].data)) // 1024} KB")


asyncio.run(main())
