#!/usr/bin/env python3
"""
content_generator.py
Generate long-tail content (FAQs, intro/outro) for calculator pages using OpenAI API.
- Provide a CSV with columns: slug, page_type, language, topic
- Writes JSON files with generated content per slug.
"""
import os, csv, json, argparse
from datetime import date

# pip install openai>=1.0.0
from openai import OpenAI

DEFAULT_PROMPT_FAQ = "Write 3 concise, SEO-optimized FAQs (Q/A) for a {topic} calculator in {language}. Keep each answer under 90 words."
DEFAULT_PROMPT_INTRO = "Write a 120-word helpful introduction for a {topic} calculator page in {language}. Start with the main keyword naturally."

def generate(client, prompt, model="gpt-4o-mini"):
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role":"system","content":"You write concise, factual website copy."},
                  {"role":"user","content":prompt}]
    )
    return resp.choices[0].message.content.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True, help="input CSV with slug,page_type,language,topic")
    ap.add_argument("--outdir", default="generated_content", help="output directory")
    ap.add_argument("--model", default="gpt-4o-mini")
    args = ap.parse_args()

    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    os.makedirs(args.outdir, exist_ok=True)

    with open(args.csv, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            slug = row["slug"]
            language = row.get("language","en")
            topic = row.get("topic","BMI")
            faq_prompt = DEFAULT_PROMPT_FAQ.format(topic=topic, language=language)
            intro_prompt = DEFAULT_PROMPT_INTRO.format(topic=topic, language=language)
            data = {
                "date": str(date.today()),
                "slug": slug,
                "language": language,
                "topic": topic,
                "faq": generate(client, faq_prompt, model=args.model),
                "intro": generate(client, intro_prompt, model=args.model),
            }
            with open(os.path.join(args.outdir, f"{slug}.json"), "w", encoding="utf-8") as out:
                json.dump(data, out, ensure_ascii=False, indent=2)
    print("Done. See", args.outdir)

if __name__ == "__main__":
    main()
