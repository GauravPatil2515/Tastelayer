"""Three directions built from distinct layout archetypes, then deduplicated."""
from . import color
from .ranking import pair
from .schema import Context, Direction, FontRecord

# Archetypes describe composition, not industries.
ARCHETYPES = [
    dict(key="structured", name="Structured Grid", mode="light", chroma=0.11, tint=0.006,
         heading={"SANS_SERIF"}, body={"SANS_SERIF"}, emphasis={"restrained": 1.8, "technical": 1.3},
         layout="modular", grid="12-column, 24px gutter, equal modules", ratio=1.2, hero=36,
         spacing=[4, 8, 12, 16, 24, 40, 64], radius=6, border="1px hairline around modules",
         hierarchy="compact headline, scannable equal-weight modules",
         image="cropped to module bounds; no decorative imagery", illustration="labelled diagrams only",
         motion="120ms state transitions; none on scroll", tracking="-0.01em",
         trade="Most conservative and easiest to extend; least distinctive."),
    dict(key="editorial", name="Editorial Column", mode="light", chroma=0.09, tint=0.014,
         heading={"SERIF", "DISPLAY"}, body={"SERIF", "SANS_SERIF"},
         emphasis={"editorial": 2.0, "premium": 1.4},
         layout="editorial", grid="asymmetric 4/8 split with a side rail", ratio=1.333, hero=40,
         spacing=[8, 16, 24, 32, 48, 72, 112], radius=0, border="horizontal rules between sections",
         hierarchy="large serif headline, running heads in the side rail",
         image="full-column figures with captions", illustration="engraved or line figures",
         motion="no motion beyond link and focus states", tracking="-0.015em",
         trade="Strong reading rhythm; uses more vertical space, weak for dense data."),
    dict(key="expressive", name="Bold Field", mode="dark", chroma=0.15, tint=0.02,
         heading={"SANS_SERIF", "DISPLAY", "SERIF"}, body={"SANS_SERIF"},
         emphasis={"expressive": 2.2, "approachable": 1.3},
         layout="statement", grid="single fluid field with offset stacked bands", ratio=1.414, hero=42,
         spacing=[6, 12, 20, 32, 52, 84, 136], radius=20, border="no borders; tonal bands",
         hierarchy="oversized headline dominates; sections numbered",
         image="large bleed imagery", illustration="bold geometric shapes",
         motion="240ms ease-out on interaction; respects reduced motion", tracking="-0.025em",
         trade="Most memorable; highest risk of overpowering restrained brands."),
]


def scale(ratio: float, hero: int) -> dict[str, str]:
    steps = {f"h{i}": round(16 * ratio ** (4 - i), 2) for i in (2, 3)}
    return {"small": "0.875rem", "body": "1rem",
            **{k: f"{v / 16:.3f}rem" for k, v in steps.items()},
            "h1": f"clamp({hero / 16:.3f}rem, {hero / 16 * .6:.3f}rem + 4vw, {hero * 1.7 / 16:.3f}rem)"}


def distance(a: Direction, b: Direction) -> int:
    """Number of visual dimensions on which two directions differ (0-8)."""
    checks = [a.typography.heading != b.typography.heading, a.typography.body != b.typography.body,
              a.layout != b.layout, a.radius != b.radius, a.spacing != b.spacing,
              a.border != b.border, a.palette.mode != b.palette.mode,
              color.delta_e(a.palette.roles["primary"], b.palette.roles["primary"]) > 0.08]
    return sum(checks)


def dedupe(directions: list[Direction], minimum: int = 4) -> list[Direction]:
    kept: list[Direction] = []
    for d in directions:
        if all(distance(d, k) >= minimum for k in kept):
            kept.append(d)
    return kept


def generate(ctx: Context, records: list[FontRecord], reuse: dict[str, int] | None = None) -> list[Direction]:
    brief, used, out = ctx.brief, set(), []
    brand = brief.brand_colors[0] if brief.brand_colors else None
    for i, a in enumerate(ARCHETYPES):
        systems = pair(records, ctx, a["heading"], a["body"], a["emphasis"],
                       exclude=used, reuse=reuse, hero_px=a["hero"])
        if not systems:
            raise ValueError(f"no type system fits the headline for {a['key']}")
        ts = systems[0]
        used.add(ts.heading)
        hue = color.seed_hue(brief.business_name, i)
        other = "dark" if a["mode"] == "light" else "light"
        mk = lambda mode: color.generate(f"{a['key']}-{mode}", hue, mode, a["chroma"], a["tint"], brand)
        top = sorted(ctx.personality.items(), key=lambda kv: -kv[1].value)[:3]
        out.append(Direction(
            id=f"direction-{i + 1:02d}", name=a["name"],
            rationale=f"{a['name']} composition with {ts.heading} over {ts.body}.",
            brand_interpretation="Strongest signals in the brief: " + ", ".join(
                f"{k} {v.value:.2f} ({v.source})" for k, v in top),
            typography=ts, type_scale=scale(a["ratio"], a["hero"]),
            line_height={"heading": 1.1, "body": 1.6, "data": 1.4},
            tracking={"heading": a["tracking"], "body": "0"},
            palette=mk(a["mode"]), alternate_palette=mk(other), layout=a["layout"], grid=a["grid"],
            hierarchy=a["hierarchy"], spacing=a["spacing"], radius=a["radius"], border=a["border"],
            image_treatment=a["image"], illustration=a["illustration"], motion=a["motion"],
            responsive="single column below 760px; tables scroll inside their own region",
            accessibility=["text pairs meet 4.5:1, focus and control borders 3:1",
                           "visible focus ring", "prefers-reduced-motion respected",
                           *brief.accessibility_needs],
            trade_offs=[a["trade"]]))
    return dedupe(out)
