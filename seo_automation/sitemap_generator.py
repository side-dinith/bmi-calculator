import datetime
from pathlib import Path

BASE_URL = "https://bmibody.com"
ROOT = Path(__file__).resolve().parents[1]

def main():
    urls = []
    for p in ROOT.glob("*.html"):
        urls.append((f"{BASE_URL}/{p.name}", datetime.date.today().isoformat()))
    es_dir = ROOT / "es"
    if es_dir.exists():
        for p in es_dir.glob("*.html"):
            urls.append((f"{BASE_URL}/es/{p.name}", datetime.date.today().isoformat()))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, last in urls:
        xml.append(f"  <url><loc>{loc}</loc><lastmod>{last}</lastmod></url>")
    xml.append('</urlset>')
    (ROOT/'sitemap.xml').write_text("\n".join(xml), encoding='utf-8')

if __name__=="__main__":
    main()


# """
# sitemap_generator.py
# Rebuilds sitemap.xml from all .html files at site root; updates <lastmod> date.
# """
# import os, glob, datetime

# ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# BASE_URL = os.environ.get("BASE_URL", "https://example.com")

# def main():
#     htmls = [f for f in glob.glob(os.path.join(ROOT,"*.html")) if os.path.basename(f).lower() not in ("404.html","offline.html")]
#     today = datetime.date.today().isoformat()
#     urls = []
#     for path in sorted(htmls):
#         loc = f"{BASE_URL.rstrip('/')}/{os.path.basename(path)}"
#         urls.append(f"<url><loc>{loc}</loc><lastmod>{today}</lastmod></url>")
#     xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
#     with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
#         f.write(xml)
#     print(f"Wrote sitemap.xml with {len(urls)} URLs.")

# if __name__=="__main__":
#     main()
