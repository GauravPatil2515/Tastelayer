"""Font ingestion from a google/fonts checkout: real metadata from METADATA.pb and
the binaries themselves."""
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont

from .schema import FontRecord

ALLOWED_LICENSES = {"OFL", "APACHE2", "UFL"}
LICENSE_FILES = ("OFL.txt", "LICENSE.txt", "UFL.txt", "LICENCE.txt")
SCRIPT_PROBES = {
    "latin": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
    "latin-ext": "ĀāĂăĄąĆćČčĎďĒēĘęŁłŃńŘřŚśŠšŽž",
    "devanagari": "अआइईउऊएऐओऔकखगघचछजझटठडढणतथदधनपफबभमयरलवशषसह",
    "cyrillic": "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЭЮЯабвгдежзийклмнопрстуфхцчшщэюя",
    "greek": "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρστυφχψω",
}
FAMILIES = """inter roboto opensans lato montserrat sourcesans3 sourceserif4 sourcecodepro ibmplexsans
ibmplexserif ibmplexmono notosans notoserif notosansdevanagari worksans manrope dmsans dmserifdisplay
dmmono spacegrotesk spacemono fraunces newsreader literata lora merriweather playfairdisplay
cormorantgaramond ebgaramond librebaskerville librefranklin karla rubik nunitosans figtree
plusjakartasans outfit sora urbanist publicsans atkinsonhyperlegible archivo barlow jetbrainsmono
firacode firasans inconsolata redhatdisplay redhattext bricolagegrotesque instrumentsans
instrumentserif schibstedgrotesk bitter crimsonpro spectral alegreya vollkorn syne epilogue
hankengrotesk onest geist geistmono mulish lexend chivo cabin tiro-devanagari tirodevanagarihindi
hind mukta martelsans""".split()


def parse_metadata(text: str) -> dict:
    def first(key):
        m = re.search(rf'^{key}: "?([^"\n]+)"?$', text, re.M)
        return m.group(1) if m else None
    fonts = [dict(re.findall(r'(\w+): "?([^"\n]+?)"?\n', block))
             for block in re.findall(r"^fonts \{\n(.*?)^\}", text, re.M | re.S)]
    return {"name": first("name"), "license": first("license"), "category": first("category"),
            "stroke": first("stroke"), "fonts": fonts}


def measure(data: bytes) -> dict:
    font = TTFont(io.BytesIO(data))
    upm = font["head"].unitsPerEm
    cmap = font.getBestCmap()
    os2, hhea = font["OS/2"], font["hhea"]
    axes = ({a.axisTag: [a.minValue, a.defaultValue, a.maxValue] for a in font["fvar"].axes}
            if "fvar" in font else {})
    features = set()
    if "GSUB" in font and font["GSUB"].table.FeatureList:
        features = {r.FeatureTag for r in font["GSUB"].table.FeatureList.FeatureRecord}
    glyphs = font.getGlyphSet(location={"wght": 400} if "wght" in axes else None)

    def height(ch, declared):
        from fontTools.pens.boundsPen import BoundsPen
        pen = BoundsPen(glyphs)
        glyphs[cmap[ord(ch)]].draw(pen)
        return pen.bounds[3] / upm if pen.bounds else declared / upm

    hbfont = hb.Font(hb.Face(data))
    if "wght" in axes:
        hbfont.set_variations({"wght": 400})

    def advance(s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(hbfont, buf)
        return sum(p.x_advance for p in buf.glyph_positions) / upm

    sample = "the quick brown fox jumps over the lazy dog"
    digit_widths = {round(advance(d), 4) for d in "0123456789"}
    return {
        "axes": axes,
        "glyph_count": font["maxp"].numGlyphs,
        "codepoints": sorted(cmap),
        "scripts": [s for s, probe in SCRIPT_PROBES.items() if all(ord(c) in cmap for c in probe)],
        "x_height": round(height("x", getattr(os2, "sxHeight", 0)), 4) if 120 in cmap else 0.0,
        "cap_height": round(height("H", getattr(os2, "sCapHeight", 0)), 4) if 72 in cmap else 0.0,
        "ascender": round(hhea.ascent / upm, 4),
        "descender": round(hhea.descent / upm, 4),
        "avg_width": round(advance(sample) / len(sample), 4),
        "numeral_features": sorted(features & {"tnum", "lnum", "onum", "pnum", "zero", "frac"}),
        "tabular_default": len(digit_widths) == 1,
    }


def shape_width(data: bytes, text: str, size_px: float, weight: int) -> float:
    """Rendered advance width of `text` in CSS px, from HarfBuzz shaping."""
    face = hb.Face(data)
    font = hb.Font(face)
    if face.axis_infos:
        font.set_variations({"wght": weight})
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return sum(p.x_advance for p in buf.glyph_positions) * size_px / face.upem


def ingest(repo: Path, slugs: list[str] = FAMILIES) -> tuple[list[FontRecord], list[str]]:
    repo = Path(repo).resolve()  # stored paths must work from any working directory
    rev = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                         capture_output=True, text=True, check=True).stdout.strip()
    records, skipped = [], []
    for slug in slugs:
        d = next((repo / lic / slug for lic in ("ofl", "apache", "ufl")
                  if (repo / lic / slug / "METADATA.pb").exists()), None)
        if d is None:
            skipped.append(f"{slug}: not in checkout")
            continue
        meta = parse_metadata((d / "METADATA.pb").read_text())
        lic_file = next((d / n for n in LICENSE_FILES if (d / n).exists()), None)
        if meta["license"] not in ALLOWED_LICENSES or lic_file is None:
            skipped.append(f"{slug}: licence unverified ({meta['license']})")
            continue
        normal = [f for f in meta["fonts"] if f.get("style") == "normal"]
        if not normal:
            skipped.append(f"{slug}: no upright style")
            continue
        main = min(normal, key=lambda f: abs(int(f["weight"]) - 400))
        path = d / main["filename"]
        data = path.read_bytes()
        m = measure(data)
        if "wght" in m["axes"]:
            lo, _, hi = m["axes"]["wght"]
            weights = [w for w in range(100, 1000, 100) if lo <= w <= hi]
        else:
            weights = sorted({int(f["weight"]) for f in normal})
        records.append(FontRecord(
            family=meta["name"], slug=slug, license=meta["license"],
            license_file=str(lic_file), source="https://github.com/google/fonts",
            revision=rev, category=meta["category"] or "UNKNOWN", stroke=meta["stroke"],
            file=str(path), sha256=hashlib.sha256(data).hexdigest(),
            file_size=len(data), weights=weights, **m))
    return records, skipped


def save_index(records: list[FontRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([r.model_dump() for r in records], ensure_ascii=False))


def load_index(path: Path) -> list[FontRecord]:
    if not path.exists():
        raise FileNotFoundError(f"no font index at {path}; run `tastelayer fonts index`")
    return [FontRecord.model_validate(r) for r in json.loads(path.read_text())]
