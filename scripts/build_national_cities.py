"""Build the national city pages under accounting-recruiters/ (NATIONAL_CITY_PAGES_v1).

Gus 11-29: "add national city pages like lawstaff has". Same 15 metros as
lawstaffgroup.net/locations. Staff Financial runs Direct Hire searches there,
on site or remote, and places contract staff only in states where it can
payroll (the same promise as accounting-recruiters/remote). 100X has almost no
candidates in these metros, so the pages describe the market and the service
and carry no candidate cards.

Each page keeps the menu, footer and form of accounting-recruiters/alpharetta-ga.html
so the site stays consistent. Re-run after editing the copy below:

    python scripts/build_national_cities.py

It rewrites the 15 pages and adds any missing entries to sitemap.xml and llms.txt.
The hub (accounting-recruiters/index.html) and the home page link list are edited by hand.

HIRING_RULES_v1 (11-30): each page also gets a "Hiring Finance Staff in <state>" panel from
scripts/state_hiring_rules.py (pay posting, pay history, credit checks, CPA licensing), labeled
general information, not legal advice. Files are written with their own line endings and only
when the content changes, so a rerun with no copy edits changes no files.
"""

import html
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_positions import write as write_keep_eol  # noqa: E402
from state_hiring_rules import NOTE as RULES_NOTE, RULES as HIRING_RULES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.stafffinancial.com"
DIR = ROOT / "accounting-recruiters"
TEMPLATE = DIR / "alpharetta-ga.html"


def esc(text):
    return html.escape(text, quote=True)


CITIES = [
    {
        "slug": "new-york-ny",
        "name": "New York",
        "place": "New York, NY",
        "h1_place": "New York, NY",
        "state": "New York",
        "areas": ["New York, New York"],
        "short": "fund accountants, controllers, FP&A and tax",
        "hero": "New York employers hire finance people who can keep up with funds, banks and fast-moving companies.",
        "market_h2": "New York's Finance Hiring: Midtown, Lower Manhattan and Hudson Yards",
        "market": [
            "New York has the deepest finance job market in the country. Banks, asset managers, hedge funds and private equity firms fill Midtown and Lower Manhattan, and Hudson Yards has added newer headquarters. Their accounting teams run fund accounting, investor reporting, management company books and the regulatory filings that come with managing other people's money.",
            "Outside financial services, media, advertising, fashion, real estate and a large nonprofit sector hire controllers and staff accountants who know their industry's rules, from production costs and royalties to restricted grants. We tell you up front which world each candidate comes from, because a fund accountant and a media controller are not interchangeable.",
        ],
        "roles": "Fund accountants and senior fund accountants, management company and carried interest accountants, SEC and financial reporting managers, FP&A analysts, controllers for real estate and media companies, and tax staff who prepare partnership returns and K-1s. For quarter-end, audit season or a system conversion, we place contract accountants.",
        "rules_h2": "New York Rules That Shape a Finance Hire",
        "rules": "New York City and New York State require most employers to post a good-faith pay range with each job, so we agree on the range with you before the search opens. New York City also taxes the income of its residents, which comes up when a candidate weighs a Manhattan offer against a commute from New Jersey or Connecticut. If the role calls for a CPA, we confirm the candidate's New York license status before you make an offer.",
        "work_h2": "Commute and Work Style in New York",
        "work": "New York candidates commute by train from all five boroughs, Westchester, Long Island, New Jersey and Connecticut, so the subway or rail line matters as much as the miles. Many finance teams here have brought staff back to the office for most of the week, while some fund administrators and smaller firms hire remote. We confirm each candidate's commute and in-office expectations before you interview.",
        "faq": [
            ("Do you recruit fund accountants for hedge funds and private equity?", "Yes. We screen for the fund work you need, such as NAV and capital calls, management company books, waterfalls and carried interest, or investor reporting, and for whether the candidate worked at a fund or a fund administrator."),
            ("Do New York job postings need a pay range?", "Yes, for most employers. New York City and New York State require a good-faith pay range in job postings, and we set the range with you before we post or contact candidates."),
        ],
        "nearby": ["boston-ma", "washington-dc", "charlotte-nc"],
    },
    {
        "slug": "los-angeles-ca",
        "name": "Los Angeles",
        "place": "Los Angeles, CA",
        "h1_place": "Los Angeles, CA",
        "state": "California",
        "areas": ["Los Angeles, California"],
        "short": "production, cost and staff accountants, controllers and FP&A",
        "hero": "Los Angeles employers need finance people who know their industry, from studios and production companies to aerospace, logistics and consumer brands.",
        "market_h2": "Los Angeles Finance Hiring: Downtown, Century City and the South Bay",
        "market": [
            "Los Angeles finance hiring follows its industries. Entertainment and media companies in Burbank, Hollywood and Century City need accountants who understand production costs, participations and residuals. Aerospace and defense firms in the South Bay hire cost accountants who know government contract rules, and the ports of Los Angeles and Long Beach anchor a large logistics and import economy.",
            "Downtown and the Westside add law firms, real estate owners, private equity and a long list of consumer brands. Many of these companies are mid-sized and want a controller or senior accountant who can run the close without a large team behind them.",
        ],
        "roles": "Production and entertainment accountants, cost accountants for aerospace and manufacturing, controllers and accounting managers for consumer brands and real estate, FP&A analysts, and tax staff who know California filings. Contract accountants cover production timelines, audit preparation and ERP moves.",
        "rules_h2": "California Rules That Shape a Finance Hire",
        "rules": "California requires employers with 15 or more employees to include a pay scale in job postings. The state does not enforce most non-compete agreements, so candidates here can move between competitors more freely than in many states. California also sets a higher salary floor for exempt employees than federal law, which matters when you classify a staff accountant role. We work through these points with you before the search opens.",
        "work_h2": "Commute and Work Style in Los Angeles",
        "work": "In Los Angeles, the freeway between home and office decides more offers than the title does. A candidate in the San Fernando Valley rarely wants a daily drive to the South Bay, and the reverse is just as true. Hybrid schedules are common, and we screen for commute and in-office days early so offers are not lost to the 405 or the 10.",
        "faq": [
            ("Do you recruit production and entertainment accountants?", "Yes. For studios, production companies and media firms we look for candidates who have tracked production budgets and costs, and for participations and residuals experience when the role calls for it."),
            ("Does California require a pay range in job postings?", "Yes, for employers with 15 or more employees. We agree on the pay scale with you before we post or contact candidates."),
        ],
        "nearby": ["san-francisco-ca", "phoenix-az", "seattle-wa"],
    },
    {
        "slug": "san-francisco-ca",
        "name": "San Francisco Bay Area",
        "place": "San Francisco, CA",
        "h1_place": "the San Francisco Bay Area",
        "state": "California",
        "areas": ["San Francisco, California", "San Jose, California", "Oakland, California"],
        "short": "revenue and SEC accountants, controllers and FP&A",
        "hero": "Bay Area employers hire finance people who can keep pace with venture-backed growth and public-company reporting.",
        "market_h2": "Bay Area Finance Hiring: San Francisco, Silicon Valley and the East Bay",
        "market": [
            "The Bay Area's finance teams are shaped by venture-backed technology. Software and AI companies in San Francisco's SoMa and Financial District, and across Silicon Valley from Palo Alto to San Jose, need accountants who can handle revenue recognition under ASC 606, stock-based compensation and the board and investor reporting that comes with each funding round.",
            "South San Francisco and the Peninsula add biotech companies with research accruals and grant accounting, while Oakland and the East Bay bring healthcare, logistics and established corporate offices. We tell you which candidates have worked before an IPO, at a public company, or both.",
        ],
        "roles": "Revenue accountants, technical accounting managers, SEC reporting and SOX staff, FP&A analysts who track SaaS metrics, controllers for growth-stage companies, and equity and stock plan accountants. For an audit, IPO readiness work or a system move, we place contract accountants.",
        "rules_h2": "California Rules That Shape a Bay Area Hire",
        "rules": "California law voids most non-compete agreements, which keeps Bay Area finance talent mobile between startups and public companies. Employers with 15 or more employees must post a pay scale with each job, and California's salary floor for exempt employees sits well above the federal one. We set the pay range and the role's classification with you before the search opens.",
        "work_h2": "Commute and Work Style in the Bay Area",
        "work": "Bay Area candidates weigh BART, Caltrain and bridge traffic when they look at an office. Many technology finance teams are hybrid, and some hire remote staff across the country. When the role is on site, we look first at candidates who already live on that side of the Bay.",
        "faq": [
            ("Do you recruit accountants with ASC 606 and stock compensation experience?", "Yes. We screen for the technical work your team does, such as multi-element revenue arrangements, usage-based billing or equity plan administration, and ask candidates to walk through a real example."),
            ("Can you find a controller to get us ready for an IPO?", "Yes. We look for controllers and accounting managers who have built SOX controls, closed on a public-company timeline or worked through an S-1."),
        ],
        "nearby": ["los-angeles-ca", "seattle-wa", "denver-co"],
    },
    {
        "slug": "chicago-il",
        "name": "Chicago",
        "place": "Chicago, IL",
        "h1_place": "Chicago, IL",
        "state": "Illinois",
        "areas": ["Chicago, Illinois"],
        "short": "cost and plant accountants, controllers, FP&A and tax",
        "hero": "Chicago employers hire finance people for trading firms, manufacturers, insurers and headquarters across the city and suburbs.",
        "market_h2": "Chicago Finance Hiring: The Loop, River North and the Suburbs",
        "market": [
            "Chicago has one of the most balanced finance job markets in the country. Trading firms and exchanges, banks, insurers and large accounting firms fill the Loop, while River North and Fulton Market add technology companies and consumer brands. Manufacturing, food and logistics companies run headquarters across the city and the suburbs.",
            "Suburban corridors such as Oak Brook, Schaumburg and the North Shore hold many of those headquarters, and their accounting teams look for cost accountants, plant controllers and consolidation managers. We recruit for downtown and suburban roles and tell you which candidates know manufacturing cost systems.",
        ],
        "roles": "Cost and plant accountants, controllers and consolidation managers for multi-entity companies, FP&A analysts, internal auditors, treasury analysts and tax staff. Contract accountants cover month-end backlogs, audits and ERP projects.",
        "rules_h2": "Illinois Rules That Shape a Finance Hire",
        "rules": "Illinois requires employers with 15 or more employees to include the pay scale and a general description of benefits in job postings, so we set both with you before the search opens. Illinois also limits non-compete agreements for employees below set earnings levels, and Chicago has its own paid leave ordinance. We flag the points that apply to your role before you make an offer.",
        "work_h2": "Commute and Work Style in Chicago",
        "work": "Chicago candidates plan around the Metra and the L as much as the expressways. A North Side candidate may not want a daily drive to the western suburbs, and a suburban candidate may not want the train into the Loop. Hybrid schedules are common, and we confirm commute fit before you interview.",
        "faq": [
            ("Do you recruit cost accountants for manufacturers?", "Yes. We look for standard costing, inventory valuation and variance analysis experience, and for the ERP your plants run."),
            ("Do Illinois job postings need a pay range?", "Yes, for employers with 15 or more employees. Illinois requires the pay scale and a general description of benefits, and we set both with you before posting."),
        ],
        "nearby": ["denver-co", "dallas-tx", "nashville-tn"],
    },
    {
        "slug": "dallas-tx",
        "name": "Dallas–Fort Worth",
        "place": "Dallas–Fort Worth, TX",
        "h1_place": "Dallas–Fort Worth",
        "state": "Texas",
        "areas": ["Dallas, Texas", "Fort Worth, Texas"],
        "short": "controllers, SEC and real estate accountants, FP&A and tax",
        "hero": "Dallas–Fort Worth employers are building finance teams for headquarters, banks, real estate and investment firms across the region.",
        "market_h2": "Dallas–Fort Worth Finance Hiring: Uptown, Las Colinas and Legacy West",
        "market": [
            "Dallas–Fort Worth has drawn a steady stream of corporate headquarters and regional offices, and each move brings a finance team to build. Uptown and Downtown Dallas hold banks, private equity and investment firms, Las Colinas in Irving has a large cluster of headquarters, and Plano and Frisco along the Dallas North Tollway add Legacy West and newer campuses.",
            "Fort Worth adds aviation, defense, energy and real estate. When a company moves into the region and needs an accounting team at once, we recruit the controller, managers and staff together so the team can close its first month on time.",
        ],
        "roles": "Controllers and assistant controllers, consolidation and SEC reporting accountants, FP&A analysts, real estate and fund accountants, and tax staff who handle Texas franchise tax and multistate filings. Contract accountants help with a relocation build-out, an audit or an ERP conversion.",
        "rules_h2": "Texas Rules That Shape a Finance Hire",
        "rules": "Texas has no state personal income tax, which helps when you ask a candidate to relocate from California, Illinois or the Northeast. Companies here still file the Texas franchise tax, so tax roles often call for that experience. Texas has no statewide law requiring pay ranges in job postings, but candidates moving from states that have one expect a number, so we set a range with you before the search opens.",
        "work_h2": "Commute and Work Style in Dallas–Fort Worth",
        "work": "Dallas–Fort Worth is a driving market spread across a large area. A candidate in Fort Worth rarely wants a daily commute to Plano, so we look at where each candidate lives along I-635, the Tollway and SH 114 before you interview. In-office expectations vary by company, and we confirm them up front.",
        "faq": [
            ("Can you staff a new accounting team for a company relocating to Dallas?", "Yes. We can recruit the controller first and then the staff around them, or run the searches together so the team starts within the same few weeks."),
            ("Do you recruit Texas franchise tax specialists?", "Yes. For tax roles we screen for Texas franchise tax and multistate income and sales tax experience, as the role requires."),
        ],
        "nearby": ["houston-tx", "austin-tx", "phoenix-az"],
    },
    {
        "slug": "houston-tx",
        "name": "Houston",
        "place": "Houston, TX",
        "h1_place": "Houston, TX",
        "state": "Texas",
        "areas": ["Houston, Texas"],
        "short": "oil and gas revenue, JIB and project accountants, controllers",
        "hero": "Houston employers hire finance people who understand energy, healthcare, construction and the port economy.",
        "market_h2": "Houston Finance Hiring: Downtown, the Energy Corridor and the Medical Center",
        "market": [
            "Energy sets the pace of Houston's finance hiring. Oil and gas producers, midstream companies, oilfield services firms and a growing number of renewable energy companies run accounting teams Downtown and along the Energy Corridor on I-10. Those teams need revenue accountants, joint interest billing specialists and accountants who understand lease operating statements and commodity pricing.",
            "The Texas Medical Center, the Port of Houston, petrochemical plants along the Ship Channel, and engineering and construction firms add steady demand for cost accountants, project accountants and controllers.",
        ],
        "roles": "Oil and gas revenue accountants, joint interest billing (JIB) analysts, land and royalty accountants, project and cost accountants for construction and engineering, healthcare finance staff, controllers and FP&A analysts. Contract accountants cover audit season, acquisitions and system conversions.",
        "rules_h2": "Texas Rules That Shape a Houston Hire",
        "rules": "Like the rest of Texas, Houston has no state personal income tax, which makes relocation offers easier to compare. Businesses here pay the Texas franchise tax, and energy companies also handle severance taxes and royalty reporting, so tax and revenue roles call for that background. Texas has no statewide pay range posting law, and we set a realistic range with you anyway, because energy pay moves with the commodity cycle.",
        "work_h2": "Commute and Work Style in Houston",
        "work": "Houston is a driving city, and the distance between Katy, The Woodlands, Sugar Land and Downtown can make or break an offer. Energy Corridor roles draw from the west side and Downtown roles from across the region. We check commute and in-office expectations before you interview.",
        "faq": [
            ("Do you recruit joint interest billing and oil and gas revenue accountants?", "Yes. We screen for JIB, revenue distribution, division orders and lease operating statement experience, and for the oil and gas accounting software your team uses."),
            ("Do you place project accountants for construction and engineering firms?", "Yes. We look for percentage-of-completion revenue, job costing and contract billing experience."),
        ],
        "nearby": ["dallas-tx", "austin-tx", "miami-fl"],
    },
    {
        "slug": "austin-tx",
        "name": "Austin",
        "place": "Austin, TX",
        "h1_place": "Austin, TX",
        "state": "Texas",
        "areas": ["Austin, Texas"],
        "short": "revenue accountants, first controllers, FP&A and tax",
        "hero": "Austin employers hire finance people who can grow with technology companies, from a startup's first close to a public company's quarter.",
        "market_h2": "Austin Finance Hiring: Downtown, the Domain and Round Rock",
        "market": [
            "Austin's finance hiring is driven by technology. Software companies, semiconductor makers and the large tech employers that opened campuses here hire revenue accountants, FP&A analysts and controllers, especially Downtown, around the Domain in North Austin and in Round Rock.",
            "State government, the University of Texas, healthcare systems and a busy startup scene add public sector, nonprofit and venture-backed roles. Many startups need their first controller, and we tell you which candidates have built a finance function from scratch.",
        ],
        "roles": "Revenue and technical accountants, FP&A analysts who model SaaS metrics, first controllers for startups, cost accountants for semiconductor and hardware makers, and tax staff for multistate filings. Contract accountants help with audits, fundraising diligence and ERP moves.",
        "rules_h2": "Texas Rules That Shape an Austin Hire",
        "rules": "Texas has no state personal income tax, which helps Austin recruit finance people from California and the coasts. Texas franchise tax and multistate sales tax on software come up often in Austin tax roles. Texas has no pay range posting law, but many Austin candidates come from states that do, so we set a range with you before we contact them.",
        "work_h2": "Commute and Work Style in Austin",
        "work": "Austin candidates watch I-35 and MoPac traffic closely, and North Austin and Round Rock roles draw from different neighborhoods than Downtown. Hybrid work is common in technology finance teams. We confirm commute and office expectations before you interview.",
        "faq": [
            ("Can you find a first controller for an Austin startup?", "Yes. We look for controllers who have built the close, chosen systems and worked with investors and auditors at a company your size."),
            ("Do you recruit accountants who know SaaS revenue?", "Yes. We screen for ASC 606, deferred revenue and subscription billing experience."),
        ],
        "nearby": ["dallas-tx", "houston-tx", "denver-co"],
    },
    {
        "slug": "miami-fl",
        "name": "Miami",
        "place": "Miami, FL",
        "h1_place": "Miami, FL",
        "state": "Florida",
        "areas": ["Miami, Florida"],
        "short": "bilingual accountants, controllers, fund and real estate staff",
        "hero": "Miami employers hire finance people for funds, banks, multinational headquarters and real estate, often in two languages.",
        "market_h2": "Miami Finance Hiring: Brickell, Coral Gables and Doral",
        "market": [
            "Miami's finance market has grown fast. Brickell has become a hub for banks, investment firms and fund managers, many of them new to the city. Coral Gables holds the Latin American headquarters of many multinational companies, and Doral, near the airport, is home to logistics, trade and distribution businesses.",
            "Tourism, hospitality, real estate development and healthcare add steady hiring. Many roles here call for accountants who can report to a parent company in another country, work in Spanish and English, and handle foreign currency and intercompany accounts.",
        ],
        "roles": "Bilingual Spanish-English accountants and controllers, consolidation and intercompany accountants, fund and investment accountants, real estate and hospitality accountants, FP&A analysts and tax staff. Contract accountants help with audits, year-end close and acquisitions.",
        "rules_h2": "Florida Rules That Shape a Finance Hire",
        "rules": "Florida has no state personal income tax, a large part of why fund managers and companies keep moving finance teams to Miami. Florida does have a corporate income tax and its own sales tax rules, and companies that report to a foreign parent may need U.S. GAAP and IFRS side by side. Florida has no statewide pay range posting law; we still agree on a range with you before the search opens.",
        "work_h2": "Commute and Work Style in Miami",
        "work": "Miami-Dade traffic and the causeways shape commute choices, and many candidates live in Broward County and drive south. We confirm each candidate's commute, office expectations and language skills before you interview.",
        "faq": [
            ("Can you find bilingual Spanish-English accountants?", "Yes. When the role calls for Spanish, we confirm language ability during screening, including whether the candidate has reported to a Latin American parent or subsidiary."),
            ("Do you recruit accountants with IFRS and foreign currency experience?", "Yes. For multinational headquarters we screen for IFRS, intercompany eliminations and foreign currency remeasurement."),
        ],
        "nearby": ["charlotte-nc", "houston-tx", "new-york-ny"],
    },
    {
        "slug": "boston-ma",
        "name": "Boston",
        "place": "Boston, MA",
        "h1_place": "Boston, MA",
        "state": "Massachusetts",
        "areas": ["Boston, Massachusetts", "Cambridge, Massachusetts"],
        "short": "fund, biotech and grant accountants, controllers and FP&A",
        "hero": "Boston employers hire finance people for asset managers, life sciences companies, hospitals and universities.",
        "market_h2": "Boston Finance Hiring: the Financial District, the Seaport and Kendall Square",
        "market": [
            "Boston's finance hiring rests on asset management and life sciences. Mutual fund companies, investment advisers and private equity firms in the Financial District and Back Bay need fund accountants and investment operations staff. Across the river, biotech and pharmaceutical companies in Cambridge's Kendall Square run accounting teams around research spending and clinical trials.",
            "Hospitals, universities and a technology corridor along Route 128 add demand for controllers, grant accountants and revenue accountants, and the Seaport has added newer headquarters and fast-growing companies.",
        ],
        "roles": "Fund accountants and investment operations staff, biotech accountants who handle research and clinical trial accruals, grant and nonprofit accountants for universities and hospitals, technology revenue accountants, FP&A analysts and controllers. Contract accountants cover audits, financings and system moves.",
        "rules_h2": "Massachusetts Rules That Shape a Finance Hire",
        "rules": "Massachusetts requires employers with 25 or more employees to include a pay range in job postings, so we agree on the range with you before the search opens. The state's noncompetition law limits non-competes, and they cannot be enforced against non-exempt employees. If the role calls for a CPA, we confirm the candidate's Massachusetts license status before you make an offer.",
        "work_h2": "Commute and Work Style in Boston",
        "work": "Boston candidates choose jobs by the T line, the commuter rail and the Pike. A candidate on the North Shore may not want to cross the city to a Route 128 campus. Hybrid schedules are common, especially in life sciences and technology, and we confirm commute and office expectations before you interview.",
        "faq": [
            ("Do you recruit biotech accountants who handle clinical trial accruals?", "Yes. We screen for research and development accruals, clinical trial and CRO accounting, and grant revenue, depending on your stage."),
            ("Do Massachusetts job postings need a pay range?", "Yes, for employers with 25 or more employees. We set the range with you before we post or contact candidates."),
        ],
        "nearby": ["new-york-ny", "washington-dc", "charlotte-nc"],
    },
    {
        "slug": "washington-dc",
        "name": "Washington, DC",
        "place": "Washington, DC",
        "h1_place": "Washington, DC",
        "state": "the District of Columbia",
        "areas": ["Washington, District of Columbia"],
        "short": "government contract and nonprofit accountants, controllers",
        "hero": "Washington employers hire finance people who know government contracts, nonprofits and associations.",
        "market_h2": "Washington, DC Finance Hiring: Downtown and the Contracting Corridor",
        "market": [
            "Washington's finance hiring is shaped by the federal government. Government contractors in the District and in nearby Northern Virginia and Maryland need accountants who know government contract cost accounting, from indirect rates to incurred cost submissions, and who can prepare for a DCAA audit.",
            "Downtown DC also holds trade associations, nonprofits, law firms and policy organizations whose accounting teams manage restricted grants, fund accounting and Form 990 reporting. We tell you which candidates have worked under federal contract rules and which come from the nonprofit side.",
        ],
        "roles": "Government contract accountants, indirect rate and cost analysts, project accountants, nonprofit and association controllers, grant accountants, FP&A analysts and tax staff for exempt-organization filings. Contract accountants help with year-end, audits and incurred cost submissions.",
        "rules_h2": "District of Columbia Rules That Shape a Finance Hire",
        "rules": "The District requires employers to include a pay range in job postings, and it bars non-compete agreements for most employees below a high earnings threshold. Many DC finance staff live in Maryland or Virginia, so payroll withholding depends on where each employee lives and works. We work through these points with you before the search opens.",
        "work_h2": "Commute and Work Style in the DC Area",
        "work": "DC-area candidates plan around Metro, the Beltway and the bridges across the Potomac. A candidate in Northern Virginia may prefer a Tysons or Reston office over one Downtown. Many contractors run hybrid schedules, and when a role requires a security clearance we ask about it up front.",
        "faq": [
            ("Do you recruit accountants who know DCAA and indirect rates?", "Yes. We screen for FAR cost principles, indirect rate structures, timekeeping compliance and incurred cost submissions, and for the contract accounting system your team uses."),
            ("Do you recruit nonprofit and association accountants?", "Yes. We look for restricted fund accounting, grant reporting and Form 990 experience."),
        ],
        "nearby": ["new-york-ny", "boston-ma", "charlotte-nc"],
    },
    {
        "slug": "seattle-wa",
        "name": "Seattle",
        "place": "Seattle, WA",
        "h1_place": "Seattle, WA",
        "state": "Washington",
        "areas": ["Seattle, Washington", "Bellevue, Washington"],
        "short": "revenue, cost and B&O tax accountants, controllers and FP&A",
        "hero": "Seattle employers hire finance people for technology, e-commerce, aerospace and maritime companies.",
        "market_h2": "Seattle Finance Hiring: South Lake Union, Downtown and the Eastside",
        "market": [
            "Seattle's finance hiring is led by technology and e-commerce. Large tech employers and hundreds of software companies in South Lake Union, Downtown and across Lake Washington in Bellevue and Redmond need revenue accountants, technical accounting staff and FP&A analysts.",
            "Aerospace, the port, maritime companies, healthcare and retail add steady demand for cost accountants, controllers and tax staff.",
        ],
        "roles": "Revenue and technical accountants, stock compensation accountants, FP&A analysts, cost accountants for aerospace and manufacturing, controllers, and tax staff who handle Washington business and occupation tax and sales tax. Contract accountants help with audits, close backlogs and ERP moves.",
        "rules_h2": "Washington Rules That Shape a Finance Hire",
        "rules": "Washington has no state income tax on wages, but it taxes business revenue through the business and occupation (B&O) tax, so tax roles here need that experience. Employers with 15 or more employees must include a wage scale or salary range in job postings, and Washington limits non-compete agreements for employees below set earnings. We set the pay range with you before the search opens.",
        "work_h2": "Commute and Work Style in Seattle",
        "work": "Seattle candidates weigh the bridges across Lake Washington, light rail and the ferries. An Eastside candidate may not want a daily trip into the city, and the reverse is true too. Many technology finance teams are hybrid, and we confirm commute and office expectations before you interview.",
        "faq": [
            ("Do you recruit tax staff who know Washington B&O tax?", "Yes. We screen for B&O tax, Washington sales and use tax, and multistate filings."),
            ("Do Washington job postings need a pay range?", "Yes, for employers with 15 or more employees. We set the range with you before we post or contact candidates."),
        ],
        "nearby": ["san-francisco-ca", "denver-co", "phoenix-az"],
    },
    {
        "slug": "denver-co",
        "name": "Denver",
        "place": "Denver, CO",
        "h1_place": "Denver, CO",
        "state": "Colorado",
        "areas": ["Denver, Colorado"],
        "short": "energy and cost accountants, controllers, FP&A and tax",
        "hero": "Denver employers hire finance people for energy, aerospace, technology and consumer brands.",
        "market_h2": "Denver Finance Hiring: LoDo, Cherry Creek and the Denver Tech Center",
        "market": [
            "Denver's finance market mixes energy, aerospace, technology and consumer brands. Oil and gas and renewable energy companies keep accounting teams Downtown, aerospace and telecommunications firms run offices across the metro, and the Denver Tech Center along I-25 holds corporate headquarters and software companies.",
            "LoDo and RiNo add startups and outdoor and consumer brands, while Cherry Creek holds investment firms and family offices. Many companies here are mid-sized and want an accounting manager or controller who can work across the whole close.",
        ],
        "roles": "Controllers and accounting managers, oil and gas and renewable energy accountants, cost accountants for aerospace and manufacturing, FP&A analysts, revenue accountants for software companies, and tax staff. Contract accountants help with audits, acquisitions and ERP moves.",
        "rules_h2": "Colorado Rules That Shape a Finance Hire",
        "rules": "Colorado's Equal Pay for Equal Work Act requires a pay range and a general description of benefits in job postings, and it was one of the first state laws of its kind. Colorado also limits non-compete agreements to highly compensated workers. We set the range and the benefits summary with you before the search opens.",
        "work_h2": "Commute and Work Style in Denver",
        "work": "Denver candidates weigh I-25 and light rail when they look at a role, and a Downtown candidate may not want a daily drive to the Tech Center. Hybrid schedules are common. We confirm commute and office expectations before you interview.",
        "faq": [
            ("Do Colorado job postings need a pay range?", "Yes. Colorado requires a pay range and a general description of benefits in job postings, and we set both with you before we post or contact candidates."),
            ("Do you recruit energy accountants in Denver?", "Yes. We screen for oil and gas revenue and joint interest billing, and for renewable energy project accounting, as the role requires."),
        ],
        "nearby": ["phoenix-az", "seattle-wa", "austin-tx"],
    },
    {
        "slug": "charlotte-nc",
        "name": "Charlotte",
        "place": "Charlotte, NC",
        "h1_place": "Charlotte, NC",
        "state": "North Carolina",
        "areas": ["Charlotte, North Carolina"],
        "short": "bank reporting accountants, controllers, FP&A and audit",
        "hero": "Charlotte employers hire finance people for banks, fintech companies and corporate headquarters.",
        "market_h2": "Charlotte Finance Hiring: Uptown, SouthPark and Ballantyne",
        "market": [
            "Charlotte is one of the largest banking centers in the country. Uptown holds the headquarters and major offices of national banks and their financial reporting, regulatory reporting and accounting policy teams, and fintech and payments companies have followed them.",
            "SouthPark and Ballantyne add corporate headquarters in energy, manufacturing, retail and healthcare. Charlotte is a short flight or a few hours' drive from our Atlanta office.",
        ],
        "roles": "Bank financial reporting and regulatory reporting accountants, accounting policy and SEC reporting staff, FP&A analysts, controllers and accounting managers for corporate headquarters, internal auditors and tax staff. Contract accountants help with audits, close backlogs and system projects.",
        "rules_h2": "North Carolina Rules That Shape a Finance Hire",
        "rules": "North Carolina has a flat state income tax, and many Charlotte employees live across the state line in South Carolina, which affects payroll withholding. North Carolina has no statewide pay range posting law, but bank and fintech candidates often expect a number up front, so we set a range with you before the search opens.",
        "work_h2": "Commute and Work Style in Charlotte",
        "work": "Charlotte candidates plan around I-77, I-485 and the light rail. A candidate in Fort Mill or Lake Norman may prefer a Ballantyne or SouthPark office over Uptown. In-office expectations vary from bank to bank and team to team, and we confirm each role's before you interview.",
        "faq": [
            ("Do you recruit bank regulatory reporting accountants?", "Yes. We screen for call reports, FR Y-9C and other regulatory filings, and for accounting policy and SEC reporting experience at banks."),
            ("Do you recruit for employers in the South Carolina part of the Charlotte region?", "Yes. We recruit across the Charlotte region, including Fort Mill and Rock Hill, and confirm where each candidate lives and will work."),
        ],
        "nearby": ["nashville-tn", "washington-dc", "miami-fl"],
    },
    {
        "slug": "nashville-tn",
        "name": "Nashville",
        "place": "Nashville, TN",
        "h1_place": "Nashville, TN",
        "state": "Tennessee",
        "areas": ["Nashville, Tennessee"],
        "short": "healthcare and consolidation accountants, controllers and FP&A",
        "hero": "Nashville employers hire finance people for healthcare companies, entertainment and a growing list of headquarters.",
        "market_h2": "Nashville Finance Hiring: Downtown, the Gulch and Cool Springs",
        "market": [
            "Nashville is a national center for healthcare management. Hospital operators, physician practice managers, healthcare services and technology companies, and the investors who back them run large finance teams across the city. Those teams need accountants who understand healthcare revenue, contractual allowances and the reporting that comes with multi-site operations.",
            "Music and entertainment, insurance, auto manufacturing and a growing list of corporate relocations add demand, and Brentwood and Franklin's Cool Springs area hold many headquarters south of the city. Nashville is a short flight from our Atlanta office.",
        ],
        "roles": "Healthcare accountants and revenue cycle finance staff, consolidation accountants for multi-site companies, FP&A analysts, controllers and accounting managers, music and entertainment accountants, and tax staff. Contract accountants help with acquisitions, audits and system moves.",
        "rules_h2": "Tennessee Rules That Shape a Finance Hire",
        "rules": "Tennessee has no state income tax on wages, which helps when you recruit a candidate from another state. Businesses pay Tennessee's franchise and excise taxes, so tax roles here call for that experience. Tennessee has no statewide pay range posting law; we set a range with you before the search opens.",
        "work_h2": "Commute and Work Style in Nashville",
        "work": "Nashville traffic on I-65, I-40 and I-24 has grown with the city, and a candidate in Franklin may not want a daily drive Downtown. In-office expectations vary by company, and we confirm commute and office expectations before you interview.",
        "faq": [
            ("Do you recruit healthcare accountants in Nashville?", "Yes. We screen for healthcare revenue and contractual allowances, cost reports and multi-site consolidations, depending on the role."),
            ("Do you recruit for Brentwood and Franklin employers?", "Yes. We recruit across the Nashville region, including Brentwood and Cool Springs, and confirm where each candidate lives before you interview."),
        ],
        "nearby": ["charlotte-nc", "chicago-il", "dallas-tx"],
    },
    {
        "slug": "phoenix-az",
        "name": "Phoenix",
        "place": "Phoenix, AZ",
        "h1_place": "Phoenix, AZ",
        "state": "Arizona",
        "areas": ["Phoenix, Arizona", "Scottsdale, Arizona", "Chandler, Arizona"],
        "short": "cost and project accountants, controllers, FP&A and tax",
        "hero": "Phoenix employers hire finance people for semiconductor makers, financial services, homebuilders and headquarters across the Valley.",
        "market_h2": "Phoenix Finance Hiring: Downtown, Tempe, Scottsdale and Chandler",
        "market": [
            "Phoenix has grown into a major finance market. Semiconductor and electronics manufacturers in Chandler and the East Valley, banks and financial services operations centers in Tempe and Phoenix, and homebuilders and real estate developers across the Valley all hire accountants.",
            "Scottsdale adds corporate headquarters, healthcare and investment firms, while Downtown Phoenix holds utilities, law firms and government. Manufacturing and construction growth means steady demand for cost and project accountants.",
        ],
        "roles": "Cost and plant accountants for semiconductor and manufacturing companies, project accountants for homebuilders and construction, controllers and accounting managers, FP&A analysts, financial services accountants and tax staff. Contract accountants help with audits, close backlogs and ERP moves.",
        "rules_h2": "Arizona Rules That Shape a Finance Hire",
        "rules": "Arizona has a flat state income tax, which keeps relocation offers simple to compare. Arizona has no statewide pay range posting law, but candidates moving from California, Colorado or Washington often expect a number, so we set a range with you before the search opens. If the role calls for a CPA, we confirm the candidate's Arizona license status before you make an offer.",
        "work_h2": "Commute and Work Style in Phoenix",
        "work": "The Valley is spread out, and a candidate in the West Valley rarely wants a daily drive to Chandler or Scottsdale. Loop 101 and I-10 decide many offers. We confirm commute and office expectations before you interview.",
        "faq": [
            ("Do you recruit cost accountants for semiconductor and manufacturing companies?", "Yes. We screen for standard costing, inventory and variance analysis, and for experience in high-volume manufacturing."),
            ("Do you recruit project accountants for homebuilders?", "Yes. We look for job costing, land and lot accounting, and percentage-of-completion experience."),
        ],
        "nearby": ["los-angeles-ca", "denver-co", "dallas-tx"],
    },
]

BY_SLUG = {c["slug"]: c for c in CITIES}


def url(city):
    return f"{SITE}/accounting-recruiters/{city['slug']}"


def title(city):
    return f"Accounting Recruiters in {city['place']} | Staff Financial Group"


def meta(city):
    text = f"{city['name']} accounting recruiters: {city['short']}. Direct Hire on site or remote; contract where we payroll."
    assert len(text) <= 160, (city["slug"], len(text))
    return text


def common_faq(city):
    name, state = city["name"], city["state"]
    return [
        (f"Do you have an office in {name}?", f"No. Staff Financial Group is based in Atlanta and recruits for {name} companies by phone and video. Candidates interview with you in person or by video, whichever you prefer."),
        (f"Can you place contract or temp accountants in {state}?",f"Direct Hire works anywhere in the U.S. For contract, interim and temp-to-hire roles we payroll as Employer of Record in the states we support, and we confirm {state} at the start of the search."),
        (f"How do I start a search in {name}?", "Use the Get Started form with the role, timing and whether it is on site, hybrid or remote, and a recruiter will follow up with next steps."),
    ]


def schema(city, faqs):
    u = url(city)
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{u}#webpage",
            "url": u,
            "name": title(city),
            "description": meta(city),
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": f"{u}#service"},
            "breadcrumb": {"@id": f"{u}#breadcrumb"},
            "inLanguage": "en-US",
        },
        {
            "@type": "Service",
            "@id": f"{u}#service",
            "name": f"Accounting & Finance Recruiters in {city['place']}",
            "serviceType": "Accounting and finance recruiting and staffing",
            "provider": {"@id": f"{SITE}/#organization"},
            "areaServed": [{"@type": "City", "name": a} for a in city["areas"]],
            "audience": {"@type": "BusinessAudience", "audienceType": "Employers hiring accounting and finance staff"},
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": "Hiring options",
                "itemListElement": [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Direct Hire placement"}},
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Contract and interim staffing"}},
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Temp-to-hire"}},
                ],
            },
            "potentialAction": {"@type": "Action", "name": "Get Started", "target": f"{SITE}/opt-in.html"},
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{u}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Accounting Recruiters", "item": f"{SITE}/accounting-recruiters/"},
                {"@type": "ListItem", "position": 3, "name": city["place"], "item": u},
            ],
        },
        {
            "@type": "FAQPage",
            "@id": f"{u}#faq",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faqs
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def rules_panel(city):
    """The state hiring-rules panel (HIRING_RULES_v1)."""
    items = HIRING_RULES[city["slug"]]
    lis = "\n".join(f"        <li>{esc(line)}</li>" for line in items)
    return f"""
    <div class="rules-panel">
      <span class="section-kicker">Hiring Rules</span>
      <h3>Hiring Finance Staff in {esc(city["state"])}</h3>
      <ul>
{lis}
      </ul>
      <p class="rules-note">{esc(RULES_NOTE)}</p>
    </div>"""


def chrome():
    text = TEMPLATE.read_text(encoding="utf-8").replace("\r\n", "\n")
    head_top = text[: text.index("  <title>")]
    nav = text[text.index('<nav class="navbar"') : text.index("</nav>") + len("</nav>")]
    footer = text[text.index("<footer>") :]
    form_start = text.index('<div class="form-card" id="get-started">')
    form = text[form_start : text.index("</form>", form_start) + len("</form>\n    </div>")]
    return head_top, nav, form, footer


def render(city, head_top, nav, form, footer):
    name, u = city["name"], url(city)
    faqs = city["faq"] + common_faq(city)
    form_html = form.replace('value="Alpharetta, GA"', f'value="{esc(city["place"])}"')
    assert f'value="{esc(city["place"])}"' in form_html
    faq_html = "\n".join(
        f'      <details class="faq-item"><summary><h3 style="display:inline;font-size:1.05rem;">{esc(q)}</h3></summary><p>{esc(a)}</p></details>'
        for q, a in faqs
    )
    nearby = [BY_SLUG[s] for s in city["nearby"]]
    nearby_html = " · ".join(
        f'<a href="/accounting-recruiters/{c["slug"]}">{esc(c["place"])}</a>' for c in nearby
    )
    nearby_html += ' · <a href="/accounting-recruiters/">Metro Atlanta</a> · <a href="/accounting-recruiters/remote">Remote</a>'
    market_html = "".join(f"<p>{esc(p)}</p>" for p in city["market"])
    services = ' See <a href="../services.html">Direct Hire specialties</a>, <a href="../temps.html">contract and interim talent</a>, <a href="../tax-talent.html">tax talent</a> and <a href="/finance-recruiters">finance recruiters by role</a>.'
    pay = f' Pay varies by market. Our <a href="/salary-guide-2027">2027 Salary Guide</a> covers metro Atlanta by title, and we talk through {esc(name)} pay with you before the search opens.'
    how = (
        f"We run {esc(name)} searches from our Atlanta office by phone and video. Send the role through the Get Started form. "
        "For an on-site or hybrid role we look for candidates who live within reach of your office, and for a remote role anywhere in the U.S. "
        "We screen each one, and each can record an optional video intro. You interview them in person or by video. "
        "Direct Hire works in every state. For contract, interim and temp-to-hire roles we payroll as Employer of Record in the states we support, "
        f"and we confirm {esc(city['state'])} before the search starts."
    )
    return f"""{head_top}  <title>{esc(title(city))}</title>
  <meta name="description" content="{esc(meta(city))}">
  <link rel="canonical" href="{u}">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Staff Financial Group">
  <meta property="og:title" content="{esc(title(city))}">
  <meta property="og:description" content="{esc(meta(city))}">
  <meta property="og:url" content="{u}">
  <meta property="og:image" content="{SITE}/img/logo-badge.png">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0c1f47">
  <!-- NATIONAL_CITY_PAGES_v1: built by scripts/build_national_cities.py. Edit the copy there, not here. -->
  <script type="application/ld+json">
{schema(city, faqs)}
  </script>
  <link rel="stylesheet" href="../css/styles.css">
</head>
<body>
{nav}

<section class="page-hero">
  <div class="container" style="position:relative;z-index:1;">
    <div class="breadcrumb"><a href="../index.html">Home</a><span>/</span><a href="./">Accounting Recruiters</a><span>/</span>{esc(city['place'])}</div>
    <h1>Accounting &amp; Finance Recruiters in {esc(city['h1_place'])}</h1>
    <p>{esc(city['hero'])} From our Atlanta office, Staff Financial Group runs Direct Hire searches for {esc(name)} companies, on site, hybrid or remote, and places contract accountants where we can payroll.</p>
    <a href="#get-started" class="btn btn-gold">Get Started</a>
  </div>
</section>

<main class="locations">
<section class="section">
  <div class="container" style="max-width:860px;">
    <h2 class="section-title">{esc(city['market_h2'])}</h2>
    {market_html}
    <h2 class="section-title">Roles We Recruit for {esc(name)} Teams</h2>
    <p>{esc(city['roles'])}{services}</p>
    <h2 class="section-title">{esc(city['rules_h2'])}</h2>
    <p>{esc(city['rules'])}</p>{rules_panel(city)}
    <h2 class="section-title">{esc(city['work_h2'])}</h2>
    <p>{esc(city['work'])}{pay}</p>
    <h2 class="section-title">How We Recruit for {esc(name)} Companies</h2>
    <p>{how}</p>
    <h2 class="section-title">{esc(name)} Hiring FAQ</h2>
{faq_html}
    <h2 class="section-title">Other Cities We Recruit For</h2>
    <p>{nearby_html} · <a href="./">All locations</a></p>
  </div>
</section>
<section class="section">
  <div class="container" style="max-width:720px;">
{form_html}
  </div>
</section>
</main>

{footer}"""


def patch_sitemap():
    path = ROOT / "sitemap.xml"
    text = path.read_text(encoding="utf-8")
    today = date.today().isoformat()
    added = []
    for city in CITIES:
        loc = f"<loc>{url(city)}</loc>"
        if loc in text:
            continue
        entry = f"  <url>\n    {loc}\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n"
        anchor = f"<loc>{SITE}/accounting-recruiters/remote</loc>"
        i = text.index(anchor)
        i = text.index("</url>\n", i) + len("</url>\n")
        text = text[:i] + entry + text[i:]
        added.append(city["slug"])
    write_keep_eol(path, text)
    return added


def patch_llms():
    path = ROOT / "llms.txt"
    text = path.read_text(encoding="utf-8")
    anchor = f"- [Remote Accounting & Finance Recruiters]({SITE}/accounting-recruiters/remote)\n"
    lines = [
        f"- [Accounting & Finance Recruiters in {c['place']}]({url(c)})\n"
        for c in CITIES
        if f"({url(c)})" not in text
    ]
    if lines:
        i = text.index(anchor) + len(anchor)
        text = text[:i] + "".join(lines) + text[i:]
        write_keep_eol(path, text)
    return len(lines)


def main():
    head_top, nav, form, footer = chrome()
    for city in CITIES:
        out = DIR / f"{city['slug']}.html"
        if write_keep_eol(out, render(city, head_top, nav, form, footer)):
            print("wrote", out.relative_to(ROOT))
    print("sitemap added:", patch_sitemap())
    print("llms.txt lines added:", patch_llms())


if __name__ == "__main__":
    main()

# SHORT_TITLES_v1: keep the titles this build writes short enough for Google
if __name__ == "__main__":
    import pathlib, subprocess, sys
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("short_titles.py")), str(pathlib.Path(__file__).resolve().parents[1])], check=True)
