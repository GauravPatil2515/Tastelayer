"""Versioned schema shared by all modules (see docs/architecture.md)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import SCHEMA_VERSION
from .color import hex_to_rgb, rgb_to_hex

WebsiteType = Literal["marketing", "ecommerce", "dashboard", "portfolio", "editorial", "redesign"]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Section(Strict):
    title: str
    body: str = ""
    items: list[str] = Field(default_factory=list)


class Table(Strict):
    caption: str
    columns: list[str]
    rows: list[list[str]]


class Content(Strict):
    headline: str
    subheadline: str = ""
    cta: str
    sections: list[Section] = Field(default_factory=list)
    table: Table | None = None


class Brief(Strict):
    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    business_name: str
    industry: str
    description: str
    audience: list[str]
    positioning: str
    conversion_goal: str
    website_type: WebsiteType
    content: Content
    pages: list[str] = Field(default_factory=lambda: ["home"])
    languages: list[str] = Field(default_factory=lambda: ["en"])
    accessibility_needs: list[str] = Field(default_factory=list)
    brand_colors: list[str] = Field(default_factory=list)
    brand_fonts: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)
    avoid: list[str] = Field(default_factory=list)
    assets: list[str] = Field(default_factory=list)
    content_is_sample: bool = True

    @field_validator("brand_colors")
    @classmethod
    def _hex_colors(cls, values: list[str]) -> list[str]:
        try:
            return [rgb_to_hex(hex_to_rgb(v)) for v in values]
        except ValueError:
            raise ValueError(f"brand colours must be #RGB or #RRGGBB, got {values}") from None


class Inferred(Strict):
    value: float
    confidence: float
    evidence: list[str]
    source: Literal["explicit", "inferred", "default"]


class Context(Strict):
    schema_version: str = SCHEMA_VERSION
    brief: Brief
    personality: dict[str, Inferred]
    density: Literal["low", "medium", "high"]
    scripts: list[str]
    method: str = "heuristic-lexicon-v1"


class FontRecord(Strict):
    family: str
    slug: str
    license: str
    license_file: str
    source: str
    revision: str
    category: str
    stroke: str | None = None
    file: str
    sha256: str
    italic_file: str | None = None
    file_size: int
    weights: list[int]
    axes: dict[str, list[float]]
    scripts: list[str]
    glyph_count: int
    codepoints: list[int] = Field(repr=False)
    x_height: float
    cap_height: float
    ascender: float
    descender: float
    avg_width: float
    numeral_features: list[str]
    tabular_default: bool


class TypeSystem(Strict):
    heading: str
    body: str
    data: str
    score: float
    measurements: dict[str, float]
    reasons: list[str]


class Palette(Strict):
    name: str
    mode: Literal["light", "dark"]
    roles: dict[str, str]


class Direction(Strict):
    id: str
    name: str
    rationale: str
    brand_interpretation: str
    typography: TypeSystem
    type_scale: dict[str, str]
    line_height: dict[str, float]
    tracking: dict[str, str]
    palette: Palette
    alternate_palette: Palette
    layout: str
    grid: str
    hierarchy: str
    spacing: list[int]
    radius: int
    border: str
    image_treatment: str
    illustration: str
    motion: str
    responsive: str
    accessibility: list[str]
    trade_offs: list[str]


class Issue(Strict):
    check: str
    page: str
    viewport: int
    selector: str
    region: list[float] | None = None
    measured: str
    expected: str
    severity: Literal["critical", "warning", "manual"]
    correction: str
    confidence: float
