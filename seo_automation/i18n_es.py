import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "es"
DEST.mkdir(exist_ok=True)

def translate_stub(s: str) -> str:
    s = s.replace("BMI Calculator", "Calculadora IMC")
    s = s.replace("Body Fat", "Grasa Corporal")
    s = s.replace("Health Tips", "Consejos de Salud")
    s = s.replace("Contact", "Contacto")
    s = s.replace("About", "Acerca de")
    s = s.replace("Blog", "Blog")
    return s

def main():
    for path in ROOT.glob("*.html"):
        name = path.name
        text = path.read_text(encoding="utf-8", errors="ignore")
        # Point canonical to /es/ on the Spanish copy
        text = re.sub(r'href="https://bmibody\.com/([^"]*)"', r'href="https://bmibody.com/es/\1"', text)
        text = translate_stub(text)
        (DEST / name).write_text(text, encoding="utf-8")

if __name__=="__main__":
    main()
