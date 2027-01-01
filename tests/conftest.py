from pathlib import Path

import pytest

from tastelayer import fonts
from tastelayer.schema import Brief

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "data/fonts/index.json"


@pytest.fixture
def brief():
    return Brief.model_validate_json((ROOT / "examples/briefs/pipemint.json").read_text())


@pytest.fixture(scope="session")
def tiny_font(tmp_path_factory):
    """A generated font so metric tests need no download."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    def box(w, h):
        pen = TTGlyphPen(None)
        pen.moveTo((0, 0)); pen.lineTo((0, h)); pen.lineTo((w, h)); pen.lineTo((w, 0)); pen.closePath()
        return pen.glyph()

    order = [".notdef", "x", "H", "space"]
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({120: "x", 72: "H", 32: "space"})
    fb.setupGlyf({".notdef": box(500, 700), "x": box(500, 500), "H": box(600, 700), "space": TTGlyphPen(None).glyph()})
    fb.setupHorizontalMetrics({n: (600, 0) for n in order})
    fb.setupHorizontalHeader(ascent=900, descent=-250)
    fb.setupNameTable({"familyName": "Tiny", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    path = tmp_path_factory.mktemp("font") / "Tiny.ttf"
    fb.save(path)
    return path.read_bytes()


@pytest.fixture(scope="session")
def records():
    if not INDEX.exists():
        pytest.skip("font corpus not fetched")
    return fonts.load_index(INDEX)
