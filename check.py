from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.tracks = 0

    def handle_starttag(self, tag, attrs):
        if tag == "polyline" and dict(attrs).get("points"):
            self.tracks += 1
        for key, value in attrs:
            if key in ("href", "src"):
                if tag == "a" and key == "href" and value == "mailto:accounts@fmaur.ch":
                    continue
                target = (self.page.parent / value).resolve()
                if not target.is_relative_to(DIST) or not target.is_file():
                    raise ValueError(f"Ungültiger Link in {self.page}: {value}")


def check():
    tours = {p.name for p in (ROOT / "touren").iterdir() if p.is_dir()}
    expected = {"index.html", "style.css", "touren/index.html", "impressum/index.html"}
    expected.update(f"touren/{slug}/index.html" for slug in tours)
    expected.update(f"touren/{slug}/titel.jpg" for slug in tours
                    if (ROOT / "touren" / slug / "titel.jpg").is_file())
    files = {p.relative_to(DIST).as_posix(): p for p in DIST.rglob("*") if p.is_file()}
    if not tours or files.keys() != expected:
        raise ValueError(f"Touren oder Dateien prüfen: {expected ^ files.keys()}")
    total = 0
    for name, path in files.items():
        if path.resolve() != path or not path.stat().st_size:
            raise ValueError(name)
        total += path.stat().st_size
        if name.endswith(".html"):
            parser = Links(path)
            parser.feed(path.read_text(encoding="utf8"))
            parser.close()
            if name.count("/") == 2 and not parser.tracks:
                raise ValueError(f"Track fehlt: {name}")
    if total > 900_000_000:
        raise ValueError("Website überschreitet 900 MB")
    print(f"{len(tours)} Touren, {len(files)} Dateien, {total} Bytes")
    return sorted(files, key=lambda n: (-n.count("/"), n == "index.html", n))


if __name__ == "__main__":
    check()
