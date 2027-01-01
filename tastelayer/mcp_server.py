"""MCP stdio server. Tool errors are returned to the client by the SDK."""
import asyncio
import functools

from mcp.server.fastmcp import FastMCP

from . import service

server = FastMCP("tastelayer")


def analyze_project(project: str) -> dict:
    """Read existing fonts, colours and design files from a local project."""
    return service.analyze_project(project)


def extract_brand_identity(brief: dict) -> dict:
    """Personality, density and scripts inferred from a brief, with evidence."""
    return service.brand_identity(brief)


def recommend_fonts(brief: dict, role: str = "body", limit: int = 5) -> list[dict]:
    """Ranked licensed fonts for role heading, body or data."""
    return service.recommend_fonts(brief, role, limit)


def generate_palette(name: str, brand_color: str | None = None, count: int = 3, mode: str = "light") -> list[dict]:
    """Contrast-validated palettes."""
    return service.generate_palette(name, brand_color, count, mode)


def retrieve_references(query: str) -> dict:
    """Licensed visual reference retrieval (not yet available)."""
    return {"available": False, "reason": "no licensed reference dataset has been collected", "results": []}


def generate_directions(project: str, brief_path: str, peers: list[str] | None = None) -> dict:
    """Three audited design directions with HTML previews."""
    return service.generate_directions(project, brief_path, peers)


def compare_directions(project: str) -> list[dict]:
    """Structural differences and trade-offs."""
    return service.compare_directions(project)


def select_direction(project: str, direction_id: str) -> dict:
    """Approve a direction as the project's identity. Ask the user first."""
    return service.select_direction(project, direction_id)


def export_design_system(project: str, out: str | None = None, force: bool = False) -> dict:
    """Write DESIGN.md, tokens and CSS. force=True replaces an approved export."""
    return service.export_design_system(project, out, force)


def audit_website(target: str) -> list[dict]:
    """Deterministic browser checks of a URL or HTML file at six widths."""
    return service.audit_website(target)


def check_consistency(project: str, target: str) -> list[dict]:
    """Audit a page against the approved fonts."""
    return service.check_consistency(project, target)


def suggest_fixes(issues: list[dict]) -> list[dict]:
    """Group audit issues by selector, most severe first."""
    return service.suggest_fixes(issues)


def record_feedback(project: str, direction_id: str, verdict: str, comment: str = "") -> dict:
    """Store like, dislike or neutral for a direction, locally."""
    return service.record_feedback(project, direction_id, verdict, comment)


TOOLS = [analyze_project, extract_brand_identity, recommend_fonts, generate_palette, retrieve_references,
         generate_directions, compare_directions, select_direction, export_design_system, audit_website,
         check_consistency, suggest_fixes, record_feedback]
BROWSER_TOOLS = {generate_directions, audit_website, check_consistency}


def _in_thread(tool):
    """Playwright's sync API refuses to run on the server's event loop."""
    @functools.wraps(tool)
    async def run(*args, **kwargs):
        return await asyncio.to_thread(tool, *args, **kwargs)
    return run


for tool in TOOLS:
    server.add_tool(_in_thread(tool) if tool in BROWSER_TOOLS else tool)


def main() -> None:
    server.run()


if __name__ == "__main__":
    main()
