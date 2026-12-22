"""Generate static HTML per Bible chapter for public search indexing.

Problem: rhemabibles.com is a Flutter web app that renders the whole UI
into a <canvas>. Google, Bing, and LLM crawlers cannot index the verse
text inside a canvas, so searches like "Joel 2:25" don't surface the
site. Fix: emit one static, semantic-HTML page per chapter that Google
CAN index, keyed at web/bible/{book-slug}/{chapter}/index.html. Each
page carries the full chapter text, per-verse <span id="vN"> anchors
(so /bible/joel/2/#v25 deep-links to Joel 2:25), meta tags, and JSON-LD
structured data. The page also links to the Flutter reader via
`?book=X&chapter=Y&verse=Z` so a user clicking a Google result can jump
straight into the app.

Regenerate on demand:
    python3 scripts/build_bible_seo.py

Output:
    web/bible/index.html                       — book index
    web/bible/{slug}/index.html                — chapter index per book
    web/bible/{slug}/{ch}/index.html           — chapter page × 1189
    web/sitemap.xml                            — regenerated with all URLs

Data source: assets/bibles/kjv/*.json — flat list of
    {type, chapterNumber, verseNumber, value}
"""

from __future__ import annotations

import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KJV_DIR = ROOT / "assets" / "bibles" / "kjv"
OUT_ROOT = ROOT / "web" / "bible"
SITEMAP = ROOT / "web" / "sitemap.xml"

SITE = "https://rhemabibles.com"

# ── Book display + slug + testament + Old-Testament ordering ──────────
BOOKS = [
    # (filename stem, display name, slug, testament, canonical position)
    ("genesis", "Genesis", "genesis", "OT"),
    ("exodus", "Exodus", "exodus", "OT"),
    ("leviticus", "Leviticus", "leviticus", "OT"),
    ("numbers", "Numbers", "numbers", "OT"),
    ("deuteronomy", "Deuteronomy", "deuteronomy", "OT"),
    ("joshua", "Joshua", "joshua", "OT"),
    ("judges", "Judges", "judges", "OT"),
    ("ruth", "Ruth", "ruth", "OT"),
    ("1samuel", "1 Samuel", "1-samuel", "OT"),
    ("2samuel", "2 Samuel", "2-samuel", "OT"),
    ("1kings", "1 Kings", "1-kings", "OT"),
    ("2kings", "2 Kings", "2-kings", "OT"),
    ("1chronicles", "1 Chronicles", "1-chronicles", "OT"),
    ("2chronicles", "2 Chronicles", "2-chronicles", "OT"),
    ("ezra", "Ezra", "ezra", "OT"),
    ("nehemiah", "Nehemiah", "nehemiah", "OT"),
    ("esther", "Esther", "esther", "OT"),
    ("job", "Job", "job", "OT"),
    ("psalms", "Psalms", "psalms", "OT"),
    ("proverbs", "Proverbs", "proverbs", "OT"),
    ("ecclesiastes", "Ecclesiastes", "ecclesiastes", "OT"),
    ("songofsolomon", "Song of Solomon", "song-of-solomon", "OT"),
    ("isaiah", "Isaiah", "isaiah", "OT"),
    ("jeremiah", "Jeremiah", "jeremiah", "OT"),
    ("lamentations", "Lamentations", "lamentations", "OT"),
    ("ezekiel", "Ezekiel", "ezekiel", "OT"),
    ("daniel", "Daniel", "daniel", "OT"),
    ("hosea", "Hosea", "hosea", "OT"),
    ("joel", "Joel", "joel", "OT"),
    ("amos", "Amos", "amos", "OT"),
    ("obadiah", "Obadiah", "obadiah", "OT"),
    ("jonah", "Jonah", "jonah", "OT"),
    ("micah", "Micah", "micah", "OT"),
    ("nahum", "Nahum", "nahum", "OT"),
    ("habakkuk", "Habakkuk", "habakkuk", "OT"),
    ("zephaniah", "Zephaniah", "zephaniah", "OT"),
    ("haggai", "Haggai", "haggai", "OT"),
    ("zechariah", "Zechariah", "zechariah", "OT"),
    ("malachi", "Malachi", "malachi", "OT"),
    ("matthew", "Matthew", "matthew", "NT"),
    ("mark", "Mark", "mark", "NT"),
    ("luke", "Luke", "luke", "NT"),
    ("john", "John", "john", "NT"),
    ("acts", "Acts", "acts", "NT"),
    ("romans", "Romans", "romans", "NT"),
    ("1corinthians", "1 Corinthians", "1-corinthians", "NT"),
    ("2corinthians", "2 Corinthians", "2-corinthians", "NT"),
    ("galatians", "Galatians", "galatians", "NT"),
    ("ephesians", "Ephesians", "ephesians", "NT"),
    ("philippians", "Philippians", "philippians", "NT"),
    ("colossians", "Colossians", "colossians", "NT"),
    ("1thessalonians", "1 Thessalonians", "1-thessalonians", "NT"),
    ("2thessalonians", "2 Thessalonians", "2-thessalonians", "NT"),
    ("1timothy", "1 Timothy", "1-timothy", "NT"),
    ("2timothy", "2 Timothy", "2-timothy", "NT"),
    ("titus", "Titus", "titus", "NT"),
    ("philemon", "Philemon", "philemon", "NT"),
    ("hebrews", "Hebrews", "hebrews", "NT"),
    ("james", "James", "james", "NT"),
    ("1peter", "1 Peter", "1-peter", "NT"),
    ("2peter", "2 Peter", "2-peter", "NT"),
    ("1john", "1 John", "1-john", "NT"),
    ("2john", "2 John", "2-john", "NT"),
    ("3john", "3 John", "3-john", "NT"),
    ("jude", "Jude", "jude", "NT"),
    ("revelation", "Revelation", "revelation", "NT"),
]


BASE_CSS = """
:root {
  /* Palette warmed Oct 2026 to match the app's refreshed theme —
     surfaces shift a few degrees warmer so the SEO chapter pages
     feel like the same product as the Flutter app, not a utility
     fallback. */
  --gold: #D4A843;
  --gold-deep: #A07B28;
  --parchment: #FBF2DF;
  --cream: #FFF4D6;
  --brown: #5D4037;
  --brown-deep: #4A2C1F;
  --brown-mid: #8D6E63;
}
* { box-sizing: border-box; }
/* Typographic signature kit (Dec 2026): oldstyle figures, real
   ligatures, discretionary ligatures, kerning on globally. Literata
   is the body face across Flutter + web (the Google Fonts face Google
   Books commissioned for long-form reading); Cormorant Garamond
   remains the display face. Two families, two jobs. */
html, body { margin: 0; padding: 0; background: var(--parchment); color: var(--brown-deep); font-family: 'Literata', Georgia, 'Times New Roman', serif; line-height: 1.6; font-feature-settings: 'onum' 1, 'liga' 1, 'dlig' 1, 'kern' 1; text-rendering: optimizeLegibility; font-optical-sizing: auto; }
/* Demoted the dark-brown nav band to a thin parchment bar so the
   chapter H1 is the first thing the eye catches (hierarchy review:
   the chapter page previously stacked 5 anchors above scripture).
   Brand stays legible via the SVG mark; nav links sit quietly in
   brown. */
header { background: var(--parchment); color: var(--brown-deep); padding: 10px 20px; border-bottom: 1px solid rgba(160,123,40,0.3); display: flex; align-items: center; gap: 20px; flex-wrap: wrap; }
header .brand { color: var(--brown-deep); text-decoration: none; font-weight: 700; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 20px; letter-spacing: 0.3px; margin-right: auto; display: inline-flex; align-items: center; }
header .brand svg { color: var(--gold-deep); }
header .brand:hover { color: var(--gold-deep); }
header .nav-link { color: var(--brown); text-decoration: none; font-family: 'Literata', Georgia, serif; font-size: 13px; font-weight: 500; letter-spacing: 0.2px; padding: 4px 2px; border-bottom: 1px solid transparent; transition: border-color 0.15s, color 0.15s; }
header .nav-link:hover { color: var(--gold-deep); border-bottom-color: var(--gold-deep); }
@media (max-width: 560px) { header { padding: 10px 14px; gap: 12px; } header .brand { font-size: 17px; width: 100%; } header .nav-link { font-size: 12px; } }
main { max-width: 720px; margin: 0 auto; padding: 24px 20px 120px; }
/* Roman-numeral chapter eyebrow — the Cambridge Pitt Minion convention.
   Deliberately overrides Unvibe rule 2 (no eyebrows) because printed
   Bibles have used this chapter marker for 500 years; it is scripture
   convention, not AI-template chrome. */
.chapter-eyebrow { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 12px; letter-spacing: 0.32em; text-transform: uppercase; color: var(--brown-mid); margin: 16px 0 2px; font-weight: 500; }
h1 { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 48px; margin: 4px 0 2px; color: var(--brown-deep); font-weight: 700; letter-spacing: -0.5px; text-wrap: balance; }
h2 { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 22px; margin: 24px 0 8px; color: var(--brown); font-weight: 600; }
.breadcrumb { font-size: 13px; color: var(--brown); margin-bottom: 4px; }
.breadcrumb a { color: var(--brown); text-decoration: none; }
.breadcrumb a:hover { color: var(--gold-deep); text-decoration: underline; }
/* Compact chapter navigator (only one, below the last verse — not
   above). Thin inline arrows + a quiet centre label. No block band,
   no background pill. */
.chapter-nav { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; margin: 24px 0 4px; font-size: 14px; }
.chapter-nav a { color: var(--brown); text-decoration: none; font-weight: 600; }
.chapter-nav a:hover { color: var(--gold-deep); }
.chapter-nav .center { color: var(--brown-mid); font-family: 'Cormorant Garamond', Georgia, serif; font-size: 15px; letter-spacing: 0.08em; }
/* Inline "Open in app" button — used only on the book-index and
   bible-index pages. Chapter pages use the floating pill below. */
.open-app { display: inline-block; margin: 16px 0 8px; padding: 10px 18px; background: var(--gold); color: #3E2723; text-decoration: none; font-weight: 700; border-radius: 22px; font-size: 14px; box-shadow: 0 2px 6px rgba(160,123,40,0.2); }
.open-app:hover { background: #E3B855; }
/* Floating "Open in Rhema app" pill — a single bottom-right action,
   lets scripture start right at the fold. Replaces the two block CTAs
   that previously sat above and below the chapter text. */
.open-app-float { position: fixed; bottom: 24px; right: 24px; z-index: 50; padding: 12px 20px; background: var(--gold); color: #3E2723; text-decoration: none; font-weight: 700; border-radius: 999px; font-size: 14px; box-shadow: 0 6px 20px rgba(42,33,24,0.25); display: inline-flex; align-items: center; gap: 8px; }
.open-app-float:hover { background: #E3B855; }
@media (max-width: 480px) { .open-app-float { bottom: 16px; right: 16px; padding: 10px 16px; font-size: 13px; } }
/* Hanging verse numbers — oldstyle Cormorant figures in a 48px left
   gutter. Replaces the previous inline gold superscript which read as
   UI chrome; this reads as a printed study Bible. */
.chapter-text { font-size: 18px; line-height: 1.7; letter-spacing: -0.1px; padding-left: 56px; position: relative; text-wrap: pretty; }
.chapter-text .verse { display: block; position: relative; padding: 2px 0; scroll-margin-top: 80px; }
.chapter-text .verse-num { position: absolute; left: -56px; top: 0; width: 44px; text-align: right; font-family: 'Cormorant Garamond', Georgia, serif; font-variant-numeric: oldstyle-nums; font-feature-settings: 'onum' 1; color: var(--brown-mid); font-size: 0.9em; font-weight: 500; padding-top: 6px; }
.chapter-text .verse-num a { color: inherit; text-decoration: none; }
.chapter-text .verse-num a:hover { color: var(--brown-deep); }
.chapter-text .verse-text { display: inline; }
/* Drop cap on verse 1 — 3-line Cormorant Garamond, printed-Bible
   register. Only the first verse of the chapter. */
.chapter-text .verse:first-of-type .verse-text::first-letter { float: left; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 4.4em; line-height: 0.85; padding: 6px 10px 0 0; color: var(--gold-deep); font-weight: 700; }
/* Tetragrammaton: L-ᴏʀᴅ small caps with a touch of letter-spacing.
   Markup carries aria-label="LORD" so screen readers still say the
   name correctly even though the glyphs render as small caps. */
.tetra { font-variant: small-caps; letter-spacing: 0.04em; }
/* Per-verse "open in app" link: subtle, appears on hover/target. */
.verse-open { display: inline-block; margin-left: 6px; padding: 0 6px; color: var(--gold-deep); text-decoration: none; font-size: 0.8em; font-weight: 700; opacity: 0; transition: opacity 0.15s; vertical-align: super; }
.verse:hover .verse-open, .verse:target .verse-open { opacity: 1; }
.verse-open:hover { color: var(--brown-deep); }
.chapter-text .verse:target { background: rgba(212,168,67,0.25); border-radius: 4px; padding-left: 6px; padding-right: 6px; margin-left: -6px; }
@media (max-width: 480px) {
  .chapter-text { padding-left: 42px; font-size: 17px; }
  .chapter-text .verse-num { left: -42px; width: 32px; font-size: 0.85em; }
  .chapter-text .verse:first-of-type .verse-text::first-letter { font-size: 3.6em; padding: 4px 8px 0 0; }
  h1 { font-size: 36px; }
}
.book-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 8px; margin: 12px 0 32px; }
.book-grid a { display: block; padding: 10px 12px; background: var(--cream); color: var(--brown-deep); text-decoration: none; border: 1px solid rgba(160,123,40,0.25); border-radius: 8px; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 16px; font-weight: 600; text-align: center; transition: background-color 0.15s, color 0.15s, border-color 0.15s; }
.book-grid a:hover { background: var(--gold); color: var(--brown-deep); border-color: var(--gold-deep); }
.chapter-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(52px, 1fr)); gap: 6px; margin: 12px 0 32px; }
.chapter-grid a { display: block; padding: 10px 0; background: var(--cream); color: var(--brown-deep); text-decoration: none; border: 1px solid rgba(160,123,40,0.25); border-radius: 6px; font-size: 15px; font-weight: 600; text-align: center; transition: background-color 0.15s, color 0.15s, border-color 0.15s; }
.chapter-grid a:hover { background: var(--gold); color: var(--brown-deep); border-color: var(--gold-deep); }
footer { text-align: center; padding: 24px 20px 40px; color: var(--brown); font-size: 12px; }
footer a { color: var(--brown); }
/* Unvibe rule 9: respect reduced motion. */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
  .open-app-float { transform: none; }
}
@media (prefers-color-scheme: dark) {
  html, body { background: #2C1A12; color: #E8D9C4; }
  main { color: #E8D9C4; }
  h1, h2 { color: #F5E6C8; }
  .breadcrumb, .breadcrumb a { color: #C8A97E; }
  .chapter-nav a { background: rgba(212,168,67,0.15); color: #F5E6C8; }
  .book-grid a, .chapter-grid a { background: #3E2A1F; color: #E8D9C4; border-color: rgba(212,168,67,0.3); }
  footer { color: #A8926E; }
}
"""


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def int_to_roman(n: int) -> str:
    """Printed-Bible convention: chapter headings carry a roman-numeral
    eyebrow ('CHAPTER III'). We follow the classical additive-subtractive
    system up to 3999 which comfortably covers every chapter in any book
    of scripture (max: Psalms 150)."""
    vals = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    syms = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I']
    out = []
    for v, s in zip(vals, syms):
        while n >= v:
            out.append(s)
            n -= v
    return ''.join(out)


# Match the tetragrammaton as it appears in the KJV: LORD (most common),
# the possessives LORD'S / LORDS, and GOD when used as the second element
# of "Lord GOD" (Adonai YHWH). Case-sensitive — the KJV never shouts
# these words for emphasis, so an all-caps token here is always the
# divine name. Match on esc()'d text so HTML entities stay safe.
_TETRA_RE = re.compile(r"\b(LORD(?:&#x27;S|&#39;S|\u2019S|S)?|GOD)\b")


def _tetra_sub(m: "re.Match") -> str:
    tok = m.group(0)
    # Render as "Lord" / "God" (first letter capital, rest lowercase)
    # so the CSS small-caps variant renders the classical L-ᴏʀᴅ form.
    # Apostrophe variants (&#39;S, ’S, S) carry through.
    first = tok[0]
    rest = tok[1:]
    # Normalise straight apostrophes to typographic within the rendered span
    if rest.startswith('&#x27;S') or rest.startswith('&#39;S'):
        rest = '\u2019s'
    elif rest.startswith('\u2019S'):
        rest = '\u2019s'
    elif rest == 'S':
        rest = 's'
    else:
        rest = rest.lower()
    return f'<span class="tetra" aria-label="{tok}">{first}{rest}</span>'


def mark_tetragrammaton(escaped_text: str) -> str:
    return _TETRA_RE.sub(_tetra_sub, escaped_text)


def load_book(stem: str) -> dict:
    """Return {chapter_num: [(verse_num, text), ...]} sorted by verse."""
    path = KJV_DIR / f"{stem}.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text())
    chapters: dict = {}
    for e in data:
        ch = int(e["chapterNumber"])
        vn = int(e["verseNumber"])
        chapters.setdefault(ch, []).append((vn, e["value"]))
    for ch in chapters:
        chapters[ch].sort()
    return chapters


def render_chapter_page(
    book_name: str,
    book_slug: str,
    chapter_num: int,
    verses: list,
    total_chapters: int,
    testament: str,
) -> str:
    ref = f"{book_name} {chapter_num}"
    canonical = f"{SITE}/bible/{book_slug}/{chapter_num}/"
    prev_ch = chapter_num - 1 if chapter_num > 1 else None
    next_ch = chapter_num + 1 if chapter_num < total_chapters else None

    first_verse_text = verses[0][1] if verses else ""
    description = (
        f"{ref} (King James Version). "
        + (first_verse_text[:140] + "…" if len(first_verse_text) > 140 else first_verse_text)
    )

    open_app_url = f"{SITE}/?book={book_name.replace(' ', '%20')}&chapter={chapter_num}"

    # JSON-LD: a Chapter whose hasPart is every verse as a Quotation
    # with its exact text and a #vN deep-link. This is what AI search
    # engines (Perplexity, ChatGPT, Google AI Overviews) key on when
    # they want to QUOTE scripture — before this they only saw the
    # Chapter wrapper and had no structured handle on individual
    # verses, so citations fell back to prose summaries.
    ldjson = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "Chapter",
            "position": chapter_num,
            "name": ref,
            "url": canonical,
            "inLanguage": "en",
            "isPartOf": {
                "@type": "Book",
                "name": book_name,
                "bookEdition": "King James Version",
                "url": f"{SITE}/bible/{book_slug}/",
            },
            "publisher": {"@type": "Organization", "name": "Rhema Study Bible"},
            "hasPart": [
                {
                    "@type": "Quotation",
                    "position": vn,
                    "name": f"{ref}:{vn}",
                    "text": text,
                    "url": f"{canonical}#v{vn}",
                    "inLanguage": "en",
                    "citation": f"{ref}:{vn} (KJV)",
                }
                for vn, text in verses
            ],
        },
        separators=(",", ":"),
    )

    # Every verse carries both an in-page anchor (#vN) and a deep-link
    # into the Flutter app that lands the reader exactly on that verse
    # (highlightVerseProvider + auto-scroll — see main.dart). Previous
    # chapter pages had one "Open in app" button that only passed book
    # + chapter, so Google's AI card quoting "Hebrews 9:27" sent users
    # to Hebrews 9:1 instead. Now the tiny "↗" after each verse number
    # opens the app at THAT verse.
    verse_app_base = f"{SITE}/?book={book_name.replace(' ', '%20')}&chapter={chapter_num}&verse="
    verse_lines = []
    for vn, text in verses:
        # Verse text wrapped in its own span so the ::first-letter drop
        # cap on verse 1 targets the first letter of the SCRIPTURE, not
        # the verse number. Tetragrammaton markup runs after esc() so
        # HTML entities stay safe (see mark_tetragrammaton).
        body = mark_tetragrammaton(esc(text))
        verse_lines.append(
            f'<span class="verse" id="v{vn}">'
            f'<span class="verse-num"><a href="#v{vn}" aria-label="Verse {vn}">{vn}</a></span>'
            f'<span class="verse-text">{body}</span>'
            f'<a class="verse-open" href="{verse_app_base}{vn}" rel="noopener" '
            f'aria-label="Open verse {vn} in the Rhema app" title="Open in app">↗</a>'
            f'</span>'
        )
    verse_html = "\n      ".join(verse_lines)
    chapter_roman = int_to_roman(chapter_num)

    nav_prev = (
        f'<a href="/bible/{book_slug}/{prev_ch}/" rel="prev">‹ Chapter {prev_ch}</a>'
        if prev_ch else '<span></span>'
    )
    nav_next = (
        f'<a href="/bible/{book_slug}/{next_ch}/" rel="next">Chapter {next_ch} ›</a>'
        if next_ch else '<span></span>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{esc(ref)} (KJV) | Rhema Study Bible</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(ref)} (KJV)">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Rhema Study Bible">
<meta property="og:image" content="https://rhemabibles.com/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Rhema Study Bible — read, study, share scripture">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(ref)} (KJV)">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="https://rhemabibles.com/og-image.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700;800&family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400..700&display=swap" rel="stylesheet">
<script type="application/ld+json">{ldjson}</script>
<style>{BASE_CSS}</style>
</head>
<body>
<header>
  <a href="/bible/" class="brand"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-4px;margin-right:6px;"><path d="M4 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4z"/><path d="M20 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/><path d="M12 10v3M10.5 11.5h3"/></svg>Rhema Study Bible</a>
  <a href="/bible/" class="nav-link">Read</a>
  <a href="/" class="nav-link">Search</a>
  <a href="/welcome.html" class="nav-link">Features</a>
  <a href="/#rhema-search" class="nav-link">Download</a>
  <a href="https://github.com/Ademoba01/Bible-App" class="nav-link" rel="noopener">GitHub</a>
</header>
<main>
  <div class="breadcrumb"><a href="/bible/">Bible</a> · <a href="/bible/{book_slug}/">{esc(book_name)}</a> · Chapter {chapter_num}</div>
  <p class="chapter-eyebrow">Chapter {chapter_roman}</p>
  <h1>{esc(ref)}</h1>

  <article class="chapter-text">
      {verse_html}
  </article>

  <!-- Compact chapter navigator — one instance only, below the last
       verse, thin inline arrows. The previous template stacked two
       block navigators + two block "Open in app" buttons around the
       chapter text, burying scripture under five anchors. -->
  <div class="chapter-nav">
    {nav_prev}
    <span class="center">Chapter {chapter_num} of {total_chapters}</span>
    {nav_next}
  </div>
</main>

<!-- Floating "Open in Rhema app" pill. One action, out of the way of
     scripture, always one tap from a logged-in reader. -->
<a class="open-app-float" href="{open_app_url}" rel="noopener">Open in Rhema app →</a>

<script>
/* Keep the floating pill in sync with whichever verse the reader is
   looking at. If the URL has #v23 the pill rewrites its href to
   include &verse=23 so the Flutter app lands exactly there with
   highlight + auto-scroll. */
(function() {{
  var baseUrl = "{open_app_url}";
  function syncOpenAppLinks() {{
    var hash = window.location.hash;
    var m = hash.match(/^#v(\\d+)$/);
    var target = m ? baseUrl + "&verse=" + m[1] : baseUrl;
    document.querySelectorAll('a.open-app-float').forEach(function(a) {{
      a.href = target;
    }});
  }}
  window.addEventListener('hashchange', syncOpenAppLinks);
  syncOpenAppLinks();
}})();
</script>
<footer>
  <p>The Holy Bible, King James Version — Public Domain.<br>
  Curated by <a href="{SITE}">Rhema Study Bible</a>. <a href="/privacy.html">Privacy</a>.</p>
</footer>
</body>
</html>
"""


def render_book_page(book_name: str, book_slug: str, chapters: dict, testament: str) -> str:
    canonical = f"{SITE}/bible/{book_slug}/"
    description = f"{book_name} in the King James Version. {len(chapters)} chapters. Full text with verse-level anchors and a companion app for deep study."
    total = len(chapters)
    chapter_links = "\n    ".join(
        f'<a href="/bible/{book_slug}/{ch}/">{ch}</a>' for ch in sorted(chapters.keys())
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{esc(book_name)} (KJV) — All Chapters | Rhema Study Bible</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(book_name)} (KJV) — All Chapters">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Rhema Study Bible">
<meta property="og:image" content="https://rhemabibles.com/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Rhema Study Bible — read, study, share scripture">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(book_name)} (KJV) — All Chapters">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="https://rhemabibles.com/og-image.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700;800&family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400..700&display=swap" rel="stylesheet">
<style>{BASE_CSS}</style>
</head>
<body>
<header>
  <a href="/bible/" class="brand"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-4px;margin-right:6px;"><path d="M4 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4z"/><path d="M20 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/><path d="M12 10v3M10.5 11.5h3"/></svg>Rhema Study Bible</a>
  <a href="/bible/" class="nav-link">Read</a>
  <a href="/" class="nav-link">Search</a>
  <a href="/welcome.html" class="nav-link">Features</a>
  <a href="/#rhema-search" class="nav-link">Download</a>
  <a href="https://github.com/Ademoba01/Bible-App" class="nav-link" rel="noopener">GitHub</a>
</header>
<main>
  <div class="breadcrumb"><a href="/bible/">Bible</a> · {esc(book_name)}</div>
  <h1>{esc(book_name)}</h1>
  <p style="color:var(--brown-mid); font-size:13px; margin:0 0 12px;">King James Version · {testament} · {total} chapters</p>
  <h2>Chapters</h2>
  <div class="chapter-grid">
    {chapter_links}
  </div>
  <a class="open-app" href="{SITE}/?book={book_name.replace(' ', '%20')}&chapter=1" rel="noopener">Open {esc(book_name)} in the Rhema app →</a>
</main>
<footer>
  <p>The Holy Bible, King James Version — Public Domain.<br>
  Curated by <a href="{SITE}">Rhema Study Bible</a>.</p>
</footer>
</body>
</html>
"""


def render_index(books: list) -> str:
    canonical = f"{SITE}/bible/"
    description = "The complete King James Bible online — all 66 books, 1,189 chapters, 31,102 verses. Fully searchable, indexed by chapter and verse, with a companion study app."

    ot_links = "\n    ".join(
        f'<a href="/bible/{slug}/">{esc(name)}</a>'
        for (_, name, slug, testament) in BOOKS if testament == "OT"
    )
    nt_links = "\n    ".join(
        f'<a href="/bible/{slug}/">{esc(name)}</a>'
        for (_, name, slug, testament) in BOOKS if testament == "NT"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>The King James Bible Online (KJV) | Rhema Study Bible</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="The King James Bible Online (KJV)">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="Rhema Study Bible">
<meta property="og:image" content="https://rhemabibles.com/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Rhema Study Bible — read, study, share scripture">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="The King James Bible Online (KJV)">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="https://rhemabibles.com/og-image.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700;800&family=Literata:ital,opsz,wght@0,7..72,400..700;1,7..72,400..700&display=swap" rel="stylesheet">
<style>{BASE_CSS}</style>
</head>
<body>
<header>
  <a href="/bible/" class="brand"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="vertical-align:-4px;margin-right:6px;"><path d="M4 4h6a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4z"/><path d="M20 4h-6a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h7z"/><path d="M12 10v3M10.5 11.5h3"/></svg>Rhema Study Bible</a>
  <a href="/bible/" class="nav-link">Read</a>
  <a href="/" class="nav-link">Search</a>
  <a href="/welcome.html" class="nav-link">Features</a>
  <a href="/#rhema-search" class="nav-link">Download</a>
  <a href="https://github.com/Ademoba01/Bible-App" class="nav-link" rel="noopener">GitHub</a>
</header>
<main>
  <h1>The King James Bible</h1>
  <p style="color:var(--brown-mid); font-size:14px; margin:0 0 16px;">66 books · 1,189 chapters · 31,102 verses · Public Domain</p>
  <a class="open-app" href="{SITE}/" rel="noopener">Open the study app →</a>

  <h2>Old Testament</h2>
  <div class="book-grid">
    {ot_links}
  </div>

  <h2>New Testament</h2>
  <div class="book-grid">
    {nt_links}
  </div>
</main>
<footer>
  <p>The Holy Bible, King James Version — Public Domain.<br>
  Curated by <a href="{SITE}">Rhema Study Bible</a>. <a href="/privacy.html">Privacy</a>.</p>
</footer>
</body>
</html>
"""


def render_sitemap(book_chapters: dict) -> str:
    today = date.today().isoformat()
    urls = [
        f"{SITE}/",
        f"{SITE}/welcome.html",
        f"{SITE}/bible/",
    ]
    for (_, _, slug, _) in BOOKS:
        urls.append(f"{SITE}/bible/{slug}/")
        for ch in book_chapters.get(slug, []):
            urls.append(f"{SITE}/bible/{slug}/{ch}/")

    entries = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    # Global index
    (OUT_ROOT / "index.html").write_text(render_index(BOOKS))

    total_chapters = 0
    total_verses = 0
    book_chapters_index: dict = {}

    for (stem, name, slug, testament) in BOOKS:
        chapters = load_book(stem)
        if not chapters:
            print(f"  ⚠️  skipped {name} (no data)")
            continue
        book_dir = OUT_ROOT / slug
        book_dir.mkdir(parents=True, exist_ok=True)
        # Book landing page
        (book_dir / "index.html").write_text(
            render_book_page(name, slug, chapters, testament)
        )
        book_chapters_index[slug] = sorted(chapters.keys())
        for ch, verses in chapters.items():
            ch_dir = book_dir / str(ch)
            ch_dir.mkdir(exist_ok=True)
            (ch_dir / "index.html").write_text(
                render_chapter_page(
                    name, slug, ch, verses, len(chapters), testament
                )
            )
            total_chapters += 1
            total_verses += len(verses)
        print(f"  ✓ {name}: {len(chapters)} chapters")

    # Sitemap
    SITEMAP.write_text(render_sitemap(book_chapters_index))

    print()
    print(f"Wrote {total_chapters} chapter pages, {total_verses} verses, plus 66 book indexes and 1 global index.")
    print(f"Sitemap: {SITEMAP} ({len(book_chapters_index) + total_chapters + 3} URLs)")


if __name__ == "__main__":
    main()
