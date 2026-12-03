#!/usr/bin/env python3
"""Render one page in es/ca/en without writing site/ (fails on any marker without 3 segments).
Usage: python3 tools/i18n/check_page.py page.html [--show-en]"""
import importlib.util, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
s = importlib.util.spec_from_file_location("build", ROOT / "tools/build.py"); b = importlib.util.module_from_spec(s); s.loader.exec_module(b)
page = sys.argv[1]
src = (ROOT / "src/pages" / page).read_text()
for lang in b.LANGS:
    out = b.render(src, lang, page)
    if lang == "en" and "--show-en" in sys.argv:
        print(out)
print(f"{page}: es/ca/en render OK")
