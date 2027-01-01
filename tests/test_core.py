import json
import random
from pathlib import Path

import pytest

from tastelayer import benchmark, color, context, directions, export, fonts, preferences, ranking, study
from tastelayer.memory import Memory
from tastelayer.schema import Brief
from conftest import ROOT


def test_metadata_parsing():
    text = '''name: "X"
license: "OFL"
category: "SERIF"
fonts {
  name: "X"
  style: "normal"
  weight: 400
  filename: "X.ttf"
}
'''
    meta = fonts.parse_metadata(text)
    assert (meta["license"], meta["category"], meta["fonts"][0]["filename"]) == ("OFL", "SERIF", "X.ttf")


def test_metrics_and_glyph_coverage(tiny_font):
    m = fonts.measure(tiny_font)
    assert (m["x_height"], m["cap_height"], m["ascender"], m["descender"]) == (0.5, 0.7, 0.9, -0.25)
    assert m["scripts"] == [] and set(m["codepoints"]) == {32, 72, 120}
    assert fonts.shape_width(tiny_font, "xx", 10, 400) == pytest.approx(12.0)


def test_unverified_license_is_rejected(tmp_path, monkeypatch):
    d = tmp_path / "ofl/x"
    d.mkdir(parents=True)
    (d / "METADATA.pb").write_text('name: "X"\nlicense: "OFL"\n')  # no licence file
    monkeypatch.setattr(fonts.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": "rev\n"}))
    records, skipped = fonts.ingest(tmp_path, ["x"])
    assert not records and "licence unverified" in skipped[0]


def test_colour_conversion_and_contrast():
    for h in ("#000000", "#FFFFFF", "#3366CC", "#C0FFEE"):
        assert color.oklch_to_hex(*color.rgb_to_oklch(color.hex_to_rgb(h))) == h
    assert color.contrast("#000000", "#FFFFFF") == pytest.approx(21.0)
    assert color.contrast("#777777", "#FFFFFF") == pytest.approx(4.48, abs=0.01)


def test_gamut_mapping_keeps_hue():
    mapped = color.oklch_to_hex(0.7, 0.4, 150)
    L, C, H = color.rgb_to_oklch(color.hex_to_rgb(mapped))
    assert C < 0.4 and H == pytest.approx(150, abs=1.5) and L == pytest.approx(0.7, abs=0.01)


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_palettes_pass_for_every_hue_and_extreme_brand(mode):
    for hue in range(0, 360, 10):
        assert not color.validate(color.generate("p", hue, mode))
    for brand in ("#FFFF00", "#000000", "#FFFFFF", "#FF0000", "#808080"):
        p = color.generate("p", 0, mode, brand=brand)
        assert not color.validate(p)
        assert p.roles.get("brand_original", p.roles["primary"]) == brand


def test_context_uses_words_not_industry(brief):
    a = context.analyze(brief)
    b = context.analyze(brief.model_copy(update={"industry": "Anything else"}))
    assert a.personality == b.personality
    assert a.personality["expressive"].value == 0.1  # "playful" was listed under avoid
    assert a.personality["restrained"].evidence


def test_text_brief():
    b = context.parse_brief_text(
        "id: t\nbusiness name: T\nindustry: X\ndescription: d\naudience: a, b\npositioning: p\n"
        "conversion goal: g\nwebsite type: marketing\nheadline: H\ncta: Go")
    assert b.audience == ["a", "b"] and b.content.headline == "H"


def test_ranking_respects_hard_requirements(records, brief):
    ctx = context.analyze(brief.model_copy(update={"languages": ["hi"]}))
    ranked = ranking.rank(records, ctx, "body")
    assert ranked and all("devanagari" in f.scripts for _, f, _ in ranked)
    assert ranked == ranking.rank(records, ctx, "body")


def test_script_specific_family_needs_that_script(records, brief):
    names = lambda b: {f.family for _, f, _ in ranking.rank(records, context.analyze(b), "body")}
    assert "Noto Sans Devanagari" not in names(brief)
    assert "Noto Sans Devanagari" in names(brief.model_copy(update={"languages": ["hi"]}))


def test_directions_and_deduplication(records, brief):
    ds = directions.generate(context.analyze(brief), records)
    assert len(ds) == 3 and len({d.typography.heading for d in ds}) == 3
    assert all(directions.distance(a, b) >= 4 for i, a in enumerate(ds) for b in ds[i + 1:])
    assert len(directions.dedupe([ds[0], ds[0], ds[1]])) == 2


def test_reuse_penalty_changes_choice(records, brief):
    ctx = context.analyze(brief)
    first = ranking.rank(records, ctx, "body")[0][1].family
    assert ranking.rank(records, ctx, "body", reuse={first: 3})[0][1].family != first


def test_export_tokens_and_no_silent_overwrite(records, brief, tmp_path):
    by_name = {f.family: f for f in records}
    a, b, _ = directions.generate(context.analyze(brief), records)
    export.export("P", a, by_name, tmp_path)
    tokens = json.loads((tmp_path / "design-tokens.json").read_text())
    for role in tokens["semantic"]["light"]["color"].values():
        assert role["$value"].strip("{}").split(".")[-1] in tokens["primitive"]["color"]
    assert export.export("P", a, by_name, tmp_path) == ""
    with pytest.raises(FileExistsError):
        export.export("P", b, by_name, tmp_path)
    assert "+++ b/DESIGN.md" in export.export("P", b, by_name, tmp_path, force=True)


def test_preference_persistence(tmp_path):
    Memory(tmp_path).append("feedback", {"verdict": "like"})
    Memory(tmp_path).append("feedback", {"verdict": "dislike"})
    assert [x["verdict"] for x in Memory(tmp_path).read("feedback")] == ["like", "dislike"]


def test_bradley_terry_and_blind_study(tmp_path):
    vote = lambda o: preferences.Vote(brief="x", a="s1", b="s2", overall=o, annotator="n")
    s = preferences.bradley_terry([vote("a")] * 8 + [vote("b")] * 2 + [vote("tie")])
    assert s["s1"] > s["s2"]
    tied = preferences.bradley_terry([vote("tie")] * 5)
    assert tied["s1"] == pytest.approx(tied["s2"])
    img = tmp_path / "secret-system.png"
    img.write_bytes(b"x")
    page = study.build([{"brief": "x", "description": "</script>d", "a": {"system": "SYS-A", "image": img},
                         "b": {"system": "SYS-B", "image": img}}], tmp_path / "study", seed=1)
    html = page.read_text()
    assert "SYS-" not in html and "secret-system" not in html and "</script>d" not in html


def test_benchmark_dry_run(tmp_path):
    r = benchmark.plan(ROOT / "benchmark/config.json", ROOT / "benchmark/briefs/dev.jsonl", tmp_path)
    assert r["dry_run"] and r["jobs"] == 20 * 3 * len(r["ready"]) and r["estimated_cost_upper"] is None
    assert r["ready"][:2] == ["B0", "B1"] and "T1" in r["unavailable"]


def test_index_paths_are_absolute(tmp_path, tiny_font, monkeypatch):
    d = tmp_path / "ofl/tiny"
    d.mkdir(parents=True)
    (d / "Tiny.ttf").write_bytes(tiny_font)
    (d / "OFL.txt").write_text("licence")
    (d / "METADATA.pb").write_text('name: "Tiny"\nlicense: "OFL"\nfonts {\n  style: "normal"\n'
                                   '  weight: 400\n  filename: "Tiny.ttf"\n}\n')
    monkeypatch.setattr(fonts.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": "rev\n"}))
    monkeypatch.chdir(tmp_path)
    [record], _ = fonts.ingest(Path("."), ["tiny"])
    assert Path(record.file).is_absolute() and Path(record.license_file).is_absolute()


@pytest.mark.parametrize("brand", ["#0A7F5A", "#FFF", "#000", "#777777", "#FF0000", "#00FF00", "#0000FF"])
@pytest.mark.parametrize("mode", ["light", "dark"])
def test_any_valid_brand_colour_makes_a_palette(brand, mode):
    assert color.validate(color.generate("p", 0, mode, brand=brand)) == []


def test_random_brand_colours_make_palettes():
    rng = random.Random(0)
    for _ in range(500):
        brand = f"#{rng.randrange(1 << 24):06X}"
        for mode in ("light", "dark"):
            color.generate("p", 0, mode, brand=brand)


def test_brief_brand_colours_are_normalised_or_rejected(brief):
    data = brief.model_dump()
    assert Brief.model_validate({**data, "brand_colors": ["#fff"]}).brand_colors == ["#FFFFFF"]
    with pytest.raises(ValueError, match="#RRGGBB"):
        Brief.model_validate({**data, "brand_colors": ["navy"]})
