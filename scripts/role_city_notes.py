"""Hand-written role and market notes.

Each page gets its own paragraphs. City facts are real (districts, roads, commute).
They are rewritten per role so the sentences are not copied.
"""

from __future__ import annotations

import html

ROLES = [
    ("staff-accountant", "Staff Accountant"),
    ("senior-accountant", "Senior Accountant"),
    ("accounting-manager", "Accounting Manager"),
    ("bookkeeper", "Bookkeeper"),
    ("payroll", "Payroll"),
    ("controller", "Controller"),
    ("cfo", "CFO"),
    ("tax-manager", "Tax Manager"),
    ("audit-manager", "Audit Manager"),
    ("financial-reporting-analyst", "Financial Reporting Analyst"),
    ("financial-analyst", "Financial Analyst"),
]


def index_links():
    items = []
    for slug, name in ROLES:
        items.append(f'<li><a href="/{slug}-recruiters">{html.escape(name)} recruiters</a></li>')
    return '<ul class="role-links">' + "".join(items) + "</ul>"


INDEX_PARAS = [
    "Open a role hub, then a city. The city page says how many profiles in the public metro search actually write that city on the location line. When the city is missing, the page says the figures are the metro pool and the cards are that pool.",
    "Direct Hire means the person joins your company. Contract and interim cover a close, a system change, or the months while the Direct Hire search runs. No fee is printed on these pages. The form is how a quote starts.",
    "Cards show a title, years when the profile has them, skills, and an area. They do not show a name, an employer, or a school. A blank skill list is left blank.",
    "Sandy Springs, Buckhead, and Johns Creek are real hiring markets. The public profiles rarely use those names. They say Atlanta. The city page explains that instead of pretending the slice is large.",
]

INDEX_FAQS = [
    (
        "Where do the counts come from?",
        "They are counts from the public metro Atlanta candidate search. A profile is counted only when the title matches the role.",
    ),
    (
        "Why do some cities show the metro pool?",
        "Because too few profiles, often zero, write that city in the location field. The page says so.",
    ),
    (
        "Do the pages list pay?",
        "No. The salary field on these public profiles came back blank, and this site does not invent a rate.",
    ),
    (
        "Do the pages list schools?",
        "No. Education is not in this public payload, and schools are not shown.",
    ),
    (
        "How do I start a search?",
        "Use the Get Started form. Say the role, the city or the pay state if the work is remote, and whether you want Direct Hire, contract, or interim.",
    ),
]


# (slug, key) -> list of work paragraphs. Key is a city slug or "hub".
WORK = {}
MARKET = {}


def paragraphs(slug, key):
    return WORK[(slug, key)]


def market(slug, key):
    return MARKET[(slug, key)]


def extra(slug, key):
    return EXTRA.get((slug, key), [])


EXTRA = {}


def _extra(slug, key, paras):
    EXTRA[(slug, key)] = paras


def _add(slug, key, work, market):
    WORK[(slug, key)] = work
    MARKET[(slug, key)] = market


import role_city_notes_a as _notes_a
import role_city_notes_b as _notes_b
import role_city_notes_c as _notes_c
import role_city_notes_d as _notes_d
import role_city_notes_e as _notes_e

for _mod in (_notes_a, _notes_b, _notes_c, _notes_d):
    _mod.register(_add)
_notes_e.register(_extra)

# One more local paragraph on CFO pages. Those city pairs share the metro
# stat block, so they need more unique prose than the other roles.
_CFO_MORE = {
    ("cfo", "atlanta"): "Ask also who prepares the board book. In Atlanta that might be the CFO, a controller, or a borrowed analyst. The answer changes the first month. If the book is built the night before, say that. Candidates who have only presented a finished pack will plan the week wrong.",
    ("cfo", "alpharetta"): "Investor updates on GA-400 are often a short memo plus a model, not a 30-page board book. Say which one you send. A CFO who wants a staff of three to build slides will not fit a company where the CFO still exports the workbook.",
    ("cfo", "marietta"): "Lender packages in Cobb are practical. Borrowing base, equipment list, a job schedule. Put a sample in the note if you can, with names removed. A candidate should see the actual page they will defend, not a generic CFO description. If the plant runs a second shift, say whether the CFO is expected on the floor or only in the office on Barrett. Those are different weeks, and East Cobb candidates will ask.",
    ("cfo", "sandy-springs"): "If a parent company issues the forecast template, attach the section titles, not the numbers. Perimeter candidates want to know whether they are filling a form or writing the plan. Those are different CFO jobs in the same tower.",
    ("cfo", "buckhead"): "Partnership accounting questions arrive without warning. Allocations, a distribution, a property sale. Say whether the CFO is in that conversation or only in the operating forecast. On Peachtree those get mixed, and the mix should be explicit. Also say whether the books include one operating company or a set of property entities. A single P&L and a stack of property statements recruit different people, even on the same block of Peachtree Road.",
    ("cfo", "johns-creek"): "First-time CFO seats in Johns Creek fail when the owner still signs every check and will not stop. Say what the owner will keep. Cash controls the owner will not hand over are part of the job design, not a surprise in month two.",
    ("cfo", "remote"): "Name the standing calls by weekday and clock time, including who talks first. A remote CFO can live with a Tuesday forecast review. A remote CFO cannot live with a calendar that only exists in someone else's head.",
    ("cfo", "hub"): "When you leave this hub for a city page, read the location count before you read the commute paragraph. A zero there means the public profiles typed Atlanta. It does not mean we refuse the search. It means we will not pretend the slice is large.",
}
for _key, _para in _CFO_MORE.items():
    EXTRA[_key] = EXTRA.get(_key, []) + [_para]
