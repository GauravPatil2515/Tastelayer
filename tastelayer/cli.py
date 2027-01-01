import json
from pathlib import Path
from typing import Optional

import typer

from . import service
from .memory import Memory

app = typer.Typer(help="TasteLayer design intelligence", no_args_is_help=True, pretty_exceptions_enable=False)
fonts_app = typer.Typer(no_args_is_help=True)
bench = typer.Typer(no_args_is_help=True)
app.add_typer(fonts_app, name="fonts")
app.add_typer(bench, name="benchmark")
Project = typer.Option(".", "--project", "-p")


def show(x):
    typer.echo(json.dumps(x, indent=2, ensure_ascii=False))


@app.command()
def init(project: str = Project):
    Memory(Path(project)).write("config", {"schema_version": "1.0"})
    show({"initialised": str(Path(project) / ".tastelayer")})


@app.command()
def analyze(project: str = Project, brief: Optional[Path] = None):
    result = {"project": service.analyze_project(project)}
    if brief:
        from .pipeline import load_brief
        result["context"] = service.brand_identity(load_brief(brief).model_dump())
    show(result)


@fonts_app.command("index")
def fonts_index(repo: Path = Path("data/fonts")):
    from . import fonts
    records, skipped = fonts.ingest(repo)
    fonts.save_index(records, repo / "index.json")
    show({"indexed": len(records), "skipped": skipped, "revision": records[0].revision})


@fonts_app.command("recommend")
def fonts_recommend(brief: Path, role: str = "body", limit: int = 5):
    from .pipeline import load_brief
    show(service.recommend_fonts(load_brief(brief).model_dump(), role, limit))


@fonts_app.command("specimen")
def fonts_specimen(brief: Path, out: Path = Path("runs/specimens"),
                   family: list[str] = typer.Option([], help="default: top ranked per role")):
    """Render specimen pages and screenshots; exit 1 on fallback or other critical defects."""
    result = service.render_specimens(str(brief), str(out), family)
    show(result)
    if any(i["severity"] == "critical" for i in result["issues"]):
        raise typer.Exit(1)


@app.command()
def palette(name: str, brand: Optional[str] = None, count: int = 3, mode: str = "light"):
    show(service.generate_palette(name, brand, count, mode))


@app.command()
def directions(brief: Path, project: str = Project, peer: list[str] = typer.Option([]), check: bool = True):
    show(service.generate_directions(project, str(brief), peer, check))


@app.command()
def select(direction_id: str, project: str = Project):
    show(service.select_direction(project, direction_id))


@app.command("export")
def export_(project: str = Project, out: Optional[str] = None, force: bool = False):
    show(service.export_design_system(project, out, force))


@app.command()
def audit(target: str, project: Optional[str] = typer.Option(None, "--project", "-p"),
          shots: Optional[str] = None):
    """Audit a URL or HTML file; with --project also check approved fonts."""
    issues = service.check_consistency(project, target) if project else service.audit_website(target, shots=shots)
    show(service.suggest_fixes(issues))
    if any(i["severity"] == "critical" for i in issues):
        raise typer.Exit(1)


@app.command()
def compare(project: str = Project):
    show(service.compare_directions(project))


@app.command()
def feedback(direction_id: str, verdict: str, comment: str = "", project: str = Project):
    show(service.record_feedback(project, direction_id, verdict, comment))


@bench.command("plan")
def bench_plan(config: Path = Path("benchmark/config.json"), briefs: Path = Path("benchmark/briefs/dev.jsonl"),
               out: Path = Path("runs/benchmark")):
    """Dry run: write prompts and manifests and estimate cost. Calls no model."""
    from . import benchmark
    show(benchmark.plan(config, briefs, out))


@bench.command("report")
def bench_report(votes: Path, key: Path):
    from . import benchmark
    from .study import decode
    show(benchmark.report(decode(votes, key)))


if __name__ == "__main__":
    app()
