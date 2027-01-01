"""Brief -> context -> directions -> previews -> audit."""
import json
import time
from pathlib import Path

from . import context, directions, fonts, render
from .audit import audit
from .schema import Brief

DEFAULT_INDEX = Path("data/fonts/index.json")


def load_brief(path: Path) -> Brief:
    text = Path(path).read_text()
    if Path(path).suffix == ".json":
        return Brief.model_validate_json(text)
    return context.parse_brief_text(text)


def run(brief_path: Path, out: Path, index: Path = DEFAULT_INDEX, reuse: dict | None = None,
        check: bool = True) -> dict:
    t0 = time.perf_counter()
    records = fonts.load_index(index)
    by_name = {r.family: r for r in records}
    ctx = context.analyze(load_brief(brief_path))
    dirs = directions.generate(ctx, records, reuse)
    out.mkdir(parents=True, exist_ok=True)
    (out / "context.json").write_text(ctx.model_dump_json(indent=2))
    (out / "directions.json").write_text(json.dumps([d.model_dump() for d in dirs], indent=2, ensure_ascii=False))
    t1 = time.perf_counter()
    previews = [render.write_preview(ctx.brief, d, by_name, out / "previews") for d in dirs]
    report = {"brief": ctx.brief.id, "font_index_revision": records[0].revision, "fonts_indexed": len(records),
              "directions": [{"id": d.id, "heading": d.typography.heading, "body": d.typography.body,
                              "primary": d.palette.roles["primary"]} for d in dirs],
              "generate_seconds": round(t1 - t0, 2)}
    if check:
        issues = []
        for d, p in zip(dirs, previews):
            approved = [d.typography.heading, d.typography.body, d.typography.data]
            issues += audit([p], approved, out / "screenshots")
        (out / "audit.json").write_text(json.dumps([i.model_dump() for i in issues], indent=2))
        report["audit_seconds"] = round(time.perf_counter() - t1, 2)
        report["issues"] = {s: sum(i.severity == s for i in issues) for s in ("critical", "warning", "manual")}
    (out / "report.json").write_text(json.dumps(report, indent=2))
    return report
