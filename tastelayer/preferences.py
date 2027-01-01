"""Bradley-Terry baseline for pairwise votes. A tie counts as half a win to each
side; an L2 prior (pseudo-ties against a 1.0 anchor) regularises sparse items."""
import math
from typing import Literal

from pydantic import BaseModel, ConfigDict

Choice = Literal["a", "b", "tie", "unsure"]


class Vote(BaseModel):
    model_config = ConfigDict(extra="forbid")
    brief: str
    a: str
    b: str
    overall: Choice
    annotator: str
    aspects: dict[str, Choice] = {}  # brand, typography, colour, layout, trust, readability
    comment: str = ""


def bradley_terry(votes: list[Vote], prior: float = 1.0, iterations: int = 500) -> dict[str, float]:
    """Log-strength per item (MM algorithm). `unsure` votes are excluded."""
    items = sorted({x for v in votes for x in (v.a, v.b)})
    wins = {i: prior / 2 for i in items}
    games: dict[tuple[str, str], int] = {}
    for v in votes:
        if v.overall == "unsure" or v.a == v.b:
            continue
        wins[v.a] += {"a": 1.0, "tie": 0.5, "b": 0.0}[v.overall]
        wins[v.b] += {"b": 1.0, "tie": 0.5, "a": 0.0}[v.overall]
        key = tuple(sorted((v.a, v.b)))
        games[key] = games.get(key, 0) + 1
    p = {i: 1.0 for i in items}
    for _ in range(iterations):
        new = {}
        for i in items:
            denom = prior / (p[i] + 1.0)
            denom += sum(n / (p[i] + p[a if b == i else b]) for (a, b), n in games.items() if i in (a, b))
            new[i] = wins[i] / denom if denom else p[i]
        p = new
    return {i: math.log(v) for i, v in p.items()}


def win_rate_ci(wins: float, n: int, z: float = 1.96) -> tuple[float, float, float]:
    """Wilson interval. Assumes independent votes; cluster by annotator and brief
    before making claims."""
    if n == 0:
        return (float("nan"), 0.0, 1.0)
    p = wins / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, max(0.0, mid - half), min(1.0, mid + half)
