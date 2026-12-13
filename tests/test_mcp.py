"""End-to-end MCP test: start the server as a subprocess over stdio and call every tool."""

import asyncio
import json
import os
import sys

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def _session_calls():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "brandworld.mcp_server"],
        env={**os.environ, "BRANDWORLD_MODEL": "stub"},
    )
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        await session.initialize()
        tools = {t.name for t in (await session.list_tools()).tools}
        results = {}
        results["search"] = await session.call_tool(
            "search_knowledge", {"query": "letterbox refills", "k": 3}
        )
        results["file"] = await session.call_tool(
            "get_knowledge_file", {"path": "knowledge/brand/world.yaml"}
        )
        results["skills"] = await session.call_tool("list_skills", {})
        results["skill"] = await session.call_tool("get_skill", {"name": "brand-check"})
        results["check_bad"] = await session.call_tool(
            "brand_check", {"text": "A revolutionary clean"}
        )
        results["check_ok"] = await session.call_tool("brand_check", {"text": "Keep the bottle."})
        results["missing"] = await session.call_tool("get_skill", {"name": "nope"})
        return tools, results


def _payload(result):
    if result.structuredContent is not None:
        data = result.structuredContent
        return data.get("result", data) if isinstance(data, dict) else data
    return json.loads(result.content[0].text)


def test_mcp_server_end_to_end():
    tools, r = asyncio.run(_session_calls())
    assert tools == {
        "search_knowledge",
        "get_knowledge_file",
        "list_skills",
        "get_skill",
        "brand_check",
    }
    hits = _payload(r["search"])
    assert hits and all(h["source"].startswith("knowledge/") for h in hits)
    assert "Fernlow" in r["file"].content[0].text
    assert len(_payload(r["skills"])) == 5
    assert "Brand check" in r["skill"].content[0].text
    assert _payload(r["check_bad"])["passed"] is False
    assert _payload(r["check_ok"])["passed"] is True
    assert r["missing"].isError
