"""Read existing design constraints from a local project. Nothing leaves the machine."""
import re
from collections import Counter
from pathlib import Path

SKIP = {"node_modules", ".git", "dist", "build", ".next", ".venv", "venv", ".tastelayer", "vendor"}


def scan(project: Path, max_files: int = 400) -> dict:
    colors, families = Counter(), Counter()
    sources = []
    root = Path(project)
    if not root.is_dir():
        raise NotADirectoryError(str(root))
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if SKIP & set(rel.parts) or path.is_symlink() or not path.is_file():
            continue
        if not (path.suffix in (".css", ".scss") or path.name == "DESIGN.md"
                or path.name.startswith("tailwind.config") or path.name.endswith("tokens.json")):
            continue
        if path.stat().st_size > 500_000:
            continue
        text = path.read_text(errors="ignore")
        colors.update(c.upper() for c in re.findall(r"#[0-9a-fA-F]{6}\b", text))
        for decl in re.findall(r"(?:font-family|fontFamily|--font[\w-]*)\s*:\s*\[?\s*[\"']?([A-Za-z][\w ]+)", text):
            if decl.strip().lower() not in ("inherit", "var", "system-ui", "sans-serif", "serif", "monospace"):
                families[decl.strip()] += 1
        sources.append(str(rel))
        if len(sources) >= max_files:
            break
    return {"files": sources, "colors": dict(colors.most_common(20)), "fonts": dict(families.most_common(8)),
            "has_design_md": any(s.endswith("DESIGN.md") for s in sources),
            "note": "observed usage, not confirmed brand requirements"}
