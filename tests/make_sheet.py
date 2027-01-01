import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
briefs, width, out = sys.argv[1].split(","), sys.argv[2], sys.argv[3]
rows = "".join("<div style='display:flex;gap:10px;margin-bottom:10px;align-items:start'>" + "".join(
    f"<img style='width:32%;max-height:900px;object-fit:cover;object-position:top' src='{Path(f'runs/{b}/screenshots/direction-0{i}-{width}.png').resolve().as_uri()}'>"
    for i in (1, 2, 3)) + "</div>" for b in briefs)
p = Path(out).with_suffix(".html"); p.write_text("<body style='margin:0;background:#888'>" + rows)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1500, "height": 900})
    pg.goto(p.resolve().as_uri()); pg.screenshot(path=out, full_page=True); b.close()
