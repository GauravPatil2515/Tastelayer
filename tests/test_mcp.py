import asyncio
import os
import sys

import pytest

pytest.importorskip("mcp")
from tastelayer.mcp_server import server  # noqa: E402
from conftest import ROOT  # noqa: E402


def test_tools_are_listed_and_callable():
    names = {t.name for t in asyncio.run(server.list_tools())}
    assert len(names) == 13 and {"analyze_project", "record_feedback", "retrieve_references"} <= names
    assert "#" in str(asyncio.run(server.call_tool("generate_palette", {"name": "x", "count": 1})))
    with pytest.raises(Exception, match="mode"):
        asyncio.run(server.call_tool("generate_palette", {"name": "x", "mode": "sepia"}))


def test_browser_tools_work_over_stdio(records, tmp_path):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    async def run():
        params = StdioServerParameters(command=sys.executable, args=["-m", "tastelayer.mcp_server"],
                                       cwd=str(tmp_path), env=dict(os.environ))
        async with stdio_client(params) as (read, write), ClientSession(read, write) as client:
            await client.initialize()
            project = str(tmp_path)

            async def call(name, **args):
                result = await client.call_tool(name, args)
                assert not result.isError, result.content
            await call("generate_directions", project=project,
                       brief_path=str(ROOT / "examples/briefs/pipemint.json"))
            page = str(tmp_path / ".tastelayer/run/previews/direction-01.html")
            await call("select_direction", project=project, direction_id="direction-01")
            await call("audit_website", target=page)
            await call("check_consistency", project=project, target=page)

    asyncio.run(run())
