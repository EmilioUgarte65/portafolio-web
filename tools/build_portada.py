"""Regenera las partes de datos de la portada (index.html y en/index.html).

Fuente: tools/portada_catalogo.json (catálogo, previews, FAQ y datos del JSON-LD).
Solo reescribe lo que está entre marcadores <!-- GEN:xxx --> ... <!-- /GEN:xxx -->:
  JSONLD (datos estructurados), FILTROS, GRID (tarjetas), TABLA (vista en tabla), FAQ y SVGINF
  (gráfica de la tarjeta destacada de Inferencia).
El resto de la portada (hero, destacados, sobre mí, contacto, estilos y scripts) se edita a mano.

Uso, desde la raíz del repo:  python tools/build_portada.py
Reglas: Chek se nombra así (la URL sigue siendo proyectos/distrito/); nada que invite a probar apps ni enlaces a código;
sin cifras de MN Home Center / Chek.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://emiliougarte65.github.io/portafolio-web/"
DATA = json.load(open(os.path.join(ROOT, "tools", "portada_catalogo.json"), encoding="utf-8"))

T = {
    "es": {"go": "Ver ficha", "aria": "Ver la ficha de", "all": "Todos", "base": "proyectos/", "assets": "assets/",
           "pills": {"ia": "IA &amp; ML", "auto": "Automatización &amp; BI", "web": "Web &amp; ERP", "hardware": "3D &amp; Juegos"}},
    "en": {"go": "View details", "aria": "View the case study for", "all": "All", "base": "projects/", "assets": "../assets/",
           "pills": {"ia": "AI &amp; ML", "auto": "Automation &amp; BI", "web": "Web &amp; ERP", "hardware": "3D &amp; Games"}},
}
PILL_ORDER = ["ia", "auto", "web", "hardware"]


def esc(s):
    return html.escape(s, quote=True)


def preview(slug, p, lang, cls_img=""):
    t = T[lang]
    if p.get("svg"):
        key = p["svg"] + ("_en" if lang == "en" and (p["svg"] + "_en") in DATA["svgs"] else "")
        return DATA["svgs"][key]
    src = t["assets"] + "previews/" + p["image"]
    src = src.replace("previews/../", "")
    return f'<img src="{src}" alt="" loading="lazy" width="320" height="200" />'


def search_str(p, lang):
    d = p[lang]
    cat = DATA["categories"][p["cat"]]
    parts = [d["title"], d["tag"], cat["es"], cat["en"], " ".join(d["stack"]), d["desc"], p.get("search_extra", "")]
    return esc(" ".join(parts).lower())


def chips(stack, n=3):
    return "".join(f'<span class="chip">{esc(s)}</span>' for s in stack[:n])


def gen_grid(lang):
    t = T[lang]
    out = []
    for slug in DATA["order"]:
        p = DATA["projects"][slug]
        d = p[lang]
        href = t["base"] + slug + "/"
        out.append(
            f'<a class="card catalog-item" href="{href}" data-slug="{slug}" data-category="{p["cat"]}" data-search="{search_str(p, lang)}">\n'
            f'          <div class="preview">{preview(slug, p, lang)}</div>\n'
            f'          <div class="card-body">\n'
            f'            <span class="cat-label">{esc(DATA["categories"][p["cat"]][lang])}</span>\n'
            f'            <h3>{esc(d["title"])}</h3>\n'
            f'            <p>{esc(d["desc"])}</p>\n'
            f'            <div class="stack">{chips(d["stack"])}</div>\n'
            f'            <span class="card-go">{t["go"]} <span aria-hidden="true">→</span></span>\n'
            f'          </div>\n'
            f'        </a>')
    return "\n".join(out)


def gen_table(lang):
    t = T[lang]
    out = []
    for slug in DATA["order"]:
        p = DATA["projects"][slug]
        d = p[lang]
        href = t["base"] + slug + "/"
        out.append(
            f'<tr class="index-row catalog-item" data-href="{href}" data-slug="{slug}" data-category="{p["cat"]}" data-search="{search_str(p, lang)}">\n'
            f'          <td class="col-project"><div class="index-proj-cell"><div class="index-thumb-mini">{preview(slug, p, lang)}</div>'
            f'<div><a class="index-title" href="{href}">{esc(d["title"])}</a><span class="index-summary">{esc(d["tag"])}</span></div></div></td>\n'
            f'          <td class="col-cat"><span class="index-cat-badge">{esc(DATA["categories"][p["cat"]][lang])}</span></td>\n'
            f'          <td class="col-stack"><div class="index-stack-wrap">{chips(d["stack"])}</div></td>\n'
            f'          <td class="col-action"><a class="index-go-btn" href="{href}" tabindex="-1" aria-hidden="true">{t["go"]}</a></td>\n'
            f'        </tr>')
    return "\n".join(out)


def gen_filters(lang):
    t = T[lang]
    counts = {}
    for slug in DATA["order"]:
        c = DATA["projects"][slug]["cat"]
        counts[c] = counts.get(c, 0) + 1
    out = [f'<button type="button" class="cat-pill active" data-filter="all" aria-pressed="true"><span>{t["all"]}</span><span class="pill-count">{len(DATA["order"])}</span></button>']
    for c in PILL_ORDER:
        out.append(f'<button type="button" class="cat-pill" data-filter="{c}" aria-pressed="false"><span>{t["pills"][c]}</span><span class="pill-count">{counts.get(c, 0)}</span></button>')
    return "\n            ".join(out)


def gen_faq(lang):
    out = []
    for i, qa in enumerate(DATA["faq"][lang]):
        op = " open" if i == 0 else ""
        out.append(f'<details class="faq-item"{op}>\n          <summary>{esc(qa["q"])}</summary>\n          <p>{esc(qa["a"])}</p>\n        </details>')
    return "\n        ".join(out)


def gen_jsonld(lang):
    meta = DATA["meta"][lang]
    page_url = SITE if lang == "es" else SITE + "en/"
    base = SITE + ("proyectos/" if lang == "es" else "en/projects/")
    person_id = SITE + "#person"
    items = []
    for i, slug in enumerate(DATA["order"], 1):
        p = DATA["projects"][slug]
        d = p[lang]
        items.append({"@type": "ListItem", "position": i, "item": {
            "@type": "CreativeWork", "name": d["title"], "description": d["desc"],
            "genre": DATA["categories"][p["cat"]][lang], "url": base + slug + "/",
            "keywords": ", ".join(d["stack"]), "author": {"@id": person_id}}})
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Emilio Fonseca",
             "description": meta["site_description"], "inLanguage": ["es-MX", "en-US"]},
            {"@type": "ProfilePage", "@id": page_url + "#profilepage", "url": page_url, "name": meta["title"],
             "inLanguage": "es-MX" if lang == "es" else "en-US", "mainEntity": {"@id": person_id}},
            {"@type": "Person", "@id": person_id, "name": "Emilio Fonseca", "jobTitle": "AI Engineer",
             "description": meta["person_description"],
             "worksFor": {"@type": "Organization", "name": "MN Home Center"},
             "url": SITE, "image": SITE + "og-cover.png", "email": "mailto:emilio656565@outlook.com",
             "telephone": "+528331273591", "sameAs": ["https://www.linkedin.com/in/emilio-fonseca65"],
             "knowsAbout": DATA["knows_about"],
             "alumniOf": {"@type": "CollegeOrUniversity", "name": "Universidad Autónoma de Tamaulipas"},
             "address": {"@type": "PostalAddress", "addressLocality": "Tampico", "addressRegion": "Tamaulipas", "addressCountry": "MX"}},
            {"@type": "ItemList", "@id": page_url + "#portfolio-items", "name": meta["itemlist_name"], "itemListElement": items},
            {"@type": "FAQPage", "@id": page_url + "#faq", "mainEntity": [
                {"@type": "Question", "name": qa["q"], "acceptedAnswer": {"@type": "Answer", "text": qa["a"]}}
                for qa in DATA["faq"][lang]]},
        ],
    }
    txt = json.dumps(graph, ensure_ascii=False, indent=2).replace("</", "<\\/")
    return '<script type="application/ld+json">\n' + txt + "\n  </script>"


def replace_block(src, name, content, path):
    pat = re.compile(r"(<!-- GEN:%s -->)(.*?)(<!-- /GEN:%s -->)" % (name, name), re.S)
    if not pat.search(src):
        sys.exit(f"No encontré el marcador GEN:{name} en {path}")
    return pat.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(3), src, count=1)


def main():
    for lang, rel in (("es", "index.html"), ("en", os.path.join("en", "index.html"))):
        path = os.path.join(ROOT, rel)
        src = open(path, encoding="utf-8").read()
        src = replace_block(src, "JSONLD", gen_jsonld(lang), path)
        src = replace_block(src, "FILTROS", gen_filters(lang), path)
        src = replace_block(src, "GRID", gen_grid(lang), path)
        src = replace_block(src, "TABLA", gen_table(lang), path)
        src = replace_block(src, "FAQ", gen_faq(lang), path)
        src = replace_block(src, "SVGINF", DATA["svgs"]["inferencia" + ("_en" if lang == "en" else "")], path)
        open(path, "w", encoding="utf-8", newline="\n").write(src)
        print("ok", rel)


if __name__ == "__main__":
    main()
