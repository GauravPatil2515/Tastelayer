import asyncio

import pytest

pytest.importorskip("mcp")
from tastelayer.mcp_server import server  # noqa: E402


def test_tools_are_listed_and_callable():
    names = {t.name for t in asyncio.run(server.list_tools())}
    assert len(names) == 13 and {"analyze_project", "record_feedback", "retrieve_references"} <= names
    assert "#" in str(asyncio.run(server.call_tool("generate_palette", {"name": "x", "count": 1})))
    with pytest.raises(Exception, match="mode"):
        asyncio.run(server.call_tool("generate_palette", {"name": "x", "mode": "sepia"}))
