"""Benchmark scaffolding. `plan` never calls a model: it writes one prompt and
manifest per (system, brief, seed) so generation is an explicit separate step."""
import hashlib
import json
import platform
from pathlib import Path

from . import __version__
from .preferences import Vote, bradley_terry, win_rate_ci
from .schema import Brief


def load_briefs(path: Path) -> list[Brief]:
    briefs = [Brief.model_validate_json(l) for l in path.read_text().splitlines() if l.strip()]
    if len({b.id for b in briefs}) != len(briefs):
        raise ValueError("duplicate brief ids")
    return briefs


def task_prompt(brief: Brief, framework: str) -> str:
    data = brief.model_dump(exclude={"id", "content_is_sample"})
    return (f"Build the website described below using {framework}. Use the supplied content verbatim; "
            "do not invent testimonials, metrics or logos.\n\n" + json.dumps(data, indent=2, ensure_ascii=False))


def plan(config: Path, briefs_path: Path, out: Path) -> dict:
    cfg = json.loads(config.read_text())
    briefs = load_briefs(briefs_path)
    ready, unavailable, jobs = {}, {}, 0
    for sid, system in cfg["systems"].items():
        extra = system.get("system_prompt_file")
        if system.get("status") == "not_implemented":
            unavailable[sid] = "not implemented"
        elif extra and not (config.parent / extra).exists():
            unavailable[sid] = f"missing {extra}"
        else:
            ready[sid] = (config.parent / extra).read_text() if extra else ""
    in_tokens = 0
    for sid, system_prompt in ready.items():
        for brief in briefs:
            prompt = task_prompt(brief, cfg["framework"])
            for seed in cfg["seeds"]:
                d = out / sid / brief.id / f"seed-{seed}"
                d.mkdir(parents=True, exist_ok=True)
                (d / "prompt.txt").write_text(prompt)
                (d / "system.txt").write_text(system_prompt)
                manifest = {
                    "system": sid, "brief": brief.id, "industry": brief.industry, "seed": seed,
                    "model": cfg["model"], "framework": cfg["framework"], "tastelayer": __version__,
                    "python": platform.python_version(),
                    "prompt_sha256": hashlib.sha256((system_prompt + prompt).encode()).hexdigest(),
                    "max_output_tokens": cfg["max_output_tokens"], "status": "planned",
                    "tokens": None, "cost": None, "latency_s": None, "screenshots": [], "outputs": []}
                (d / "manifest.json").write_text(json.dumps(manifest, indent=2))
                in_tokens += (len(prompt) + len(system_prompt)) // 4
                jobs += 1
    out_tokens = jobs * cfg["max_output_tokens"]
    price = cfg.get("price_per_mtok") or {}
    cost = (in_tokens * price["input"] + out_tokens * price["output"]) / 1e6 \
        if price.get("input") is not None and price.get("output") is not None else None
    return {"dry_run": True, "jobs": jobs, "ready": sorted(ready), "unavailable": unavailable,
            "estimated_input_tokens": in_tokens, "max_output_tokens": out_tokens,
            "estimated_cost_upper": cost,
            "cost_note": "chars/4 token estimate" if cost is not None else "set price_per_mtok in the config"}


def report(votes: list[Vote]) -> dict:
    """Bradley-Terry strengths and per-pair win rates. Industry breakdown is keyed
    on brief id; join against the brief file."""
    pairs: dict[tuple[str, str], list[float]] = {}
    per_brief: dict[str, int] = {}
    for v in votes:
        if v.overall == "unsure" or v.a == v.b:
            continue
        x, y = sorted((v.a, v.b))
        winner = {"a": v.a, "b": v.b}.get(v.overall)
        s = pairs.setdefault((x, y), [0.0, 0])
        s[0] += 0.5 if winner is None else float(winner == x)
        s[1] += 1
        per_brief[v.brief] = per_brief.get(v.brief, 0) + 1
    rows = []
    for (x, y), (w, n) in sorted(pairs.items()):
        p, lo, hi = win_rate_ci(w, n)
        rows.append({"system": x, "versus": y, "n": n, "win_rate": round(p, 3), "ci95": [round(lo, 3), round(hi, 3)]})
    return {"strengths": bradley_terry(votes), "pairs": rows, "votes_per_brief": per_brief,
            "caveat": "intervals treat votes as independent"}
