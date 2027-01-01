from datetime import date
from hashlib import sha256
from html import escape
import json
from math import cos, radians
from pathlib import Path
import re
from xml.etree import ElementTree

root = Path(__file__).resolve().parent
out = root / "dist"
css = (root / "style.css").read_bytes()
css_version = sha256(css).hexdigest()[:12]


def page(path, title, body):
    folder = out / path
    folder.mkdir(parents=True, exist_ok=True)
    prefix = "../" * len(Path(path).parts)
    (folder / "index.html").write_text(f"""<!doctype html>
<html lang="de-CH"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · fmaur.ch</title>
<link rel="stylesheet" href="{prefix}style.css?v={css_version}">
<nav><a class="logo" href="{prefix}index.html"><svg width="34" height="23" viewBox="0 0 34 23" aria-hidden="true"><path d="M2 20 13 4l5 8 5-6 9 14H2ZM13 20l5-8" fill="none" stroke="currentColor" stroke-width="2"/></svg> fmaur.ch</a>
<a class="{'active' if not path else ''}" href="{prefix}index.html">Start</a>
<a class="{'active' if path.startswith('touren') else ''}" href="{prefix}touren/index.html">Touren</a></nav>
<main>{body}</main>
<footer><span>© Fabian Mauron</span>
<a href="{prefix}impressum/index.html">Impressum &amp; Datenschutz</a></footer>
</html>""", encoding="utf8")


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


grades = {
    "Wanderung": r"T[1-6]",
    "Schneeschuhtour": r"WT[1-6]",
    "Hochtour": r"(?:L|WS|ZS|S|SS|AS|EX)[+-]?",
}
page("impressum", "Impressum &amp; Datenschutz", """
<article class="legal">
<h1>Impressum &amp; Datenschutz</h1>
<p>Ich betreibe fmaur.ch als private Website. Verantwortlich für die Inhalte
und die Bearbeitung von Personendaten bin ich, Fabian Mauron.</p>
<a href="mailto:accounts@fmaur.ch">accounts@fmaur.ch</a>
<h2>Besuch der Website</h2>
<p>Diese Website wird bei Hostfactory (OptimaNet Schweiz AG) gehostet.
Zur Auslieferung der Seiten und für den sicheren Betrieb verarbeitet der Anbieter
technische Daten wie deine IP-Adresse, den Zeitpunkt des Zugriffs und die aufgerufene Seite.
Je nach Hosting-Einstellung erstellt Hostfactory daraus auch Zugriffsstatistiken.</p>
<p>Ich setze keine eigenen Analyse- oder Werbedienste ein. Bilder und GPS-Strecken
werden direkt von dieser Website geladen.</p>
<h2>E-Mail und Datenschutzfragen</h2>
<p>Wenn du mir schreibst, verwende ich deine E-Mail-Adresse und deine Nachricht,
um deine Anfrage zu bearbeiten. Über die oben genannte Adresse kannst du auch
Auskunft über deine Daten oder deren Berichtigung verlangen.</p>
</article>""")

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
    kind, grade = t["art"], t["grad"]
    if kind not in grades or not re.fullmatch(grades[kind], grade):
        raise ValueError(f"{slug}: Tourenart und SAC-Grad prüfen")
    meta = f"{kind} · SAC {grade}"
    distance, climb, duration = map(str.strip, t["daten"].split("/"))
    facts = "".join(f"<div><dt>{key}</dt><dd>{escape(value)}</dd></div>"
                    for key, value in [("Distanz", distance), ("Aufstieg", climb),
                                       ("Dauer", duration), ("SAC-Grad", grade)])
    report = (folder / "bericht.txt").read_text(encoding="utf8")
    paragraphs = "".join(f"<p>{escape(p)}</p>" for p in report.split("\n\n"))
    photo = folder / "titel.jpg"
    hero = '<img src="titel.jpg" alt="">' if photo.exists() else ""
    page("touren/"+slug, title, f"""
    <a class="back" href="../index.html">← Tourenübersicht</a>
    <header class="cover">{hero}<small>{day:%d.%m.%Y} · {meta}</small><h1>{title}</h1></header>
    <dl>{facts}</dl><div class="story"><article><h2>Unterwegs</h2>{paragraphs}</article>
    <figure><figcaption>GPS-Track · Norden oben</figcaption>{route(folder / 'track.gpx')}</figure></div>""")
    if hero:
        (out / "touren" / slug / "titel.jpg").write_bytes(photo.read_bytes())
    image = f'<img src="{slug}/titel.jpg" alt="">' if hero else ""
    entries.append((day, f"""<a class="entry" data-type="{kind}" href="{slug}/index.html">
    {image}<small>{meta}</small><strong>{title}</strong>
    <span>{day:%d.%m.%Y} · {escape(t['daten'])}</span><b>↗</b></a>"""))

rows = "".join(row for _, row in sorted(entries, reverse=True))
filters = "".join(f'<button value="{kind}">{label}</button>' for kind, label in
                  [("", "Alle"), ("Wanderung", "Wandern"), ("Schneeschuhtour", "Schneeschuh"), ("Hochtour", "Hochtouren")])
page("touren", "Touren", f"""<div class="archive"><small>Tourenbuch</small><h1>Meine Touren</h1>
<div id="filters" hidden>{filters}</div>
<div id="list">{rows}</div><p role="status" hidden>Noch keine Einträge für diese Tourenart.</p></div>
<script>
const bar = document.getElementById('filters');
function select(kind) {{
  let first = true;
  for (const item of document.querySelectorAll('.entry')) {{
    item.hidden = !!kind && kind !== item.dataset.type;
    item.classList.toggle('cover', first && !item.hidden);
    if (!item.hidden) first = false;
  }}
  for (const button of bar.children) button.setAttribute('aria-pressed', button.value === kind);
  document.querySelector('[role=status]').hidden = !first;
}}
for (const button of bar.children) button.onclick = () => select(button.value);
select('');
bar.hidden = false;
</script>""")
teaser = next(iter(sorted((root / "touren").glob("*/titel.jpg"),
                          key=lambda p: p.parent.name != "bruelisau-stauberen")), None)
thumbnail = f'<img src="{teaser.relative_to(root).as_posix()}" alt="">' if teaser else ""
page("", "Start", f"""<div class="home"><small>Fabian Mauron</small>
<h1>Hoi, ich bin Fabian<span>.</span></h1>
<p>Willkommen auf meiner persönlichen Seite.</p>
<a class="teaser" href="touren/index.html">
{thumbnail}
<div><small>Tourenbuch</small><strong>Unterwegs in den Alpen</strong>
<span>Wanderungen, Schneeschuh- und Hochtouren</span></div><b>↗</b></a></div>""")
(out / "style.css").write_bytes(css)
