"""
schema_injector.py
Injects JSON-LD for FAQPage, BreadcrumbList, and WebApplication (calculator) into generated HTML files.
"""
import os, json, glob
from bs4 import BeautifulSoup

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def inject_jsonld(html_path, payloads):
    with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
        html = f.read()
    soup = BeautifulSoup(html, "html.parser")
    # remove existing ld+json blocks
    for tag in soup.find_all("script", {"type":"application/ld+json"}):
        tag.decompose()
    for obj in payloads:
        tag = soup.new_tag("script", type="application/ld+json")
        tag.string = json.dumps(obj, ensure_ascii=False)
        soup.head.append(tag)
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(str(soup))

def build_payloads(page):
    faq = {
        "@context":"https://schema.org",
        "@type":"FAQPage",
        "mainEntity":[{"@type":"Question","name":qa["question"],"acceptedAnswer":{"@type":"Answer","text":qa["answer"]}} for qa in page.get("faqs",[])]
    }
    breadcrumb = {
        "@context":"https://schema.org",
        "@type":"BreadcrumbList",
        "itemListElement":[
            {"@type":"ListItem","position":1,"name":"Home","item": page["base_url"].rstrip("/") + "/"},
            {"@type":"ListItem","position":2,"name":page["h1"],"item": page["base_url"].rstrip("/") + "/" + page["slug"] + ".html"}
        ]
    }
    webapp = {
        "@context":"https://schema.org",
        "@type":"WebApplication",
        "name": page["title"],
        "applicationCategory":"BusinessApplication",
        "operatingSystem":"All",
        "url": page["base_url"].rstrip("/") + "/" + page["slug"] + ".html",
        "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}
    }
    return [webapp, faq, breadcrumb]

def run():
    for fn in glob.glob(os.path.join(ROOT, "*.html")):
        pass  # this injector is used by page_generator; nothing to do standalone.

if __name__=="__main__":
    run()
