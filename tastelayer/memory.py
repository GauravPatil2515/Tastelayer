"""Project design memory in <project>/.tastelayer/ (plain JSON, local only)."""
import json
from datetime import datetime, timezone
from pathlib import Path


class Memory:
    def __init__(self, project: Path):
        self.dir = Path(project) / ".tastelayer"

    def read(self, name: str, default=None):
        path = self.dir / f"{name}.json"
        return json.loads(path.read_text()) if path.exists() else default

    def write(self, name: str, data) -> Path:
        self.dir.mkdir(parents=True, exist_ok=True)
        path = self.dir / f"{name}.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        tmp.replace(path)
        return path

    def append(self, name: str, entry: dict) -> None:
        stamped = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **entry}
        self.write(name, self.read(name, []) + [stamped])
