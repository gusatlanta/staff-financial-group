"""Build the added metro Atlanta area pages under accounting-recruiters/ (METRO_AREA_PAGES_v1).

Gus 11-29: "WE WANT TO MAKE SURE STAFF FINANCIAL IS SEO OPTIONIZED ALL OVER METRO
ATLANTA", naming Tucker, Chamblee and Gainesville among others. These 15 pages
fill the gaps left by the hand-written pages from PR 4 (Alpharetta, Buckhead,
Midtown, Sandy Springs, Marietta, Cumberland, Roswell, Johns Creek, Cumming,
Duluth, Norcross, Athens): Downtown, Dunwoody, Kennesaw, Smyrna, Woodstock,
Lawrenceville, Suwanee, Decatur, Tucker, Chamblee, Gainesville, College Park,
Peachtree City, McDonough and Douglasville.

They follow the Alpharetta page's sections and reuse its menu, footer and form.
Run after editing the copy below:

    python scripts/build_metro_cities.py

It rewrites the 15 pages and adds, only where missing: sitemap.xml and llms.txt
entries, the hub list and ItemList entries, the home page chips, and links from
the nearby hand-written pages.
"""

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_national_cities import chrome, esc  # noqa: E402
from build_positions import write as write_keep_eol  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://www.stafffinancial.com"
DIR = ROOT / "accounting-recruiters"

# Hand-written metro pages the new ones link to (and that link back).
EXISTING = {
    "alpharetta-ga": "Alpharetta, GA",
    "buckhead-ga": "Buckhead, Atlanta",
    "midtown-ga": "Midtown, Atlanta",
    "cumberland-ga": "Cumberland, GA",
    "marietta-ga": "Marietta, GA",
    "roswell-ga": "Roswell, GA",
    "johns-creek-ga": "Johns Creek, GA",
    "sandy-springs-ga": "Sandy Springs, GA",
    "cumming-ga": "Cumming, GA",
    "duluth-ga": "Duluth, GA",
    "norcross-ga": "Norcross, GA",
    "athens-ga": "Athens, GA",
}

# Which hand-written pages get a "Nearby Areas We Serve" link to which new page.
LINK_BACK = {
    "midtown-ga": ["downtown-atlanta-ga", "decatur-ga"],
    "buckhead-ga": ["downtown-atlanta-ga", "chamblee-ga"],
    "sandy-springs-ga": ["dunwoody-ga"],
    "marietta-ga": ["kennesaw-ga", "smyrna-ga"],
    "cumberland-ga": ["smyrna-ga"],
    "roswell-ga": ["woodstock-ga"],
    "duluth-ga": ["lawrenceville-ga", "suwanee-ga"],
    "norcross-ga": ["tucker-ga", "chamblee-ga"],
    "cumming-ga": ["suwanee-ga", "gainesville-ga"],
    "athens-ga": ["gainesville-ga"],
}

AREAS = [
    {
        "slug": "downtown-atlanta-ga",
        "name": "Downtown Atlanta",
        "place": "Downtown Atlanta",
        "chip": "Downtown",
        "counties": ["Fulton County, Georgia"],
        "short": "government, hospitality and staff accountants, payroll, controllers",
        "hero": "Downtown Atlanta employers hire finance people for government agencies, universities, law firms, hotels and headquarters.",
        "market_h2": "Downtown's Finance Hiring: Five Points, Peachtree Center and Centennial Olympic Park",
        "market": [
            "Downtown is Atlanta's government and convention core. State agencies around the Capitol, city and county offices, federal agencies at Five Points and Georgia State University all employ accountants, along with the law firms and corporate headquarters in the towers around Peachtree Center.",
            "Hotels, the convention center and the arenas and stadium around Centennial Olympic Park run on event and hospitality revenue. Their finance teams need staff who can handle high-volume revenue, payroll for large hourly workforces and fast closes. We tell you which candidates come from government or nonprofit accounting and which from private industry.",
        ],
        "roles": "Government and fund accountants, grant accountants for universities and nonprofits, hospitality and event revenue accountants, payroll specialists for large hourly workforces, staff and senior accountants for law firms and headquarters, and controllers. For fiscal year-end, audits and budget season, we place contract accountants who can start quickly.",
        "work_h2": "Commute and Work Style Downtown",
        "work": "Downtown is the one Atlanta office district where many candidates can leave the car at home: every MARTA rail line meets at Five Points. Parking costs and the Downtown Connector shape offers for drivers. Government and university roles are often on site, while corporate teams are more often hybrid.",
        "faq": [
            ("Do you recruit government and fund accountants?", "Yes. For state, county and city agencies and for nonprofits, we screen for fund accounting, GASB reporting, grant compliance and budget experience."),
            ("Do you place payroll staff for hotels and event venues?", "Yes. We look for experience with large hourly payrolls, tip reporting and multi-location timekeeping."),
            ("Which areas do your Downtown candidates come from?", "All over the metro, because MARTA reaches Downtown from every direction, plus drivers from the south and west sides on I-20, I-75 and I-85."),
        ],
        "nearby": ["midtown-ga", "buckhead-ga", "decatur-ga", "college-park-ga"],
    },
    {
        "slug": "dunwoody-ga",
        "name": "Dunwoody",
        "place": "Dunwoody, GA",
        "chip": "Dunwoody",
        "counties": ["DeKalb County, Georgia"],
        "short": "AP, payroll, shared-service and insurance accountants, FP&A",
        "hero": "Dunwoody employers hire finance people for the shared-service centers, insurers and regional offices of Perimeter Center.",
        "market_h2": "Dunwoody's Finance Hiring: Perimeter Center and Ashford-Dunwoody Road",
        "market": [
            "Dunwoody holds the DeKalb County side of Perimeter Center, one of the largest suburban office markets in the region. Towers along Ashford-Dunwoody Road and around Perimeter Mall house insurance, healthcare, technology and corporate regional offices, and the Dunwoody MARTA station puts many of them a short walk from the train.",
            "Large employers here run shared-service centers with big payables, payroll and general ledger teams, while smaller firms in Dunwoody Village and Georgetown want one strong generalist. We recruit for both and tell you which candidates come from a high-volume shared-service team.",
        ],
        "roles": "Accounts payable and receivable specialists, payroll specialists, staff and senior accountants for shared-service teams, insurance and healthcare accountants, FP&A analysts and accounting managers. Contract staff cover close backlogs, system conversions and audit preparation.",
        "work_h2": "Commute and Work Style at Perimeter",
        "work": "Perimeter candidates weigh the I-285 and GA-400 interchange and the MARTA Red Line. Many live in Dunwoody, Sandy Springs, Brookhaven, Chamblee or Peachtree Corners and want to avoid crossing I-285 at rush hour. Shared-service teams often run hybrid schedules, and we confirm in-office days before you interview.",
        "faq": [
            ("Do you recruit for shared-service accounting teams at Perimeter?", "Yes. We place payables, receivables, payroll and general ledger staff who have worked in high-volume shared-service centers, and the supervisors who run them."),
            ("Do you recruit insurance accountants?", "Yes. We screen for statutory and GAAP reporting, reserves and premium accounting, depending on the role."),
            ("Which areas do your Dunwoody candidates come from?", "Mostly Dunwoody, Sandy Springs, Brookhaven, Chamblee, Peachtree Corners and Johns Creek, plus north Fulton commuters on GA-400 and MARTA riders."),
        ],
        "nearby": ["sandy-springs-ga", "chamblee-ga", "norcross-ga", "johns-creek-ga"],
    },
    {
        "slug": "kennesaw-ga",
        "name": "Kennesaw",
        "place": "Kennesaw, GA",
        "chip": "Kennesaw",
        "counties": ["Cobb County, Georgia"],
        "short": "staff, cost and senior accountants, controllers and FP&A",
        "hero": "Kennesaw employers hire finance people for mid-sized headquarters, manufacturers and distributors along I-75.",
        "market_h2": "Kennesaw's Finance Hiring: Town Center, Chastain Road and the I-75 Corridor",
        "market": [
            "Kennesaw sits where I-75 and I-575 meet in Cobb County, and its office parks around Town Center and along Chastain Road and Barrett Parkway hold medical device, technology, manufacturing and distribution companies. Many are mid-sized headquarters that want an accounting manager or controller who can run the close with a small team.",
            "Kennesaw State University's business school graduates a steady stream of accounting students, which makes Kennesaw a good place to hire staff accountants and grow them. We tell you which candidates are early in their careers and which have already run a function.",
        ],
        "roles": "Staff and senior accountants, cost accountants for manufacturers and distributors, inventory and AP specialists, accounting managers, controllers for mid-sized headquarters and FP&A analysts. Contract accountants cover inventory counts, audits and ERP moves.",
        "work_h2": "Commute and Work Style on the I-75 and I-575 Corridor",
        "work": "Kennesaw candidates usually live in Cobb, Cherokee or Bartow County and want to stay north of the I-285 traffic. A role at Town Center draws from Acworth, Woodstock, Marietta and Cartersville. Manufacturing and distribution roles are usually on site, while office roles are often hybrid.",
        "faq": [
            ("Do you recruit cost accountants for manufacturers and distributors in Cobb County?", "Yes. We look for standard costing, inventory valuation, cycle counts and landed cost experience, and for the ERP your plant or warehouse uses."),
            ("Can you find entry-level staff accountants?", "Yes. For staff accountant roles we look at recent accounting graduates and early-career candidates, including Kennesaw State alumni, and screen them for the basics of the close."),
            ("Which areas do your Kennesaw candidates come from?", "Mostly Acworth, Marietta, Woodstock, Powder Springs and Cartersville, along I-75 and I-575."),
        ],
        "nearby": ["marietta-ga", "woodstock-ga", "smyrna-ga", "cumberland-ga"],
    },
    {
        "slug": "smyrna-ga",
        "name": "Smyrna",
        "place": "Smyrna, GA",
        "h1_place": "Smyrna & Vinings, GA",
        "chip": "Smyrna",
        "counties": ["Cobb County, Georgia"],
        "short": "bookkeepers, staff and construction accountants, controllers",
        "hero": "Smyrna and Vinings employers hire finance people for professional firms, construction and real estate companies and growing small businesses.",
        "market_h2": "Smyrna's Finance Hiring: Vinings, Spring Road and the Battery",
        "market": [
            "Smyrna and Vinings sit along I-285 in southeast Cobb County, next to the Cumberland office district and the Battery. Offices in Vinings along Paces Ferry Road hold professional firms, investment offices and regional teams, while Smyrna's Spring Road and South Cobb Drive corridors add healthcare, construction and service businesses.",
            "Many Smyrna employers are small and mid-sized businesses that need one accountant who can do it all, from payables to the monthly close, and construction and real estate companies that need job costing. We tell you which candidates have worked as the only accountant and which come from larger teams.",
        ],
        "roles": "Full-charge bookkeepers and staff accountants, construction and real estate accountants who know job costing, accounting managers, controllers, and AP and payroll specialists. Contract accountants cover month-end backlogs, audits and staff leaves.",
        "work_h2": "Commute and Work Style in Smyrna and Vinings",
        "work": "Smyrna and Vinings sit close to I-75, I-285 and the Chattahoochee bridges into Buckhead, so they draw candidates from Marietta, Mableton, Austell and northwest Atlanta. A short commute is one of the strongest selling points for roles here, and we check commute fit before you interview.",
        "faq": [
            ("Do you recruit full-charge bookkeepers for small businesses?", "Yes. We look for candidates who have handled payables, receivables, payroll and the monthly close on their own, and who know QuickBooks or the system you use."),
            ("Do you recruit construction and real estate accountants?", "Yes. We screen for job costing, work-in-progress schedules, property accounting and lender reporting, depending on the role."),
            ("Which areas do your Smyrna candidates come from?", "Mostly Smyrna, Vinings, Marietta, Mableton, Austell and northwest Atlanta."),
        ],
        "nearby": ["cumberland-ga", "marietta-ga", "kennesaw-ga", "buckhead-ga"],
    },
    {
        "slug": "woodstock-ga",
        "name": "Woodstock",
        "place": "Woodstock, GA",
        "h1_place": "Woodstock & Cherokee County, GA",
        "chip": "Woodstock",
        "counties": ["Cherokee County, Georgia"],
        "short": "staff and senior accountants, bookkeepers, first controllers",
        "hero": "Woodstock and Cherokee County employers hire finance people for growing companies that often need their first controller.",
        "market_h2": "Cherokee County Finance Hiring: Downtown Woodstock, Towne Lake and Canton",
        "market": [
            "Cherokee County is a fast-growing part of metro Atlanta, and its employers have grown with it. Woodstock's downtown and Towne Lake, and Canton up I-575, hold healthcare providers, construction and home services companies, manufacturers and a long list of small and mid-sized businesses.",
            "Many of these companies are founder-led and hiring their first controller or senior accountant. We tell you which candidates have built processes at a growing company and which come from larger teams.",
        ],
        "roles": "Staff and senior accountants, full-charge bookkeepers, construction and job-cost accountants, healthcare accountants, payroll specialists and first controllers. Contract accountants cover month-end backlogs, audits and staff leaves.",
        "work_h2": "Commute and Work Style on I-575",
        "work": "Many Cherokee County candidates already commute down I-575 and I-75 and would welcome a job closer to home. A local role in Woodstock or Canton can win candidates who would turn down a drive to Cumberland or Buckhead, and we screen for that early.",
        "faq": [
            ("Can you find a first controller for a growing Cherokee County company?", "Yes. We look for controllers who have built the close, set up controls and worked with outside CPAs at a company your size."),
            ("Do you recruit construction and home services accountants?", "Yes. We screen for job costing, work-in-progress schedules and the field-service or construction software you use."),
            ("Which areas do your Woodstock candidates come from?", "Mostly Woodstock, Towne Lake, Canton, Holly Springs, Acworth and Kennesaw, plus east Cobb."),
        ],
        "nearby": ["kennesaw-ga", "roswell-ga", "marietta-ga", "alpharetta-ga"],
    },
    {
        "slug": "lawrenceville-ga",
        "name": "Lawrenceville",
        "place": "Lawrenceville, GA",
        "chip": "Lawrenceville",
        "counties": ["Gwinnett County, Georgia"],
        "short": "government, healthcare and cost accountants, payroll, controllers",
        "hero": "Lawrenceville employers hire finance people for county government, healthcare, higher education and the manufacturers along GA-316.",
        "market_h2": "Lawrenceville's Finance Hiring: the Gwinnett County Seat and the GA-316 Corridor",
        "market": [
            "Lawrenceville is Gwinnett County's seat, with county government, the courts and a major hospital campus near downtown, and Georgia Gwinnett College along GA-316. Those employers hire government, healthcare and higher education accountants.",
            "Along GA-316 and Sugarloaf Parkway, manufacturers, distributors and service companies add cost accounting, inventory and payroll roles. We tell you which candidates come from public sector accounting and which from private industry.",
        ],
        "roles": "Government and fund accountants, healthcare and revenue cycle finance staff, cost and inventory accountants for manufacturers and distributors, payroll specialists, staff accountants and controllers. Contract accountants cover budget season, audits and system conversions.",
        "work_h2": "Commute and Work Style in Lawrenceville",
        "work": "Lawrenceville draws candidates from across Gwinnett, including Snellville, Dacula, Lilburn, Buford and Grayson, and from Barrow County along GA-316. Many would rather work in the county than drive to Perimeter or Midtown on I-85. We check commute fit before you interview.",
        "faq": [
            ("Do you recruit government accountants in Gwinnett County?", "Yes. For county, city and school system roles, we screen for fund accounting, GASB reporting, grants and budget experience."),
            ("Do you recruit healthcare finance staff?", "Yes. We look for hospital and physician practice revenue, contractual allowances and cost reporting experience, depending on the role."),
            ("Which areas do your Lawrenceville candidates come from?", "Mostly Lawrenceville, Snellville, Dacula, Lilburn, Grayson, Buford and Barrow County."),
        ],
        "nearby": ["duluth-ga", "suwanee-ga", "tucker-ga", "norcross-ga"],
    },
    {
        "slug": "suwanee-ga",
        "name": "Suwanee",
        "place": "Suwanee, GA",
        "h1_place": "Suwanee & Buford, GA",
        "chip": "Suwanee & Buford",
        "counties": ["Gwinnett County, Georgia"],
        "short": "cost, inventory and AP accountants, payroll and controllers",
        "hero": "Suwanee and Buford employers hire finance people for distribution, manufacturing and the growing businesses of north Gwinnett.",
        "market_h2": "Suwanee and Buford Finance Hiring: the I-85 and I-985 Corridor",
        "market": [
            "Suwanee and Buford sit along I-85 and I-985 in north Gwinnett, where distribution centers, manufacturers and logistics companies line the interstates. Their finance teams need cost and inventory accountants, freight and AP specialists, and controllers who understand warehouse and transportation costs.",
            "Suwanee Town Center, the Mall of Georgia area in Buford and the office parks off Lawrenceville-Suwanee Road add healthcare, retail, technology and professional firms. Many companies here are mid-sized and want an accountant who can work across the whole close.",
        ],
        "roles": "Cost and inventory accountants, freight audit and accounts payable specialists, staff and senior accountants, payroll specialists, accounting managers and controllers for distribution and manufacturing companies. Contract accountants cover inventory counts, audits and ERP moves.",
        "work_h2": "Commute and Work Style in North Gwinnett",
        "work": "North Gwinnett candidates live in Suwanee, Buford, Sugar Hill, Duluth, Cumming and south Hall County, and many will not drive south on I-85 every day. A role here can win candidates who would turn down Perimeter or Midtown. Warehouse and plant roles are on site, while office roles are often hybrid.",
        "faq": [
            ("Do you recruit accountants for distribution and logistics companies?", "Yes. We screen for inventory valuation, freight and landed costs, three-way match and warehouse management system experience."),
            ("Do you place contract staff for inventory counts and year-end?", "Yes. We place contract accountants and AP staff for counts, audits and year-end, and they can convert to permanent hires."),
            ("Which areas do your Suwanee and Buford candidates come from?", "Mostly Suwanee, Buford, Sugar Hill, Duluth, Lawrenceville, Cumming and south Hall County."),
        ],
        "nearby": ["duluth-ga", "lawrenceville-ga", "cumming-ga", "gainesville-ga"],
    },
    {
        "slug": "decatur-ga",
        "name": "Decatur",
        "place": "Decatur, GA",
        "chip": "Decatur",
        "counties": ["DeKalb County, Georgia"],
        "short": "grant, nonprofit, government and healthcare accountants",
        "hero": "Decatur employers hire finance people for government, universities, healthcare, public health and nonprofits.",
        "market_h2": "Decatur's Finance Hiring: Downtown Decatur, Emory and the DeKalb County Seat",
        "market": [
            "Decatur is DeKalb County's seat, and its finance hiring follows the county government, the courts and the school system, along with Emory University, Emory Healthcare and the federal public health campus on Clifton Road just west of the city.",
            "Agnes Scott College, nonprofits and professional firms around the Decatur Square add grant and fund accounting roles. We tell you which candidates know government and nonprofit accounting, grants and research funding.",
        ],
        "roles": "Grant and research accountants, government and fund accountants, healthcare finance staff, nonprofit accountants and controllers, payroll specialists and staff accountants. Contract accountants cover fiscal year-end, audits and grant reporting deadlines.",
        "work_h2": "Commute and Work Style in Decatur",
        "work": "Decatur is one of the few Atlanta suburbs where many candidates can walk, bike or ride MARTA to work, since the Blue Line stops in downtown Decatur. Candidates come from Decatur, Kirkwood, Druid Hills, Tucker, Stone Mountain and east Atlanta. Higher education and government roles are often on site.",
        "faq": [
            ("Do you recruit grant and research accountants?", "Yes. We screen for federal grant compliance, effort reporting, indirect cost rates and sponsored research accounting, depending on the role."),
            ("Do you recruit nonprofit accountants and controllers?", "Yes. We look for restricted fund accounting, grant reporting and Form 990 experience."),
            ("Which areas do your Decatur candidates come from?", "Mostly Decatur, east Atlanta, Druid Hills, Tucker, Stone Mountain and Lithonia, including MARTA riders on the Blue Line."),
        ],
        "nearby": ["tucker-ga", "downtown-atlanta-ga", "midtown-ga", "chamblee-ga"],
    },
    {
        "slug": "tucker-ga",
        "name": "Tucker",
        "place": "Tucker, GA",
        "chip": "Tucker",
        "counties": ["DeKalb County, Georgia"],
        "short": "cost, utility and construction accountants, payroll, controllers",
        "hero": "Tucker employers hire finance people for utilities, manufacturers, distributors and the offices around Northlake.",
        "market_h2": "Tucker's Finance Hiring: Northlake, Main Street and Mountain Industrial",
        "market": [
            "Tucker is home to the Northlake office district at I-285 and LaVista Road and to Mountain Industrial Boulevard, one of the largest industrial corridors in DeKalb County. Energy cooperatives and utilities, manufacturers, distributors and construction companies keep accounting teams here.",
            "Main Street and the offices around Northlake add healthcare, insurance and professional firms. Many Tucker employers are mid-sized and want a senior accountant or controller who can handle cost accounting and the monthly close together.",
        ],
        "roles": "Cost and plant accountants, utility and regulatory accountants, inventory and AP specialists, construction accountants, staff and senior accountants, payroll specialists and controllers. Contract accountants cover inventory counts, audits and ERP moves.",
        "work_h2": "Commute and Work Style in Tucker",
        "work": "Tucker sits at I-285, US-78 and Lawrenceville Highway, so candidates come from Tucker, Stone Mountain, Lilburn, Decatur, Chamblee and Doraville. Plant and warehouse roles on Mountain Industrial are on site, while office roles at Northlake are often hybrid. We check commute fit before you interview.",
        "faq": [
            ("Do you recruit accountants for utilities and energy cooperatives?", "Yes. We screen for utility plant accounting, regulatory and member reporting, and work order and capital project accounting, depending on the role."),
            ("Do you recruit cost accountants for manufacturers on Mountain Industrial?", "Yes. We look for standard costing, inventory valuation and variance analysis, and for the ERP your plant uses."),
            ("Which areas do your Tucker candidates come from?", "Mostly Tucker, Stone Mountain, Lilburn, Decatur, Chamblee, Doraville and Snellville."),
        ],
        "nearby": ["chamblee-ga", "decatur-ga", "norcross-ga", "lawrenceville-ga"],
    },
    {
        "slug": "chamblee-ga",
        "name": "Chamblee",
        "place": "Chamblee, GA",
        "chip": "Chamblee",
        "counties": ["DeKalb County, Georgia"],
        "short": "bookkeepers, bilingual and staff accountants, AP and payroll",
        "hero": "Chamblee employers hire finance people for distributors, contractors, aviation businesses and the international companies of Buford Highway.",
        "market_h2": "Chamblee's Finance Hiring: Peachtree Industrial, Buford Highway and PDK",
        "market": [
            "Chamblee mixes light industry, aviation and international business. Peachtree Industrial Boulevard holds distributors, contractors and service companies, DeKalb-Peachtree Airport supports aviation businesses, and Buford Highway is lined with family-owned and international companies.",
            "Downtown Chamblee around the MARTA station has added offices and apartments, and many companies here are small and growing. Some international and family-owned businesses on Buford Highway hire bilingual bookkeepers and accountants, and we screen for language skills when the role calls for them.",
        ],
        "roles": "Full-charge bookkeepers and staff accountants, bilingual accountants, AP and AR specialists, aviation and distribution accountants, payroll specialists, accounting managers and controllers. Contract accountants cover month-end backlogs, audits and staff leaves.",
        "work_h2": "Commute and Work Style in Chamblee",
        "work": "Chamblee is on the MARTA Gold Line and close to I-285 and I-85, so candidates come from Chamblee, Doraville, Brookhaven, Dunwoody, Tucker and Norcross. A short commute is a strong selling point here. We check commute fit before you interview.",
        "faq": [
            ("Can you find bilingual accountants for international businesses?", "Yes. When the role calls for Korean, Spanish, Chinese or another language, we confirm language ability during screening."),
            ("Do you recruit accountants for aviation and distribution businesses?", "Yes. We screen for inventory, parts and job costing, and for the systems your business runs."),
            ("Which areas do your Chamblee candidates come from?", "Mostly Chamblee, Doraville, Brookhaven, Dunwoody, Tucker, Norcross and Peachtree Corners."),
        ],
        "nearby": ["dunwoody-ga", "tucker-ga", "norcross-ga", "buckhead-ga"],
    },
    {
        "slug": "gainesville-ga",
        "name": "Gainesville",
        "place": "Gainesville, GA",
        "chip": "Gainesville",
        "counties": ["Hall County, Georgia"],
        "short": "cost accountants, plant controllers, payroll, healthcare finance",
        "hero": "Gainesville employers hire finance people for food processing, manufacturing, healthcare and higher education.",
        "market_h2": "Gainesville's Finance Hiring: Poultry, Manufacturing and Healthcare",
        "market": [
            "Gainesville calls itself the Poultry Capital of the World, and food processing still drives much of Hall County's finance hiring. Poultry and food plants, along with a large base of other manufacturers in the industrial parks around the city, need cost accountants, plant controllers and payroll teams for large hourly workforces.",
            "Northeast Georgia Medical Center adds healthcare finance roles, and the University of North Georgia and Brenau University anchor higher education. Gainesville is about an hour up I-985 from Atlanta, and many candidates here want to work close to home.",
        ],
        "roles": "Cost and plant accountants, plant controllers, payroll specialists for large hourly workforces, inventory accountants, healthcare finance staff, staff and senior accountants and controllers. Contract accountants cover inventory counts, audits and system moves.",
        "work_h2": "Commute and Work Style in Hall County",
        "work": "Gainesville candidates live in Hall, Jackson, Banks, Lumpkin and north Forsyth counties, and many have left long I-985 commutes to Atlanta behind them. Plant roles are on site, and some start early in the day. We confirm schedule and commute fit before you interview.",
        "faq": [
            ("Do you recruit cost accountants and plant controllers for food and poultry plants?", "Yes. We screen for standard and process costing, yield and variance analysis, and inventory valuation in food and protein processing."),
            ("Can you recruit payroll staff for large hourly workforces?", "Yes. We look for experience with high-volume hourly payroll, multiple shifts, timekeeping systems and bilingual employee support when needed."),
            ("Which areas do your Gainesville candidates come from?", "Mostly Gainesville, Oakwood, Flowery Branch, Buford, Braselton, Dahlonega and Commerce."),
        ],
        "nearby": ["suwanee-ga", "cumming-ga", "athens-ga", "duluth-ga"],
    },
    {
        "slug": "college-park-ga",
        "name": "College Park",
        "place": "College Park, GA",
        "h1_place": "College Park & the Airport Area",
        "chip": "College Park & Airport",
        "counties": ["Fulton County, Georgia", "Clayton County, Georgia"],
        "short": "airline, freight and hospitality accountants, AP and payroll",
        "hero": "Airport-area employers hire finance people for airlines, air cargo, logistics, hotels and the headquarters near Hartsfield-Jackson.",
        "market_h2": "Airport-Area Finance Hiring: College Park, Hapeville and Camp Creek",
        "market": [
            "Hartsfield-Jackson Atlanta International Airport, one of the busiest airports in the world, anchors finance hiring on Atlanta's south side. Airlines, air cargo and logistics companies, hotels and the convention center in College Park, and corporate headquarters near the airport all hire accountants.",
            "The Camp Creek Parkway corridor and the industrial parks around the airport add distribution, freight and fulfillment operations. Their finance teams need freight and AP specialists, cost accountants and controllers who understand transportation costs.",
        ],
        "roles": "Airline and travel accountants, freight audit and AP specialists, cost and inventory accountants for distribution, hospitality accountants, payroll specialists, staff accountants and controllers. Contract accountants cover peak seasons, audits and system moves.",
        "work_h2": "Commute and Work Style by the Airport",
        "work": "Airport-area candidates live in College Park, East Point, Hapeville, Fayetteville, Union City, Fairburn and southwest Atlanta, and MARTA's Red and Gold lines reach the College Park and Airport stations. Many south-side candidates would rather not drive north through the Downtown Connector, which makes local roles easier to fill.",
        "faq": [
            ("Do you recruit freight audit and AP specialists?", "Yes. We screen for freight audit, carrier invoices, three-way match and high-volume payables."),
            ("Do you recruit accountants for hotels and travel businesses?", "Yes. We look for hotel revenue, night audit oversight, payroll for hourly staff and multi-property reporting experience."),
            ("Which areas do your airport-area candidates come from?", "Mostly College Park, East Point, Hapeville, Fayetteville, Union City, Fairburn and southwest Atlanta."),
        ],
        "nearby": ["downtown-atlanta-ga", "peachtree-city-ga", "mcdonough-ga", "douglasville-ga"],
    },
    {
        "slug": "peachtree-city-ga",
        "name": "Peachtree City",
        "place": "Peachtree City, GA",
        "h1_place": "Peachtree City & Fayetteville, GA",
        "chip": "Peachtree City",
        "counties": ["Fayette County, Georgia"],
        "short": "cost, intercompany and production accountants, controllers",
        "hero": "Fayette County employers hire finance people for manufacturers, international companies, film studios and healthcare.",
        "market_h2": "Fayette County Finance Hiring: Peachtree City, Fayetteville and Trilith",
        "market": [
            "Fayette County's finance hiring centers on the Peachtree City industrial park, home to manufacturers, distributors and the U.S. offices of several international companies, and on Fayetteville, where the film studios at Trilith have brought production companies to the south side.",
            "Piedmont Fayette Hospital and healthcare practices, along with professional firms in Fayetteville and Peachtree City, add steady demand. Many manufacturers here report to a parent company overseas and need accountants comfortable with intercompany and foreign currency work.",
        ],
        "roles": "Cost and plant accountants, intercompany and consolidation accountants, production accountants for film and TV, healthcare finance staff, staff accountants, payroll specialists and controllers. Contract accountants cover production timelines, audits and ERP moves.",
        "work_h2": "Commute and Work Style in Fayette County",
        "work": "Fayette County candidates prize short commutes, and many live in Peachtree City, Fayetteville, Tyrone, Newnan or Senoia so they can work south of the airport. Plant and studio roles are on site. We check commute and schedule fit before you interview.",
        "faq": [
            ("Do you recruit production accountants for film and TV?", "Yes. For studios and production companies we look for production budget, cost report and production payroll experience."),
            ("Do you recruit accountants for international manufacturers?", "Yes. We screen for intercompany accounting, foreign currency and reporting to an overseas parent, along with standard costing."),
            ("Which areas do your Fayette County candidates come from?", "Mostly Peachtree City, Fayetteville, Tyrone, Newnan, Senoia and Sharpsburg."),
        ],
        "nearby": ["college-park-ga", "mcdonough-ga", "douglasville-ga", "downtown-atlanta-ga"],
    },
    {
        "slug": "mcdonough-ga",
        "name": "McDonough",
        "place": "McDonough, GA",
        "h1_place": "McDonough & Henry County, GA",
        "chip": "McDonough",
        "counties": ["Henry County, Georgia"],
        "short": "inventory, freight and payroll staff, site controllers",
        "hero": "Henry County employers hire finance people for distribution centers, healthcare and the regional operations along I-75.",
        "market_h2": "Henry County Finance Hiring: McDonough, Stockbridge and the I-75 Corridor",
        "market": [
            "Henry County has become one of metro Atlanta's largest distribution hubs. Warehouses and fulfillment centers along I-75 and I-675 in McDonough, Stockbridge and Locust Grove need inventory accountants, freight and AP specialists, and payroll teams for large hourly workforces.",
            "Hospitals and medical practices, construction companies and the speedway area in Hampton add more roles. Many companies here are regional operations of national firms and want local staff who can report to a corporate office elsewhere.",
        ],
        "roles": "Inventory and cost accountants, freight audit and AP specialists, payroll specialists for hourly workforces, staff accountants, healthcare finance staff and site controllers. Contract staff cover peak season, inventory counts and system conversions.",
        "work_h2": "Commute and Work Style in Henry County",
        "work": "Henry County candidates live in McDonough, Stockbridge, Hampton, Locust Grove, Jonesboro and Griffin, and many would rather not drive north on I-75 into the city. Distribution roles are on site and some run on second shift. We confirm schedule and commute fit before you interview.",
        "faq": [
            ("Do you recruit accountants for warehouses and fulfillment centers?", "Yes. We screen for inventory control, cycle counts, freight costs and warehouse management systems."),
            ("Do you recruit site controllers for regional operations?", "Yes. We look for controllers who have run a site's books and reported to a corporate office in another state."),
            ("Which areas do your Henry County candidates come from?", "Mostly McDonough, Stockbridge, Hampton, Locust Grove, Jonesboro and Griffin."),
        ],
        "nearby": ["peachtree-city-ga", "college-park-ga", "decatur-ga", "downtown-atlanta-ga"],
    },
    {
        "slug": "douglasville-ga",
        "name": "Douglasville",
        "place": "Douglasville, GA",
        "chip": "Douglasville",
        "counties": ["Douglas County, Georgia"],
        "short": "staff, inventory and government accountants, AP and payroll",
        "hero": "Douglasville employers hire finance people for distribution, data center operations, healthcare and local government along I-20 West.",
        "market_h2": "Douglasville's Finance Hiring: the I-20 West Corridor",
        "market": [
            "Douglasville and Douglas County sit along I-20 west of Atlanta, where distribution centers, manufacturers and large data center campuses have grown alongside the retail around Arbor Place.",
            "Hospitals, the county government and the school system add steady accounting and payroll roles, and many small and mid-sized businesses want one accountant who can handle the full cycle.",
        ],
        "roles": "Staff accountants and full-charge bookkeepers, inventory and AP specialists, payroll specialists, government accountants, healthcare finance staff and controllers. Contract accountants cover month-end backlogs, audits and staff leaves.",
        "work_h2": "Commute and Work Style on I-20 West",
        "work": "Douglas County candidates live in Douglasville, Lithia Springs, Villa Rica, Austell, Powder Springs and Carrollton, and many are tired of the I-20 drive into Downtown. A local role is a strong selling point. We check commute fit before you interview.",
        "faq": [
            ("Do you recruit accountants for distribution and data center operations?", "Yes. We screen for inventory, fixed asset and capital project accounting, and for high-volume payables."),
            ("Do you recruit government accountants in Douglas County?", "Yes. For county, city and school system roles, we screen for fund accounting, GASB reporting and grants."),
            ("Which areas do your Douglasville candidates come from?", "Mostly Douglasville, Lithia Springs, Villa Rica, Austell, Powder Springs and Carrollton."),
        ],
        "nearby": ["smyrna-ga", "marietta-ga", "college-park-ga", "kennesaw-ga"],
    },
]

BY_SLUG = {a["slug"]: a for a in AREAS}

ROLE_HUBS = [
    ("staff-accountant-recruiters", "Staff Accountant"),
    ("senior-accountant-recruiters", "Senior Accountant"),
    ("accounting-manager-recruiters", "Accounting Manager"),
    ("controller-recruiters", "Controller"),
    ("cfo-recruiters", "CFO"),
    ("tax-manager-recruiters", "Tax Manager"),
    ("financial-analyst-recruiters", "Financial Analyst"),
    ("payroll-recruiters", "Payroll"),
    ("bookkeeper-recruiters", "Bookkeeper"),
]


def url(a):
    return f"{SITE}/accounting-recruiters/{a['slug']}"


def title(a):
    return f"Accounting Recruiters in {a['place']} | Staff Financial Group"


def meta(a):
    text = f"Accounting recruiters for {a['name']} companies: {a['short']}. Direct Hire, contract and temp."
    assert len(text) <= 160, (a["slug"], len(text))
    return text


def label(slug):
    return BY_SLUG[slug]["place"] if slug in BY_SLUG else EXISTING[slug]


def all_faq(a):
    return a["faq"] + [
        ("Can we start with a contract accountant and hire later?", "Yes. Temp-to-hire lets you see the work first, and we act as Employer of Record during the contract period."),
        (f"How do I start a search in {a['name']}?", "Use the Get Started form with the role, timing and location, and a recruiter will follow up with next steps."),
    ]


def schema(a, faqs):
    u = url(a)
    city = a["place"] if a["place"].endswith(", GA") else "Atlanta, GA"
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{u}#webpage",
            "url": u,
            "name": title(a),
            "description": meta(a),
            "isPartOf": {"@id": f"{SITE}/#website"},
            "about": {"@id": f"{u}#service"},
            "breadcrumb": {"@id": f"{u}#breadcrumb"},
            "inLanguage": "en-US",
        },
        {
            "@type": "Service",
            "@id": f"{u}#service",
            "name": f"Accounting & Finance Recruiters in {a.get('h1_place', a['place'])}",
            "serviceType": "Accounting and finance recruiting and staffing",
            "provider": {"@id": f"{SITE}/#organization"},
            "areaServed": [{"@type": "City", "name": city.replace(", GA", ", Georgia")}]
            + [{"@type": "AdministrativeArea", "name": c} for c in a["counties"]],
            "audience": {"@type": "BusinessAudience", "audienceType": "Employers hiring accounting and finance staff"},
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": "Hiring options",
                "itemListElement": [
                    {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}}
                    for n in ("Direct Hire placement", "Contract and interim staffing", "Temp-to-hire", "Employer of Record payroll")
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
                {"@type": "ListItem", "position": 3, "name": a["place"], "item": u},
            ],
        },
        {
            "@type": "FAQPage",
            "@id": f"{u}#faq",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}}
                for q, ans in faqs
            ],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)


def render(a, head_top, nav, form, footer):
    u, name = url(a), a["name"]
    faqs = all_faq(a)
    form_html = form.replace('value="Alpharetta, GA"', f'value="{esc(a["place"])}"')
    assert f'value="{esc(a["place"])}"' in form_html
    faq_html = "\n".join(
        f'      <details class="faq-item"><summary><h3 style="display:inline;font-size:1.05rem;">{esc(q)}</h3></summary><p>{esc(ans)}</p></details>'
        for q, ans in faqs
    )
    nearby_html = " · ".join(f'<a href="/accounting-recruiters/{s}">{esc(label(s))}</a>' for s in a["nearby"])
    roles_html = "\n".join(f'<li><a href="/{slug}">{esc(n)} recruiters</a></li>' for slug, n in ROLE_HUBS)
    market_html = "".join(f"<p>{esc(p)}</p>" for p in a["market"])
    services = ' See <a href="../services.html">Direct Hire specialties</a>, <a href="../temps.html">contract and interim talent</a> and <a href="../tax-talent.html">tax talent</a>.'
    pay = ' Current pay ranges by title are in our <a href="/salary-guide-2027">2027 Salary Guide</a>.'
    h1_place = a.get("h1_place", a["place"])
    return f"""{head_top}  <title>{esc(title(a))}</title>
  <meta name="description" content="{esc(meta(a))}">
  <link rel="canonical" href="{u}">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Staff Financial Group">
  <meta property="og:title" content="{esc(title(a))}">
  <meta property="og:description" content="{esc(meta(a))}">
  <meta property="og:url" content="{u}">
  <meta property="og:image" content="{SITE}/img/logo-badge.png">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#0c1f47">
  <!-- METRO_AREA_PAGES_v1: built by scripts/build_metro_cities.py. Edit the copy there, not here. -->
  <script type="application/ld+json">
{schema(a, faqs)}
  </script>
  <link rel="stylesheet" href="../css/styles.css">
</head>
<body>
{nav}

<section class="page-hero">
  <div class="container" style="position:relative;z-index:1;">
    <div class="breadcrumb"><a href="../index.html">Home</a><span>/</span><a href="./">Accounting Recruiters</a><span>/</span>{esc(a['place'])}</div>
    <h1>Accounting &amp; Finance Recruiters in {esc(h1_place)}</h1>
    <p>{esc(a['hero'])} Staff Financial Group recruits controllers, FP&amp;A analysts, tax and staff accountants for {esc(name)} companies through Direct Hire, contract and temp-to-hire placements.</p>
    <a href="#get-started" class="btn btn-gold">Get Started</a>
  </div>
</section>

<main class="locations">
<section class="section">
  <div class="container" style="max-width:860px;">
    <h2 class="section-title">{esc(a['market_h2'])}</h2>
    {market_html}
    <h2 class="section-title">Roles We Fill Most Often in {esc(name)}</h2>
    <p>{esc(a['roles'])}{services}</p>
    <h2 class="section-title">{esc(a['work_h2'])}</h2>
    <p>{esc(a['work'])}{pay}</p>
    <h2 class="section-title">How Hiring Works</h2>
    <p>Send the role through the Get Started form. We invite and screen qualified finance professionals, each of whom can record an optional video intro, and you hire through Direct Hire, contract or temp-to-hire.</p>
    <h2 class="section-title">{esc(name)} Hiring FAQ</h2>
{faq_html}
    <h2 class="section-title">Nearby Areas We Serve</h2>
    <p>{nearby_html} · <a href="./">All locations</a></p>
  </div>
</section>
<section class="section">
  <div class="container" style="max-width:720px;">
<h2 class="section-title">Role pages</h2>
<p>Recruiters by role across metro Atlanta:</p>
<ul>
{roles_html}
</ul>
<p><a href="/finance-recruiters">All finance recruiter roles</a></p>
{form_html}
  </div>
</section>
</main>

{footer}"""


def read(path):
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def write(path, text, nl):
    path.write_bytes(text.replace("\n", nl).encode("utf-8"))


def patch_sitemap():
    path = ROOT / "sitemap.xml"
    text, nl = read(path)
    today = date.today().isoformat()
    anchor = f"<loc>{SITE}/accounting-recruiters/athens-ga</loc>"
    added = []
    for a in reversed(AREAS):
        loc = f"<loc>{url(a)}</loc>"
        if loc in text:
            continue
        i = text.index("</url>\n", text.index(anchor)) + len("</url>\n")
        text = text[:i] + f"  <url>\n    {loc}\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>\n" + text[i:]
        added.append(a["slug"])
    write(path, text, nl)
    return len(added)


def patch_llms():
    path = ROOT / "llms.txt"
    text, nl = read(path)
    anchor = f"- [Accounting & Finance Recruiters in Athens, GA]({SITE}/accounting-recruiters/athens-ga)\n"
    lines = [f"- [Accounting & Finance Recruiters in {a.get('h1_place', a['place'])}]({url(a)})\n" for a in AREAS if f"({url(a)})" not in text]
    if lines:
        i = text.index(anchor) + len(anchor)
        text = text[:i] + "".join(lines) + text[i:]
        write(path, text, nl)
    return len(lines)


def patch_hub():
    path = DIR / "index.html"
    text, nl = read(path)
    n = 0
    anchor = '      <li><a href="remote.html"><strong>Remote (U.S.)</strong></a>'
    for a in AREAS:
        href = f'href="/accounting-recruiters/{a["slug"]}"'
        if href in text:
            continue
        li = f'      <li><a {href}><strong>{esc(a.get("h1_place", a["place"]))}</strong></a>: {esc(a["short"][0].upper() + a["short"][1:])}.</li>\n'
        text = text.replace(anchor, li + anchor, 1)
        n += 1
    # ItemList: append after the last entry.
    for a in AREAS:
        if f'"url": "{url(a)}"' in text:
            continue
        start = text.index('"@type": "ItemList"')
        end = text.index("\n      ]", start)
        last_pos = max(int(p) for p in __import__("re").findall(r'"position": (\d+)', text[start:end]))
        entry = (
            ',\n        {\n          "@type": "ListItem",\n          "position": %d,\n          "url": "%s",\n          "name": "Accounting & Finance Recruiters in %s"\n        }'
            % (last_pos + 1, url(a), a.get("h1_place", a["place"]))
        )
        close = text.rindex("}", start, end) + 1
        text = text[:close] + entry + text[close:]
    write(path, text, nl)
    return n


def patch_home():
    path = ROOT / "index.html"
    text, nl = read(path)
    anchor = '        <li><a href="/accounting-recruiters/remote">Remote</a></li>'
    assert text.count(anchor) == 1
    n = 0
    for a in AREAS:
        href = f'href="/accounting-recruiters/{a["slug"]}"'
        if href in text:
            continue
        text = text.replace(anchor, f'        <li><a {href}>{esc(a["chip"])}</a></li>\n' + anchor, 1)
        n += 1
    write(path, text, nl)
    return n


def patch_link_back():
    n = 0
    for page, targets in LINK_BACK.items():
        path = DIR / f"{page}.html"
        text, nl = read(path)
        tail = ' · <a href="./">All locations</a></p>'
        start = text.index("Nearby Areas We Serve</h2>")
        i = text.index(tail, start)
        add = "".join(
            f' · <a href="/accounting-recruiters/{s}">{esc(label(s))}</a>'
            for s in targets
            if f'href="/accounting-recruiters/{s}"' not in text
        )
        if add:
            text = text[:i] + add + text[i:]
            write(path, text, nl)
            n += add.count("<a ")
    return n


def main():
    head_top, nav, form, footer = chrome()
    for a in AREAS:
        assert all(s in BY_SLUG or s in EXISTING for s in a["nearby"]), a["slug"]
        out = DIR / f"{a['slug']}.html"
        write_keep_eol(out, render(a, head_top, nav, form, footer))  # POSITIONS_WE_PLACE_v1: keep line endings
        print("wrote", out.relative_to(ROOT))
    print("sitemap entries added:", patch_sitemap())
    print("llms.txt lines added:", patch_llms())
    print("hub list items added:", patch_hub())
    print("home chips added:", patch_home())
    print("links added to nearby pages:", patch_link_back())


if __name__ == "__main__":
    main()

# SHORT_TITLES_v1: keep the titles this build writes short enough for Google
if __name__ == "__main__":
    import pathlib, subprocess, sys
    subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("short_titles.py")), str(pathlib.Path(__file__).resolve().parents[1])], check=True)
