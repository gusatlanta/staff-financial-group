"""Every position Staff Financial places, and the new position hubs (POSITIONS_WE_PLACE_v1, 2026-11-30).

Gus: "do the same for staff financial", after NorthPoint, MedPoint and LawStaff got "positions we
place" pages modeled on Staff Financial's role and city pages. Asked in the LawStaff session, he chose:
  1. "Live-card pages": the same template as the 9 existing role hubs, built by
     scripts/build_role_city.py, with the live 100X candidate search. One hub per position, no
     city versions.
  2. "Real pools only": hubs for Tax Accountant, Cost Accountant, VP of Finance, FP&A and Treasury
     Analyst. Accounts Payable and Accounts Receivable are written but held, like Audit Manager
     (scripts/held_roles.py), until their candidate pools grow.

POSITION_ROLES below are added to build_role_city.py's ROLES with "hub_only": True. Their page copy
is in scripts/essays/<slug>.json under "hub". The pages ship live-only: no baked-in cards and no
counts; js/controller-search.js fills the grid on load. Build them without touching the other pages:

    python scripts/build_role_city.py --positions

scripts/build_positions.py reads CATEGORIES, FOOTER and MENU for the home grid, the footer column,
the menu links and llms.txt. All text here is plain text; the builders escape it. Copy rules: write
"and", never a raw "&" (the term "FP&A" is the one exception), no em dashes, no stats, no client or
employer names, "Direct Hire", never "permanent".
"""

SITE = "https://www.stafffinancial.com"

# Area pages under accounting-recruiters/ that position hubs link to.
AREA_NAMES = {
    "alpharetta-ga": "Alpharetta", "buckhead-ga": "Buckhead", "midtown-ga": "Midtown",
    "sandy-springs-ga": "Sandy Springs", "cumberland-ga": "Cumberland", "norcross-ga": "Norcross",
    "dunwoody-ga": "Dunwoody", "duluth-ga": "Duluth", "lawrenceville-ga": "Lawrenceville",
    "gainesville-ga": "Gainesville", "mcdonough-ga": "McDonough", "douglasville-ga": "Douglasville",
    "kennesaw-ga": "Kennesaw", "college-park-ga": "College Park", "downtown-atlanta-ga": "Downtown Atlanta",
    "johns-creek-ga": "Johns Creek", "remote": "remote roles",
}

POSITION_ROLES = [
    {
        "slug": "tax-accountant",
        "name": "Tax Accountant",
        "plural": "tax accountants",
        "words": ["tax", "accountants"],
        "search": "Tax Accountant",
        "pay": None,
        "pay_name": "Tax Accountant",
        "related": ["tax-manager", "senior-accountant", "controller"],
        "tries": ["Tax Accountant", "Tax Senior", "Tax Analyst", "Tax Manager"],
        "blurb": "returns, workpapers and busy season, in firms and companies",
        "areas": ["buckhead-ga", "midtown-ga", "sandy-springs-ga", "alpharetta-ga", "cumberland-ga", "duluth-ga", "remote"],
        "desc": "Tax accountant recruiters for metro Atlanta CPA firms and corporate tax teams: tax seniors, analysts and preparers. Direct Hire or busy season contract.",
        "lead": "Staff Financial Group recruits tax accountants, tax seniors and tax analysts for CPA firms and corporate tax departments across metro Atlanta. The search below shows live candidate previews, and names stay off the page.",
    },
    {
        "slug": "cost-accountant",
        "name": "Cost Accountant",
        "plural": "cost accountants",
        "words": ["cost", "accountants"],
        "search": "Cost Accountant",
        "pay": None,
        "pay_name": "Cost Accountant",
        "related": ["senior-accountant", "controller", "financial-analyst"],
        "tries": ["Cost Accountant", "Cost Analyst", "Plant Controller", "Senior Accountant"],
        "blurb": "standard costs, inventory and variances for plants",
        "areas": ["norcross-ga", "lawrenceville-ga", "gainesville-ga", "mcdonough-ga", "douglasville-ga", "kennesaw-ga", "college-park-ga"],
        "desc": "Cost accountant recruiters for metro Atlanta plants and distributors: standard costs, inventory, variances and product margin. Direct Hire or contract.",
        "lead": "Staff Financial Group recruits cost accountants for plants, distributors and processors across metro Atlanta and north Georgia. The search below shows live candidate previews, and names stay off the page.",
    },
    {
        "slug": "vp-of-finance",
        "name": "VP of Finance",
        "plural": "VPs of Finance",
        "words": ["vps", "finance"],
        "search": "Vice President of Finance",
        "pay": None,
        "pay_name": "CFO / VP of Finance",
        "related": ["cfo", "controller", "fpa"],
        "tries": ["Vice President of Finance", "Director of Finance", "CFO", "Controller"],
        "blurb": "the finance leader below or in place of a CFO",
        "areas": ["buckhead-ga", "midtown-ga", "alpharetta-ga", "cumberland-ga", "sandy-springs-ga", "downtown-atlanta-ga", "remote"],
        "desc": "VP of Finance recruiters for metro Atlanta companies that need a finance leader below or in place of a CFO: planning, reporting, banks and the team.",
        "lead": "Staff Financial Group recruits vice presidents of finance for private companies, sponsor-backed companies and divisions across metro Atlanta. The search below shows live candidate previews, and names stay off the page.",
    },
    {
        "slug": "fpa",
        "name": "FP&A",
        "plural": "FP&A managers and analysts",
        "words": ["fpa", "managers"],
        "search": "FP&A Manager",
        "pay": None,
        "pay_name": "FP&A / Financial Analyst",
        "related": ["financial-analyst", "vp-of-finance", "cfo"],
        "tries": ["FP&A Manager", "FP&A Analyst", "Financial Analyst", "Director of FP&A"],
        "blurb": "budget, forecast and the variance story",
        "areas": ["midtown-ga", "alpharetta-ga", "sandy-springs-ga", "cumberland-ga", "buckhead-ga", "johns-creek-ga", "remote"],
        "desc": "FP&A recruiters for metro Atlanta: FP&A managers and analysts who own budgets, forecasts and variance reporting. Direct Hire, plus contract budget help.",
        "lead": "Staff Financial Group recruits FP&A managers and analysts who own the budget, the forecast and the monthly variance story for metro Atlanta companies. The search below shows live candidate previews, and names stay off the page.",
    },
    {
        "slug": "treasury-analyst",
        "name": "Treasury Analyst",
        "plural": "treasury analysts",
        "words": ["treasury", "analysts"],
        "search": "Treasury Analyst",
        "pay": None,
        "pay_name": "Treasury Analyst",
        "related": ["financial-analyst", "controller", "cfo"],
        "tries": ["Treasury Analyst", "Cash Manager", "Treasury Manager", "Financial Analyst"],
        "blurb": "daily cash, forecasts, banks and payment controls",
        "areas": ["midtown-ga", "buckhead-ga", "sandy-springs-ga", "cumberland-ga", "alpharetta-ga", "downtown-atlanta-ga", "remote"],
        "desc": "Treasury analyst and cash manager recruiters for metro Atlanta: daily cash, 13-week forecasts, bank relationships and payment controls. Direct Hire.",
        "lead": "Staff Financial Group recruits treasury analysts, cash managers and treasury managers for metro Atlanta companies. The search below shows live candidate previews, and names stay off the page.",
    },
    # Held (scripts/held_roles.py): written and ready, kept off the site until the pools grow.
    {
        "slug": "accounts-payable",
        "name": "Accounts Payable",
        "plural": "accounts payable specialists",
        "words": ["payables", "specialists"],
        "search": "Accounts Payable",
        "pay": None,
        "pay_name": "Accounts Payable",
        "related": ["accounts-receivable", "payroll", "bookkeeper"],
        "tries": ["Accounts Payable", "Accounts Payable Specialist", "Bookkeeper", "Payroll Specialist"],
        "blurb": "invoices, payments and vendor controls",
        "areas": ["sandy-springs-ga", "dunwoody-ga", "cumberland-ga", "alpharetta-ga", "norcross-ga", "duluth-ga", "remote"],
        "desc": "Accounts payable recruiters for metro Atlanta: AP specialists, leads and managers who match invoices, run payments and stop duplicates. Direct Hire or temp.",
        "lead": "Staff Financial Group places accounts payable specialists, leads and managers with metro Atlanta employers. The search below shows live candidate previews, and names stay off the page.",
    },
    {
        "slug": "accounts-receivable",
        "name": "Accounts Receivable",
        "plural": "accounts receivable specialists",
        "words": ["receivables", "specialists"],
        "search": "Accounts Receivable",
        "pay": None,
        "pay_name": "Accounts Receivable",
        "related": ["accounts-payable", "staff-accountant", "bookkeeper"],
        "tries": ["Accounts Receivable", "Billing Specialist", "Collections Specialist", "Bookkeeper"],
        "blurb": "billing, cash application, collections and credit",
        "areas": ["norcross-ga", "lawrenceville-ga", "college-park-ga", "alpharetta-ga", "midtown-ga", "duluth-ga", "remote"],
        "desc": "Accounts receivable recruiters for metro Atlanta: billing, cash application, collections and credit staff who keep the aging clean. Direct Hire or temp.",
        "lead": "Staff Financial Group fills billing, cash application, collections and credit seats for metro Atlanta businesses. The search below shows live candidate previews, and names stay off the page.",
    },
]

# The home page grid, the footer column and llms.txt read this list.
# An item is (label, href); href None means the position has no page and shows as plain text.
CATEGORIES = [
    {
        "label": "Finance Leadership",
        "href": None,
        "items": [
            ("CFO", "/cfo-recruiters"),
            ("VP of Finance", "/vp-of-finance-recruiters"),
            ("Controller", "/controller-recruiters"),
            ("Assistant Controller", "/controller-recruiters"),
            ("Accounting Manager", "/accounting-manager-recruiters"),
        ],
    },
    {
        "label": "Accounting",
        "href": None,
        "items": [
            ("Senior Accountant", "/senior-accountant-recruiters"),
            ("Staff Accountant", "/staff-accountant-recruiters"),
            ("Cost Accountant", "/cost-accountant-recruiters"),
            ("Bookkeeper", "/bookkeeper-recruiters"),
        ],
    },
    {
        "label": "FP&A and Treasury",
        "href": None,
        "items": [
            ("Financial Analyst", "/financial-analyst-recruiters"),
            ("FP&A Manager", "/fpa-recruiters"),
            ("FP&A Analyst", "/fpa-recruiters"),
            ("Treasury Analyst", "/treasury-analyst-recruiters"),
            ("Cash Manager", "/treasury-analyst-recruiters"),
        ],
    },
    {
        "label": "Tax",
        "href": "/tax-talent.html",
        "items": [
            ("Tax Manager", "/tax-manager-recruiters"),
            ("Tax Accountant", "/tax-accountant-recruiters"),
            ("Tax Senior", "/tax-accountant-recruiters"),
            ("Tax Analyst", "/tax-accountant-recruiters"),
        ],
    },
    {
        "label": "Payroll, AP and AR",
        "href": None,
        "items": [
            ("Payroll Manager", "/payroll-recruiters"),
            ("Payroll Specialist", "/payroll-recruiters"),
            ("Accounts Payable", None),
            ("Accounts Receivable", None),
            ("Billing and Collections", None),
        ],
    },
    {
        "label": "Audit and Compliance",
        "href": None,
        "items": [
            ("Internal Auditor", None),
            ("Audit Manager", None),
        ],
    },
    {
        "label": "Contract and Interim",
        "href": "/temps.html",
        "items": [
            ("Interim CFO", None),
            ("Interim Controller", None),
            ("Contract Accountant", None),
            ("Month-End Close Support", None),
        ],
    },
]

# The footer column: a short pick of position pages plus the hub.
FOOTER = [
    ("Controller", "/controller-recruiters"),
    ("CFO", "/cfo-recruiters"),
    ("VP of Finance", "/vp-of-finance-recruiters"),
    ("FP&A", "/fpa-recruiters"),
    ("Cost Accountant", "/cost-accountant-recruiters"),
    ("Tax Accountant", "/tax-accountant-recruiters"),
    ("Treasury Analyst", "/treasury-analyst-recruiters"),
    ("All Positions", "/finance-recruiters"),
]

# Recruiting Areas menu labels and the page each should open. The menu is copied onto every
# page, and on most pages these links still went to services.html. Labels appear both with a
# raw "&" and as "&amp;"; build_positions.py matches either. Internal Audit stays on services.html,
# and so does Accounts Payable and Receivable while those pages are held.
MENU = {
    "Controller & Accounting Manager": "/controller-recruiters",
    "CFO & VP Finance": "/cfo-recruiters",
    "Senior & Staff Accountant": "/senior-accountant-recruiters",
    "Financial Analyst & FP&A": "/financial-analyst-recruiters",
    "Tax Manager & Tax Analyst": "/tax-manager-recruiters",
    "Cost Accountant": "/cost-accountant-recruiters",
    "Treasury & Cash Management": "/treasury-analyst-recruiters",
    "Accounts Payable & Receivable": "/services.html",
    "Payroll Manager": "/payroll-recruiters",
}
