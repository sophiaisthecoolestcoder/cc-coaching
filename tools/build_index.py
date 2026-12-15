#!/usr/bin/env python3
"""Generate index.html (German) and en/index.html (English) from Christine's
.docx files.

RULE: every word of body content is inserted verbatim from content/source/.
Anything that is not her text is wrapped in a .ph placeholder. Do not type
her prose into this file - read it from the documents.

Run:  cd tools && python3 build_index.py
"""
from pathlib import Path
from extract import paragraphs, esc

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# APPROVED INTERFACE LABELS
#
# These are NOT Christine's prose. They are navigation and button labels that
# she approved explicitly. Nothing may be added here without her say-so, and
# anything added here must also be listed in tools/verify_verbatim.py so the
# verbatim check stays honest about what is hers and what is not.
# ---------------------------------------------------------------------------
UI = {
    "btn_mehr":           "Mehr erfahren",
    "footer_kontakt":     "Kontakt",
    "footer_uebersicht":  "Übersicht",
    "footer_rechtliches": "Rechtliches",
    # Section headings she approved. "Grundtonbestimmung" and "Kontakt" are
    # words from her own text; "Ausbildung" is not, and is used only with
    # her explicit sign-off.
    "h_grundton":         "Grundtonbestimmung",
    "h_kontakt":          "Kontakt",
    "h_ausbildung":       "Ausbildung",
    "h_kontakt_lang":     "Schreiben Sie mir",
    "hero_eyebrow":       "Christine Clausing \u00b7 Einzelcoaching",
    "img_alt":            "Christine Clausing",
}

# Written by the assistant, not by her, and restored at her explicit request.
# Kept here rather than inline so that everything that is not hers is visible
# in one place.
TIMELINE = [
    ("1964 \u00b7 M\u00fcnchen",
     "Geboren als \u201eM\u00fcnchner Kindl\u201c. Studium der Betriebswirtschaft, Diplom-Kauffrau"),
    ("1991 \u00b7 Berlin",
     "Referentin, sp\u00e4ter stellvertretende Abteilungsleiterin im Direktorat Abwicklung der Treuhandanstalt"),
    ("1993 \u00b7 Spreewald",
     "Aufbau des Hotels \u201eZur Bleiche\u201c - heute unter den 100 besten Hotels Europas"),
    ("Heute",
     "Einzelcoaching und Beratung. Kuratorin der Spreew\u00e4lder Kulturstiftung"),
]

# Which of her Wer.docx paragraphs unfold under which timeline entry
# (instruction of 2026-12-15). Indices into WER; every paragraph after the
# heading appears exactly once, whole and in her order.
TIMELINE_FULL = [[1], [], [2, 3], [4, 5, 6, 7]]

# No full stop at the end of timeline and qualification lines, and
# "SaMa Sonologin" with a space plus the tonkraft.net link: her instructions
# of 2026-12-14; the intraactplus.de and spreewaelder-kulturstiftung.de
# links: instructions of 2026-12-15.
# Third field: optional link shown after the name.
# The words of the meta description and link preview (instruction of
# 2026-12-15), joined with " · ".
META_TERMS = ("Christine Clausing", "Coaching & Consulting", "Einzelcoaching")

QUALS = [
    ("Diplom-Kauffrau",
     "Studium der Betriebswirtschaftslehre, M\u00fcnchen", None),
    ("Ausgebildeter Business-Coach",
     "Coaching-Ausbildung mit Schwerpunkt auf beruflicher Entwicklung", None),
    ("SaMa Sonologin",
     "Grundtonbestimmung nach dem Nadabrahma-System von Vemu Mukunda. Mitglied im Institut f\u00fcr Tonkraft",
     ("https://tonkraft.net", "tonkraft.net")),
    ("Intraact-Konzept",
     "Verhaltenstherapeutischer Ansatz mit dem Fokus auf Bindung und Beziehung",
     ("https://www.intraactplus.de", "intraactplus.de")),
    ("Kuratorin der Spreew\u00e4lder Kulturstiftung",
     "Ehrenamtliches Engagement f\u00fcr Kultur und Region",
     ("https://www.spreewaelder-kulturstiftung.de", "spreewaelder-kulturstiftung.de")),
]


# ---------------------------------------------------------------------------
# ENGLISH
#
# She has written no English copy yet. Every paragraph of hers therefore
# appears on /en/ as a visible placeholder - translating her prose would be
# writing it, which rule zero forbids.
#
# VALUES_EN: the English names of her five values, supplied by the client on
# 2026-12-14, in the order of her German sentence in Werte.docx. Kept exactly
# as given, lower case included.
VALUES_EN = ["truth", "right conduct", "peace", "love", "nonviolence"]

# UI_EN: interface labels PROPOSED by the assistant on 2026-12-14 and
# PENDING Christine's approval. The client chose "propose and mark as
# pending" over placeholders. en/index.html stays noindex until she signs
# these off. Terms of her method ("Grundtonbestimmung") are not proposed -
# they stay placeholders until she names them herself.
UI_EN = {
    "btn_mehr":           "Learn more",
    "footer_kontakt":     "Contact",
    "footer_uebersicht":  "Overview",
    "footer_rechtliches": "Legal",
    "h_ausbildung":       "Training",
    "h_kontakt_lang":     "Write to me",
    "hero_eyebrow":       "Christine Clausing · Individual coaching",
    "img_alt":            "Christine Clausing",
    "skip":               "Skip to content",
    "menu":               "Menu",
    "menu_close":         "Close menu",
    "nav_label":          "Main navigation",
    "lang_label":         "Language",
    "nav_was":            "What",
    "nav_wer":            "Who",
    "nav_wie":            "How",
    "nav_werte":          "Values",
    "nav_ref":            "References",
    "impressum":          "Legal notice",
    "datenschutz":        "Privacy policy",
}

# The German page's chrome. Not prose; listed so both languages are built by
# the same code. verify_verbatim.py already allows every one of these.
CHROME_DE = {
    "skip": "Zum Inhalt springen", "menu": "Menü", "menu_close": "Menü schließen",
    "nav_label": "Hauptnavigation", "lang_label": "Sprache",
    "nav_was": "Was", "nav_wer": "Wer", "nav_wie": "Wie", "nav_werte": "Werte",
    "nav_ref": "Referenzen",
    "impressum": "Impressum", "datenschutz": "Datenschutzerklärung",
}

# Language switch: the language's own name and its code. Not prose.
LANG_NAMES = {"de": ("Deutsch", "DE"), "en": ("English", "EN")}
SITE = "https://cc-coaching.net/"


WAS   = paragraphs("Was.docx")
WER   = paragraphs("Wer.docx")
WIE   = paragraphs("Wie.docx")
WERTE = paragraphs("Werte.docx")
REF   = paragraphs("Referenz.docx")
PAULA = paragraphs("Referenz-Paula.txt")


def ph(label, hint=None, block=False, lang="de"):
    cls = "ph ph--block" if block else "ph"
    word = "Placeholder" if lang == "en" else "Platzhalter"
    h = f'<span class="ph__hint">{esc(hint)}</span>' if hint else ""
    return f'<span class="{cls}">[ {word}: {esc(label)} ]{h}</span>'


def paras(items, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "\n".join(f"        <p{c}>{esc(p)}</p>" for p in items)


# Linkify only - the visible characters stay exactly as she wrote them.
def linkify(s):
    s = esc(s)
    s = s.replace("christine@cc-coaching.net",
                  '<a href="mailto:christine@cc-coaching.net">christine@cc-coaching.net</a>')
    s = s.replace("www.tonkraft.net",
                  '<a href="https://www.tonkraft.net" rel="noopener">www.tonkraft.net</a>')
    return s


# Her five values are one sentence in Werte.docx. Splitting it into lines is a
# layout choice she asked for; the words are taken straight out of her sentence
# and their capitalisation is left exactly as she wrote it ("richtiges Handeln"
# stays lower case).
VALUES = [v.strip() for v in WERTE[3].rstrip(".").split(",")]
assert len(VALUES) == 5, "expected five values in Werte.docx"
for _v in VALUES:
    assert _v in WERTE[3], "each value must come from her sentence"
assert len(VALUES_EN) == len(VALUES), "one English name per value"

# ---------------------------------------------------------------- hero
# "Es geht mir um den Menschen. Immer." was tried as a claim and rejected as
# too strong for a single sentence; it stays where she wrote it, at the end
# of Wer.docx. Both lines below are taken word for word out of Was.docx[1];
# the assertions fail the build if either stops matching her document.
HERO_H1 = "Ich begleite, berate und unterstütze Menschen in ihrer Entwicklung."
HERO_LEAD = ("Der berufliche Aspekt steht oft im Vordergrund, das Private darf dabei "
             "nicht außen vor bleiben.")
# Her heading REF[0] is "Referenzen Grundtonbestimmung"; the page shows
# only "Referenzen" (her nav label): instruction of 2026-12-15.
assert REF[0] == "Referenzen Grundtonbestimmung", "Referenz heading changed"
# First reference: only the full name from REF[1] "Charlotte Dörken, <date>";
# the first-name line REF[4] and the date are left out: instruction of
# 2026-12-15.
assert REF[4] == "Charlotte" and REF[1].startswith("Charlotte Dörken,"), "Charlotte attribution moved"
REF_CHARLOTTE = REF[1].split(",")[0]
# The second reference is Referenz.docx[9] and [10], chosen by her.
assert REF[9].startswith("Ich glaube, am meisten hängen geblieben"), "Pia reference moved"
assert REF[10].startswith("Unsere Session kam in einer sehr besonderen Phase"), "Pia reference moved"
assert REF[15] == "Pia" and REF[22] == "piaheld.com", "Pia attribution lines moved"
# Paula's reference was sent as a message, not a document; it is kept verbatim
# in Referenz-Paula.txt - two paragraphs, then her own one-line attribution.
assert len(PAULA) == 3 and PAULA[2].startswith("Paula,"), "Paula reference changed shape"
# Her website, shown like Pia's under the attribution: instruction of 2026-12-15.
PAULA_SITE = ("https://paulaschierholt.com", "paulaschierholt.com")

assert HERO_H1 in WAS[1], "hero heading must be a verbatim excerpt of Was.docx"
assert HERO_LEAD in WAS[1], "hero lead must be a verbatim excerpt of Was.docx"

IMG_SIZES = "(min-width: 56rem) 26rem, 100vw"


def build(lang):
    en = lang == "en"
    P = "../" if en else ""                       # asset path prefix
    U = UI_EN if en else UI                       # approved / pending labels
    C = UI_EN if en else CHROME_DE                # page chrome

    def her(text, label, fn=esc):
        """Her words in German; a visible placeholder in English."""
        return ph(f"English version of {label}", lang="en") if en else fn(text)

    def her_paras(items, label):
        if not en:
            return paras(items)
        return "\n".join(f"        <p>{her(t, f'{label} ¶{i}')}</p>"
                         for i, t in enumerate(items, 1))

    def h2(german_heading, nav_key):
        # Her section headings are the German words; English uses the
        # proposed nav label.
        return esc(U[nav_key]) if en else esc(german_heading)

    other = "de" if en else "en"
    other_href = "../" if en else "en/"
    own_name, own_code = LANG_NAMES[lang]
    oth_name, oth_code = LANG_NAMES[other]

    nav_items = [("was", "nav_was"), ("wer", "nav_wer"), ("wie", "nav_wie"),
                 ("werte", "nav_werte"), ("referenzen", "nav_ref")]
    nav_html = "\n".join(
        f'        <li><a class="nav__link" data-nav-link href="#{a}">{esc(C[k])}</a></li>'
        for a, k in nav_items)
    foot_nav = "\n".join(
        f'          <li><a href="#{a}">{esc(C[k])}</a></li>' for a, k in nav_items)

    # Meta description and link preview: only these three terms, for now -
    # instruction of 2026-12-15. The same on /en/ until there is English copy.
    meta_desc = esc(" · ".join(META_TERMS))
    og_title = esc(" · ".join(META_TERMS[:2]))
    og_url = SITE + ("en/" if en else "")
    og_locale = "en_GB" if en else "de_DE"

    head = f"""<!doctype html>
<html lang="{lang}" data-palette="erde">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CC</title>
<meta name="description" content="{meta_desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{og_url}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{meta_desc}">
<meta property="og:locale" content="{og_locale}">
<meta name="robots" content="noindex">
<script>document.documentElement.classList.add('js');</script>
<link rel="alternate" hreflang="de" href="{SITE}">
<link rel="alternate" hreflang="en" href="{SITE}en/">
<link rel="icon" href="{P}assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{P}assets/img/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="{P}assets/img/favicon-256.png" sizes="256x256" type="image/png">
<link rel="apple-touch-icon" href="{P}assets/img/apple-touch-icon.png">
<link rel="preload" href="{P}assets/fonts/cormorant-garamond-300-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{P}assets/fonts/inter-400-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{P}styles/fonts.css">
<link rel="stylesheet" href="{P}styles/tokens.css">
<link rel="stylesheet" href="{P}styles/base.css">
<link rel="stylesheet" href="{P}styles/layout.css">
<link rel="stylesheet" href="{P}styles/components.css">
<link rel="stylesheet" href="{P}styles/sections.css">
</head>
<body>

<a class="skip-link" href="#main">{esc(C["skip"])}</a>


"""

    hero_h1 = ph("English hero heading", lang="en") if en else esc(HERO_H1)
    cover_nav = "\n".join(
        f'        <li><a href="#{a}">{esc(C[k])}</a></li>' for a, k in nav_items)
    # The cover: header option A of design-optionen.html, chosen 2026-12-14
    # with the Erde palette. It is the first screen. With JavaScript the bar
    # (site-header--cover) is fixed on top in the cover's own colour and fades
    # in as the cover scrolls under it, while the index entries fly into the
    # bar's nav (main.js); without JavaScript it sits below the cover and sticks.
    cover = f"""
<div class="cover" id="top">
  <div class="container container--wide cover__inner">
    <p class="cover__row">Christine Clausing</p>
    <div class="cover__row cover__row--split">
      <span>Coaching &amp; Consulting</span>
      <ul class="lang-switch cover__lang" aria-label="{esc(C["lang_label"])}">
        <li><span class="lang-switch__item is-current" aria-current="page" title="{own_name}">{own_code}</span></li>
        <li><a class="lang-switch__item" href="{other_href}" hreflang="{other}" lang="{other}" title="{oth_name}" aria-label="{oth_name}">{oth_code}</a></li>
      </ul>
    </div>
    <h1 class="cover__claim">{hero_h1}</h1>
    <svg class="cover__mark" viewBox="0 0 3824 1862" aria-hidden="true" focusable="false"><use href="{P}assets/img/cc-icon.svg#cc-icon"/></svg>
    <nav class="cover__nav" aria-label="{esc(C["nav_label"])}">
      <ul>
{cover_nav}
      </ul>
    </nav>
  </div>
</div>
"""

    bar = f"""
<header class="site-header site-header--cover" data-header>
  <div class="container container--wide site-header__inner">
    <a class="logo" href="#top" aria-label="CC Coaching &amp; Consulting">
      <svg class="logo__mark" viewBox="0 0 11223 1863" width="675" height="112" aria-hidden="true" focusable="false"><use href="{P}assets/img/logo.svg#logo"/></svg>
    </a>
    <button class="nav__toggle" type="button" data-nav-open aria-expanded="false" aria-controls="hauptnavigation" aria-label="{esc(C["menu"])}">
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.25" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
    </button>
    <nav class="nav nav--overlay" id="hauptnavigation" data-nav aria-label="{esc(C["nav_label"])}">
      <button class="nav__close" type="button" data-nav-close aria-label="{esc(C["menu_close"])}">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.25" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>
      </button>
      <ul class="nav__list">
{nav_html}
      </ul>
    </nav>
    <ul class="lang-switch" aria-label="{esc(C["lang_label"])}">
      <li><span class="lang-switch__item is-current" aria-current="page" title="{own_name}">{own_code}</span></li>
      <li><a class="lang-switch__item" href="{other_href}" hreflang="{other}" lang="{other}" title="{oth_name}" aria-label="{oth_name}">{oth_code}</a></li>
    </ul>
  </div>
</header>

<main id="main">
"""

    portrait = f"""
        <figure class="portrait">
          <picture>
            <source type="image/webp" sizes="{IMG_SIZES}"
                    srcset="{P}assets/img/christine-600.webp 600w, {P}assets/img/christine-1200.webp 1200w">
            <img src="{P}assets/img/christine-1200.jpg" sizes="{IMG_SIZES}"
                 srcset="{P}assets/img/christine-600.jpg 600w, {P}assets/img/christine-1200.jpg 1200w"
                 alt="{esc(U["img_alt"])}" width="1200" height="1600" loading="lazy">
          </picture>
        </figure>"""

    was = f"""
  <section class="section section--alt" id="was">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{h2(WAS[0], "nav_was")}</h2>
      </div>
      <div class="prose" data-reveal>
{her_paras(WAS[1:], "Was.docx")}
      </div>
    </div>
  </section>
"""

    _used = [i for full in TIMELINE_FULL for i in full]
    assert len(TIMELINE_FULL) == len(TIMELINE)
    assert _used == list(range(1, len(WER))), "each Wer paragraph once, in order"

    def timeline_full(idx):
        if not idx:
            return ""
        body = "\n".join("    " + line for line in
                         (paras([WER[i] for i in idx]) if not en else "\n".join(
                             f"        <p>{her(WER[i], f'Wer.docx ¶{i}')}</p>" for i in idx)).split("\n"))
        return (f'\n          <details class="timeline__more">\n'
                f'            <summary>{esc(U["btn_mehr"])}</summary>\n'
                f'            <div class="timeline__full prose">\n{body}\n'
                f'            </div>\n'
                f'          </details>')

    timeline_items = "\n".join(
        f'        <li class="timeline__item">\n'
        f'          <span class="timeline__year">{her(y, "timeline year") if en else esc(y)}</span>\n'
        f'          <p>{her(t, "timeline entry")}</p>{timeline_full(full)}\n'
        f'        </li>'
        for (y, t), full in zip(TIMELINE, TIMELINE_FULL)
    )
    wer = f"""
  <section class="section" id="wer">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{h2(WER[0], "nav_wer")}</h2>{portrait}
      </div>
      <ol class="timeline" data-reveal>
{timeline_items}
      </ol>
    </div>
  </section>
"""

    def qual_item(n, d, link):
        a = (f'\n            <a class="qual__link" href="{link[0]}" rel="noopener">{esc(link[1])}</a>'
             if link else "")
        return (f'        <li class="qual">\n'
                f'          <div class="qual__head">\n'
                f'            <h3 class="qual__name">{her(n, "qualification")}</h3>{a}\n'
                f'          </div>\n'
                f'          <p class="qual__note">{her(d, "qualification note")}</p>\n'
                f'        </li>')
    qual_items = "\n".join(qual_item(*q) for q in QUALS)
    quals = f"""
  <section class="section section--alt" id="qualifikationen">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{esc(U["h_ausbildung"])}</h2>
      </div>
      <ul class="quals" style="max-width: var(--w-prose);" data-reveal>
{qual_items}
      </ul>
    </div>
  </section>
"""

    wie = f"""
  <section class="section" id="wie">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{h2(WIE[0], "nav_wie")}</h2>
      </div>
      <div class="prose" data-reveal>
        <p>{her(WIE[1], "Wie.docx ¶1")}</p>
        <p>{her(WIE[2], "Wie.docx ¶2", linkify)}</p>
      </div>
    </div>
  </section>
"""

    grundton = ph("English name for Grundtonbestimmung", lang="en") if en else esc(UI["h_grundton"])
    ablauf = f"""
  <section class="section section--alt" id="ablauf">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{grundton}</h2>
      </div>
      <div class="prose" data-reveal>
        <p>{her(WIE[4], "Wie.docx ¶4")}</p>
      </div>
      <blockquote class="pullquote" data-reveal>{her(WIE[5], "Wie.docx ¶5")}</blockquote>
    </div>
  </section>
"""

    value_items = "\n".join(
        f'        <li class="values__item">{esc(v)}</li>'
        for v in (VALUES_EN if en else VALUES))
    werte = f"""
  <section class="section" id="werte">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{h2(WERTE[0], "nav_werte")}</h2>
      </div>
      <div class="prose" data-reveal>
        <p>{her(WERTE[1], "Werte.docx ¶1")}</p>
        <p>{her(WERTE[2], "Werte.docx ¶2")}</p>
      </div>
      <ul class="values" style="margin-top: var(--sp-7); max-width: var(--w-prose);" data-reveal>
{value_items}
      </ul>
      <div class="prose" data-reveal>
        <p>{her(WERTE[4], "Werte.docx ¶4")}</p>
      </div>
    </div>
  </section>
"""

    # The references are her clients' own words. On /en/ they stay in the
    # original German, marked lang="de" - quoting is not translating.
    q = ' lang="de"' if en else ""
    ref = f"""
  <section class="section section--alt" id="referenzen">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{h2(CHROME_DE["nav_ref"], "nav_ref")}</h2>
      </div>
      <div class="testimonials" style="max-width: var(--w-prose);">
        <blockquote class="quote"{q} data-reveal>
          <p class="quote__text">{esc(REF[2])}</p>
          <p class="quote__text">{esc(REF[3])}</p>
          <cite class="testimonial__meta"><span>{esc(REF_CHARLOTTE)}</span></cite>
        </blockquote>
        <blockquote class="quote"{q} data-reveal>
          <p class="quote__text">{esc(REF[9])}</p>
          <p class="quote__text">{esc(REF[10])}</p>
          <cite class="testimonial__meta">
            <span>{esc(REF[15])}</span>
            <span><a href="https://piaheld.com" rel="noopener">{esc(REF[22])}</a></span>
          </cite>
        </blockquote>
        <blockquote class="quote"{q} data-reveal>
          <p class="quote__text">{esc(PAULA[0])}</p>
          <p class="quote__text">{esc(PAULA[1])}</p>
          <cite class="testimonial__meta">
            <span>{esc(PAULA[2])}</span>
            <span><a href="{PAULA_SITE[0]}" rel="noopener">{esc(PAULA_SITE[1])}</a></span>
          </cite>
        </blockquote>
      </div>
    </div>
  </section>
"""

    kontakt = f"""
  <section class="section" id="kontakt">
    <div class="container container--wide section__grid">
      <div class="section-head" data-reveal>
        <h2>{esc(U["h_kontakt_lang"])}</h2>
      </div>
      <div class="prose" data-reveal>
        <p>{her(WIE[3], "Wie.docx ¶3", linkify)}</p>
      </div>
    </div>
  </section>
"""

    # The legal pages exist in German only; /en/ links to them with hreflang.
    legal_hl = ' hreflang="de"' if en else ""
    foot = f"""
</main>

<footer class="site-footer">
  <div class="container container--wide">
    <div class="grid grid--3">
      <div>
        <span class="site-footer__title">{esc(U["footer_kontakt"])}</span>
        <ul class="site-footer__list stack stack--sm">
          <li>Christine Clausing</li>
          <li><a href="mailto:christine@cc-coaching.net">christine@cc-coaching.net</a></li>
        </ul>
      </div>
      <div>
        <span class="site-footer__title">{esc(U["footer_uebersicht"])}</span>
        <ul class="site-footer__list stack stack--sm">
{foot_nav}
        </ul>
      </div>
      <div>
        <span class="site-footer__title">{esc(U["footer_rechtliches"])}</span>
        <ul class="site-footer__list stack stack--sm">
          <li><a href="{P}impressum.html"{legal_hl}>{esc(C["impressum"])}</a></li>
          <li><a href="{P}datenschutz.html"{legal_hl}>{esc(C["datenschutz"])}</a></li>
        </ul>
      </div>
    </div>
    <div class="site-footer__bottom">
      <span>© 2026 Christine Clausing</span>
    </div>
  </div>
</footer>

<script src="{P}scripts/main.js" defer></script>
</body>
</html>
"""
    return head + cover + bar + was + wer + quals + wie + ablauf + werte + ref + kontakt + foot


OUTPUTS = {"de": ROOT / "index.html", "en": ROOT / "en" / "index.html"}

if __name__ == "__main__":
    for lang, path in OUTPUTS.items():
        path.parent.mkdir(exist_ok=True)
        page = build(lang)
        path.write_text(page, encoding="utf-8")
        print(f"{path.relative_to(ROOT)} written - {len(page.splitlines())} lines")
    # Cache-busting ?v= stamps on CSS, JS and SVG references (all pages).
    import stamp_assets
    stamp_assets.main()
