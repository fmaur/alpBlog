from datetime import date
from html import escape
import json
from math import cos, radians
from pathlib import Path
import re
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
out = root / "dist"


def page(path, title, body):
    folder = out / path
    folder.mkdir(parents=True, exist_ok=True)
    prefix = "../" * len(Path(path).parts)
    (folder / "index.html").write_text(f"""<!doctype html>
<html lang="de-CH"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · fmaur.ch</title>
<link rel="stylesheet" href="{prefix}style.css">
<nav><a href="{prefix}index.html">fmaur.ch</a><a href="{prefix}touren/index.html">Touren</a></nav>
<main>{body}</main></html>""", encoding="utf8")


def route(file):
    tree = ElementTree.parse(file)
    segments = [[(float(p.get("lon")), float(p.get("lat")))
                 for p in seg.findall("{*}trkpt")]
                for seg in tree.iterfind(".//{*}trkseg")]
    segments = [s for s in segments if len(s) > 1]
    if not segments:
        raise ValueError(f"Kein Track in {file}")
    xs, ys = zip(*(point for seg in segments for point in seg))
    dx, dy = max(xs)-min(xs), max(ys)-min(ys)
    factor = cos(radians((min(ys)+max(ys))/2))
    scale = 1 / max(dx*factor/560, dy/240, 1e-10)
    cx, cy = min(xs)+dx/2, min(ys)+dy/2

    def project(x, y):
        return f"{300+(x-cx)*factor*scale:.1f},{140-(y-cy)*scale:.1f}"

    lines = "".join('<polyline points="' + " ".join(project(*p) for p in seg)
                    + '"/>' for seg in segments)
    return f'<svg viewBox="0 0 600 280" role="img" aria-label="GPS-Verlauf, Norden oben">{lines}</svg>'


entries = []
for folder in (root / "touren").iterdir():
    if not folder.is_dir():
        continue
    slug = folder.name
    if not re.fullmatch("[a-z0-9-]+", slug):
        raise ValueError(slug)
    t = json.loads((folder / "tour.json").read_text(encoding="utf8"))
    day = date.fromisoformat(t["datum"])
    title = escape(t["titel"])
    info = escape(f'{day:%d.%m.%Y} · {t["grad"]} · {t["daten"]}')
    report = (folder / "bericht.txt").read_text(encoding="utf8")
    paragraphs = "".join(f"<p>{escape(p)}</p>" for p in report.split("\n\n"))
    graphic = route(folder / "track.gpx")
    page("touren/"+slug, title, f"<small>{info}</small><h1>{title}</h1>{paragraphs}"
         f"<h2>GPS-Verlauf</h2>{graphic}<small>Trackschema · Norden oben</small>")
    entries.append((day, f'<a class="row" href="{slug}/index.html"><small>{info}</small>{title}</a>'))

rows = "".join(row for _, row in sorted(entries, reverse=True))
page("touren", "Touren", f"<small>Tourenarchiv</small><h1>Meine Touren</h1>{rows}")
page("", "Start", f"""<small>Persönliches Tourenbuch</small><h1>Unterwegs in den<br>Schweizer Alpen</h1>
<p>Hier sammle ich meine Wanderungen mit kurzen Berichten und GPS-Verläufen.</p>
<a class="button" href="touren/index.html">Zu den Touren →</a>""")
(out / "style.css").write_bytes((root / "style.css").read_bytes())
