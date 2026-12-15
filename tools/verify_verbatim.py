#!/usr/bin/env python3
"""Prove that every sentence rendered on the site is Christine's, verbatim.

Strips markup from index.html and en/index.html, removes anything inside a .ph placeholder,
then checks each remaining line against the source documents.
"""
import re, html as _html
from pathlib import Path
from extract import paragraphs

ROOT = Path(__file__).resolve().parent.parent

source = []
for doc in ("Was.docx", "Wer.docx", "Wie.docx", "Werte.docx", "Referenz.docx",
            "Referenz-Paula.txt"):
    source += paragraphs(doc)
corpus = "\n".join(source)

# Not her prose. Imported from the generator so the two can never drift apart:
# anything the page shows that is not in her documents must be declared there.
from build_index import (UI, UI_EN, CHROME_DE, VALUES_EN, LANG_NAMES,
                         TIMELINE, QUALS, PAULA_SITE)

COMMON = {
    "Christine Clausing", "CC Coaching & Consulting",
    "Coaching & Consulting",   # the brand name, second row of the cover
    "christine@cc-coaching.net", "© 2026 Christine Clausing", "·",
}
# Link labels after a qualification (tonkraft.net, ...): her instructions,
# declared with the link in QUALS.
COMMON.update(_link[1] for _n, _d, _link in QUALS if _link)
COMMON.add(PAULA_SITE[1])   # Paula's website, the same instruction
for _name, _code in LANG_NAMES.values():
    COMMON.update({_name, _code})

ALLOW_DE = set(UI.values()) | set(CHROME_DE.values()) | COMMON
for _year, _text in TIMELINE:
    ALLOW_DE.update({_year, _text})
for _name, _desc, _link in QUALS:
    ALLOW_DE.update({_name, _desc})

# English: the proposed labels (PENDING her approval - see UI_EN), the value
# names the client supplied, and her clients' German references quoted as-is.
ALLOW_EN = set(UI_EN.values()) | set(VALUES_EN) | COMMON


def lines_of(path):
    html = path.read_text(encoding="utf-8")
    # Drop head, scripts, svg, and every placeholder span.
    body = html.split("<body>", 1)[1]
    body = re.sub(r"<script.*?</script>", " ", body, flags=re.S)
    body = re.sub(r"<svg.*?</svg>", " ", body, flags=re.S)
    body = re.sub(r'<span class="ph[^"]*">.*?</span>\s*(?:<span class="ph__hint">.*?</span>)?',
                  " ", body, flags=re.S)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    text = _html.unescape(re.sub(r"<[^>]+>", "\n", body))
    return [l.strip() for l in text.split("\n") if l.strip()]


failed = False
for rel, allow in (("index.html", ALLOW_DE), ("en/index.html", ALLOW_EN)):
    lines = lines_of(ROOT / rel)
    missing = []
    for line in lines:
        if line in allow or line.startswith(("[ Platzhalter", "[ Placeholder")) or len(line) < 3:
            continue
        if line not in corpus:
            missing.append(line)
    print(f"{rel}")
    print(f"  lines checked : {len(lines)}")
    print(f"  not verbatim  : {len(missing)}")
    for m in missing:
        print("     NOT IN SOURCE >>", m[:120])
    failed |= bool(missing)

print("\nRESULT:", "FAIL" if failed else "PASS - every sentence is verbatim")
