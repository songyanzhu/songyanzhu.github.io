"""Build index.html from template.html and publications.json.

Edit publications.json (one entry per paper) or template.html, then run:  python build.py
"""
import datetime
import html
import json
from pathlib import Path

HERE = Path(__file__).parent
ME = ("Songyan Zhu",)


def fmt_authors(authors):
    out = []
    for a in authors:
        s = html.escape(a)
        out.append(f"<b>{s}</b>" if a in ME else s)
    if len(out) > 12:
        i = next((k for k, a in enumerate(authors) if a in ME), None)
        head = out[:10]
        if i is not None and i >= 10:
            head += ["…", out[i]]
        out = head + ["et al."]
    return ", ".join(out)


def cite(p):
    j = f"<i>{html.escape(p['journal'])}</i>" if p.get("journal") else ""
    vol = p.get("volume", "")
    iss = f"({p['issue']})" if p.get("issue") else ""
    pages = p.get("pages", "")
    tail = ", ".join(x for x in [f"{vol}{iss}" if vol else "", pages] if x)
    return ", ".join(x for x in [j, tail] if x)


def main():
    pubs = json.loads((HERE / "publications.json").read_text(encoding="utf-8"))
    pubs.sort(key=lambda p: (-p["year"], p["title"]))
    blocks, year = [], None
    for p in pubs:
        if p["year"] != year:
            if year is not None:
                blocks.append("</ol></div>")
            year = p["year"]
            blocks.append(f'<div class="year"><h3>{year}</h3><ol class="publist">')
        first = p["authors"] and p["authors"][0] in ME
        cls = "pub first" if first else "pub"
        badge = '<span class="badge">Preprint</span>' if p.get("type") == "preprint" else ""
        doi = html.escape(p["doi"])
        blocks.append(
            f'<li class="{cls}"><a class="ptitle" href="https://doi.org/{doi}">{html.escape(p["title"])}</a>{badge}'
            f'<div class="authors">{fmt_authors(p["authors"])}</div>'
            f'<div class="venue">{cite(p)} · <a href="https://doi.org/{doi}">doi:{doi}</a></div></li>')
    if year is not None:
        blocks.append("</ol></div>")
    n_first = sum(1 for p in pubs if p["authors"] and p["authors"][0] in ME)
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = (page.replace("{PUBS}", "\n".join(blocks))
                .replace("{N_ALL}", str(len(pubs)))
                .replace("{N_FIRST}", str(n_first))
                .replace("{UPDATED}", datetime.date.today().strftime("%B %Y")))
    (HERE / "index.html").write_text(page, encoding="utf-8", newline="\n")
    print(f"index.html: {len(pubs)} publications, {n_first} first-author")


if __name__ == "__main__":
    main()
