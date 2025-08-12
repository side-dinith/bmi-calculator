"""
internal_links.py
Append a Related Tools section with anchor-rich links to existing HTML pages.
"""
import os, glob, random
from bs4 import BeautifulSoup

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def collect_pages():
    pages = []
    for path in glob.glob(os.path.join(ROOT, "*.html")):
        slug = os.path.splitext(os.path.basename(path))[0]
        pages.append({"slug": slug, "path": path, "title": slug.replace("-"," ").title()})
    return pages

def ensure_related_section(path, related):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()
    soup = BeautifulSoup(html, "html.parser")
    if soup.find(id="related-tools"):
        return
    sec = soup.new_tag("section", id="related-tools")
    h = soup.new_tag("h2"); h.string = "Related tools"
    ul = soup.new_tag("ul")
    for r in related:
        li = soup.new_tag("li")
        a = soup.new_tag("a", href=f"/{r['slug']}.html")
        a.string = r["title"]
        li.append(a); ul.append(li)
    sec.append(h); sec.append(ul)
    if soup.body:
        soup.body.append(sec)
        with open(path, "w", encoding="utf-8") as f:
            f.write(str(soup))

def main():
    pages = collect_pages()
    for p in pages:
        cands = [x for x in pages if x["slug"] != p["slug"]]
        random.shuffle(cands)
        ensure_related_section(p["path"], cands[:5])

if __name__=="__main__":
    main()
