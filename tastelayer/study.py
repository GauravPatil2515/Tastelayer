"""Static blind A/B page: random order and sides, neutral file names, votes
downloaded as JSONL. The answer key stays outside the published folder."""
import json
import random
import shutil
from pathlib import Path

from .preferences import Vote

ASPECTS = ("brand", "typography", "colour", "layout", "trust", "readability")


def build(pairs: list[dict], out: Path, seed: int = 0) -> Path:
    """pairs: [{brief, description, a:{system, image}, b:{system, image}}]"""
    rng = random.Random(seed)
    public = out / "public"
    public.mkdir(parents=True, exist_ok=True)
    trials, key = [], {}
    order = list(pairs)
    rng.shuffle(order)
    for i, pair in enumerate(order):
        sides = [pair["a"], pair["b"]]
        rng.shuffle(sides)
        names = []
        for side, item in zip("ab", sides):
            name = f"t{i:04d}{side}.png"
            shutil.copy(item["image"], public / name)
            key[name] = item["system"]
            names.append(name)
        trials.append({"brief": pair["brief"], "description": pair["description"], "a": names[0], "b": names[1]})
    (out / "key.json").write_text(json.dumps(key, indent=2))
    page = PAGE.replace("__TRIALS__", json.dumps(trials).replace("<", "\\u003c")).replace(
        "__ASPECTS__", json.dumps(ASPECTS))
    (public / "index.html").write_text(page)
    return public / "index.html"


def decode(votes_file: Path, key_file: Path) -> list[Vote]:
    key = json.loads(key_file.read_text())
    votes = []
    for line in votes_file.read_text().splitlines():
        if line.strip():
            v = json.loads(line)
            v["a"], v["b"] = key[v["a"]], key[v["b"]]
            votes.append(Vote.model_validate(v))
    return votes


PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Design comparison</title><style>body{font:16px system-ui;margin:20px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}
img{width:100%;border:1px solid #888}fieldset{margin:8px 0}label{margin-right:14px}textarea{width:100%}</style>
<h1 id="head"></h1><p id="desc"></p><div class="pair"><figure><img id="a" alt="Design A"><figcaption>A</figcaption></figure>
<figure><img id="b" alt="Design B"><figcaption>B</figcaption></figure></div><form id="f"></form>
<script>
const T=__TRIALS__, ASPECTS=__ASPECTS__, votes=[]; let i=0;
const who=prompt("Annotator code (no personal names)")||"anon";
const q=(n,req)=>`<fieldset><legend>${n}</legend>`+[["a","A"],["b","B"],["tie","Tie"],["unsure","Unsure"]]
 .map(([v,l])=>`<label><input type="radio" name="${n}" value="${v}" ${req?"required":""}> ${l}</label>`).join("")+"</fieldset>";
function show(){ if(i>=T.length){ const blob=new Blob([votes.map(JSON.stringify).join("\\n")+"\\n"]);
 document.body.innerHTML=`<p>Done. <a download="votes-${encodeURIComponent(who)}.jsonl" href="${URL.createObjectURL(blob)}">Download votes</a></p>`; return; }
 const t=T[i]; head.textContent=`Comparison ${i+1} of ${T.length}`; desc.textContent=t.description; a.src=t.a; b.src=t.b;
 f.innerHTML=q("overall",true)+ASPECTS.map(n=>q(n,false)).join("")+'<p><label>Why?<textarea name="comment"></textarea></label></p><button>Next</button>'; scrollTo(0,0); }
f.onsubmit=e=>{ e.preventDefault(); const d=new FormData(f), t=T[i], aspects={};
 ASPECTS.forEach(n=>{ if(d.get(n)) aspects[n]=d.get(n) });
 votes.push({brief:t.brief,a:t.a,b:t.b,overall:d.get("overall"),annotator:who,aspects,comment:d.get("comment")}); i++; show(); };
show();
</script>"""
