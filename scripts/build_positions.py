#!/usr/bin/env python3
"""Build Staff Financial's Positions We Place pages and the links to them (POSITIONS_WE_PLACE_v1).

    python scripts/build_positions.py

Gus 11-30: "do the same for staff financial". NorthPoint, MedPoint and LawStaff got
"positions we place" pages that day, modeled on Staff Financial's role and city pages.
Staff Financial already had nine role hubs, city pages, a remote page and a locations hub.
This script adds what it still lacked, from scripts/sf_positions.py:

  - <slug>-recruiters.html for the positions its own menu named but had no page for:
    Cost Accountant, Treasury Analyst, Accounts Payable and Accounts Receivable
  - the Positions We Place grid on the home page (between POSITIONS markers)
  - a "More positions we place" list on finance-recruiters.html (between POSITIONS_MORE markers)
  - a Positions We Place column in the footer of every page that has the site footer
  - Recruiting Areas menu links: each specialty with a page now opens it (most still
    went to services.html, because the menu writes some labels with "&" and some with "&amp;")
  - a "## Positions We Place" section in llms.txt, above the sections other builders own
  - sitemap.xml entries for the new pages

Safe to run again: every step rewrites only its own block, keeps each file's line endings and
skips files whose content would not change, so a second run changes no files.
build_role_city.py --full and build_national_cities.py call patch_site() when they finish,
so their rebuilds keep these links.
"""

from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sf_positions import CATEGORIES, FOOTER, MENU, ROLES, SITE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "accounting-recruiters" / "alpharetta-ga.html"
SKIP_DIRS = {".git", "scripts", "node_modules", ".claude"}

POS_START = "<!-- POSITIONS:START (scripts/build_positions.py writes this block) -->"
POS_END = "<!-- POSITIONS:END -->"
MORE_START = "<!-- POSITIONS_MORE:START (scripts/build_positions.py writes this block) -->"
MORE_END = "<!-- POSITIONS_MORE:END -->"
FOOT_START = "<!-- POSITIONS_FOOTER:START (scripts/build_positions.py writes this column) -->"
FOOT_END = "<!-- POSITIONS_FOOTER:END -->"
CSS_MARK = "/* POSITIONS_WE_PLACE_v1"
LLMS_HEAD = "## Positions We Place\n"

CITY_NAMES = {
    "alpharetta-ga": "Alpharetta", "buckhead-ga": "Buckhead", "midtown-ga": "Midtown",
    "sandy-springs-ga": "Sandy Springs", "cumberland-ga": "Cumberland", "norcross-ga": "Norcross",
    "dunwoody-ga": "Dunwoody", "duluth-ga": "Duluth", "lawrenceville-ga": "Lawrenceville",
    "gainesville-ga": "Gainesville", "mcdonough-ga": "McDonough", "douglasville-ga": "Douglasville",
    "kennesaw-ga": "Kennesaw", "college-park-ga": "College Park", "downtown-atlanta-ga": "Downtown Atlanta",
    "remote": "Remote",
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def write(path: Path, text: str) -> bool:
    """Write with the file's own line endings (the template's for a new file). Skip if unchanged."""
    ref = path if path.exists() else TEMPLATE
    crlf = b"\r\n" in ref.read_bytes()
    text = text.replace("\r\n", "\n")
    data = (text.replace("\n", "\r\n") if crlf else text).encode("utf-8")
    if path.exists() and path.read_bytes() == data:
        return False
    path.write_bytes(data)
    return True


def page_url(role: dict) -> str:
    return f"{SITE}/{role['slug']}-recruiters"


def page_title(role: dict) -> str:
    return f"{role['title']} Recruiters, Metro Atlanta | Staff Financial"


def search_href(role: dict) -> str:
    return "/hire-talent/results/?title=" + quote(role["search"])


def faqs(role: dict) -> list[tuple[str, str]]:
    return role["faq"] + [(role["start_q"], role["start_a"])]


# ---------------------------------------------------------------- shared chrome

def chrome() -> tuple[str, str, str, str]:
    """Head, menu, form and footer from the Alpharetta page, with root-relative links."""
    text = read(TEMPLATE)
    head_top = text[: text.index("  <title>")]
    nav = text[text.index('<nav class="navbar"'): text.index("</nav>") + len("</nav>")]
    footer = text[text.index("<footer>"):]
    start = text.index('<div class="form-card" id="get-started">')
    form = text[start: text.index("</form>", start) + len("</form>\n    </div>")]

    def rooted(part: str) -> str:
        part = part.replace('href="../index.html"', 'href="/"')
        part = part.replace('href="../', 'href="/').replace('src="../', 'src="/')
        assert "../" not in part, "unexpected relative link in the template"
        return part

    return rooted(head_top), rooted(nav), form, rooted(footer)


# ---------------------------------------------------------------- position pages

def schema(role: dict) -> str:
    u = page_url(role)
    title = page_title(role)
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{u}#webpage",
            "url": u,
            "name": title,
            "description": role["desc"],
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": f"{u}#service"},
            "breadcrumb": {"@id": f"{u}#breadcrumb"},
            "inLanguage": "en-US",
        },
        {
            "@type": "Service",
            "@id": f"{u}#service",
            "name": f"{role['title']} recruiting in metro Atlanta",
            "serviceType": "Finance and accounting recruiting",
            "provider": {"@id": f"{SITE}/#organization"},
            "areaServed": [{"@type": "City", "name": "Atlanta, GA"}, {"@type": "Country", "name": "United States"}],
            "audience": {"@type": "BusinessAudience", "audienceType": f"Employers hiring {role['plural'].lower()}"},
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": "Hiring options",
                "itemListElement": [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Direct Hire placement"}},
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Contract and temporary staffing"}},
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Temp-to-hire"}},
                ],
            },
            "potentialAction": {"@type": "Action", "name": "Get Started", "target": f"{SITE}/opt-in.html"},
            "url": u,
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{u}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Finance recruiters", "item": f"{SITE}/finance-recruiters"},
                {"@type": "ListItem", "position": 3, "name": f"{role['title']} recruiters", "item": u},
            ],
        },
        {
            "@type": "FAQPage",
            "@id": f"{u}#faq",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faqs(role)
            ],
        },
        {
            "@type": "ItemList",
            "@id": f"{u}#related",
            "name": f"Positions related to {role['title']}",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": label, "url": SITE + href}
                for i, (label, href) in enumerate(role["related"], 1)
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def render(role: dict, head_top: str, nav: str, form: str, footer: str) -> str:
    u, title = page_url(role), page_title(role)
    desc = role["desc"]
    assert 120 <= len(desc) <= 158, (role["slug"], len(desc))
    form_html = form.replace('value="Alpharetta, GA"', 'value="Metro Atlanta"')
    form_html = form_html.replace(
        'name="role_title" class="form-control" required>',
        f'name="role_title" class="form-control" value="{esc(role["title"])}" required>',
    )
    assert 'value="Metro Atlanta"' in form_html and f'value="{esc(role["title"])}"' in form_html
    faq_html = "\n".join(
        f'      <details class="faq-item"><summary><h3 style="display:inline;font-size:1.05rem;">{esc(q)}</h3></summary><p>{esc(a)}</p></details>'
        for q, a in faqs(role)
    )
    cities = " · ".join(
        f'<a href="/accounting-recruiters/{slug}">{esc(CITY_NAMES[slug])}</a>' for slug in role["cities"]
    )
    related = "\n".join(
        f'      <li><a href="{href}">{esc(label)} recruiters</a></li>' for label, href in role["related"]
    )
    related += '\n      <li><a href="/#positions">Every position we place</a></li>'
    guide = '<a href="/salary-guide-2027">2027 Salary Guide</a>'
    assert role["pay"].count("{guide}") == 1, role["slug"]
    pay = esc(role["pay"]).replace("{guide}", guide)
    name = role["title"]
    return f"""{head_top}  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{u}">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Staff Financial Group">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{u}">
  <meta property="og:image" content="{SITE}/img/logo-badge.png">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0c1f47">
  <!-- POSITIONS_WE_PLACE_v1: built by scripts/build_positions.py from scripts/sf_positions.py. Edit the copy there, not here. -->
  <script type="application/ld+json">
{schema(role)}
  </script>
  <link rel="stylesheet" href="/css/styles.css">
</head>
<body>
{nav}

<section class="page-hero">
  <div class="container" style="position:relative;z-index:1;">
    <div class="breadcrumb"><a href="/">Home</a><span>/</span><a href="/finance-recruiters">Finance Recruiters</a><span>/</span>{esc(name)}</div>
    <h1>{esc(name)} Recruiters in Metro Atlanta</h1>
    <p>{esc(role['hero'])}</p>
    <div class="pos-hero-btns"><a href="#get-started" class="btn btn-gold">Get Started</a> <a href="{search_href(role)}" class="btn btn-outline-white">Preview Candidates</a></div>
  </div>
</section>

<main class="locations">
<section class="section">
  <div class="container" style="max-width:860px;">
    <h2 class="section-title">{esc(role['work_h2'])}</h2>
    <p>{esc(role['work'])}</p>
    <h2 class="section-title">{esc(role['screen_h2'])}</h2>
    <p>{esc(role['screen'])}</p>
    <h2 class="section-title">{esc(role['scope_h2'])}</h2>
    <p>{esc(role['scope'])}</p>
    <h2 class="section-title">{esc(role['where_h2'])}</h2>
    <p>{esc(role['where'])}</p>
    <p>Area pages: {cities} · <a href="/accounting-recruiters/">All locations</a></p>
    <h2 class="section-title">{esc(role['terms_h2'])}</h2>
    <p>{esc(role['terms'])} {pay}</p>
    <h2 class="section-title">Preview {esc(name)} Candidates</h2>
    <p>{esc(role['preview'])} <a href="{search_href(role)}">Preview {esc(name.lower())} candidates</a>.</p>
    <h2 class="section-title">Related Positions</h2>
    <ul>
{related}
    </ul>
    <h2 class="section-title">{esc(name)} Recruiting FAQ</h2>
{faq_html}
  </div>
</section>
<section class="section">
  <div class="container" style="max-width:720px;">
{form_html}
  </div>
</section>
</main>

{footer}"""


# ---------------------------------------------------------------- site-wide patches

def grid_html() -> str:
    cols = []
    for cat in CATEGORIES:
        head = f'<a href="{cat["href"]}">{esc(cat["label"])}</a>' if cat["href"] else esc(cat["label"])
        items = "\n".join(
            f'          <li><a href="{href}">{esc(label)}</a></li>' if href else f"          <li>{esc(label)}</li>"
            for label, href in cat["items"]
        )
        cols.append(f'      <div class="pos-col">\n        <h3>{head}</h3>\n        <ul>\n{items}\n        </ul>\n      </div>')
    return f'    {POS_START}\n    <div class="pos-grid">\n' + "\n".join(cols) + f"\n    </div>\n    {POS_END}\n"


HOME_SECTION = """<!-- POSITIONS_WE_PLACE_v1: every accounting and finance position Staff Financial places, linked to its page
     where it has one. scripts/build_positions.py writes the grid between the POSITIONS markers. -->
<section class="home-band" id="positions" style="padding-top:8px;">
  <div class="container">
    <div class="near-head">
      <span class="section-label">Our Specialties</span>
      <h2>Positions <span class="near-accent">We Place</span></h2>
    </div>
    <p class="pos-lead">{lead}</p>
{grid}  </div>
</section>

"""
POS_LEAD = (
    "Every position below is one Staff Financial Group fills for employers, as a Direct Hire, a contractor "
    "or a temp-to-hire start, from metro Atlanta offices to remote seats anywhere in the country. "
    "Open a position to read how we search for it."
)

HOME_CSS = """/* POSITIONS_WE_PLACE_v1: the Positions We Place grid (scripts/build_positions.py). */
.pos-lead { max-width: 760px; margin: 0 auto 30px; text-align: center; color: var(--text-muted); font-size: 1rem; line-height: 1.6; }
.pos-grid { max-width: 1080px; margin: 0 auto; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 32px 28px; }
.pos-col h3 { margin: 0 0 8px; padding-bottom: 10px; border-bottom: 1px solid var(--border); font-family: var(--font-body); font-size: 1.02rem; font-weight: 700; color: var(--navy); }
.pos-col h3 a { color: inherit; text-decoration: none; }
.pos-col h3 a:hover, .pos-col h3 a:focus-visible { color: var(--blue); }
.pos-col ul { list-style: none; margin: 0; padding: 0; }
.pos-col li { padding: 5px 0; font-size: .95rem; line-height: 1.4; color: var(--text-muted); }
.pos-col li a { color: var(--ink); text-decoration: none; }
.pos-col li a:hover, .pos-col li a:focus-visible { color: var(--blue); text-decoration: underline; text-underline-offset: 3px; }
@media (max-width: 900px) { .pos-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 520px) { .pos-grid { grid-template-columns: 1fr; gap: 22px; } }
"""

# The home page's old "Recruiters by role" chips. The grid lists every one of these links.
OLD_ROLE_CHIPS = re.compile(
    r'^    <div class="near-group">\n      <h3>Recruiters by role in metro Atlanta</h3>\n.*?^    </div>\n', re.S | re.M
)


def patch_home(text: str) -> str:
    block = grid_html()
    if POS_START in text:
        text = re.sub(
            r"[ \t]*" + re.escape(POS_START) + r".*?" + re.escape(POS_END) + r"\n",
            lambda _m: block, text, count=1, flags=re.S,
        )
    else:
        anchor = "<!-- SEO_CITY_ROLE_LINKS_v1: links every live role and city page"
        assert anchor in text, "home page anchor missing"
        text = text.replace(anchor, HOME_SECTION.format(grid=block, lead=esc(POS_LEAD)) + anchor, 1)
    text = re.sub(r'<p class="pos-lead">.*?</p>', lambda _m: f'<p class="pos-lead">{esc(POS_LEAD)}</p>', text, count=1)
    text = OLD_ROLE_CHIPS.sub("", text, count=1)
    if CSS_MARK not in text:
        i = text.index("</style>\n</head>")
        text = text[:i] + HOME_CSS + text[i:]
    return text


def footer_col() -> str:
    items = "\n".join(f'          <li><a href="{href}">{esc(label)}</a></li>' for label, href in FOOTER)
    return (
        f"      {FOOT_START}\n"
        '      <div class="footer-col">\n'
        "        <h4>Positions We Place</h4>\n"
        "        <ul>\n"
        f"{items}\n"
        "        </ul>\n"
        "      </div>\n"
        f"      {FOOT_END}\n"
    )


def patch_footer(text: str) -> str:
    col = footer_col()
    if FOOT_START in text:
        return re.sub(
            r"[ \t]*" + re.escape(FOOT_START) + r".*?" + re.escape(FOOT_END) + r"\n",
            lambda _m: col, text, count=1, flags=re.S,
        )
    m = re.search(r'[ \t]*<div class="footer-col">\s*<h4>Contact</h4>', text)
    if not m or 'class="footer-grid"' not in text:
        return text
    return text[: m.start()] + col + text[m.start():]


def patch_menu(text: str) -> str:
    m = re.search(r'<nav class="navbar".*?</nav>', text, re.S)
    if not m:
        return text
    nav = m.group(0)
    for label, href in MENU.items():
        for form in (label, label.replace("&", "&amp;")):
            nav = re.sub(
                r'href="[^"]*">' + re.escape(form) + "<",
                lambda _m, href=href, form=form: f'href="{href}">{form}<',
                nav,
            )
    return text[: m.start()] + nav + text[m.end():]


def patch_hub(text: str) -> str:
    items = "".join(
        f'<li><a href="/{r["slug"]}-recruiters">{esc(r["title"])} recruiters</a></li>' for r in ROLES
    )
    block = (
        f"{MORE_START}\n<h2>More positions we place</h2>\n<ul class=\"role-links\">{items}</ul>\n"
        '<p>Every position we place, grouped by specialty, is on the <a href="/#positions">home page</a>.</p>\n'
        f"{MORE_END}\n"
    )
    if MORE_START in text:
        return re.sub(re.escape(MORE_START) + r".*?" + re.escape(MORE_END) + r"\n", lambda _m: block, text, count=1, flags=re.S)
    m = re.search(r'<h2>Role hubs</h2>\n<ul class="role-links">.*?</ul>\n', text, re.S)
    assert m, "finance-recruiters.html: Role hubs list missing"
    return text[: m.end()] + block + text[m.end():]


def html_pages() -> list[Path]:
    return sorted(
        p for p in ROOT.rglob("*.html")
        if not any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts)
    )


def patch_site() -> list[str]:
    """Menu links, footer column, home grid and hub list. Returns the files it changed."""
    changed = []
    for path in html_pages():
        text = read(path)
        new = patch_footer(patch_menu(text))
        if path == ROOT / "index.html":
            new = patch_home(new)
        if path == ROOT / "finance-recruiters.html":
            new = patch_hub(new)
        if new != text and write(path, new):
            changed.append(str(path.relative_to(ROOT)))
    return changed


def patch_sitemap() -> list[str]:
    path = ROOT / "sitemap.xml"
    text = read(path)
    added = []
    anchor = f"<loc>{SITE}/finance-recruiters</loc>"
    for role in ROLES:
        loc = f"<loc>{page_url(role)}</loc>"
        if loc in text:
            continue
        entry = (
            f"  <url>\n    {loc}\n    <lastmod>{date.today().isoformat()}</lastmod>\n"
            "    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n"
        )
        i = text.index("</url>\n", text.index(anchor)) + len("</url>\n")
        text = text[:i] + entry + text[i:]
        anchor = loc
        added.append(role["slug"])
    if added:
        write(path, text)
    return added


def llms_block() -> str:
    lines = [
        LLMS_HEAD.rstrip("\n"),
        "Every accounting and finance position Staff Financial Group places, by specialty. Linked positions have their own page; canonical URLs have no .html suffix.",
    ]
    for cat in CATEGORIES:
        label = cat["label"]
        if cat["href"]:
            label += f" ({SITE}{cat['href']})"
        lines.append(f"### {label}")
        for name, href in cat["items"]:
            lines.append(f"- [{name}]({SITE}{href})" if href else f"- {name}")
    return "\n".join(lines) + "\n\n"


def patch_llms() -> bool:
    path = ROOT / "llms.txt"
    text = read(path)
    block = llms_block()
    if LLMS_HEAD in text:
        start = text.index(LLMS_HEAD)
        end = text.index("\n## ", start) + 1
        text = text[:start] + block + text[end:]
    else:
        anchor = "## Locations\n"
        text = text.replace(anchor, block + anchor, 1)
    return write(path, text)


def main() -> None:
    changed = patch_site()
    head_top, nav, form, footer = chrome()
    for role in ROLES:
        path = ROOT / f"{role['slug']}-recruiters.html"
        if write(path, render(role, head_top, nav, form, footer)):
            changed.append(path.name)
    print("files changed:", len(changed))
    for name in changed[:12]:
        print("  ", name)
    if len(changed) > 12:
        print("   ...")
    print("sitemap added:", patch_sitemap())
    print("llms.txt changed:", patch_llms())


if __name__ == "__main__":
    main()
