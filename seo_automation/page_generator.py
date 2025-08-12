import csv, os, datetime
from pathlib import Path
from jinja2 import Template
from content_generator import ai_generate_faqs, ai_intro_paragraph

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://bmibody.com"  # your canonical

def load_rows():
    rows = []
    with open(ROOT/'seo_automation'/'data'/'pages.csv', newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        rows.extend(r)
    return rows

def pick_related(rows, current_slug, n=5):
    picks = [r for r in rows if r['slug']!=current_slug and r.get('topic')=='bmi']
    return picks[:n]

def render_page(row, rows):
    tpl_path = ROOT/'seo_automation'/'templates'/row['template']
    tpl = Template(tpl_path.read_text(encoding='utf-8'))
    slug = row['slug']
    out = ROOT/f"{slug}.html"
    faqs = ai_generate_faqs(row.get('topic','bmi'), row['h1'])
    intro = ai_intro_paragraph(row['h1'])
    canonical = f"{BASE_URL}/{slug}.html" if slug!='index' else f"{BASE_URL}/"
    html = tpl.render(
        title=row['title'],
        h1=row['h1'],
        meta_description=row['meta_description'],
        canonical=canonical,
        lastmod=datetime.date.today().isoformat(),
        faqs=faqs,
        intro=intro,
        related=pick_related(rows, slug),
        topic=row.get('topic','bmi'),
        lang=row.get('lang','en')
    )
    out.write_text(html, encoding='utf-8')

def main():
    rows = load_rows()
    # Optional: create a homepage from the BMI row if /index.html missing
    index_row = next((r for r in rows if r['slug']=='bmi-calculator'), None)
    if index_row and not (ROOT/'index.html').exists():
        r = dict(index_row)
        r['slug'] = 'index'
        r['title'] = 'BMIBody — Simple BMI & Body Composition Calculators'
        r['h1'] = 'Track Your BMI and Body Composition'
        r['meta_description'] = 'BMI and body composition calculators that are fast, accurate, and free.'
        render_page(r, rows)
    for row in rows:
        render_page(row, rows)

if __name__=="__main__":
    main()


# """
# page_generator.py
# Generate programmatic pages from CSV + Jinja2 templates; add internal links; call schema injector.
# """
# import os, csv, json, random
# from jinja2 import Environment, FileSystemLoader
# from content_generator import local_faq
# from schema_injector import inject_jsonld, build_payloads

# ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# DATA = os.path.join(os.path.dirname(__file__), "data")
# TEMPLATES = os.path.join(os.path.dirname(__file__), "templates")

# BASE_URL = os.environ.get("BASE_URL", "https://example.com")

# def load_pages():
#     rows = []
#     with open(os.path.join(DATA,"pages.csv"), newline='', encoding="utf-8") as f:
#         reader = csv.DictReader(f)
#         rows = list(reader)
#     return rows

# def load_faq_prompts():
#     mp = {}
#     with open(os.path.join(DATA,"faq_prompts.csv"), newline='', encoding="utf-8") as f:
#         reader = csv.DictReader(f)
#         for row in reader:
#             qs = [q.strip() for q in row["questions"].split(";") if q.strip()]
#             mp[row["topic"]] = qs
#     return mp

# def pick_related(all_pages, current_slug, k=4):
#     cands = [p for p in all_pages if p["slug"]!=current_slug]
#     random.shuffle(cands)
#     return [{"href": f"/{p['slug']}.html", "anchor": p["title"]} for p in cands[:k]]

# def main():
#     env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True)
#     tpl = env.get_template("calculator.html")
#     pages = load_pages()
#     faq_map = load_faq_prompts()
#     for p in pages:
#         faqs = local_faq(p["topic"], faq_map.get(p["topic"], []))
#         ctx = {
#             "title": p["title"],
#             "h1": p["h1"],
#             "meta_description": p["meta_description"],
#             "lang": p.get("lang","en"),
#             "canonical": f"{BASE_URL.rstrip('/')}/{p['slug']}.html",
#             "faqs": faqs,
#             "related_links": pick_related(pages, p["slug"]),
#             "intro": f"Use this {p['h1'].lower()} to get instant results. Free and fast."
#         }
#         html = tpl.render(**ctx)
#         out = os.path.join(ROOT, f"{p['slug']}.html")
#         with open(out, "w", encoding="utf-8") as f:
#             f.write(html)
#         # inject JSON-LD
#         inject_jsonld(out, build_payloads({**p, "faqs": faqs, "h1": ctx["h1"], "title": ctx["title"], "slug": p["slug"], "base_url": BASE_URL}))
#     print(f"Generated {len(pages)} pages.")

# if __name__=="__main__":
#     main()