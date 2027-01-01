"""Deterministic browser checks with evidence. Automated checks are not WCAG
certification."""
from pathlib import Path

from playwright.sync_api import sync_playwright

from .schema import Issue

VIEWPORTS = (320, 375, 390, 768, 1024, 1440)

PROBE = r"""(approved) => {
  const issues = [], texts = [];
  const sel = e => e.id ? '#' + e.id : e.tagName.toLowerCase() +
    (e.classList.length ? '.' + [...e.classList].join('.') : '');
  const box = r => [r.x, r.y + scrollY, r.width, r.height].map(Math.round);
  const add = (check, e, measured, expected, severity, correction, confidence = 1) =>
    issues.push({check, selector: e ? sel(e) : 'html', region: e ? box(e.getBoundingClientRect()) : null,
                 measured: String(measured), expected, severity, correction, confidence});
  const parse = c => { const m = c.match(/[\d.]+/g).map(Number); return [m[0], m[1], m[2], m[3] ?? 1]; };
  const over = (f, b) => [0, 1, 2].map(i => f[i] * f[3] + b[i] * (1 - f[3]));
  const lum = c => { const [r, g, b] = c.map(v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; });
    return .2126 * r + .7152 * g + .0722 * b; };
  const background = e => {
    const layers = []; let image = false;
    for (let n = e; n; n = n.parentElement) {
      const s = getComputedStyle(n);
      if (s.backgroundImage !== 'none') image = true;
      layers.push(parse(s.backgroundColor));
      if (layers.at(-1)[3] === 1) break;
    }
    return {color: layers.reverse().reduce((b, f) => over(f, b), [255, 255, 255]), image};
  };
  const vw = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > vw)
    add('horizontal_overflow', null, document.documentElement.scrollWidth + 'px', '<= ' + vw + 'px',
        'critical', 'constrain the widest element');
  for (const e of document.querySelectorAll('body *')) {
    const s = getComputedStyle(e), r = e.getBoundingClientRect();
    if (!r.width || s.visibility === 'hidden' || s.display === 'none') continue;
    if (['hidden', 'clip'].includes(s.overflowX) && e.scrollWidth > e.clientWidth + 1)
      add('clipped_content', e, e.scrollWidth + 'px', '<= ' + e.clientWidth + 'px', 'critical', 'remove the fixed width');
    const own = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    if (!own.length) continue;
    const range = document.createRange();
    const rects = own.flatMap(n => { range.selectNodeContents(n); return [...range.getClientRects()]; });
    texts.push({e, rects});
    const bg = background(e), fg = over(parse(s.color), bg.color);
    const [hi, lo] = [lum(fg), lum(bg.color)].sort((a, b) => b - a);
    const ratio = (hi + .05) / (lo + .05), px = parseFloat(s.fontSize);
    const need = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5;
    if (bg.image) add('contrast_unverifiable', e, 'image or gradient background', 'manual review', 'manual', 'inspect manually');
    else if (ratio < need) add('text_contrast', e, ratio.toFixed(2), '>= ' + need, 'critical', 'use a tested colour pair');
    const first = s.fontFamily.split(',')[0].trim().replace(/["']/g, '');
    if (approved && !approved.includes(first))
      add('unapproved_font', e, first, approved.join(', '), 'warning', 'use the font tokens');
  }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    const a = texts[i], b = texts[j];
    if (a.e.contains(b.e) || b.e.contains(a.e)) continue;
    const hit = a.rects.some(p => b.rects.some(q =>
      Math.min(p.right, q.right) - Math.max(p.left, q.left) > 2 &&
      Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top) > p.height * .35));
    if (hit) add('text_overlap', a.e, 'overlaps ' + sel(b.e), 'no overlap', 'critical', 'adjust layout or line height');
  }
  for (const f of document.fonts) if (f.status === 'error')
    add('font_load_failed', null, f.family, 'loaded', 'critical', 'fix the font URL');
  return issues;
}"""


def _platform_fonts(page, approved: list[str]) -> list[dict]:
    """Ask Chromium which fonts actually drew each text node (catches fallback
    and missing glyphs, which computed styles cannot show)."""
    cdp = page.context.new_cdp_session(page)
    cdp.send("DOM.enable")
    cdp.send("CSS.enable")
    root = cdp.send("DOM.getDocument", {"depth": -1})["root"]["nodeId"]
    nodes = cdp.send("DOM.querySelectorAll", {"nodeId": root, "selector": "body, body *"})["nodeIds"]
    seen: dict[str, str] = {}
    for node in nodes:
        for f in cdp.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]:
            if f["glyphCount"] and not f.get("isCustomFont"):
                tag = cdp.send("DOM.describeNode", {"nodeId": node})["node"]["localName"]
                seen.setdefault(f["familyName"], tag)
    return [dict(check="fallback_font", selector=tag, region=None, measured=name,
                 expected=", ".join(approved), severity="critical",
                 correction="use a font covering these glyphs", confidence=1.0)
            for name, tag in seen.items()]


def _focus(page) -> list[dict]:
    total = page.evaluate("document.querySelectorAll('a[href],button,input,select,textarea,[tabindex]').length")
    found, reached = [], 0
    for _ in range(min(total, 60)):
        page.keyboard.press("Tab")
        r = page.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null;
          const s = getComputedStyle(e);
          return {tag: e.tagName.toLowerCase(), ring: (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none'}; }""")
        if not r:
            continue
        reached += 1
        if not r["ring"]:
            found.append(dict(check="focus_not_visible", selector=r["tag"], region=None, measured="no outline or shadow",
                              expected="visible focus indicator", severity="critical",
                              correction="add a :focus-visible style", confidence=0.8))
    if total and reached < min(total, 60):
        found.append(dict(check="keyboard_unreachable", selector="html", region=None, measured=f"{reached}/{total}",
                          expected="all focusable elements reachable", severity="warning",
                          correction="check tab order", confidence=0.7))
    return found


def audit(targets: list[str | Path], approved: list[str] | None = None, shots: Path | None = None,
          viewports=VIEWPORTS) -> list[Issue]:
    issues: list[Issue] = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for target in targets:
            url = str(target) if str(target).startswith(("http://", "https://")) else Path(target).resolve().as_uri()
            name = Path(str(target)).stem
            for width in viewports:
                page = browser.new_page(viewport={"width": width, "height": 900})
                page.goto(url, wait_until="load")
                page.evaluate("document.fonts.ready.then(() => true)")
                found = page.evaluate(PROBE, approved)
                if approved:
                    found += _platform_fonts(page, approved)
                found += _focus(page)
                if shots:
                    shots.mkdir(parents=True, exist_ok=True)
                    page.evaluate("document.activeElement && document.activeElement.blur()")
                    page.screenshot(path=str(shots / f"{name}-{width}.png"), full_page=True)
                issues += [Issue(page=name, viewport=width, **f) for f in found]
                page.close()
        browser.close()
    return issues
