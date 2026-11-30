"""Every position Staff Financial places, and the copy for the position pages it was missing.

POSITIONS_WE_PLACE_v1 (2026-11-30). Gus: "do the same for staff financial", after NorthPoint,
MedPoint and LawStaff got "positions we place" pages modeled on Staff Financial's own role and
city pages. Staff Financial already had nine role hubs with city pages. Its Recruiting Areas menu
also named Cost Accountant, Treasury and Cash Management, and Accounts Payable and Receivable,
but those links went to services.html. ROLES below gives each of them a page.

Internal audit stays without a page: Gus held the audit manager pages on 11-29 (held_roles.py)
because the public candidate pool is thin. It is listed as plain text in the grid.

scripts/build_positions.py turns this file into the pages and the links to them.
All text here is plain text; the builder escapes it. Copy rules: write "and", never a raw "&"
(the term "FP&A" is the one exception),
no em dashes, no stats, no client or employer names, "Direct Hire", never "permanent".
Each role's copy is its own; do not reuse one role's sentences on another page.
"""

SITE = "https://www.stafffinancial.com"

# The home page grid, the footer column and llms.txt read this list.
# An item is (label, href); href None means the position has no page and shows as plain text.
CATEGORIES = [
    {
        "label": "Finance Leadership",
        "href": None,
        "items": [
            ("CFO", "/cfo-recruiters"),
            ("VP of Finance", "/cfo-recruiters"),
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
            ("FP&A Manager", "/financial-analyst-recruiters"),
            ("Treasury Analyst", "/treasury-analyst-recruiters"),
            ("Cash Manager", "/treasury-analyst-recruiters"),
        ],
    },
    {
        "label": "Tax",
        "href": "/tax-talent.html",
        "items": [
            ("Tax Manager", "/tax-manager-recruiters"),
            ("Tax Analyst", "/tax-manager-recruiters"),
            ("Senior Tax Accountant", "/tax-talent.html"),
        ],
    },
    {
        "label": "Payroll, AP and AR",
        "href": None,
        "items": [
            ("Payroll Manager", "/payroll-recruiters"),
            ("Payroll Specialist", "/payroll-recruiters"),
            ("Accounts Payable", "/accounts-payable-recruiters"),
            ("Accounts Receivable", "/accounts-receivable-recruiters"),
            ("Billing and Collections", "/accounts-receivable-recruiters"),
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
    ("Senior Accountant", "/senior-accountant-recruiters"),
    ("Cost Accountant", "/cost-accountant-recruiters"),
    ("Treasury Analyst", "/treasury-analyst-recruiters"),
    ("Accounts Payable", "/accounts-payable-recruiters"),
    ("Accounts Receivable", "/accounts-receivable-recruiters"),
    ("All Positions", "/finance-recruiters"),
]

# Recruiting Areas menu labels and the page each should open. The menu is copied onto every
# page, and on most pages these links still went to services.html. Labels appear both with a
# raw "&" and as "&amp;"; build_positions.py matches either. Internal Audit stays on services.html.
MENU = {
    "Controller & Accounting Manager": "/controller-recruiters",
    "CFO & VP Finance": "/cfo-recruiters",
    "Senior & Staff Accountant": "/senior-accountant-recruiters",
    "Financial Analyst & FP&A": "/financial-analyst-recruiters",
    "Tax Manager & Tax Analyst": "/tax-manager-recruiters",
    "Cost Accountant": "/cost-accountant-recruiters",
    "Treasury & Cash Management": "/treasury-analyst-recruiters",
    "Accounts Payable & Receivable": "/accounts-payable-recruiters",
    "Payroll Manager": "/payroll-recruiters",
}

# One entry per new page. "cities" are accounting-recruiters/<slug> pages that fit the role.
# "related" are existing or new position pages: (label, href).
ROLES = [
    {
        "slug": "cost-accountant",
        "title": "Cost Accountant",
        "plural": "Cost Accountants",
        "search": "Cost Accountant",
        "desc": "Cost accountant recruiters for metro Atlanta plants and distributors: standard costs, inventory, variances and product margin. Direct Hire or contract.",
        "hero": "Plants, distributors and processors across metro Atlanta and north Georgia hire their cost accountants through Staff Financial Group. Our shortlists are people who can walk a production floor, trace a variance to its cause and explain product margin to a plant manager and a CFO in the same week.",
        "work_h2": "What a Cost Accountant Owns",
        "work": "A cost accountant keeps product cost right. That means maintaining standard costs, bills of material and routings in the ERP, rolling standards forward each year, booking and explaining purchase price, labor and overhead variances, valuing inventory at month-end, and leading physical counts and cycle count reconciliations. In many plants the same person prepares capital requests, tracks scrap and yield, and answers the question owners eventually ask: which products actually make money.",
        "screen_h2": "How We Screen Cost Accounting Candidates",
        "screen": "We ask which costing method the candidate ran (standard, actual, job or process), which ERP held the bills of material (SAP, Oracle, Epicor, Infor, Microsoft Dynamics, NetSuite or another) and how often they were out on the floor. We ask them to walk through the largest variance they had to explain and what the plant changed afterward. For food, chemical and packaging plants, we also ask about yield, by-products and lot tracking.",
        "scope_h2": "Questions to Settle Before the Search Opens",
        "scope": "One plant or several? Does the seat sit at the plant and report to a plant controller, or at headquarters? Are the standards sound, or does this hire need to rebuild them? Is a system change coming? Is it an individual seat or a cost accounting manager with a team? The answers tell us whether to recruit only from your industry or from any shop with strong costing.",
        "where_h2": "Where Atlanta Cost Accountants Work",
        "where": "Cost accounting seats cluster where goods are made and shipped: plants and distribution centers in Gwinnett and up I-85 toward Gainesville and Jackson County, flooring and textile mills along I-75 toward Dalton, poultry and food processors around Gainesville, and industrial parks near the airport and in Henry and Douglas counties. Many candidates will pick a plant near home over a bigger title across the metro, so we check the commute first.",
        "terms_h2": "Direct Hire, Contract or Temp-to-Hire",
        "terms": "Most cost accountant searches are Direct Hire. When a plant needs help through a physical inventory, a standard cost update or an ERP cutover, we place a contract cost accountant and act as Employer of Record.",
        "pay": "Pay turns on the plant, the system and the scope, and we settle a range with you before anyone is called; the {guide} lists metro Atlanta accounting pay by title.",
        "preview": "Our candidate previews show cost accounting backgrounds before a call. Names and contact details come once you pick someone to meet.",
        "start_q": "How do I open a cost accountant search?",
        "start_a": "Fill in the Get Started form below with the plant location, the ERP and when you need someone. A recruiter follows up to set the search.",
        "cities": ["norcross-ga", "lawrenceville-ga", "gainesville-ga", "mcdonough-ga", "douglasville-ga", "kennesaw-ga", "college-park-ga"],
        "related": [
            ("Senior Accountant", "/senior-accountant-recruiters"),
            ("Staff Accountant", "/staff-accountant-recruiters"),
            ("Controller", "/controller-recruiters"),
            ("Financial Analyst", "/financial-analyst-recruiters"),
        ],
        "faq": [
            ("Do cost accountants need manufacturing experience?", "For most plants, yes. Costing in a services company is mostly allocations, while a plant needs someone who understands routings, scrap and inventory. We open the search to distribution or process industries when the costing work matches yours."),
            ("Can you find a cost accountant who knows our ERP?", "Often. We ask about the system in the first screen and tell you which candidates used it for costing, not only for entering invoices."),
            ("How is a cost accountant different from a plant controller?", "A cost accountant builds and explains product cost. A plant controller owns the plant's full profit and loss, the close and usually a team. We help you work out which of the two the opening calls for."),
            ("Can you place a contract cost accountant for a physical inventory?", "Yes. We place contract cost accountants for counts, standard cost updates and system conversions, and they work on our payroll as Employer of Record."),
        ],
    },
    {
        "slug": "treasury-analyst",
        "title": "Treasury Analyst",
        "plural": "Treasury Analysts",
        "search": "Treasury Analyst",
        "desc": "Treasury analyst and cash manager recruiters for metro Atlanta: daily cash, 13-week forecasts, bank relationships and payment controls. Direct Hire.",
        "hero": "When a company outgrows a controller watching the bank balance, it needs treasury staff. Staff Financial Group finds treasury analysts, cash managers and treasury managers for metro Atlanta employers: people who know where every dollar sits each morning, can forecast next month's needs and keep bank accounts and payment controls in order.",
        "work_h2": "What a Treasury Analyst Owns",
        "work": "A treasury analyst builds the daily cash position from bank reports, moves money between accounts, funds payroll and vendor runs, and maintains the 13-week cash forecast. Treasury teams also manage bank accounts and authorized signers, track borrowing under credit facilities and covenant tests, invest excess cash under policy and, in companies with foreign operations, watch currency exposure. A treasury manager adds the bank relationships, the cash policy and the treasury system.",
        "screen_h2": "How We Screen Treasury Candidates",
        "screen": "We ask treasury candidates how they built the daily position and the forecast, how close the forecast came and what they changed when it missed, which bank portals they used, and whether they worked in a treasury management system such as Kyriba or in spreadsheets. We ask about covenant reporting, letters of credit, and wire and ACH controls, including who could release a payment.",
        "scope_h2": "Before a Treasury Search Starts",
        "scope": "Is this a first treasury hire in a company where the controller has handled cash, or a seat on an established team? How many banks and accounts? Is there debt with covenants? Foreign entities or currency? Will this person own the forecast or feed it to FP&A? Analyst or manager? Treasury pools are smaller than accounting pools, so clear answers shorten the search.",
        "where_h2": "Where Atlanta Treasury Teams Sit",
        "where": "Treasury seats concentrate in corporate headquarters and larger private companies: Midtown and Buckhead towers, Perimeter Center, Cumberland and Alpharetta, plus the payments and financial services companies spread across the north side. Many treasury candidates come from corporate banking and treasury services, and some roles run hybrid.",
        "terms_h2": "Direct Hire or Contract",
        "terms": "Treasury searches are usually Direct Hire. For a gap between hires, a bank migration or a new credit facility, we can place a contract treasury analyst and act as Employer of Record.",
        "pay": "Treasury pay depends on the size of the cash book and whether debt is involved. We set the range together up front, using the {guide} as a starting point.",
        "preview": "Browse treasury and cash management profiles in our candidate search. We hold back names and contact information until you choose a candidate to talk to.",
        "start_q": "What do you need from us to begin a treasury search?",
        "start_a": "Call 404-250-0790 or 678-777-5627, or send the Get Started form with the number of banks, any debt and your start date.",
        "cities": ["midtown-ga", "buckhead-ga", "sandy-springs-ga", "cumberland-ga", "alpharetta-ga", "downtown-atlanta-ga", "remote"],
        "related": [
            ("Financial Analyst", "/financial-analyst-recruiters"),
            ("Controller", "/controller-recruiters"),
            ("CFO", "/cfo-recruiters"),
            ("Accounts Receivable", "/accounts-receivable-recruiters"),
        ],
        "faq": [
            ("Do treasury analysts need a CTP?", "No. The Certified Treasury Professional credential helps, but few roles require it. We screen for cash forecasting, bank operations and payment controls first."),
            ("Can a financial analyst move into treasury?", "Sometimes. Analysts who built cash forecasts or covenant models make the move well. We tell you which candidates have run daily cash and which have only forecasted it."),
            ("Do you recruit treasury managers and cash managers?", "Yes. For managers we look at bank relationships, debt and policy work, and the size of the team they led."),
            ("Can you recruit treasury staff from banks?", "Yes. Corporate banking and treasury services staff often move to company treasury teams, and we check whether they have worked on the company side of the relationship."),
        ],
    },
    {
        "slug": "accounts-payable",
        "title": "Accounts Payable",
        "plural": "Accounts Payable Specialists",
        "search": "Accounts Payable",
        "desc": "Accounts payable recruiters for metro Atlanta: AP specialists, leads and managers who match invoices, run payments and stop duplicates. Direct Hire or temp.",
        "hero": "Paying vendors is a control job as much as a clerical one. Staff Financial Group places accounts payable specialists, leads and managers with metro Atlanta employers that need the right vendor paid the right amount on time, duplicate and fraudulent payments stopped before they leave the bank, and a clean vendor master.",
        "work_h2": "What an Accounts Payable Team Owns",
        "work": "Payables staff match invoices to purchase orders and receipts, code and route invoices for approval, run payment batches by check, ACH and card, answer vendor calls and statements, and tie the AP subledger to the general ledger at month-end. Larger teams add vendor setup and W-9 collection, 1099 reporting, travel and expense audit, and use tax review on purchases. An AP manager also owns the approval matrix, payment controls and the automation tools.",
        "screen_h2": "How We Screen AP Candidates",
        "screen": "We ask AP candidates how many invoices they handled in a typical week, whether they worked with three-way match, which systems they used (an ERP plus tools such as Bill, Coupa, AvidXchange, Tipalti or Concur), and how they confirmed a vendor's bank change before releasing a payment. For leads and managers, we ask how they cut late payments or duplicate invoices and how they ran year-end 1099s.",
        "scope_h2": "What to Decide Before an AP Search",
        "scope": "How many invoices a month, and across how many entities? Is there a team, or is this one person doing it all? Is invoice automation in place or coming? Does the job also cover receivables, expense reports or vendor setup? Specialist, lead or manager? The answers decide whether a strong processor or a process owner is the right hire.",
        "where_h2": "Where Atlanta AP Roles Are",
        "where": "Payables jobs sit wherever invoices pile up: shared service centers in Perimeter Center, Cumberland and Alpharetta, distributors in Norcross and Duluth, hospital and physician group business offices across the metro, and growing companies in Midtown. Many AP teams work hybrid or fully remote, which widens the pool, so for remote candidates we also ask about home setup and payment security.",
        "terms_h2": "Direct Hire, Temp-to-Hire or Temporary",
        "terms": "We fill AP roles as Direct Hire, temp-to-hire or temporary placements. A temp AP specialist can clear an invoice backlog, cover a leave or carry the team through a system go-live, and we payroll temporary staff as Employer of Record.",
        "pay": "AP pay follows volume, systems and whether the role leads others. Check the {guide} for metro Atlanta numbers, and we confirm a range with you before outreach.",
        "preview": "Search our previews for payables experience by title and skill. A candidate's name and contact details are released when you ask for an introduction.",
        "start_q": "How do we get an AP search started?",
        "start_a": "Send the form on this page with your monthly invoice volume, your systems and whether the seat is remote, hybrid or in the office.",
        "cities": ["sandy-springs-ga", "dunwoody-ga", "cumberland-ga", "alpharetta-ga", "norcross-ga", "duluth-ga", "remote"],
        "related": [
            ("Accounts Receivable", "/accounts-receivable-recruiters"),
            ("Payroll", "/payroll-recruiters"),
            ("Bookkeeper", "/bookkeeper-recruiters"),
            ("Staff Accountant", "/staff-accountant-recruiters"),
        ],
        "faq": [
            ("Do you place AP managers as well as specialists?", "Yes. We recruit AP specialists, leads, supervisors and managers, and we screen managers for controls, team size and automation projects."),
            ("Can a temporary AP specialist clear our invoice backlog?", "Yes. Tell us the volume and the system, and we place temporary AP staff for backlogs, leaves and conversions."),
            ("Should one person handle payables and receivables?", "In a small company, often yes. In larger teams the jobs split because the controls differ, and we tell you what candidates on each side expect."),
            ("Do you screen for payment fraud awareness?", "Yes. We ask how candidates verified bank detail changes and spotted fake invoices, because one bad payment can cost more than the hire."),
        ],
    },
    {
        "slug": "accounts-receivable",
        "title": "Accounts Receivable",
        "plural": "Accounts Receivable Specialists",
        "search": "Accounts Receivable",
        "desc": "Accounts receivable recruiters for metro Atlanta: billing, cash application, collections and credit staff who keep the aging clean. Direct Hire or temp.",
        "hero": "Billing, cash application, collections and credit: Staff Financial Group fills each of these receivables seats for metro Atlanta businesses. The people we present get invoices out correctly, apply cash the day it lands and bring past-due balances in without losing the customer.",
        "work_h2": "What Receivables Work Covers",
        "work": "Receivables work starts with billing: creating invoices from orders, contracts or time records and fixing errors before the customer finds them. Then comes cash application, matching payments and remittances to open invoices, followed by collection calls and emails, dispute research with sales and customer service, credit reviews for new and growing accounts, and the aging the controller reads each month. In healthcare, the same seat may also work insurance claims and patient balances.",
        "screen_h2": "How We Screen AR, Billing and Collections Candidates",
        "screen": "We ask receivables candidates how many accounts they owned and how the past-due balance moved while they owned them, whether they applied cash from lockbox files, which billing and ERP systems they used, and how they handled a customer who disputed an invoice. For credit roles, we ask how they set limits and what they reviewed. For collections, we listen to how they talk about customers, because tone keeps accounts.",
        "scope_h2": "Before a Receivables Search Opens",
        "scope": "Billing, cash application, collections or all three? Business customers or consumers? How many accounts and invoices a month? Does the role set credit limits? Are retailer deductions and chargebacks part of it? Specialist or manager? The answers decide whether we look for a billing specialist, a collector or an AR lead.",
        "where_h2": "Where Atlanta Receivables Teams Work",
        "where": "Receivables seats follow the customers: Gwinnett distributors and manufacturers off I-85 that bill retailers and contractors, freight and logistics companies near the airport, healthcare groups across the metro, and software and services companies in Alpharetta and Midtown that bill on subscriptions. Cash application and collections often run remote.",
        "terms_h2": "Ways to Hire Receivables Staff",
        "terms": "AR hires can be Direct Hire, temp-to-hire or temporary. Temporary receivables help is common at quarter-end, during an aging cleanup or when a billing system changes. Temporary staff are on our payroll, with Staff Financial Group as Employer of Record.",
        "pay": "Receivables pay varies with the mix of billing, collections and credit work. We agree on a number before the search opens, and the {guide} shows Atlanta ranges by title.",
        "preview": "Look through billing, collections and AR profiles in the candidate search, then tell us whom you want to meet and we share full details.",
        "start_q": "What is the first step for a receivables search?",
        "start_a": "Tell us through the Get Started form which parts of receivables the job covers, your billing system and the timing, or phone 678-777-5627.",
        "cities": ["norcross-ga", "lawrenceville-ga", "college-park-ga", "alpharetta-ga", "midtown-ga", "duluth-ga", "remote"],
        "related": [
            ("Accounts Payable", "/accounts-payable-recruiters"),
            ("Staff Accountant", "/staff-accountant-recruiters"),
            ("Treasury Analyst", "/treasury-analyst-recruiters"),
            ("Bookkeeper", "/bookkeeper-recruiters"),
        ],
        "faq": [
            ("Do you recruit collections specialists?", "Yes. We recruit commercial and consumer collectors and screen for how they keep the relationship while they collect."),
            ("Can you find a billing specialist who knows our system?", "Often. We ask about billing and ERP systems in the first screen and point out candidates who have used yours."),
            ("Do you place credit analysts and AR managers?", "Yes. For credit roles we look at how candidates set and reviewed limits, and for managers we look at team size and the aging they inherited."),
            ("Can a temporary AR specialist clean up old balances?", "Yes. We place temporary staff to research old balances, unapplied cash and disputes, and they stay on our payroll while they do it."),
        ],
    },
]
