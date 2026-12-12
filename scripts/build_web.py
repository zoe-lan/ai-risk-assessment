"""Builds web/index.html from web/template.html + web/engine.js + rules/rules.json.

Run after editing the rules:  python scripts/build_web.py
The web version and the Streamlit version then use identical rules.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
template = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
engine = (ROOT / "web" / "engine.js").read_text(encoding="utf-8")
rules = json.loads((ROOT / "rules" / "rules.json").read_text(encoding="utf-8"))
rules_json = json.dumps(rules, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
assert "</script" not in engine.lower()
html = template.replace("__RULES_JSON__", rules_json).replace("/*__ENGINE__*/", engine)
(ROOT / "web" / "index.html").write_text(html, encoding="utf-8")
print(f"web/index.html written ({len(html) / 1024:.0f} KB)")
