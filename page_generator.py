#!/usr/bin/env python3
"""
page_generator.py
Programmatic SEO: turn a base HTML template + JSON content (from content_generator.py)
into many static pages. Also injects FAQ schema and calculator schema automatically.
"""
import os, json, argparse, datetime, re

TEMPLATE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="/{slug}.html">
  <link rel="stylesheet" href="styles.css">
  <script defer src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <script defer src="script.js"></script>
</head>
<body>
<header class="site-header"><a href="index.html">BMI Home</a></header>
<main>
  <h1>{h1}</h1>
  <p>{intro}</p>
  <section class="calculator">
    <h2>Quick BMI Calculator</h2>
    <p>Use the main tool for full features.</p>
    <a href="index.html">Open full BMI calculator</a>
  </section>
  {faq_html}
  <section class="related-tools">
    <h2>Related calculators & guides</h2>
    <ul>
      <li><a href="index.html">BMI Calculator</a></li>
      <li><a href="body-fat-calculator.html">Body Fat Calculator</a></li>
      <li><a href="bmi-info.html">BMI Information</a></li>
      <li><a href="health-tips.html">Healthy Weight Tips</a></li>
    </ul>
  </section>
</main>
<footer class="site-footer"><p>&copy; {year} BMI Tools</p></footer>
</body>
</html>
"""

def to_faq_html(items):
    out = ['<section class="faq"><h2>BMI Calculator FAQs</h2>']
    for q, a in items:
        out.append(f"<div class='faq-item'><h3>{q}</h3><p>{a}</p></div>")
    out.append("</section>")
    return "\\n".join(out)

def faq_schema(items):
    ent = [{
        "@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}
    } for q,a in items]
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":ent}

def calc_schema(title, url):
    return {
      "@context":"https://schema.org",
      "@type":"WebApplication",
      "name": title,
      "applicationCategory":"Calculator",
      "operatingSystem":"All",
      "url": url,
      "offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}
    }

def inject_schema(html, *objs):
    scripts = "".join([f'<script type="application/ld+json">{{json}}</script>'.replace("{json}", json.dumps(o, ensure_ascii=False)) for o in objs])
    return re.sub(r"</head>", scripts + "\\n</head>", html, flags=re.IGNORECASE)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--content-dir", required=True, help="generated_content folder with *.json")
    ap.add_argument("--outdir", default="out_pages")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    year = datetime.date.today().year
    for fname in os.listdir(args.content_dir):
        if not fname.endswith(".json"): continue
        data = json.load(open(os.path.join(args.content_dir, fname), encoding="utf-8"))
        slug = data["slug"]
        lang = data.get("language","en")
        topic = data.get("topic","BMI")
        # Very simple parsing of FAQ: expect three Q/A pairs in plain text; adjust as needed
        # Here we assume content_generator returned lines prefixed with Q: / A:
        # If not, you can parse differently.
        faq_pairs = []
        for line in data["faq"].splitlines():
            line = line.strip("- ").strip()
            if not line: continue
            if "?" in line and not line.lower().startswith("a:"):
                q = line
                faq_pairs.append([q, ""])
            elif faq_pairs:
                faq_pairs[-1][1] += (" " + line)
        faq_pairs = [tuple(p) for p in faq_pairs if p[0] and p[1]] or [
            ("How do I use this BMI calculator?", "Enter your weight and height, choose units, and press Calculate."),
            ("Is BMI accurate for athletes?", "BMI does not differentiate muscle and fat; athletes may read high."),
            ("What is a healthy BMI range?", "Most adults: 18.5–24.9 healthy, 25.0–29.9 overweight, 30.0+ obesity.")
        ]

        title = f"{topic} Calculator"
        h1 = title
        description = (data.get("intro") or f"{topic} calculator and guide.")[:155]
        html = TEMPLATE.format(
            lang=lang, title=title, description=description,
            slug=slug, h1=h1, intro=data.get("intro",""),
            faq_html=to_faq_html(faq_pairs), year=year
        )
        html = inject_schema(html, faq_schema(faq_pairs), calc_schema(title, f"/{slug}.html"))
        out_path = os.path.join(args.outdir, f"{slug}.html")
        open(out_path, "w", encoding="utf-8").write(html)
    print("Pages generated into", args.outdir)

if __name__ == "__main__":
    main()
