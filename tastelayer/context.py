"""Deterministic context analyzer. Personality comes from the words in the brief,
never from the industry field. Every score carries evidence and confidence."""
import re

from .schema import Brief, Context, Inferred

TRAITS = ("restrained", "technical", "approachable", "editorial", "premium", "expressive")

LEXICON = {
    "restrained": "trust trusted reliable reliability established enterprise compliance calm conservative clear precise rigorous institutional",
    "technical": "technical developer engineering data automation systems infrastructure analytics machine learning api code quantitative",
    "approachable": "friendly approachable welcoming simple students beginners community helpful family warm human everyone",
    "editorial": "editorial writing academic research publication essays journal reading documents long-form magazine scholarly stories",
    "premium": "premium luxury bespoke craft crafted architecture studio refined considered private heritage exclusive",
    "expressive": "bold creative experimental playful expressive artistic festival youth distinctive energetic",
}
SCRIPT_BY_LANG = {"en": "latin", "fr": "latin", "de": "latin", "es": "latin", "hi": "devanagari",
                  "mr": "devanagari", "ru": "cyrillic", "el": "greek"}


def analyze(brief: Brief) -> Context:
    fields = {"positioning": brief.positioning, "description": brief.description,
              "audience": " ".join(brief.audience), "preferences": " ".join(brief.preferences)}
    avoid = " ".join(brief.avoid).lower()
    personality = {}
    for trait in TRAITS:
        words = set(LEXICON[trait].split())
        evidence, explicit, weight = [], False, 0.0
        for name, text in fields.items():
            hits = sorted(words & set(re.findall(r"[a-z-]+", text.lower())))
            if not hits:
                continue
            evidence += [f"{name}: {h}" for h in hits]
            explicit |= name == "preferences"
            weight += len(hits) * (2.0 if name in ("preferences", "positioning") else 1.0)
        value = min(1.0, 0.3 + 0.15 * weight) if evidence else 0.3
        negated = sorted(words & set(re.findall(r"[a-z-]+", avoid)))
        if negated:
            value, explicit = 0.1, True
            evidence += [f"avoid: {w}" for w in negated]
        personality[trait] = Inferred(
            value=round(value, 2),
            confidence=0.9 if explicit else round(min(0.7, 0.2 + 0.1 * len(evidence)), 2),
            evidence=evidence,
            source="explicit" if explicit else "inferred" if evidence else "default",
        )
    if brief.website_type == "dashboard":
        density = "high"
    elif len(brief.content.sections) <= 2:
        density = "low"
    else:
        density = "medium"
    unknown = [l for l in brief.languages if l not in SCRIPT_BY_LANG]
    if unknown:
        raise ValueError(f"unsupported language codes: {unknown}")
    scripts = sorted({SCRIPT_BY_LANG[l] for l in brief.languages})
    return Context(brief=brief, personality=personality, density=density, scripts=scripts)


def content_text(brief: Brief) -> str:
    c = brief.content
    parts = [brief.business_name, c.headline, c.subheadline, c.cta, *brief.pages]
    for s in c.sections:
        parts += [s.title, s.body, *s.items]
    if c.table:
        parts += [c.table.caption, *c.table.columns, *[v for r in c.table.rows for v in r]]
    return " ".join(parts)


def parse_brief_text(text: str) -> Brief:
    """Plain-text briefs: `key: value` lines; lists are comma separated."""
    data: dict = {}
    for line in text.splitlines():
        if ":" in line and not line.startswith("#"):
            k, v = line.split(":", 1)
            data[k.strip().lower().replace(" ", "_")] = v.strip()
    content = {k: data.pop(k) for k in ("headline", "subheadline", "cta") if k in data}
    for k in ("audience", "pages", "languages", "accessibility_needs", "brand_colors",
              "brand_fonts", "preferences", "avoid", "assets"):
        if k in data:
            data[k] = [x.strip() for x in data[k].split(",") if x.strip()]
    data["content"] = content
    return Brief.model_validate(data)
