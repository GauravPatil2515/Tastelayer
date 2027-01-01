"""Integration: real Chromium. The planted-defect page proves the checks can fail."""
import json

import pytest

from tastelayer import service
from tastelayer.audit import audit
from conftest import ROOT

pytestmark = pytest.mark.browser

BROKEN = """<!doctype html><meta name="viewport" content="width=device-width"><style>
.wide{width:2000px}.faint{color:#bbb;background:#fff}.clip{width:40px;overflow:hidden;white-space:nowrap}
.o{position:absolute;top:200px;left:10px}a:focus{outline:none}</style>
<div class="wide">wide</div><p class="faint">faint text</p><div class="clip">a very long clipped sentence</div>
<p class="o">first overlapping text</p><p class="o">second overlapping text</p><a href="#">link</a>
<p style="font-family:NotInstalledFont">fallback</p>"""


def test_audit_catches_planted_defects(tmp_path):
    page = tmp_path / "broken.html"
    page.write_text(BROKEN)
    issues = audit([page], approved=["Inter"], viewports=(375,))
    checks = {i.check for i in issues}
    assert {"horizontal_overflow", "text_contrast", "clipped_content", "text_overlap",
            "focus_not_visible", "unapproved_font", "fallback_font"} <= checks
    assert all(i.viewport == 375 and i.measured and i.correction for i in issues)


def test_end_to_end(records, tmp_path):
    project = str(tmp_path)
    report = service.generate_directions(project, str(ROOT / "examples/briefs/ledgerline.json"))
    assert report["issues"] == {"critical": 0, "warning": 0, "manual": 0}
    assert len(list((tmp_path / ".tastelayer/run/screenshots").glob("*.png"))) == 18
    service.select_direction(project, "direction-01")
    service.record_feedback(project, "direction-01", "like")
    out = service.export_design_system(project)
    assert "DESIGN.md" in out["files"]
    theme = (tmp_path / "design-system/theme.css").read_text()
    assert "--color-primary" in theme and json.loads((tmp_path / "design-system/brand.json").read_text())["fonts"]


def test_specimens_render_with_the_real_font(records, tmp_path):
    out = service.render_specimens(str(ROOT / "examples/briefs/pipemint.json"), str(tmp_path), ["Inter"])
    assert out["issues"] == []
    assert {p.name for p in (tmp_path / "screenshots").iterdir()} == {"inter-375.png", "inter-1440.png"}
