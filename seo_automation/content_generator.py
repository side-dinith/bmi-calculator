import os, json, requests

# Free model via OpenRouter (optional). If not set, we use safe templates.
MODEL = os.getenv("LLM_MODEL", "deepseek/deepseek-r1:free")
OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def template_faqs(topic, name):
    return [
        {"question": f"How do I use the {name}?", "answer": f"Enter your values, choose units, and calculate. The {name.lower()} shows results instantly."},
        {"question": "Is this accurate?", "answer": "It’s an estimate for general guidance. Athletes and special populations may need additional measures."},
        {"question": "What’s a healthy range?", "answer": "Ranges vary by age and sex. Use multiple metrics for context and consult a professional if needed."}
    ]

def ai_generate_faqs(topic, name):
    if not OPENROUTER_KEY:
        return template_faqs(topic, name)
    prompt = f"Generate 3 concise FAQs with answers (<=80 words each) for a {name} page about {topic}. Return JSON list with keys: question, answer."
    headers = {"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type":"application/json"}
    data = {"model": MODEL, "messages":[{"role":"user","content":prompt}], "temperature":0.3}
    r = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=60)
    r.raise_for_status()
    txt = r.json()["choices"][0]["message"]["content"]
    try:
        out = json.loads(txt)
        if isinstance(out, list) and out and "question" in out[0]: return out
    except Exception:
        pass
    return template_faqs(topic, name)

def ai_intro_paragraph(name):
    if not OPENROUTER_KEY:
        return f"Use this {name.lower()} to get instant results. Free, fast, and privacy‑friendly."
    prompt = f"Write a 60–80 word intro for a {name} page. Simple, friendly, non‑medical tone."
    headers = {"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type":"application/json"}
    data = {"model": MODEL, "messages":[{"role":"user","content":prompt}], "temperature":0.5}
    r = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()
