"""Gera portfolio-public/ (versão do Instagram) a partir de portfolio-site/.
Tira os vídeos de clientes com compliance (H&W Publishing e Ordus System)."""
import json, re, shutil, pathlib

SRC, DST = pathlib.Path("portfolio-site"), pathlib.Path("portfolio-public")
BLOCK = re.compile(r"h&w|hw publishing|ordus|leaftide|cinnashield|artibrex", re.I)
FEATURED = ["la-stat-semana", "top5-maillots", "criativo-icf1d"]

data = json.loads((SRC / "clips.json").read_text(encoding="utf-8"))
keep = [c for c in data["clips"] if not BLOCK.search(c.get("client", "") + " " + c.get("title", ""))]
# público = só social media / criadores / motion: nada de DR (Ads & UGC, Long-form de venda)
keep = [c for c in keep if c["cat"] not in ("ads", "long")]
# no público (agências de social media) o orgânico vem primeiro
RANK = {"organic": 0, "edit": 1, "long": 2, "ads": 3}
keep.sort(key=lambda c: RANK.get(c["cat"], 9))
for c in keep:
    c.pop("featured", None)
    if c["slug"] in FEATURED:
        c["featured"] = True

# limpa o conteúdo sem apagar a pasta (pode estar aberta num servidor local)
if DST.exists():
    for f in DST.iterdir():
        shutil.rmtree(f) if f.is_dir() else f.unlink()
(DST / "posters").mkdir(parents=True)
(DST / "clips.json").write_text(json.dumps({**data, "clips": keep}, ensure_ascii=False, indent=1), encoding="utf-8")
for c in keep:
    if c.get("poster"):
        shutil.copy2(SRC / c["poster"], DST / c["poster"])

html = (SRC / "index.html").read_text(encoding="utf-8")
html = html.replace("e.g. H&amp;W Publishing, TechFinance", "e.g. TechFinance, Empreender Dinheiro")
if BLOCK.search(html):
    raise SystemExit("index.html ainda cita cliente bloqueado")
(DST / "index.html").write_text(html, encoding="utf-8")
print(f"{len(keep)} de {len(data['clips'])} vídeos mantidos")
for c in data["clips"]:
    if c not in keep and not any(k["slug"] == c["slug"] for k in keep):
        print("  fora:", c["slug"], "|", c.get("client"), "|", c["title"])
