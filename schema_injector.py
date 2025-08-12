#!/usr/bin/env python3
"""
schema_injector.py
Inject JSON-LD (FAQ + Calculator) into existing HTML pages in bulk.
"""
import os, json, argparse, re

def inject(html, jsonld):
    return re.sub(r"</head>", f'<script type="application/ld+json">{jsonld}</script></head>', html, flags=re.IGNORECASE)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True, help="folder with *.html")
    args = ap.parse_args()
    for name in os.listdir(args.path):
        if not name.endswith(".html"): continue
        p = os.path.join(args.path, name)
        html = open(p, encoding="utf-8").read()
        # dummy sample
        faq = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"How to use this BMI calculator?","acceptedAnswer":{"@type":"Answer","text":"Enter weight and height, choose units, click Calculate."}}]}
        calc = {"@context":"https://schema.org","@type":"WebApplication","name":"BMI Calculator","applicationCategory":"Calculator","operatingSystem":"All","url":"/"}
        html = inject(html, json.dumps(faq)) 
        html = inject(html, json.dumps(calc))
        open(p, "w", encoding="utf-8").write(html)
    print("Injected schema into HTML files.")

if __name__ == "__main__":
    main()
