#!/usr/bin/env python3
"""Stamp every stylesheet, script and SVG reference in the public pages with
a short hash of the file's content: styles/base.css -> styles/base.css?v=1a2b3c4d.

The server lets browsers keep CSS and JS for a week (.htaccess). Without the
stamp a returning visitor - phones especially - gets the new HTML with the old
styles and scripts, and the page falls apart. With it, any changed file has a
new address and is fetched fresh; unchanged files stay cached.

Run by build_index.py after it writes the pages, and by deploy.sh before every
upload (impressum.html and datenschutz.html are written by hand). Only the
?v=... part of the references is touched.
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ["index.html", "en/index.html", "impressum.html", "datenschutz.html"]

# href="…styles/x.css", src="…scripts/x.js", href="…assets/img/x.svg#id",
# with or without an existing ?v= stamp.
REF = re.compile(r'((?:href|src)=")((?:\.\./)?)'
                 r'((?:styles|scripts|assets/img)/[\w./-]+?\.(?:css|js|svg))'
                 r'(?:\?v=[0-9a-f]+)?([#"])')


def digest(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()[:8]


def stamp(page):
    path = ROOT / page
    html = path.read_text(encoding="utf-8")

    def sub(m):
        attr, up, rel, end = m.groups()
        if not (ROOT / rel).is_file():
            return m.group(0)
        return f"{attr}{up}{rel}?v={digest(rel)}{end}"

    new = REF.sub(sub, html)
    if new != html:
        path.write_text(new, encoding="utf-8")
        return True
    return False


def main():
    changed = [p for p in PAGES if (ROOT / p).is_file() and stamp(p)]
    print("stamped: " + (", ".join(changed) if changed else "nothing changed"))


if __name__ == "__main__":
    main()
