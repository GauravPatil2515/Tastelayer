"""Operations shared by the CLI and the MCP server. State lives in
<project>/.tastelayer/."""
import json
from pathlib import Path

from . import color, context, export, fonts, pipeline, ranking, specimen
from .analyze import scan
from .audit import audit
from .memory import Memory
from .schema import Brief, Direction

INDEX = Path(__file__).resolve().parent.parent / "data/fonts/index.json"


def _index(index=None):
    import os
    return fonts.load_index(Path(index or os.environ.get("TASTELAYER_FONT_INDEX", INDEX)))


def analyze_project(project: str) -> dict:
    result = scan(Path(project))
    Memory(Path(project)).write("scan", result)
    return result


def brand_identity(brief: dict) -> dict:
    ctx = context.analyze(Brief.model_validate(brief))
    return ctx.model_dump(exclude={"brief"})


def recommend_fonts(brief: dict, role: str = "body", limit: int = 5) -> list[dict]:
    if role not in ("heading", "body", "data"):
        raise ValueError("role must be heading, body or data")
    ctx = context.analyze(Brief.model_validate(brief))
    return [{"family": f.family, "score": s, "license": f.license, "reasons": r}
            for s, f, r in ranking.rank(_index(), ctx, role)[:limit]]


def render_specimens(brief_path: str, out: str, families: list[str] | None = None) -> dict:
    records = _index()
    brief = pipeline.load_brief(Path(brief_path))
    if families:
        by_name = {f.family: f for f in records}
        unknown = [n for n in families if n not in by_name]
        if unknown:
            raise KeyError(f"families not in the index: {unknown}")
        chosen = [by_name[n] for n in families]
    else:
        chosen = specimen.shortlist(records, brief)
    pages, issues = specimen.render(chosen, brief, Path(out))
    return {"families": [f.family for f in chosen], "pages": [str(p) for p in pages],
            "issues": suggest_fixes([i.model_dump() for i in issues])}


def generate_palette(name: str, brand_color: str | None = None, count: int = 3, mode: str = "light") -> list[dict]:
    if mode not in ("light", "dark") or not 1 <= count <= 12:
        raise ValueError("mode must be light|dark and count 1-12")
    return [color.generate(f"palette-{i + 1}", color.seed_hue(name, i), mode, brand=brand_color).model_dump()
            for i in range(count if not brand_color else 1)]


def generate_directions(project: str, brief_path: str, peers: list[str] | None = None, check: bool = True) -> dict:
    """peers: run directories of unrelated projects; their fonts are penalised."""
    reuse: dict[str, int] = {}
    for peer in peers or []:
        seen = {f for d in json.loads((Path(peer) / "directions.json").read_text())
                for f in (d["typography"]["heading"], d["typography"]["body"])}
        for family in seen:
            reuse[family] = reuse.get(family, 0) + 1
    mem = Memory(Path(project))
    out = mem.dir / "run"
    index = _index()  # fail early with a clear message
    del index
    import os
    report = pipeline.run(Path(brief_path), out, Path(os.environ.get("TASTELAYER_FONT_INDEX", INDEX)), reuse, check)
    mem.write("brief", pipeline.load_brief(Path(brief_path)).model_dump())
    return {**report, "previews": str(out / "previews")}


def _directions(project: str) -> list[Direction]:
    data = Memory(Path(project)).read("run/directions")
    if not data:
        raise FileNotFoundError("no directions yet; run generate_directions first")
    return [Direction.model_validate(d) for d in data]


def _direction(project: str, direction_id: str) -> Direction:
    found = next((d for d in _directions(project) if d.id == direction_id), None)
    if not found:
        raise KeyError(f"unknown direction {direction_id}")
    return found


def compare_directions(project: str) -> list[dict]:
    from .directions import distance
    ds = _directions(project)
    return [{"a": a.id, "b": b.id, "differing_dimensions": distance(a, b),
             "a_trade_offs": a.trade_offs, "b_trade_offs": b.trade_offs}
            for i, a in enumerate(ds) for b in ds[i + 1:]]


def select_direction(project: str, direction_id: str) -> dict:
    d = _direction(project, direction_id)
    mem = Memory(Path(project))
    mem.write("approved", d.model_dump())
    # context.json is written with directions.json, so it names what is being approved
    mem.write("approved_brief", mem.read("run/context")["brief"])
    mem.append("decisions", {"action": "select", "direction": d.id, "name": d.name})
    return {"approved": d.id, "name": d.name}


def _approved(project: str) -> Direction:
    mem = Memory(Path(project))
    data = mem.read("approved")
    if not data:
        raise FileNotFoundError("no approved direction; run select_direction first")
    owner = (mem.read("approved_brief") or {}).get("business_name")
    current = (mem.read("run/context") or {}).get("brief", {}).get("business_name")
    if not owner or owner != current:
        raise ValueError(f"the approval belongs to {owner or 'an unrecorded brief'}, not {current}; "
                         "run select_direction again")
    return Direction.model_validate(data)


def export_design_system(project: str, out: str | None = None, force: bool = False) -> dict:
    d = _approved(project)
    brief = Memory(Path(project)).read("approved_brief")
    target = Path(out) if out else Path(project) / "design-system"
    by_name = {f.family: f for f in _index()}
    diff = export.export(brief["business_name"], d, by_name, target, force)
    from .render import copy_fonts
    copy_fonts(d, by_name, target)
    return {"out": str(target), "files": sorted(export.files(brief["business_name"], d, by_name)), "diff": diff}


def audit_website(target: str, approved_fonts: list[str] | None = None, shots: str | None = None) -> list[dict]:
    return [i.model_dump() for i in audit([target], approved_fonts, Path(shots) if shots else None)]


def check_consistency(project: str, target: str) -> list[dict]:
    d = _approved(project)
    approved = [d.typography.heading, d.typography.body, d.typography.data]
    return audit_website(target, approved)


def suggest_fixes(issues: list[dict]) -> list[dict]:
    grouped: dict[tuple, dict] = {}
    for i in issues:
        g = grouped.setdefault((i["check"], i["selector"]), {
            "check": i["check"], "selector": i["selector"], "severity": i["severity"],
            "correction": i["correction"], "viewports": []})
        g["viewports"].append(i["viewport"])
    order = {"critical": 0, "warning": 1, "manual": 2}
    return sorted(grouped.values(), key=lambda g: order[g["severity"]])


def record_feedback(project: str, direction_id: str, verdict: str, comment: str = "") -> dict:
    if verdict not in ("like", "dislike", "neutral"):
        raise ValueError("verdict must be like, dislike or neutral")
    _direction(project, direction_id)
    Memory(Path(project)).append("feedback", {"direction": direction_id, "verdict": verdict, "comment": comment})
    return {"recorded": True, "used_for_ranking": False}
