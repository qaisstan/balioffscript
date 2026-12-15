#!/usr/bin/env python3
"""
Bali Off Script, static site builder.

Usage:  python3 build.py

Reads every .md file in content/, writes plain HTML into docs/.
No dependencies. No database. Push docs/ to GitHub Pages.

To add a page: copy any file in content/, change the frontmatter and body,
run this script again, commit.
"""

import json
import os
import re
import shutil
import sys
from datetime import date

import kit as K
import photos as PH

ROOT = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(ROOT, "content")
OUT = os.path.join(ROOT, "docs")
ASSETS = os.path.join(ROOT, "assets")

SITE_NAME = "Bali Off Script"

# ---- Where the site is published -------------------------------------------
#
# To move the site onto the custom domain, change this ONE line to
# DOMAIN = "balioffscript.com" and run `python3 build.py`. Everything below
# follows from it: the link prefix, canonical URLs, the sitemap, and the CNAME
# file GitHub needs.
#
# Only set this once the domain is bought AND its DNS points at GitHub Pages.
# A CNAME file naming a domain that doesn't resolve takes the site offline.
DOMAIN = "balioffscript.com"

# BASE is the path the site is served from, no trailing slash. A custom domain
# serves from the root; without one this is a GitHub project page living under
# /balioffscript/ (the account's user site is taken by an unrelated project).
BASE = "" if DOMAIN else "/balioffscript"
PH.BASE = BASE
SITE_URL = f"https://{DOMAIN}" if DOMAIN else f"https://qaisstan.github.io{BASE}"

# The @balioffscript Instagram was hacked (Sept 2026), so nothing links to it.
# Profiles listed here become schema sameAs and footer links. Add one only when
# it is live and in Kai's control.
SAME_AS = []
SAME = {"sameAs": SAME_AS} if SAME_AS else {}

# WhatsApp. wa.me wants the number with no plus, spaces or dashes.
WHATSAPP_NUMBER = "6285878052692"

# Where lead-form handoffs go. Foreign leads are bounced straight into WhatsApp
# with their answers pre-written; Indonesian numbers deliberately are not.
EMAIL = "kai@balioffscript.com"   # Kai, 2 Nov 2026: the one email address for everything
LEAD_WHATSAPP = "447441340188"   # Kai, 14 Oct 2026: UK WhatsApp number for every lead
WHATSAPP_TEXT = "Hi Kai, I need your help with a property in Bali."

# ---- Lead form ----
#
# The /opportunities/ page posts here. Paste the Google Apps Script web app URL
# (it ends in /exec) — see apps-script/README.md for the setup.
#
# Left empty, the form still works: it collects the answers and hands the person
# to WhatsApp with them pre-written, so a lead is never lost to a missing key.
LEAD_ENDPOINT = "https://script.google.com/macros/s/AKfycbylg-zRT0PjwU26xcRwdAtYSXVVFS-R_6GHvBZT9HWMIkmRIdvxEpcgpK36f4DGyYx53w/exec"

# ---- Analytics --------------------------------------------------------------
#
# GA4_ID: paste the Measurement ID from Google Analytics (looks like
#   "G-XXXXXXXXXX"). Leave empty and no tracking script is emitted at all.
# GSC_VERIFY: the token from Google Search Console's "HTML tag" verification
#   method — the content="..." value only, not the whole tag. Search Console is
#   the one that shows which search terms people found you with.
GA4_ID = "G-9LMCFLT4XX"
GSC_VERIFY = ""

AUTHOR = "Kai"
AUTHOR_ROLE = "Strategic Investment Advisor"
# Drop the file in assets/ under this name. If it isn't there, the portrait is
# simply skipped rather than rendering a broken image on all 27 pages.
AUTHOR_PHOTO = "kai.jpg"
TAGLINE = "Straight answers on buying, building and living in Bali."

CATEGORIES = {
    "ownership": ("Ownership", "What foreigners can actually own, and how the three legal routes really work."),
    "visas": ("Visas", "Every stay permit that matters, with the real requirements and costs."),
    "company": ("Companies", "PT PMA setup, capital rules, licensing and the annual compliance load."),
    "tax": ("Tax", "Transaction taxes, rental income tax, NPWP and what actually gets enforced."),
    "building": ("Building & Zoning", "Zone colours, permits, the moratorium, and what it costs to build."),
    "rental": ("Rental & ROI", "Licensing, management fees, and yields that survive contact with reality."),
    "areas": ("Areas", "Land prices, demand and constraints, area by area."),
    "living": ("Living Here", "Whether Bali works as a place to live, and where the market goes next."),
    "compare": ("Bali vs The World", "What foreigners can own, pay and keep in Bali against Dubai, Thailand, Portugal, Japan and the rest."),
    "travel": ("Bali Travel", "When to come, what it costs, how to move around, and what nobody tells you before the first trip."),
    "places": ("Where to Go", "Every part of Bali worth your time, what it is actually like, and who each one suits."),
    "islands": ("Islands & Indonesia", "Nusa, the Gilis, Lombok, Komodo, Java and the rest of the country, and how to reach them."),
}

# Category landing pages were thin — a heading and a list of cards. They are
# also the pages best placed to rank for the broad terms ("bali property tax",
# "bali visa"), so each one gets a real introduction and an SEO title.
CATEGORY_SEO = {
    "compare": (
        "Bali vs Dubai, Thailand and Portugal: 2026 Comparison",
        "Foreigners cannot own land in Bali, and the money keeps arriving anyway. These pages "
        "put Indonesia side by side with Dubai, Thailand, Vietnam, the Philippines, Japan, "
        "Malaysia, Portugal and Spain on the only four questions that matter: what you can own, "
        "what it costs to get in, what you are taxed on, and what you are left holding at the end."),
    "ownership": (
        "Bali property ownership for foreigners: every guide",
        "Foreigners cannot hold Hak Milik, Indonesian freehold, under any structure, "
        "including through a company or a spouse. Three lawful routes exist instead: a "
        "leasehold contract, Hak Pakai registered in your own name if you hold residency, "
        "or HGB held through a PT PMA for commercial use. Everything else being marketed "
        "to foreign buyers is a nominee arrangement, which has been void since 1960 and "
        "criminal in Bali since February 2026. These pages explain what each route gives "
        "you, what the certificate actually says, and the clauses that decide whether a "
        "lease is worth what you paid."),
    "visas": (
        "Indonesian visas and stay permits, explained",
        "The system was restructured in 2025: 133 indices reduced to 110, and "
        "employer-sponsored work visas cut from 31 to 6, so most visa advice written "
        "before then is wrong. The rule underneath it has not changed: you choose a permit "
        "by what you will actually do in Indonesia, not by how long you want to stay. "
        "These pages cover the investor and remote-worker routes, Second Home, family "
        "permits, permanent residence, and the pre-investment visa built for property "
        "due diligence."),
    "company": (
        "PT PMA setup, capital and licensing in Bali",
        "A PT PMA is the vehicle foreigners use to hold HGB and run a business in "
        "Indonesia. Forming one is the easy part. The load is the capital requirement, the "
        "business classification that decides what you may lawfully do, and the annual "
        "reporting that continues whether or not the company trades. Bali also closed "
        "several accommodation classifications to new foreign-owned companies in July "
        "2026, which changed what a villa PT PMA can legally be used for."),
    "tax": (
        "Bali property tax: what buyers actually pay",
        "Transaction tax, rental income tax, and the residency rule that decides which "
        "country taxes you. The buyer's transfer tax runs around 5% on a titled transfer "
        "and nothing on a leasehold, which is a larger difference than most buyers "
        "realise. Rental income attracts its own treatment, and the 10% regional "
        "accommodation tax is collected from guests and remitted by the operator, it is "
        "not income. Spend more than 183 days here and you are an Indonesian tax resident "
        "regardless of your visa."),
    "building": (
        "Bali zoning, PBG permits and what you can build",
        "Zone colour tells you whether you may build. KDB and KLB tell you how much, and "
        "a green-zone plot with a 10% footprint cap can be entirely legal and still "
        "useless as a rental business. PBG is the building approval and SLF confirms the "
        "finished building is fit for use; neither is a formality, and timelines run from "
        "3 to 6 months in Denpasar to 10 to 12 months in Badung for an existing "
        "unpermitted structure. Setbacks come off before any of it."),
    "rental": (
        "Bali rental, ROI and management: every guide",
        "Advertised yields are gross. After platform commission, the 10% regional tax, "
        "management fees, staffing, refurbishment and income tax, an advertised 12% "
        "commonly lands between 4% and 6%, and on a leasehold, amortising the premium "
        "over the years remaining can take it below zero. Licensing is the separate "
        "question underneath: whether nightly rental is permitted on that plot at all, "
        "and which business classification the operator holds."),
    "living": (
        "Living in Bali: the honest version",
        "Bali is a genuinely good place to live for some people and a slow disappointment "
        "for others, and the difference is rarely what the brochures discuss. These pages "
        "cover what actually changes when you move here, the infrastructure and policy "
        "shifts pulling capital in, and where the market is heading next as Bali prices "
        "itself out of reach for some buyers. Written the same way as the rest of the "
        "site: specific, dated, and unwilling to sell you a version of the island that "
        "does not exist."),
    "areas": (
        "Bali property areas: prices and demand, area by area",
        "Canggu has the liquidity and the strictest enforcement. The Bukit has the highest "
        "nightly rates and the setback rules that produced the 2025 Bingin demolitions. "
        "Sanur has the fastest permits on the island. Ubud has small buildable ratios and "
        "sacred-site buffers. Tabanan has the clearest appreciation story and the hardest "
        "route to a commercial accommodation licence. These pages cover what each area "
        "costs and the specific constraint that breaks deals there."),
    "travel": (
        "Bali travel guide 2026: the practical version",
        "Everything that decides whether a trip to Bali works: when to come and what the "
        "weather actually does, what a day costs at each budget, how to get between the "
        "south and the north without losing half a day to traffic, the tourist levy, the "
        "health and safety questions people are too embarrassed to ask, and the temple "
        "etiquette that locals notice. Written by someone who lives here year round, not "
        "someone who came for ten days and wrote it up."),
    "places": (
        "Where to go in Bali, and who each place suits",
        "Bali is not one destination. Canggu, Ubud, Uluwatu, Sanur, Amed and Munduk are six "
        "different holidays, and picking the wrong one is the most common way a first trip "
        "disappoints. These pages cover what each area is actually like now, what it costs, "
        "how far it really is from everywhere else, and the beaches, temples, waterfalls and "
        "itineraries that earn the drive."),
    "islands": (
        "Nusa Penida, the Gilis, Lombok and beyond",
        "The islands around Bali, and the rest of Indonesia most visitors never see. How to "
        "reach Nusa Penida and what a day trip really involves, which Gili suits which "
        "traveller, Lombok and Rinjani, Komodo from Labuan Bajo, Flores, Sumba, Raja Ampat, "
        "and the Java overland route through Bromo and Ijen. Boats, flights, seasons and the "
        "honest version of each."),
}


# Top-level navigation. Sections are grouped so the bar stays at five items
# however many pages get added underneath — each dropdown lists its own
# articles, so growth goes downward rather than sideways.
NAV_GROUPS = [
    ("Owning",    ["ownership", "building"]),
    ("Moving",    ["visas", "living"]),
    ("Business",  ["company", "tax"]),
    ("Investing", ["rental", "areas", "compare"]),
    ("Visiting",  ["travel", "places", "islands"]),
]

# Populated in main() so nav() can list each section's pages.
ALL_PAGES = []

CATEGORY_DIAGRAM = {
    "ownership": "terms",
    "building": "zoning",
    "visas": "visas",
    "company": "pma",
    "rental": None,      # the calculator is the visual here
    "tax": None,
    "areas": None,       # the land explorer is the visual here
    "living": None,
}



# ---------------------------------------------------------------- parsing

def parse(path):
    raw = open(path, encoding="utf-8").read()
    if not raw.startswith("---"):
        raise ValueError(f"{path}: missing frontmatter")
    _, fm, body = raw.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["slug"] = os.path.splitext(os.path.basename(path))[0]
    meta["body"] = body.strip()
    return meta


def md(text):
    """Minimal markdown. Enough for this site, deliberately small."""
    html, lines = [], text.split("\n")
    in_ul = in_table = False
    ids = [uid for _, _, uid in heading_map(text)]
    ids.reverse()   # popped in document order

    def close():
        nonlocal in_ul, in_table
        if in_ul:
            html.append("</ul>")
            in_ul = False
        if in_table:
            html.append("</tbody></table></div>")
            in_table = False

    def inline(s):
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        # single-star italics, used for Indonesian terms (*jaminan*, *penerjemah tersumpah*)
        s = re.sub(r"(?<![*\w])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![*\w])", r"<em>\1</em>", s)
        s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
        s = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)
        return s

    for line in lines:
        s = line.strip()
        if not s:
            close()
            continue
        if s.startswith("[[diagram:") and s.endswith("]]"):
            close()
            key = s[10:-2].strip()
            if key in DIAGRAMS:
                html.append(DIAGRAMS[key]())
            continue
        if s.startswith("| "):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if set("".join(cells)) <= set("-: "):
                continue
            if not in_table:
                close()
                html.append('<div class="table-wrap"><table><thead><tr>')
                html.append("".join(f"<th>{inline(c)}</th>" for c in cells))
                html.append("</tr></thead><tbody>")
                in_table = True
                continue
            html.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>")
            continue
        if s.startswith("- "):
            if not in_ul:
                close()
                html.append("<ul>")
                in_ul = True
            html.append(f"<li>{inline(s[2:])}</li>")
            continue
        if s.startswith("> "):
            close()
            html.append(f'<p class="callout">{inline(s[2:])}</p>')
            continue
        if s.startswith("### "):
            close()
            t = inline(s[4:])
            html.append(f'<h3 id="{ids.pop() if ids else slugify(s[4:])}">{t}</h3>')
            continue
        if s.startswith("## "):
            close()
            t = inline(s[3:])
            html.append(f'<h2 id="{ids.pop() if ids else slugify(s[3:])}">{t}</h2>')
            continue
        close()
        html.append(f"<p>{inline(s)}</p>")
    close()
    return "\n".join(html)



# ---------------------------------------------------------------- diagrams
#
# Inline SVG, no libraries and no image files. Drop one into any page body
# with a line containing only:  [[diagram:zoning]]
# Colours come from the stylesheet so they follow the section accent.

def _svg(vb, inner, cap=""):
    figcap = f'<figcaption class="dg-cap">{cap}</figcaption>' if cap else ""
    return (f'<figure class="dg"><svg viewBox="{vb}" class="dg-svg" role="img" '
            f'preserveAspectRatio="xMidYMid meet">{inner}</svg>{figcap}</figure>')


def dg_zoning():
    """Zone colour is where every Bali conversation starts and where most of
    them stop. The colours here are the actual planning colours."""
    cols = [
        ("Pink", "#d98b9a", "Tourism", ["Accommodation is the", "intended use", "Still confirm the exact", "permitted activity"]),
        ("Yellow", "#dcc98a", "Residential", ["Living, not operating", "Some conditional uses", "Not a green light for", "nightly rental"]),
        ("Green", "#93b08f", "Agricultural", ["Development heavily", "restricted", "LP2B may prohibit", "conversion entirely"]),
    ]
    out, x = "", 0
    for name, hexc, sub, lines in cols:
        out += f'<rect x="{x}" y="0" width="196" height="74" fill="{hexc}"/>'
        out += f'<text x="{x+16}" y="34" class="dg-t-lg">{name}</text>'
        out += f'<text x="{x+16}" y="55" class="dg-t-sm-d">{sub}</text>'
        out += f'<rect x="{x}" y="74" width="196" height="118" class="dg-panel"/>'
        for i, ln in enumerate(lines):
            out += f'<text x="{x+16}" y="{100+i*20}" class="dg-t">{ln}</text>'
        out += f'<line x1="{x}" y1="0" x2="{x}" y2="192" class="dg-div"/>'
        x += 200
    return _svg("0 0 596 192", out,
                "Zone colour is the start of the question, not the answer. The parcel's RDTR entry decides.")


def dg_kdb():
    """The number that turns a legal plot into an unusable one."""
    o = ""
    # Green zone plot: 500 m2, KDB 10%
    o += '<text x="0" y="14" class="dg-t-lab">GREEN ZONE &middot; 500 m&sup2; &middot; KDB 10%</text>'
    o += '<rect x="0" y="26" width="180" height="180" class="dg-plot"/>'
    o += '<rect x="60" y="86" width="57" height="57" class="dg-fill"/>'
    o += '<text x="88" y="119" class="dg-t-c">50 m&sup2;</text>'
    o += '<text x="0" y="226" class="dg-t-sm">A bungalow. Not a rental business.</text>'
    # Pink zone plot: 2000 m2, KDB 60%
    o += '<text x="260" y="14" class="dg-t-lab">PINK ZONE &middot; 2,000 m&sup2; &middot; KDB 60%</text>'
    o += '<rect x="260" y="26" width="180" height="180" class="dg-plot"/>'
    o += '<rect x="278" y="44" width="139" height="139" class="dg-fill-2"/>'
    o += '<text x="348" y="119" class="dg-t-c">1,200 m&sup2;</text>'
    o += '<text x="260" y="226" class="dg-t-sm">Same rules. Entirely different project.</text>'
    return _svg("0 0 460 240", o,
                "KDB caps the footprint as a share of the plot. Zoning says whether you may build; KDB says how much.")


def dg_terms():
    """Every right except freehold runs out. Drawn to scale against 100 years."""
    rows = [
        ("Hak Milik", [("Permanent", 100, "dg-b-perm")], "Closed to foreigners"),
        ("HGB / Hak Pakai", [("30", 30, "dg-b-1"), ("+20", 20, "dg-b-2"), ("+30", 30, "dg-b-3")], "Each step needs approval"),
        ("HGU", [("35", 35, "dg-b-1"), ("+25", 25, "dg-b-2"), ("+35", 35, "dg-b-3")], "Minimum 5 hectares"),
        ("Lease", [("20-30 typical", 27, "dg-b-1"), ("+ extension", 25, "dg-b-2")], "Only if the clause is enforceable"),
    ]
    o, y = "", 0
    SCALE = 4.4
    for label, segs, note in rows:
        o += f'<text x="0" y="{y+15}" class="dg-t-lab">{label.upper()}</text>'
        x = 0
        for txt, yrs, cls in segs:
            w = yrs * SCALE
            o += f'<rect x="{132+x}" y="{y+2}" width="{w-2}" height="20" class="{cls}"/>'
            if w > 34:
                o += f'<text x="{132+x+w/2}" y="{y+16}" class="dg-t-c-rev">{txt}</text>'
            x += w
        if label != "Hak Milik":
            o += f'<line x1="{132+x}" y1="{y-2}" x2="{132+x}" y2="{y+26}" class="dg-stop"/>'
        o += f'<text x="0" y="{y+33}" class="dg-t-note">{note}</text>'
        y += 52
    o += f'<line x1="132" y1="{y-8}" x2="{132+100*SCALE}" y2="{y-8}" class="dg-axis"/>'
    for t in (0, 25, 50, 75, 100):
        o += f'<text x="{132+t*SCALE}" y="{y+8}" class="dg-t-c-sm">{t}</text>'
    o += f'<text x="{132+100*SCALE+16}" y="{y+8}" class="dg-t-sm">years</text>'
    return _svg(f"0 0 620 {y+20}", o,
                "The vertical marks are reversion. At that point the land and everything on it returns to the owner or the State.")


def dg_pbg():
    """Permit time by regency, the months nobody budgets for."""
    rows = [("Denpasar", 3, 5), ("Gianyar", 4, 5), ("Tabanan", 4, 5), ("Badung", 5, 6), ("Klungkung", 5, 6)]
    o, y = "", 0
    SC = 62
    for name, lo, hi in rows:
        o += f'<text x="0" y="{y+15}" class="dg-t-lab">{name.upper()}</text>'
        o += f'<rect x="108" y="{y+3}" width="{lo*SC}" height="18" class="dg-b-1"/>'
        o += f'<rect x="{108+lo*SC}" y="{y+3}" width="{(hi-lo)*SC}" height="18" class="dg-b-2"/>'
        o += f'<text x="{108+hi*SC+10}" y="{y+17}" class="dg-t-sm">{lo}&ndash;{hi} months</text>'
        y += 30
    o += f'<line x1="108" y1="{y+2}" x2="{108+6*SC}" y2="{y+2}" class="dg-axis"/>'
    for m in range(0, 7):
        o += f'<text x="{108+m*SC}" y="{y+18}" class="dg-t-c-sm">{m}</text>'
    return _svg(f"0 0 560 {y+28}", o,
                "PBG from empty land. Add 8&ndash;12 months where an existing building has to be legalised instead.")


def dg_chain():
    """One broken link invalidates everything downstream."""
    steps = ["Land", "Owner", "Agreement", "Zoning", "Permitted use", "Classification", "PBG", "SLF", "Licence"]
    o, x = "", 0
    W, GAP = 58, 8
    for i, st in enumerate(steps):
        broken = st == "Classification"
        cls = "dg-node-bad" if broken else "dg-node"
        o += f'<rect x="{x}" y="14" width="{W}" height="38" class="{cls}"/>'
        words = st.split(" ")
        if len(words) == 1:
            o += f'<text x="{x+W/2}" y="{37}" class="dg-t-c-xs">{st}</text>'
        else:
            o += f'<text x="{x+W/2}" y="{31}" class="dg-t-c-xs">{words[0]}</text>'
            o += f'<text x="{x+W/2}" y="{43}" class="dg-t-c-xs">{words[1]}</text>'
        if i < len(steps) - 1:
            o += f'<line x1="{x+W}" y1="33" x2="{x+W+GAP}" y2="33" class="dg-axis"/>'
        if broken:
            o += f'<text x="{x+W/2}" y="8" class="dg-t-c-xs dg-warn">closed</text>'
            o += f'<line x1="{x+W+2}" y1="20" x2="{x+W+6}" y2="46" class="dg-break"/>'
        x += W + GAP
    o += f'<text x="0" y="72" class="dg-t-sm">A break anywhere invalidates every step to its right.</text>'
    return _svg(f"0 0 {x} 80", o,
                "The order due diligence actually runs in. Most failed deals break at zoning or classification.")



def dg_visas():
    """The rule the whole immigration system runs on: activity first."""
    rows = [
        ("Work for an Indonesian employer", "E23 family", "RPTKA required"),
        ("Invest / run a company", "E28 family", "Board role + shareholding"),
        ("Remote work, foreign employer", "E33G", "Income-tested"),
        ("Live on savings", "E33 Second Home", "Deposit or property"),
        ("Join Indonesian family", "E31 family", "Documented relationship"),
        ("Indonesian ancestry", "E32 / GCI", "Can reach indefinite ITAP"),
        ("Just evaluating a purchase", "C12 / D12", "Visitor, not residence"),
    ]
    o = '<text x="0" y="12" class="dg-t-lab">WHAT WILL YOU ACTUALLY DO?</text>'
    o += '<text x="286" y="12" class="dg-t-lab">ROUTE</text>'
    o += '<text x="418" y="12" class="dg-t-lab">GATE</text>'
    y = 24
    for act, route, gate in rows:
        o += f'<rect x="0" y="{y}" width="560" height="26" class="dg-panel"/>'
        o += f'<text x="10" y="{y+17}" class="dg-t">{act}</text>'
        o += f'<text x="286" y="{y+17}" class="dg-t-mono">{route}</text>'
        o += f'<text x="418" y="{y+17}" class="dg-t-sm">{gate}</text>'
        y += 30
    o += f'<text x="0" y="{y+16}" class="dg-t-sm">Length of stay follows from the activity. It is never the starting question.</text>'
    return _svg(f"0 0 560 {y+26}", o,
                "Choosing a permit by how long you want to stay is how people end up on a status that does not cover what they are doing.")


def dg_pma():
    """Six to ten weeks to a trading licence, if nothing stalls."""
    steps = [("Structure &amp; KBLI", 1.5), ("Deed &rarr; NPWP", 3), ("NIB", 1.5),
             ("Capital", 2.5), ("KKPR", 3), ("PBG &rarr; SLF", 13)]
    o, x = "", 0
    SC = 20
    for i, (label, wk) in enumerate(steps):
        w = wk * SC
        cls = "dg-b-1" if i < 4 else "dg-b-2"
        o += f'<rect x="{x}" y="20" width="{w-3}" height="26" class="{cls}"/>'
        o += f'<text x="{x}" y="14" class="dg-t-lab">{label}</text>'
        o += f'<text x="{x+4}" y="37" class="dg-t-c-rev" text-anchor="start">{wk:g}w</text>'
        x += w
    o += f'<line x1="0" y1="56" x2="{x}" y2="56" class="dg-axis"/>'
    o += '<text x="0" y="72" class="dg-t-sm">Trading NIB with a real domicile: 6&ndash;10 weeks. Building runs long after that.</text>'
    return _svg(f"0 0 {x+10} 82", o,
                "Any of these can double. Capital that does not reconcile, a virtual office, or an undigitised RDTR zone are the usual causes.")


DIAGRAMS = {
    "zoning": dg_zoning, "kdb": dg_kdb, "terms": dg_terms,
    "pbg": dg_pbg, "chain": dg_chain,
    "visas": dg_visas, "pma": dg_pma,
}



def slugify(t):
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"[^\w\s-]", "", t).strip().lower()
    return re.sub(r"[\s_]+", "-", t)[:60]


def heading_map(text):
    """Every ## and ### in document order, each with a unique id. Two headings
    worded the same would otherwise share an id, which is invalid HTML and
    sends both contents links to the first one."""
    out, seen = [], {}
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("### "):
            lvl, t = 3, s[4:].strip()
        elif s.startswith("## "):
            lvl, t = 2, s[3:].strip()
        else:
            continue
        base = slugify(t)
        seen[base] = seen.get(base, 0) + 1
        out.append((lvl, t, base if seen[base] == 1 else f"{base}-{seen[base]}"))
    return out


def headings(body):
    """H2s only. The table of contents is for scanning, not for every subhead."""
    return [(uid, t) for lvl, t, uid in heading_map(body) if lvl == 2]


def toc(body, extra=()):
    """Contents list for the rail. Three headings is enough to be worth one;
    below that it is furniture. `extra` appends sections that live outside the
    markdown body, such as the questions block."""
    hs = headings(body) + list(extra)
    if len(hs) < 3:
        return ""
    items = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in hs)
    return (f'<nav class="toc" aria-label="On this page">'
            f'<p class="toc-h">On this page</p><ol>{items}</ol></nav>')


def extract_faq(body):
    """Questions under a '## Common questions' heading become both an on-page
    block and FAQPage structured data, which is what Google reads for the
    People Also Ask style result."""
    m = re.search(r"^## Common questions\s*$(.*?)(?=^## |\Z)", body, re.M | re.S)
    if not m:
        return []
    out, q, buf = [], None, []
    for line in m.group(1).split("\n"):
        if line.startswith("### "):
            if q:
                out.append((q, " ".join(buf).strip()))
            q, buf = line[4:].strip(), []
        elif q and line.strip():
            buf.append(re.sub(r"[*`\[\]]|\(/[^)]*\)", "", line.strip()))
    if q:
        out.append((q, " ".join(buf).strip()))
    return [(a, b) for a, b in out if b]


# Terms that earn an internal link the first time they appear in a body.
#
# Order matters: the list is walked top down, so a specific term has to sit
# above the general one that contains it ("investor KITAS" before "KITAS").
# One link per term per article, first occurrence only, text nodes only.
LINK_TERMS = [
    # the three money pages and the areas page come first, so they always get
    # a link when the term appears (the list stops at MAX_AUTOLINKS)
    ("Bali property investment", "/rental/how-to-invest-in-bali-property/"),
    ("property investment", "/rental/how-to-invest-in-bali-property/"),
    ("invest in Bali", "/rental/how-to-invest-in-bali-property/"),
    ("investing in Bali", "/rental/how-to-invest-in-bali-property/"),
    ("good investment", "/rental/how-to-invest-in-bali-property/"),
    ("rental yields", "/rental/villa-rental-licensing-roi/"),
    ("rental yield", "/rental/villa-rental-licensing-roi/"),
    ("net yield", "/rental/villa-rental-licensing-roi/"),
    ("gross yield", "/rental/villa-rental-licensing-roi/"),
    ("ROI", "/rental/villa-rental-licensing-roi/"),
    ("leasehold vs freehold", "/ownership/leasehold-vs-freehold-bali/"),
    ("best areas", "/areas/best-areas-to-invest-bali/"),
    ("where to buy", "/areas/best-areas-to-invest-bali/"),

    # travel and the islands (specific first)
    ("Nusa Penida", "/islands/nusa-penida-guide/"),
    ("Nusa Lembongan", "/islands/nusa-lembongan-guide/"),
    ("Nusa Ceningan", "/islands/nusa-ceningan-guide/"),
    ("Gili Trawangan", "/islands/gili-trawangan-guide/"),
    ("Gili Islands", "/islands/gili-islands-which-one/"),
    ("Mount Rinjani", "/islands/mount-rinjani-trek/"),
    ("Mount Batur", "/places/mount-batur-sunrise-trek/"),
    ("Labuan Bajo", "/islands/komodo-labuan-bajo-guide/"),
    ("Raja Ampat", "/islands/raja-ampat-guide/"),
    ("Menjangan", "/islands/menjangan-pemuteran-guide/"),
    ("Borobudur", "/islands/yogyakarta-borobudur-guide/"),
    ("Jatiluwih", "/places/bali-rice-terraces/"),
    ("Tegalalang", "/places/bali-rice-terraces/"),
    ("rice terraces", "/places/bali-rice-terraces/"),
    ("rip current", "/travel/bali-beach-safety/"),
    ("tourist levy", "/travel/bali-tourist-levy/"),
    ("Nyepi", "/travel/nyepi-bali/"),
    ("Galungan", "/travel/bali-ceremonies-calendar/"),
    ("temple etiquette", "/travel/bali-temple-etiquette/"),
    ("wet season", "/travel/bali-rainy-season-truth/"),
    ("dry season", "/travel/bali-weather-month-by-month/"),
    ("private driver", "/travel/private-driver-bali/"),
    ("scooter", "/travel/renting-a-scooter-bali/"),
    ("Bali belly", "/travel/bali-belly-health/"),
    # title and the deal itself
    ("nominee arrangement", "/ownership/nominee-structure-bali/"),
    ("nominee structure", "/ownership/nominee-structure-bali/"),
    ("Hak Pakai", "/ownership/hak-pakai-explained/"),
    ("Hak Sewa", "/ownership/leasehold-vs-freehold-bali/"),
    ("Hak Milik", "/ownership/shm-shgb-shp-certificate-types/"),
    ("HGB", "/ownership/hgb-vs-leasehold-bali/"),
    ("extension clause", "/ownership/leasehold-extension-clause/"),
    ("leasehold", "/ownership/leasehold-vs-freehold-bali/"),
    ("freehold", "/ownership/leasehold-vs-freehold-bali/"),
    ("due diligence", "/ownership/bali-due-diligence-timeline/"),
    ("notary", "/ownership/notary-ppat-bali/"),
    ("PPAT", "/ownership/notary-ppat-bali/"),
    ("power of attorney", "/ownership/power-of-attorney-indonesia/"),
    ("prenuptial agreement", "/ownership/prenuptial-agreement-indonesia/"),
    ("inheritance", "/ownership/wills-inheritance-indonesia/"),
    ("land certificate", "/ownership/shm-shgb-shp-certificate-types/"),
    ("hidden costs", "/ownership/bali-hidden-costs-buying/"),
    ("property scams", "/ownership/bali-property-scams/"),
    ("buying process", "/ownership/buying-process-bali-step-by-step/"),

    # building and permits
    ("KDB", "/building/kdb-klb-bali/"),
    ("KLB", "/building/kdb-klb-bali/"),
    ("zoning", "/building/bali-zoning-colours/"),
    ("PBG", "/building/pbg-slf-building-permits/"),
    ("SLF", "/building/pbg-slf-building-permits/"),
    ("cost to build", "/building/cost-to-build-villa-bali/"),
    ("off-plan", "/building/off-plan-villa-bali-risk/"),
    ("handover", "/building/villa-handover-checklist/"),
    ("developer", "/building/how-to-choose-bali-developer/"),

    # company
    ("PT PMA", "/company/pt-pma-capital-2026/"),
    ("KBLI", "/company/pt-pma-kbli-closure-bali/"),
    ("NIB", "/company/oss-nib-indonesia/"),
    ("OSS", "/company/oss-nib-indonesia/"),
    ("virtual office", "/company/virtual-office-indonesia/"),
    ("work permit", "/company/work-permit-foreign-director/"),

    # tax
    ("BPHTB", "/tax/bphtb-transfer-tax-bali/"),
    ("PBB", "/tax/pbb-annual-property-tax/"),
    ("rental income tax", "/tax/rental-income-tax-bali/"),
    ("capital gains", "/tax/capital-gains-tax-indonesia-property/"),
    ("double tax treaty", "/tax/double-tax-treaty-indonesia/"),
    ("NPWP", "/tax/npwp-how-to-get/"),
    ("tax resident", "/tax/npwp-tax-residency/"),

    # running it
    ("break-even occupancy", "/rental/bali-villa-break-even-occupancy/"),
    ("occupancy", "/rental/bali-villa-break-even-occupancy/"),
    ("villa manager", "/rental/self-manage-vs-villa-manager/"),
    ("management agreement", "/rental/villa-management-agreement-bali/"),
    ("running costs", "/rental/bali-villa-running-costs/"),
    ("exit strategy", "/rental/bali-property-exit-strategy/"),
    ("Airbnb", "/rental/airbnb-bali-rules/"),
    ("villa insurance", "/rental/bali-villa-insurance/"),

    # visas
    ("investor KITAS", "/visas/investor-kitas-e28a/"),
    ("Second Home", "/visas/second-home-visa-indonesia/"),
    ("golden visa", "/visas/golden-visa-indonesia/"),
    ("visa on arrival", "/visas/visa-on-arrival-bali/"),
    ("E33G", "/visas/e33g-remote-worker-kitas/"),
    ("overstay", "/visas/overstay-indonesia/"),
    ("KITAP", "/visas/kitap-itap-indonesia/"),
    ("KITAS", "/visas/kitas-bali-guide/"),

    # living
    ("cost of living", "/living/cost-of-living-bali/"),
    ("international schools", "/living/international-schools-bali/"),
    ("school fees", "/living/international-schools-bali/"),
    ("medical evacuation", "/living/healthcare-in-bali/"),
    ("healthcare", "/living/healthcare-in-bali/"),

    # places
    ("the Bukit", "/areas/uluwatu-bukit-property/"),
    ("Uluwatu", "/areas/uluwatu-bukit-property/"),
    ("Canggu", "/areas/canggu-berawa-property/"),
    ("Pererenan", "/areas/pererenan-cemagi-property/"),
    ("Seminyak", "/areas/seminyak-property/"),
    ("Umalas", "/areas/umalas-property/"),
    ("Ubud", "/areas/ubud-gianyar-property/"),
    ("Sanur", "/areas/sanur-denpasar-property/"),
    ("Jimbaran", "/areas/jimbaran-property/"),
    ("Nusa Penida", "/areas/nusa-penida-property/"),
    ("Tabanan", "/areas/tabanan-west-coast-property/"),
    ("Lombok", "/areas/lombok-property-foreigners/"),
]

# Pages merged into a stronger one. The old address keeps working: it is written
# as a redirect page (canonical + instant refresh), left out of the sitemap.
REDIRECTS = {
    "/rental/is-bali-villa-good-investment/": "/rental/how-to-invest-in-bali-property/",
    "/rental/is-bali-property-worth-it/": "/rental/how-to-invest-in-bali-property/",
    "/rental/gross-vs-net-yield-bali/": "/rental/villa-rental-licensing-roi/",
    "/ownership/hak-sewa-leasehold-bali/": "/ownership/leasehold-vs-freehold-bali/",
    "/areas/where-to-buy-bali/": "/areas/best-areas-to-invest-bali/",
}


def redirect_page(new):
    url = f"{SITE_URL}{new}"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>'
            f'<link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={BASE}{new}">'
            f'<script>location.replace("{BASE}{new}" + location.hash)</script></head>'
            f'<body><p>This page has moved: <a href="{BASE}{new}">{url}</a></p></body></html>')


# The pages every property article points to, with the words people search.
KEY_GUIDES = [
    ("/rental/how-to-invest-in-bali-property/", "Bali property investment: the complete guide"),
    ("/rental/villa-rental-licensing-roi/", "Bali villa rental yield and ROI: the real numbers"),
    ("/ownership/leasehold-vs-freehold-bali/", "Leasehold vs freehold in Bali: what foreigners can own"),
    ("/areas/best-areas-to-invest-bali/", "Best areas to invest in Bali"),
]
KEY_CATS = {"rental", "ownership", "areas", "building", "company", "tax", "compare"}


def key_guides(path=""):
    links = "".join(f'<li><a href="{BASE}{u}">{t}</a></li>' for u, t in KEY_GUIDES if u != path)
    return f'<aside class="key-guides"><p class="kg-h">Start here</p><ul>{links}</ul></aside>'


# A ceiling per article. Past roughly a dozen the links stop helping a reader
# and start reading as keyword stuffing, which is the opposite of the point.
MAX_AUTOLINKS = 12


NO_LINK = {"a", "h1", "h2", "h3", "h4", "h5", "h6", "code", "th", "svg"}


def autolink(html, self_path):
    """One link per term, first occurrence only, and only in text. Walks the
    markup tag by tag so a term inside an attribute, an existing anchor, a
    heading, a table header or an inline SVG is left alone."""
    added = 0
    for term, target in LINK_TERMS:
        if added >= MAX_AUTOLINKS:
            break
        if target == self_path or f'href="{BASE}{target}"' in html:
            continue
        pat = re.compile(r"(?<![\w-])(" + re.escape(term) + r")(?![\w-])", re.I)
        parts = re.split(r"(<[^>]+>)", html)
        depth = 0
        for i, part in enumerate(parts):
            if part[:1] == "<":
                tag = re.match(r"</?\s*([a-zA-Z0-9]+)", part)
                if tag and tag.group(1).lower() in NO_LINK:
                    if part[:2] == "</":
                        depth = max(0, depth - 1)
                    elif not part.rstrip().endswith("/>"):
                        depth += 1
                continue
            if depth or not part.strip():
                continue
            linked, n = pat.subn(rf'<a href="{BASE}{target}">\1</a>', part, count=1)
            if n:
                parts[i] = linked
                html = "".join(parts)
                added += 1
                break
    return html


# ---------------------------------------------------------------- chrome


def meta_desc(summary, body="", target=120, cap=158):
    """Google discards descriptions under roughly 120 characters and substitutes
    scraped page text, which on this site meant nav and footer links. Extend a
    short summary with the article's opening sentence rather than pad it."""
    d = summary.strip()
    if len(d) >= target or not body:
        return d[:cap]
    first = re.split(r"(?<=[.!?])\s", re.sub(r"[#*`>|\[\]]", "", body.strip()))
    for sentence in first:
        sentence = sentence.strip()
        if not sentence:
            continue
        candidate = f"{d} {sentence}"
        if len(candidate) > cap:
            return candidate[:cap - 3].rsplit(" ", 1)[0] + "..."
        d = candidate
        if len(d) >= target:
            break
    return d


def title_tag(t, site=SITE_NAME):
    """Google truncates around 60 characters. Append the site name only when
    it still fits. The question itself carries the keywords, the brand does
    not, so the brand is what gets dropped."""
    if site in t:
        return t
    full = f"{t} | {site}"
    return full if len(full) <= 60 else t


NOINDEX_SECTIONS = ("/travel/", "/islands/", "/lombok/")   # /lombok/: K4's link page and its guides (lombok.py)
NOINDEX_PAGES = {"/search/", "/partnership/"}
# Kai, 29 Nov 2026: the pages Google barely showed stay out of its index (pruned.txt says why and how to bring one back).
PRUNED = {l.strip() for l in open(os.path.join(ROOT, "pruned.txt"), encoding="utf-8")
          if l.strip().startswith("/")} if os.path.exists(os.path.join(ROOT, "pruned.txt")) else set()


def indexable(path):
    return not (path in NOINDEX_PAGES or path in PRUNED or path.startswith(NOINDEX_SECTIONS))


def robots_meta(path):
    """Utility pages have nothing to rank for. Keeping them out of the index
    stops them being counted as thin content against the site."""
    # Kai, 15 Nov 2026: tourist pages (travel, islands) got 3 clicks in 90 days and pull the site away from
    # property. Out of the index and the sitemap so Google reads the site as a property expert.
    if not indexable(path):
        return '\n<meta name="robots" content="noindex,follow">'
    return ""


def head(title, desc, path, card=None, body_class="", site=SITE_NAME):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title_tag(title, site)}</title>
<meta name="description" content="{desc}">{robots_meta(path)}
<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:title" content="{title}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/og/{card or 'default'}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="{site}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{BASE}/style.css">
<link rel="icon" href="{BASE}/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="{BASE}/icon-96.png">
<link rel="icon" type="image/png" sizes="48x48" href="{BASE}/icon-48.png">
<link rel="icon" type="image/png" sizes="32x32" href="{BASE}/favicon-32x32.png">
<link rel="apple-touch-icon" href="{BASE}/apple-touch-icon.png">
<link rel="manifest" href="{BASE}/site.webmanifest">
<meta name="theme-color" content="#16191d">
<script>window.SITE_BASE={json.dumps(BASE)}</script>
{analytics()}</head>
<body{f' class="{body_class}"' if body_class else ""}>"""


def analytics():
    """Emitted only when the IDs above are filled in."""
    out = ""
    if GSC_VERIFY:
        out += f'<meta name="google-site-verification" content="{GSC_VERIFY}">\n'
    if GA4_ID:
        out += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>\n'
                "<script>window.dataLayer=window.dataLayer||[];"
                "function gtag(){{dataLayer.push(arguments);}}"
                "gtag('js',new Date());"
                f"gtag('config','{GA4_ID}');</script>\n").replace("{{", "{").replace("}}", "}")
    return out


def nav(active=""):
    """Dropdowns list sections, not every article. Questions live on the
    section page, a menu that grows with the content stops being a menu."""
    def row(key):
        name, blurb = CATEGORIES[key]
        n = len([q for q in ALL_PAGES if q["category"] == key])
        return (f'<a class="nd-row" href="{BASE}/{key}/">'
                f'<span class="nd-row-h">{name}<em>{n}</em></span>'
                f'<span class="nd-row-b">{blurb}</span></a>')

    groups = ""
    for label, keys in NAV_GROUPS:
        on = " on" if active in keys else ""
        groups += (
            f'<div class="nav-g">'
            f'<button class="nav-t{on}" type="button" aria-expanded="false">{label}</button>'
            f'<div class="nav-drop"><div class="nd-in">{"".join(row(k) for k in keys)}</div></div>'
            f"</div>"
        )

    tools = [
        ("Free Buyer's Kit", "/buyers-kit/", "The checklist, questions, lease clauses and red flags, as a PDF"),
        ("Return calculator", "/calculator/", "What a property really returns after every cost"),
        ("Area map", "/areas/#map", "What governs each area, regency by regency"),
        ("Check my deal", "/deal-check/", "Send me the deal before you sign"),
        ("What I&rsquo;d check first", "/check/", "The intake list for a live deal"),
        ("Due diligence checklist", "/checklist/", "Print it and take it to viewings"),
        ("About", "/about/", "Who writes this, and why"),
        ("Every answer", "/all/", "The full index, all of it on one page"),
    ]
    trows = "".join(
        f'<a class="nd-row" href="{BASE}{href}"><span class="nd-row-h">{t}</span>'
        f'<span class="nd-row-b">{d}</span></a>' for t, href, d in tools
    )
    groups += (f'<div class="nav-g">'
               f'<button class="nav-t" type="button" aria-expanded="false">Tools</button>'
               f'<div class="nav-drop"><div class="nd-in">{trows}</div></div></div>')

    return f"""<header class="masthead">
<div class="wrap masthead-inner">
<a class="wordmark" href="{BASE}/"><span>Bali</span> Off Script</a>
<button class="menu-btn" aria-label="Menu" aria-expanded="false">Menu</button>
<nav class="nav"><div class="nav-inner">{groups}<a class="nav-search" href="{BASE}/search/">Search</a></div></nav>
</div>
</header>"""


def footer(extra=""):
    return f"""<footer class="foot">
<div class="wrap foot-inner">
<div>
<p class="foot-mark">Bali Off Script</p>
<p class="foot-note">{TAGLINE}</p>
<p class="foot-note"><a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
<div class="foot-links">
<a class="ig-link" href="{BASE}/opportunities/">{form_logo("ig ig-sm")}<span>Find the right one</span></a>
<a href="{BASE}/buyers-kit/">Free Buyer's Kit</a>
<a href="{BASE}/guides/">Free guides</a>
<a href="{BASE}/all/">Every answer</a>
<a href="{BASE}/rental/how-to-invest-in-bali-property/">Bali property investment</a>
<a href="{BASE}/rental/villa-rental-licensing-roi/">Bali rental yields</a>
<a href="{BASE}/ownership/leasehold-vs-freehold-bali/">Leasehold vs freehold</a>
<a href="{BASE}/calculator/">ROI calculator</a>
<a href="{BASE}/about/">About</a>
<a href="{BASE}/check/">What I'd check first</a>
<a href="{BASE}/checklist/">Due diligence checklist</a>
<a href="{BASE}/disclaimer/">Disclaimer</a>
<a href="{BASE}/privacy/">Privacy</a>
</div>
</div>
<div class="wrap foot-legal">
<p>General information, not legal or tax advice. Indonesian regulations change often and are applied inconsistently between regencies. Verify anything here with a licensed Indonesian notary, lawyer or tax consultant before you act on it.</p>
</div>
<div class="wrap foot-langs"><nav class="langs" aria-label="Languages">{lang_links("en")}</nav></div>
<script src="{BASE}/search.js" defer></script><script src="{BASE}/kit.js" defer></script><script src="{BASE}/dialpicker.js" defer></script>{extra}
</footer>
</body>
</html>"""


# Language sections (langs.py). Listed in the footer of every page.
LANG_NAMES = [("en", "English", "/"), ("fr", "Français", "/fr/"), ("de", "Deutsch", "/de/"),
              ("nl", "Nederlands", "/nl/"), ("sv", "Svenska", "/sv/"), ("no", "Norsk", "/no/")]


CONTENT_I18N = os.path.join(ROOT, "content_i18n")


def live_langs():
    """A language shows up in links only once its section has pages."""
    import langs as L

    def ok(code):
        d = os.path.join(CONTENT_I18N, code)
        return code == "en" or (code in L.READY and os.path.isdir(d) and any(f.endswith(".md") for f in os.listdir(d)))
    return [x for x in LANG_NAMES if ok(x[0])]


def lang_links(current):
    out = []
    for code, name, href in live_langs():
        on = ' class="on"' if code == current else ""
        out.append(f'<a href="{BASE}{href}" hreflang="{code}" lang="{code}"{on}>{name}</a>')
    return "".join(out)


def reel(url):
    if not url:
        return ""
    return f"""<section class="reel">
<h2 class="reel-h">Watch this one</h2>
<blockquote class="instagram-media" data-instgrm-permalink="{url}" data-instgrm-version="14"></blockquote>
<script async src="//www.instagram.com/embed.js"></script>
</section>"""


def video(m):
    """Kai's YouTube video for this page (16 Nov 2026: every long YouTube video is embedded on the page it serves).
    Frontmatter: youtube (video id), youtube_title, youtube_date (ISO upload time), youtube_duration (PT8M19S),
    youtube_chapters ("0:00 Name|0:41 Name|..."). Returns the player and its VideoObject: the chapters become
    Clips, which is what Google shows as key moments in search."""
    vid = m.get("youtube")
    if not vid:
        return "", None
    from html import escape
    title = m.get("youtube_title") or m["question"]
    watch = f"https://www.youtube.com/watch?v={vid}"
    player = f"""<figure class="yt">
<div class="yt-frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}?rel=0" title="{escape(title)}" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
<figcaption>Watch: {escape(title)} &middot; <a href="{watch}" target="_blank" rel="noopener">on YouTube</a></figcaption>
</figure>"""
    dur = m.get("youtube_duration", "")
    mm = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", dur)
    total = sum(int(x or 0) * k for x, k in zip(mm.groups(), (3600, 60, 1))) if mm else 0
    marks = []
    for c in filter(None, m.get("youtube_chapters", "").split("|")):
        t, name = c.strip().split(" ", 1)
        mi, se = t.split(":")
        marks.append((int(mi) * 60 + int(se), name.strip()))
    clips = [{"@type": "Clip", "name": n, "startOffset": s,
              "endOffset": marks[i + 1][0] if i + 1 < len(marks) else total, "url": f"{watch}&t={s}"}
             for i, (s, n) in enumerate(marks)]
    obj = {"@type": "VideoObject", "name": title, "description": meta_desc(m["summary"], m["body"]),
           "thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/maxresdefault.jpg",
                            f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
           "uploadDate": m.get("youtube_date", ""), "duration": dur,
           "embedUrl": f"https://www.youtube.com/embed/{vid}", "url": watch, "inLanguage": "en",
           "author": {"@type": "Person", "name": AUTHOR, "url": SITE_URL + "/about/"}}
    if clips:
        obj["hasPart"] = clips
    return player, obj


def wa_link(text=None):
    from urllib.parse import quote
    return f"https://wa.me/{WHATSAPP_NUMBER}?text={quote(text or WHATSAPP_TEXT)}"


def form_logo(cls="ig"):
    """Arrow into a box. Reads as "go here and fill this in" at any size."""
    return (f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 4v10"/><path d="M8 11l4 4 4-4"/>'
            '<path d="M5 17v2a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-2"/></svg>')


def wa_logo(cls="ig"):
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">'
        '<path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.25-.46-2.38-1.47-.88-.79-1.48-1.75-1.65-2.05-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.06 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.69.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.42-.07-.13-.27-.2-.57-.35z"/>'
        '<path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 0 0 4.79 1.22h.01c5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01A9.82 9.82 0 0 0 12.04 2zm0 18.13h-.01a8.2 8.2 0 0 1-4.18-1.15l-.3-.18-3.11.82.83-3.04-.2-.31a8.19 8.19 0 0 1-1.26-4.36c0-4.54 3.7-8.23 8.24-8.23a8.18 8.18 0 0 1 5.82 2.42 8.18 8.18 0 0 1 2.41 5.82c0 4.54-3.7 8.23-8.24 8.23z"/>'
        "</svg>"
    )


def ig_logo(cls="ig"):
    """Instagram glyph, inline so it needs no network request and inherits
    the surrounding ink colour."""
    return (
        f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false">'
        '<path d="M12 2.16c3.2 0 3.58.01 4.85.07 1.17.05 1.8.25 2.23.41.56.22.96.48 1.38.9.42.42.68.82.9 1.38.16.42.36 1.06.41 2.23.06 1.27.07 1.65.07 4.85s-.01 3.58-.07 4.85c-.05 1.17-.25 1.8-.41 2.23-.22.56-.48.96-.9 1.38-.42.42-.82.68-1.38.9-.42.16-1.06.36-2.23.41-1.27.06-1.65.07-4.85.07s-3.58-.01-4.85-.07c-1.17-.05-1.8-.25-2.23-.41-.56-.22-.96-.48-1.38-.9-.42-.42-.68-.82-.9-1.38-.16-.42-.36-1.06-.41-2.23-.06-1.27-.07-1.65-.07-4.85s.01-3.58.07-4.85c.05-1.17.25-1.8.41-2.23.22-.56.48-.96.9-1.38.42-.42.82-.68 1.38-.9.42-.16 1.06-.36 2.23-.41 1.27-.06 1.65-.07 4.85-.07M12 0C8.74 0 8.33.01 7.05.07 5.78.13 4.9.33 4.14.63c-.79.31-1.46.72-2.13 1.38C1.35 2.68.94 3.35.63 4.14.33 4.9.13 5.78.07 7.05.01 8.33 0 8.74 0 12s.01 3.67.07 4.95c.06 1.27.26 2.15.56 2.91.31.79.72 1.46 1.38 2.13.67.67 1.34 1.07 2.13 1.38.76.3 1.64.5 2.91.56C8.33 23.99 8.74 24 12 24s3.67-.01 4.95-.07c1.27-.06 2.15-.26 2.91-.56.79-.31 1.46-.72 2.13-1.38.67-.67 1.07-1.34 1.38-2.13.3-.76.5-1.64.56-2.91.06-1.28.07-1.69.07-4.95s-.01-3.67-.07-4.95c-.06-1.27-.26-2.15-.56-2.91-.31-.79-.72-1.46-1.38-2.13C21.32 1.35 20.65.94 19.86.63c-.76-.3-1.64-.5-2.91-.56C15.67.01 15.26 0 12 0z"/>'
        '<path d="M12 5.84A6.16 6.16 0 1 0 18.16 12 6.16 6.16 0 0 0 12 5.84zM12 16a4 4 0 1 1 4-4 4 4 0 0 1-4 4z"/>'
        '<circle cx="18.41" cy="5.59" r="1.44"/>'
        "</svg>"
    )


def portrait(cls="cta-photo"):
    """Rendered only when the photo is actually present, so a missing file
    degrades to a text-only block instead of a broken image on every page."""
    if not os.path.exists(os.path.join(ASSETS, AUTHOR_PHOTO)):
        return ""
    return (f'<img class="{cls}" src="{BASE}/{AUTHOR_PHOTO}" width="96" height="96" '
            f'loading="lazy" alt="{AUTHOR}, {AUTHOR_ROLE}">')


def lead_wa(context=""):
    """Direct WhatsApp handoff. The article title rides along in the message so
    Kai opens the chat already knowing what the person was reading."""
    from urllib.parse import quote
    msg = ("Hi Kai, I just read your article on " + context + ". "
           "I would like your help with a property in Bali.") if context else \
          "Hi Kai, I would like your help with a property in Bali."
    return f"https://wa.me/{LEAD_WHATSAPP}?text={quote(msg)}"


def cta(kicker="Want me to find you the right one?",
        body="Tell me what you are looking for and I will come back to you personally. "
             "Four questions, about ten seconds, then it opens straight into my WhatsApp.",
        btn="Message me on WhatsApp"):
    """One route only. It runs through /opportunities/ rather than a raw wa.me
    link because that qualifies the person, records the lead, and keeps
    Indonesian numbers out of Kai's WhatsApp, which a direct link cannot do."""
    return f"""<section class="cta">
<div class="cta-id">
{portrait()}
<div class="cta-said">
<p class="cta-k">{kicker}</p>
<p class="cta-b">{body}</p>
<p class="cta-by">{AUTHOR}, {AUTHOR_ROLE}</p>
</div>
</div>
<div class="cta-acts">
<a class="btn btn-wa" href="{BASE}/opportunities/">{wa_logo()}<span>{btn}</span></a>
</div>
</section>"""


def kit_box(where="", lang="en"):
    """The opt-in (kit.py). One per page, always id="kit". English pages on a buyer topic offer
    that topic's guide (guides.py); everything else offers the Buyer's Kit."""
    import guides as G
    return K.box(sys.modules[__name__], lang, where, G.for_category(where) if lang == "en" else None)


# Travel and places pages bring holiday readers (ChatGPT sends many). A short bridge at the top
# shows them the property side before they leave.
BRIDGE = {"travel", "places", "islands"}


def bridge(cat):
    if cat not in BRIDGE:
        return ""
    return (f'<aside class="bridge"><b>Falling for Bali?</b> Foreigners can\'t own land here, but there are '
            f'three legal ways to own a villa. <a href="{BASE}/ownership/">See how it works</a> or '
            f'<a href="#kit">get the free Buyer\'s Kit</a>.</aside>')


# Kai, 21 Oct 2026: the free deal check, high on every buyer page. The reader sends the villa, plot or project before
# signing; that conversation is where Kai's advisory (or a better project) comes in. Straight to WhatsApp, with the page in
# the message so Kai knows what they were reading, and a GA event so we can see which pages make conversations.
DEAL_CHECK = {
    "ownership": "Looking at a lease, a certificate or a nominee setup? Send it to me before you sign.",
    "company": "Setting up a PT PMA to buy or rent? Send me the plan before you pay anyone.",
    "tax": "Not sure what a deal will really cost you in tax? Send it to me before you sign.",
    "visas": "Planning to buy and live here? Send me the property before you sign.",
    "building": "Planning to build? Send me the plot before you pay. Zoning and access first.",
    "rental": "Got a villa with promised returns? Send me the numbers. I'll tell you what they leave out.",
    "areas": "Found a villa or plot in this area? Send me the listing before you sign.",
    "living": "Thinking about buying here one day? Send me any listing. I'll tell you honestly if it's worth it.",
    "compare": "Comparing Bali with somewhere else? Send me the Bali deal you're looking at.",
}


def deal_box(cat, title, path, kicker=None, line=None, btn="Free deal check on WhatsApp", msg=None):
    if cat not in DEAL_CHECK and line is None:
        return ""
    from urllib.parse import quote
    msg = msg or f"Hi Kai, I'm reading your page \"{title}\". Can you check a Bali deal for me? Here's what I'm looking at: "
    href = f"https://wa.me/{LEAD_WHATSAPP}?text={quote(msg)}"
    track = ("if(window.gtag)gtag('event','generate_lead',{event_category:'dealcheck',event_label:'" +
             path.replace("'", "") + "'})")
    return (f'<aside class="dealbox"><div class="dealbox-t"><b>{kicker or "Free deal check."}</b> '
            f'{line or DEAL_CHECK[cat]}</div>'
            f'<a class="dealbox-btn" href="{href}" target="_blank" rel="noopener" onclick="{track}">'
            f'{wa_logo("ig ig-sm")}<span>{btn}</span></a></aside>')


def kit_mini(lang="en"):
    return K.mini(sys.modules[__name__], lang)


# Buyer intent sections get the kit in the middle of the article, where the
# reader is most engaged. Travel pages get it at the end.
KIT_MID = {"ownership", "building", "visas", "company", "tax", "rental", "areas", "living", "compare"}


def split_for_kit(html):
    """Cut the article before its third h2 (or second, on short pieces)."""
    pos = [m.start() for m in re.finditer(r"<h2 ", html)]
    if len(pos) >= 3:
        cut = pos[2]
    elif len(pos) == 2:
        cut = pos[1]
    else:
        return html, ""
    return html[:cut], html[cut:]


# ---------------------------------------------------------------- pages


def read_time(body):
    """Rough minutes at 210 wpm. Setting the expectation up front measurably
    reduces people bouncing off a long page."""
    words = len(re.sub(r"[^\w\s]", " ", body).split())
    return max(1, round(words / 210))


def next_up(m, pages):
    """One strong recommendation beats a list of five. Next in the same
    section by order, wrapping round at the end."""
    sect = [p for p in pages if p["category"] == m["category"]]
    if len(sect) < 2:
        sect = pages
    i = next((n for n, p in enumerate(sect) if p["slug"] == m["slug"]), 0)
    return sect[(i + 1) % len(sect)]



def share_bar(title, path, cls=""):
    """Share row on every article. Native sheet on a phone, explicit networks
    on desktop, and a copy-link fallback that always works."""
    from urllib.parse import quote
    url = SITE_URL + path
    u, t = quote(url, safe=""), quote(title)
    ico = {
      "wa": '<path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 0 0 4.79 1.22c5.46 0 9.91-4.45 9.91-9.91S17.5 2 12.04 2zm5.43 12.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.25-.46-2.38-1.47-.88-.79-1.48-1.75-1.65-2.05-.17-.3-.02-.46.13-.61.14-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.06 2.88 1.21 3.08c.15.2 2.1 3.2 5.08 4.49 1.9.82 2.64.89 3.59.75.58-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.42-.07-.13-.27-.2-.57-.35z"/>',
      "li": '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM2.4 21.5h5.16V9.06H2.4V21.5zM10.6 9.06h4.95v1.7h.07c.69-1.24 2.37-2.55 4.88-2.55 5.22 0 6.18 3.32 6.18 7.63v5.66h-5.15v-5.02c0-1.2-.02-2.74-1.71-2.74-1.72 0-1.98 1.3-1.98 2.65v5.11H10.6V9.06z"/>',
      "fb": '<path d="M22 12.06C22 6.5 17.52 2 12 2S2 6.5 2 12.06c0 5.02 3.66 9.18 8.44 9.94v-7.03H7.9v-2.91h2.54V9.85c0-2.52 1.5-3.91 3.77-3.91 1.09 0 2.24.2 2.24.2v2.46h-1.26c-1.24 0-1.63.78-1.63 1.57v1.89h2.78l-.45 2.91h-2.33V22c4.78-.76 8.44-4.92 8.44-9.94z"/>',
      "x":  '<path d="M18.24 2h3.31l-7.23 8.26L22.8 22h-6.6l-5.17-6.76L5.1 22H1.78l7.73-8.84L1.4 2h6.77l4.67 6.18L18.24 2zm-1.16 18h1.83L7.06 3.9H5.09L17.08 20z"/>',
      "tg": '<path d="M21.9 4.3 18.6 20c-.25 1.1-.9 1.37-1.82.85l-5.03-3.7-2.43 2.34c-.27.27-.5.5-1.01.5l.36-5.13L18.1 6.5c.4-.36-.09-.56-.62-.2L5.9 13.05.87 11.5c-1.1-.34-1.12-1.1.23-1.62L20.5 2.6c.9-.34 1.7.22 1.4 1.7z"/>',
    }
    def a(cls, href, label, key):
        return (f'<a class="sh-b sh-{cls}" href="{href}" target="_blank" rel="noopener" '
                f'aria-label="Share on {label}">'
                f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">{ico[key]}</svg></a>')
    return f"""<div class="sh{cls}" data-url="{url}" data-title="{title}">
<span class="sh-l">Share</span>
{a("wa", f"https://wa.me/?text={t}%20{u}", "WhatsApp", "wa")}
{a("li", f"https://www.linkedin.com/sharing/share-offsite/?url={u}", "LinkedIn", "li")}
{a("fb", f"https://www.facebook.com/sharer/sharer.php?u={u}", "Facebook", "fb")}
{a("x", f"https://twitter.com/intent/tweet?text={t}&url={u}", "X", "x")}
{a("tg", f"https://t.me/share/url?url={u}&text={t}", "Telegram", "tg")}
<button class="sh-b sh-more" type="button" aria-label="More sharing options">
<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18 16.08a2.9 2.9 0 0 0-1.96.77L8.9 12.7a3.3 3.3 0 0 0 0-1.4l7.05-4.11A2.98 2.98 0 1 0 15 5a3 3 0 0 0 .06.59L8.02 9.7a3 3 0 1 0 0 4.6l7.12 4.16c-.05.19-.08.39-.08.59a2.92 2.92 0 1 0 2.94-2.97z"/></svg>
</button>
</div>"""


def onward(m, pages):
    nxt = next_up(m, pages)
    cat = CATEGORIES[nxt["category"]][0]
    others = [p for p in pages
              if p["category"] == m["category"]
              and p["slug"] not in (m["slug"], nxt["slug"])][:5]
    more = "".join(
        f'<li><a href="{BASE}/{p["category"]}/{p["slug"]}/">{p["question"]}</a></li>'
        for p in others
    )
    more_block = (f'<div class="on-more"><p class="on-more-h">More in '
                  f'{CATEGORIES[m["category"]][0]}</p><ul>{more}</ul></div>') if more else ""
    return f"""<section class="onward">
<a class="on-next" href="{BASE}/{nxt["category"]}/{nxt["slug"]}/">
<span class="on-k">Read this next &middot; {cat}</span>
<span class="on-h">{nxt["question"]}</span>
<span class="on-b">{nxt["summary"]}</span>
</a>
{more_block}
</section>"""


def rail_questions(faq):
    """The questions repeated in the rail. People arrive on these pages from a
    question typed into a search box, and this puts the exact wording in front
    of them without a scroll, next to the answer they came for."""
    if not faq:
        return ""
    items = "".join(f'<li><a href="#q-{slugify(q)}">{q}</a></li>' for q, _ in faq)
    return (f'<nav class="rail-q" aria-label="Questions answered on this page">'
            f'<p class="toc-h">Questions answered</p><ul>{items}</ul></nav>')


def rail_cta():
    """The rail follows the reader down the page, so this is the only CTA that
    is on screen the whole way through rather than only at the end."""
    return (f'<div class="rail-cta"><p>Not sure how this applies to the place '
            f'you are looking at?</p>'
            f'<a href="{BASE}/opportunities/">{wa_logo("ig ig-sm")}'
            f'<span>Ask {AUTHOR}</span></a></div>')


def article(m, siblings):
    cat_name = CATEGORIES[m["category"]][0]
    path = f'/{m["category"]}/{m["slug"]}/'
    seo_title = m.get("title") or m["question"]
    updated = m.get("verified", str(date.today()))
    faq = extract_faq(m["body"])

    # The questions are lifted out into their own block below, so strip the
    # source section or the page carries the whole FAQ twice, under two
    # elements sharing one id.
    prose_src = re.sub(r"^## Common questions\s*$.*?(?=^## |\Z)", "",
                       m["body"], flags=re.M | re.S) if faq else m["body"]
    body_html = autolink(md(prose_src.rstrip()), path)
    hero, body_html = PH.decorate(m["slug"], m["category"], body_html)

    if m["category"] in KIT_MID:
        top, rest = split_for_kit(body_html)
        prose_with_kit = (f'<div class="prose">{top}</div>{kit_box(m["category"])}<div class="prose">{rest}</div>'
                          if rest else f'<div class="prose">{body_html}</div>{kit_box(m["category"])}')
    else:
        prose_with_kit = f'<div class="prose">{body_html}</div>{kit_box(m["category"])}'

    faq_block = ""
    if faq:
        rows = "".join(
            f'<details class="fq" id="q-{slugify(q)}"><summary>{q}</summary><p>{a}</p></details>'
            for q, a in faq
        )
        faq_block = f'<section class="faqs"><h2 id="common-questions">Common questions</h2>{rows}</section>'

    # FAQPage carries every question on the page, which is what Google reads
    # for People Also Ask. Article carries authorship and dates, which is what
    # answer engines use to decide whether a page is attributable.
    faq_entities = [{"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]
    if not faq_entities:
        faq_entities = [{"@type": "Question", "name": m["question"],
                         "acceptedAnswer": {"@type": "Answer", "text": m["summary"]}}]
    player, video_obj = video(m)                    # Kai's YouTube video takes the hero's place

    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "FAQPage", "mainEntity": faq_entities},
            {
                "@type": "Article",
                "headline": seo_title,
                "alternativeHeadline": m["question"],
                "description": meta_desc(m["summary"], m["body"]),
                "image": f"{SITE_URL}/og/{m['slug']}.jpg",
                "datePublished": updated,
                "dateModified": updated,
                "inLanguage": "en",
                "speakable": {"@type": "SpeakableSpecification",
                              "cssSelector": [".standfirst", ".prose h2"]},
                "isAccessibleForFree": True,
                "wordCount": len(re.sub(r"[^\w\s]", " ", m["body"]).split()),
                "author": {"@type": "Person", "name": AUTHOR, "jobTitle": AUTHOR_ROLE,
                           "url": SITE_URL + "/about/", **SAME},
                "publisher": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL,
                              "logo": {"@type": "ImageObject",
                                       "url": f"{SITE_URL}/icon-512.png"}},
                "mainEntityOfPage": {"@type": "WebPage", "@id": SITE_URL + path},
                "articleSection": cat_name,
                "about": {"@type": "Thing", "name": cat_name},
                "citation": m.get("regulation", ""),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
                    {"@type": "ListItem", "position": 2, "name": cat_name,
                     "item": f'{SITE_URL}/{m["category"]}/'},
                    {"@type": "ListItem", "position": 3, "name": seo_title,
                     "item": SITE_URL + path},
                ],
            },
        ] + ([video_obj] if video_obj else []),
    })

    return f"""{head(seo_title, meta_desc(m["summary"], m["body"]), path, card=m["slug"])}
<script type="application/ld+json">{schema}</script>
{nav(m["category"])}
<main class="wrap article">
<nav class="crumbs" aria-label="Breadcrumb">
<a href="{BASE}/">Home</a><span>/</span><a href="{BASE}/{m['category']}/">{cat_name}</a>
</nav>
<h1>{m["question"]}</h1>
<p class="standfirst">{m["summary"]}</p>
{bridge(m["category"])}
<div class="byline">
<span>By {AUTHOR}, {AUTHOR_ROLE}</span>
<span>Updated <time datetime="{updated}">{updated}</time></span>
<span>{read_time(m["body"])} min read</span>
</div>
{deal_box(m["category"], m["question"], path)}
<div class="art-grid">
<div class="art-main">
{player or hero}
{prose_with_kit}
{faq_block}
{map_widget(focus=m["slug"], compact=True) if m["category"] == "areas" and any(a["slug"] == m["slug"] for a in MAP_AREAS) else ""}
{reel(m.get("reel", ""))}
{key_guides(path) if m["category"] in KEY_CATS else ""}
{cta()}
{onward(m, ALL_PAGES)}
</div>
<aside class="art-rail">
{toc(prose_src, [("common-questions", "Common questions")] if faq else [])}
{rail_questions(faq)}
{kit_mini()}
{share_bar(seo_title, path, cls=" sh-rail")}
{rail_cta()}
</aside>
</div>
</main>
{footer(f'<script src="{BASE}/map.js" defer></script>') if m["category"] == "areas" else footer()}"""


def card_img(slug, cat, used=None):
    """Thumbnail for a card. Pass the same `used` set for every card on a page
    so neighbouring cards never repeat a picture."""
    options = PH.pick(slug, cat, 12)
    pid, alt = options[0]
    if used is not None:
        pid, alt = next(((p, a) for p, a in options if p not in used), options[0])
        used.add(pid)
    return (f'<img class="card-img" src="{PH.url(pid, 640, 400)}" width="640" height="400" '
            f'alt="{alt}" loading="lazy" decoding="async">')


def category(key, pages):
    name, blurb = CATEGORIES[key]
    used = set()
    items = "".join(
        f"""<li class="card">
<a href="{BASE}/{key}/{p['slug']}/">
{card_img(p["slug"], key, used)}
<h3>{p["question"]}</h3>
<p>{p["summary"]}</p>
</a></li>"""
        for p in pages
    )
    seo_title, intro = CATEGORY_SEO[key]
    # Meta description has to fit Google's ~158 char cut; the intro is the
    # on-page copy that gives the landing page something to rank with.
    meta = meta_desc(blurb, intro)
    cat_schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CollectionPage", "name": seo_title, "description": meta,
             "url": f"{SITE_URL}/{key}/", "inLanguage": "en",
             "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": SITE_URL},
             "hasPart": [{"@type": "Article", "headline": q["question"],
                          "url": f'{SITE_URL}/{key}/{q["slug"]}/'} for q in pages]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": name}]},
        ],
    })
    return f"""{head(seo_title, meta, f"/{key}/")}
<script type="application/ld+json">{cat_schema}</script>
{nav(key)}
<main class="wrap section">
<p class="eyebrow">Section</p>
<h1>{seo_title}</h1>
<p class="standfirst">{blurb}</p>
{PH.figure(*PH.pick("section-" + key, key, 1)[0], cls="art-hero", eager=True)}
<div class="prose section-intro"><p>{intro}</p>
{DIAGRAMS[CATEGORY_DIAGRAM[key]]() if CATEGORY_DIAGRAM.get(key) else ""}</div>
{map_widget() if key == "areas" else ""}
{key_guides() if key in ("rental", "ownership", "areas") else ""}
<h2 class="sec-h">Every answer in this section</h2>
<ul class="cards">{items}</ul>
{kit_box("section-" + key)}
{cta()}
{share_bar(seo_title, f"/{key}/")}
</main>
{footer(f'<script src="{BASE}/map.js" defer></script>') if key == "areas" else footer()}"""


CHECK_ITEMS = [
    ("The plot", [
        "Exact location, regency and village, not 'Canggu area'",
        "Certificate type and number: Hak Milik, HGB, Hak Pakai, or a lease",
        "Whose name is on the certificate, and their authority to transact",
        "Land area, and the cadastral drawing against what you walked",
    ]),
    ("The zoning", [
        "RDTR designation for this parcel, from the regency, not the agent",
        "KDB and KLB figures. What you can actually build, not just whether you can",
        "Setbacks: beach, river, cliff, temple",
        "Whether LP2B or subak protections apply",
    ]),
    ("The building", [
        "PBG for every structure standing on the plot",
        "SLF issued, not 'being processed'",
        "If off-plan: what has actually been approved, with application numbers",
    ]),
    ("The business", [
        "The rental model, nightly, monthly, or genuine long-term residential",
        "Which KBLI classification the operator intends to use",
        "Whether that classification is open for new registration today",
        "Whether the NIB covers this location or only a company domicile",
    ]),
    ("The agreement", [
        "If leasehold: term remaining, and whether extension is priced or merely promised",
        "Whether transfer and sublease rights are explicit",
        "Whether the extension clause binds the owner's heirs and successors",
        "Who pays which taxes, in writing",
    ]),
]


ABOUT_FAQ = [
    ("Who is Kai from Bali Off Script?",
     "Kai is a strategic investment advisor based in Bali. He helps foreign buyers and investors check "
     "villas, land and off-plan projects before they sign: the land certificate, the owner, the zoning, "
     "the lease, the rental licence and the real return after costs."),
    ("Is Bali Off Script a real estate agency?",
     "No. Bali Off Script is an independent guide to buying, building and living in Bali, written by Kai. "
     "Kai works in Bali property, so he isn't neutral, and he says so. He'll still tell you "
     "when a deal isn't worth doing."),
    ("Can a foreigner buy a villa in Bali?",
     "Yes, but not as freehold. Foreigners can hold a leasehold, Hak Pakai with residency, or HGB through "
     "a PT PMA company. Nominee arrangements are void. Kai helps buyers pick the structure that fits what "
     "they actually want to do with the property."),
    ("What does a first conversation with Kai cost?",
     "Nothing. Send the location, the title type, the zoning you were told and any permits you were shown, "
     "and Kai will tell you what he'd check first."),
    ("Which languages does Bali Off Script cover?",
     "The site has guides in English, French, German, Dutch, Swedish and Norwegian, written for how buyers "
     "from each country think about Bali. Kai replies on WhatsApp in English or Swedish."),
    ("Which areas of Bali does Kai cover?",
     "All of Bali and the islands around it: Canggu, Berawa, Pererenan, Seminyak, Umalas, Uluwatu and the "
     "Bukit, Sanur, Ubud, Tabanan, Nusa Penida, Lombok and the Gilis. Rules and enforcement differ by "
     "regency, so the area changes the answer."),
]


def about_page():
    """The entity page. Search engines and answer engines both need one place
    that states plainly who publishes this and what they do, otherwise a
    'who is X' question has nothing to resolve against."""
    desc = ("Kai is an investment advisor in Bali. He checks villas, land and off-plan deals for foreign "
            "buyers before they sign: title, zoning, lease, permits and return.")
    n_pages = len(ALL_PAGES)
    faq_entities = [{"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ABOUT_FAQ]
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "AboutPage", "url": f"{SITE_URL}/about/", "name": f"About {AUTHOR}, {SITE_NAME}",
             "description": desc, "inLanguage": "en", "mainEntity": {"@id": f"{SITE_URL}/#kai"}},
            {"@type": "Person", "@id": f"{SITE_URL}/#kai", "name": AUTHOR,
             "jobTitle": AUTHOR_ROLE, "url": f"{SITE_URL}/about/",
             "image": f"{SITE_URL}/{AUTHOR_PHOTO}", **SAME,
             "description": desc,
             "worksFor": {"@id": f"{SITE_URL}/#org"},
             "homeLocation": {"@type": "Place", "name": "Bali, Indonesia"},
             "knowsLanguage": ["en", "sv"],
             "knowsAbout": ["Bali property investment", "Buying a villa in Bali as a foreigner",
                            "Indonesian property law", "Leasehold in Bali", "Hak Pakai", "HGB",
                            "PT PMA", "Nominee arrangements", "Due diligence in Bali",
                            "Bali zoning and RDTR", "PBG and SLF permits", "Villa rental licensing",
                            "Bali rental yields", "Off-plan villas in Bali", "Second Home visa",
                            "Investor KITAS", "Canggu", "Uluwatu", "Ubud", "Sanur", "Lombok"]},
            {"@type": "ProfessionalService", "@id": f"{SITE_URL}/#org", "name": SITE_NAME,
             "url": SITE_URL, "logo": f"{SITE_URL}/icon-512.png", "image": f"{SITE_URL}/icon-512.png",
             "description": TAGLINE, **SAME,
             "founder": {"@id": f"{SITE_URL}/#kai"},
             "serviceType": "Strategic investment advice for foreign property buyers in Bali",
             "areaServed": [{"@type": "Place", "name": "Bali, Indonesia"},
                            {"@type": "Place", "name": "Lombok, Indonesia"},
                            {"@type": "Place", "name": "Nusa Penida, Indonesia"}],
             "availableLanguage": ["English", "French", "German", "Dutch", "Swedish", "Norwegian"]},
            {"@type": "FAQPage", "mainEntity": faq_entities},
        ],
    })
    faq_rows = "".join(
        f'<details class="fq" id="q-{slugify(q)}"><summary>{q}</summary><p>{a}</p></details>'
        for q, a in ABOUT_FAQ)
    langs = "".join(f'<li><a href="{BASE}{href}" hreflang="{code}">{name}</a></li>'
                    for code, name, href in live_langs() if code != "en")
    return f"""{head(f"{AUTHOR}, Strategic Investment Advisor for Bali Property", desc, "/about/")}
<script type="application/ld+json">{schema}</script>
{nav()}
<main class="wrap article">
<p class="eyebrow">About</p>
<h1>I'm Kai. I check Bali property deals before foreign buyers sign.</h1>
<p class="standfirst">Thinking about a villa, a plot of land or an off-plan project here? I'll tell you if it's worth your money and how to hold it legally, before you sign anything.</p>

<div class="who who-about">
{portrait("who-photo")}
<div>
<h2 class="who-h">{AUTHOR}</h2>
<p class="who-b">{AUTHOR_ROLE}, based in Bali. I work with foreign buyers and investors here. What can you actually own? What can you legally build and rent out? What does the deal return once every cost is in? And which setups fall apart the moment someone looks at them closely?</p>
</div>
</div>

<div class="prose">
<h2>What I help with</h2>
<ul>
<li><strong>Buying a villa in Bali as a foreigner.</strong> Leasehold, Hak Pakai with residency, or HGB through a PT PMA, and which one fits what you actually want to do with the property</li>
<li><strong>Land and title due diligence.</strong> The certificate (SHM, SHGB or Hak Pakai), the BPN check, the owner and the heirs, the access road and the boundaries</li>
<li><strong>Zoning and permits.</strong> The RDTR zone colour, KDB and KLB, setbacks, PBG building approval and SLF, and how long each really takes in each regency</li>
<li><strong>Off-plan villas and developers.</strong> Whether the developer controls the land, how payments are tied to construction, and what happens if a project stops</li>
<li><strong>Rental yields and licensing.</strong> Net returns, not gross, management and platform costs, and whether a villa may legally take paying guests at all</li>
<li><strong>Where to buy.</strong> Canggu, Berawa, Pererenan, Seminyak, Umalas, Uluwatu and the Bukit, Sanur, Ubud, Tabanan, Nusa Penida and Lombok, and the rule that breaks deals in each</li>
<li><strong>Residency linked to property.</strong> The Second Home visa, investor KITAS and the permits that decide which title you can hold</li>
<li><strong>Exit planning.</strong> Selling the remaining years of a lease, extensions, and what the property is worth with ten years left instead of twenty-five</li>
</ul>
<p>Every island plays by its own rules. Spatial plans, permit times and enforcement change from one regency to the next, and copying what worked in Canggu over to Lombok is a common and expensive mistake.</p>

<h2>Who I work with</h2>
<p>Buyers from Australia, the UK, the US, Singapore and all over Europe. Most of them compare Bali with what they know from home: Spain and Portugal, Mauritius and Dubai, Thailand and Mallorca. That's why parts of this site are written for buyers from specific countries, in their own language:</p>
<ul>{langs}</ul>

<h2>Why this site exists</h2>
<p>Most of what you read about Bali property is written by people selling Bali property. Nothing sinister about that, it's their job. But it means the uncomfortable answers rarely get written down.</p>
<p>So here they are. Foreigners can't own freehold land in Indonesia. Nominee deals, still the most common setup sold on the island, have been void since 1960 and a crime in Bali since February 2026. The rental yields in the ads are gross: no platform commission, no regional tax, no management, no staff and, on a lease, no mention that the asset runs out. None of this is secret. It just doesn't help close a sale.</p>
<p>Every page names the regulation it relies on and the date I last checked it. The videos that started Bali Off Script reached more than 1.7 million views in one month, mostly from people asking the questions these pages answer.</p>

<h2>How to judge whether I'm any use</h2>
<p>Not by testimonials. Anyone can write those. Check whether the reasoning holds up:</p>
<ul>
<li>Where there's a regulation, I name it by number, so you can look it up yourself instead of taking my word for it</li>
<li>When the rules change, the page gets rewritten</li>
<li>When a rule is unclear, new, or applied differently from one regency to the next, the page says so</li>
<li>When a number gets quoted a lot but could change, I say that too</li>
<li>Nothing here is a workaround for the foreign ownership rules</li>
</ul>
<p>The <a href="{BASE}/calculator/">return calculator</a> is the best example. It shows what a property really returns after every cost, including the lease running down, which turns an advertised 12% into something very different. Someone who only wanted to sell you a villa wouldn't build that.</p>

<h2>How I work</h2>
<p>Send me a deal and I'll tell you which link breaks first: the zoning, the licence, the lease term or the numbers. Here's the <a href="{BASE}/check/">intake list</a>, and the <a href="{BASE}/buyers-kit/">Buyer's Kit</a> is the full checklist I use. The first look is free.</p>
<p>Often the most useful thing I can say is &ldquo;not this one&rdquo;. If a deal can't survive a proper check, it isn't worth doing, whoever is selling it.</p>

<h2>What this is not</h2>
<p>This isn't legal, tax or financial advice, and reading it doesn't make me your advisor. I'm not a notary, a lawyer or a tax consultant. Indonesian rules change often, and every regency and office applies them a little differently. Before you sign anything or send any money, check it with your own licensed notary or PPAT, your own lawyer and your own registered tax consultant. Not the seller's. The <a href="{BASE}/disclaimer/">full disclaimer is here</a>.</p>
<p>I work in Bali property. That's how I know what goes wrong, and it also means I'm not neutral. So check what I tell you with your own notary, lawyer and tax consultant, the same way you would with anyone else here.</p>
</div>

<section class="faqs"><h2 id="common-questions">Common questions</h2>{faq_rows}</section>

{kit_box("about")}
{share_bar(f"About {AUTHOR}, {SITE_NAME}", "/about/")}
{cta("Got a specific situation?",
     "Send me the details. Location, title type, zoning, and whatever permits you've been shown. I'll tell you what I'd check first.",
     "Message me on WhatsApp")}
</main>
{footer()}"""


def check_page():
    desc = ("The information I need to tell you whether a Bali property works, and the "
            "list of things that decide it, in the order they decide it.")
    blocks = "".join(
        f"""<section class="chk">
<h2>{title}</h2>
<ul class="chk-list">{''.join(f'<li>{i}</li>' for i in items)}</ul>
</section>"""
        for title, items in CHECK_ITEMS
    )
    return f"""{head("What I'd check first before you buy", desc, "/check/")}
{nav()}
<main class="wrap article">
<p class="eyebrow">Before you commit</p>
<h1>What I'd check first</h1>
<p class="standfirst">{desc}</p>

<div class="prose">
<p>Most Bali deals do not fail on price. They fail because one link in a chain does not match the others, and nobody checked the chain in order.</p>
<p>The order is: <strong>land → owner → agreement → zoning → permitted use → business classification → PBG → SLF → operating licence</strong>. A break anywhere invalidates everything downstream. A beautiful plot with clean title is worthless for a rental business if the classification is closed, and a perfect licence is worthless if the building has no PBG.</p>
<p>Below is what I go through. If you send me these, I can tell you where the problem is. If a seller becomes evasive about any single line, you have already learned something.</p>
</div>

{DIAGRAMS["chain"]()}

{blocks}

<div class="prose">
<h2>What the answers usually reveal</h2>
<p>In practice the break is nearly always in the same three places: the zoning does not permit the intended use, the business classification is unavailable, or the lease extension was promised verbally and never written into the deed.</p>
<p>None of those are visible in a photograph of a villa.</p>
</div>

{kit_box("check")}
{share_bar("What I'd check first before you buy", "/check/")}
{cta("Want me to look at the numbers with you?",
     "Location, title type, zoning, and any permits you've been shown. I'll tell you which link in the chain breaks, and what it would take to fix it. ",
     "Message me on WhatsApp").replace(f'href="{BASE}/opportunities/"', f'href="{BASE}/deal-check/"')}
</main>
{footer()}"""


def home(pages):
    counts = "".join(
        f"""<a class="ledger-row" href="{BASE}/{k}/">
<span class="ledger-name">{v[0]}</span>
<span class="ledger-rule"></span>
<span class="ledger-n">{len([p for p in pages if p["category"] == k])}</span>
</a>"""
        for k, v in CATEGORIES.items()
    )
    used = set()
    recent = "".join(
        f"""<li class="card"><a href="{BASE}/{p['category']}/{p['slug']}/">
{card_img(p["slug"], p["category"], used)}
<h3>{p["question"]}</h3><p>{p["summary"]}</p></a></li>"""
        for p in pages[:6]
    )
    site_schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebSite", "name": SITE_NAME, "url": SITE_URL,
             "description": TAGLINE, "inLanguage": "en",
             "potentialAction": {"@type": "SearchAction",
                                 "target": SITE_URL + "/search/?q={search_term_string}",
                                 "query-input": "required name=search_term_string"}},
            {"@type": "ProfessionalService", "@id": f"{SITE_URL}/#org",
             "name": SITE_NAME, "url": SITE_URL, "description": TAGLINE,
             "logo": f"{SITE_URL}/icon-512.png", "image": f"{SITE_URL}/icon-512.png",
             **SAME,
             "founder": {"@id": f"{SITE_URL}/#kai"},
             "areaServed": [{"@type": "Place", "name": "Bali, Indonesia"},
                            {"@type": "Place", "name": "Lombok, Indonesia"},
                            {"@type": "Place", "name": "Nusa Penida, Indonesia"}],
             "knowsAbout": ["Bali property law", "Indonesian land titles",
                            "Hak Pakai", "HGB", "Leasehold in Indonesia",
                            "PT PMA", "Indonesian visas", "Villa rental licensing",
                            "Bali zoning and building permits"],
             "serviceType": "Property advisory for foreign buyers in Bali",
             "priceRange": "$$"},
            {"@type": "Person", "@id": f"{SITE_URL}/#kai",
             "name": AUTHOR, "jobTitle": AUTHOR_ROLE,
             "url": SITE_URL + "/about/", **SAME,
             "image": f"{SITE_URL}/{AUTHOR_PHOTO}",
             "worksFor": {"@id": f"{SITE_URL}/#org"},
             "knowsAbout": ["Indonesian property law", "Bali real estate",
                            "PT PMA", "Indonesian visas", "Land zoning"]},
        ],
    })
    import langs as L
    me = sys.modules[__name__]
    home_alts = L.alternates(me, {"en": "/", **{l: f"/{l}/" for l in L.live(me)}}) if L.live(me) else ""
    home_head = head("Bali Property for Foreigners: Straight Answers", "What a Bali property certificate actually gives you, what you can legally build and rent on the land, and what a deal returns once every real cost is counted.", "/")
    home_head = home_head.replace("</head>", home_alts.lstrip("\n") + "\n</head>", 1) if home_alts else home_head
    return f"""{home_head}
<script type="application/ld+json">{site_schema}</script>
{nav()}
<main>
<section class="hero-split">
<div class="hero-copy">
<h1 class="hero-h">Send me the deal<br><span>before you sign it.</span></h1>
<p class="hero-sub">What a certificate actually gives you. What you can legally build and rent on the land. What a deal returns once every real cost is counted.</p>
<p class="hero-note">Eyes on the ground in Bali. Message me before you sign anything.</p>
<div class="hero-acts">
<a class="lnk lnk-solid" href="{BASE}/calculator/">Work out the real return</a>
<a class="lnk lnk-wa" href="{BASE}/opportunities/">{form_logo("ig")}<span>Find the right one</span></a>
</div>
<form class="hero-search" action="{BASE}/search/">
<input type="search" name="q" placeholder="nominee, E33G, BPHTB, Pererenan…" aria-label="Search">
<button type="submit">Search</button>
</form>
</div>
<div class="hero-fig">
<img src="{BASE}/kai-hero.jpg" width="726" height="969" alt="{AUTHOR}, {AUTHOR_ROLE}" fetchpriority="high">
<figcaption class="hero-cap"><span>{AUTHOR}</span>{AUTHOR_ROLE}</figcaption>
</div>
</section>
<section class="wrap">
<h2 class="sec-h">Start here</h2>
<ul class="cards">{recent}</ul>
{kit_box("home")}
</section>

<section class="wrap calc-teaser"><a class="teaser" href="{BASE}/calculator/"><span class="proof-k">Return calculator</span>
<b>What a Bali property really returns after every cost</b><span class="teaser-go">Open the calculator →</span></a></section>

{reel_strip()}

<section class="wrap who-wrap">
<div class="who">
{portrait("who-photo")}
<div>
<h2 class="who-h">I'm {AUTHOR}.</h2>
<p class="who-b">I advise on property in Bali, and I'm on the ground here. This site exists because the honest answers to these questions are not what gets published. The market runs on optimism, and buyers find out afterwards. Everything here carries the regulation it comes from and the date I last checked it.</p>
<p class="who-b">If you're looking at something specific, send it to me. I'll tell you what I'd check first.</p>
</div>
</div>
</section>

<section class="wrap">{share_bar(SITE_NAME, "/")}{cta()}</section>
</main>
{footer(f'<script src="{BASE}/reels.js" defer></script>')}"""


def field(fid, label, val, info="", step="1", cls=""):
    """Every input carries an explanation behind an info toggle, the reader is
    usually meeting these terms for the first time."""
    btn = (f'<button type="button" class="info" aria-expanded="false" '
           f'aria-label="What is {label}?">i</button>') if info else ""
    hint = f'<span class="f-h" hidden>{info}</span>' if info else ""
    return f"""<label class="f {cls}">
<span class="f-l">{label}{btn}</span>
<input type="number" id="{fid}" value="{val}" step="{step}" inputmode="decimal">
{hint}
</label>"""


def choice(name, label, opts, info=""):
    """Segmented control. Radios stay real radios for keyboard and screen
    readers; the styling sits on the label."""
    btn = (f'<button type="button" class="info" aria-expanded="false" '
           f'aria-label="What is {label}?">i</button>') if info else ""
    hint = f'<span class="f-h" hidden>{info}</span>' if info else ""
    radios = "".join(
        f'<label class="seg"><input type="radio" name="{name}" value="{v}"'
        f'{" checked" if i == 0 else ""}><span>{lbl}</span></label>'
        for i, (v, lbl) in enumerate(opts)
    )
    return f"""<div class="f f-choice">
<span class="f-l">{label}{btn}</span>
<div class="segs">{radios}</div>
{hint}
</div>"""


def out(oid, label, note=""):
    return f"""<div class="calc-row" id="row_{oid.replace('o_', '')}">
<span class="calc-k">{label}{f'<em>{note}</em>' if note else ''}</span>
<span class="calc-v" id="{oid}">&middot;</span>
</div>"""


CALC_DESC = ("Work out what a Bali villa or apartment really returns after platform fees, "
             "PB1, management and tax. Including the lease amortisation nobody shows you.")
# Longer version for the page itself, where there is no character limit.
CALC_INTRO = ("Model what a Bali property actually returns: occupancy, platform commission, "
              "PB1, management and running costs, and, on a time-limited right, the "
              "amortisation nobody puts in the projection. Works for leasehold, HGB or "
              "freehold, and for nightly or long-term letting.")




def section_grid(pages, limit=4):
    """A visual index of the whole site. Replaces the counts ledger, which
    told a reader how many answers existed without showing them any."""
    cells = ""
    for k, (name, blurb) in CATEGORIES.items():
        items = [p for p in pages if p["category"] == k]
        links = "".join(
            f'<a class="sg-q" href="{BASE}/{k}/{q["slug"]}/">{q["question"]}</a>'
            for q in items[:limit]
        )
        more = (f'<a class="sg-more" href="{BASE}/{k}/">All {len(items)} in {name} &rarr;</a>'
                if len(items) > limit else
                f'<a class="sg-more" href="{BASE}/{k}/">Open {name} &rarr;</a>')
        cells += f"""<div class="sg-cell">
<a class="sg-h" href="{BASE}/{k}/">{name}<em>{len(items)}</em></a>
<p class="sg-b">{blurb}</p>
<div class="sg-qs">{links}</div>
{more}
</div>"""
    return f'<div class="sg">{cells}</div>'


def all_page(pages):
    """Every answer on one page. Useful for a reader who wants to browse, and
    a strong internal-linking hub for search engines."""
    desc = ("Every answer on Bali Off Script in one place, ownership, visas, "
            "companies, tax, building, rental returns, areas and living here.")
    blocks = ""
    for k, (name, blurb) in CATEGORIES.items():
        items = [p for p in pages if p["category"] == k]
        rows = "".join(
            f'<li><a href="{BASE}/{k}/{q["slug"]}/"><span>{q["question"]}</span>'
            f'<em>{q["summary"]}</em></a></li>' for q in items
        )
        blocks += f"""<section class="ax">
<h2 class="ax-h"><a href="{BASE}/{k}/">{name}</a><span>{len(items)}</span></h2>
<p class="ax-b">{blurb}</p>
<ul class="ax-list">{rows}</ul>
</section>"""
    return f"""{head("Every answer, in one place", desc, "/all/")}
{nav()}
<main class="wrap article">
<p class="eyebrow">Index</p>
<h1>Every answer, in one place</h1>
<p class="standfirst">{len(pages)} answers across eight sections, written from the regulations rather than from the sales pitch.</p>
<div class="ax-tools">
<a class="lnk lnk-solid" href="{BASE}/calculator/">Return calculator</a>
<a class="lnk lnk-wa" href="{BASE}/opportunities/">{form_logo("ig")}<span>Find the right one</span></a>
<a class="lnk" href="{BASE}/areas/#map">Area map</a>
</div>
{blocks}
{cta()}
{share_bar("Every answer, in one place", "/all/")}
</main>
{footer()}"""


# Areas plotted on a schematic Bali. Not a survey map — the coastline is
# stylised — but the relative positions, regencies and constraints are real.
MAP_AREAS = [
    dict(id="tabanan", n="Tabanan &amp; Tanah Lot", x=288, y=284, r="Tabanan",
         price="30–50% below Canggu", pbg="4–5 months",
         watch="LP2B and coastal setback. Hardest place to licence a rental",
         slug="tabanan-west-coast-property", url="/areas/tabanan-west-coast-property/"),
    dict(id="pererenan", n="Pererenan &amp; Cemagi", x=299, y=296, r="Badung",
         price="USD 55–75k / are", pbg="5–6 months",
         watch="More green zone than Canggu, check LP2B and KDB before the view",
         slug="pererenan-cemagi-property", url="/areas/pererenan-cemagi-property/"),
    dict(id="canggu", n="Canggu &amp; Berawa", x=310, y=295, r="Badung",
         price="~USD 82.5k / are", pbg="5–6 months",
         watch="Tightest short-term rental enforcement on the island",
         slug="canggu-berawa-property", url="/areas/canggu-berawa-property/"),
    dict(id="seminyak", n="Seminyak &amp; Umalas", x=322, y=314, r="Badung",
         price="Near the ceiling", pbg="5–6 months",
         watch="Mature market, stable cashflow, modest appreciation",
         slug="seminyak-property", url="/areas/seminyak-property/"),
    dict(id="uluwatu", n="Uluwatu &amp; the Bukit", x=287, y=372, r="Badung",
         price="USD 25–60k / are", pbg="5–6 months",
         watch="Cliff and beach setbacks. Bingin was demolished in 2025",
         slug="uluwatu-bukit-property", url="/areas/uluwatu-bukit-property/"),
    dict(id="sanur", n="Sanur", x=361, y=312, r="Denpasar",
         price="Best value, established", pbg="3–5 months",
         watch="Fastest permits in Bali. Lower rates than the west coast",
         slug="sanur-denpasar-property", url="/areas/sanur-denpasar-property/"),
    dict(id="ubud", n="Ubud &amp; Tegallalang", x=361, y=236, r="Gianyar",
         price="Good land value", pbg="4–5 months",
         watch="Temple buffers and very small buildable ratios",
         slug="ubud-gianyar-property", url="/areas/ubud-gianyar-property/"),
    dict(id="penida", n="Nusa Penida", x=479, y=329, r="Klungkung",
         price="Frontier pricing", pbg="5–6 months",
         watch="Water supply is the binding constraint, not the permit",
         slug="nusa-penida-property", url="/areas/nusa-penida-property/"),
    dict(id="lombok", n="Lombok", x=804, y=296, r="West Nusa Tenggara",
         price="Materially cheaper", pbg="Varies by regency",
         watch="Different province. Bali's 2026 closure and nominee Perda do not apply",
         slug="lombok-property-foreigners", url="/areas/lombok-property-foreigners/"),
    dict(id="gili", n="Gili Islands", x=685, y=171, r="West Nusa Tenggara",
         price="Thin, seasonal market", pbg="Varies by regency",
         watch="Tiny land supply, boat-dependent construction, fragile water",
         slug="lombok-property-foreigners", url="/areas/lombok-property-foreigners/"),
]



# ---------------------------------------------------------------- reels
#
# Add or reorder by editing this list. Paste the shortcode from the URL:
# instagram.com/balioffscript/reel/DZggWgDPwoV/  ->  "DZggWgDPwoV"
# Order here is the order on the page. Put the strongest first.
REELS = []  # emptied 4 Oct 2026: the reels live on the hacked account
_OLD_REELS = [
    "DcDDNqXxTdx", "DbPebwERD-W", "DbAUMTsxs5D", "Db90Tkgvx4l",
    "Db65NkhPtHo", "Db2Yy1ox5sO", "DaRfEbhvymR", "DZggWgDPwoV",
    "DZM-yYrvpOq", "DZLuTzVvHEa", "DYqa-PGPUZd", "DY6ApqbPkl2",
]


def reel_strip():
    """Continuous marquee of reels. Custom cards rather than Instagram's embed,
    because their embed renders a header, like count, comment and share row
    that cannot be styled from outside the iframe. Thumbnails are served from
    this site so nothing depends on a CDN link that expires. Clicking opens
    the real reel in a lightbox."""
    if not REELS:
        return ""
    def card(code):
        return (f'<button class="rl-card" type="button" data-reel="{code}" '
                f'aria-label="Play reel">'
                f'<img src="{BASE}/reels/{code}.jpg" width="360" height="640" '
                f'loading="lazy" alt="">'
                f'<span class="rl-play" aria-hidden="true"></span></button>')
    # The track is duplicated so the loop has no visible seam.
    once = "".join(card(c) for c in REELS)
    return f"""<section class="rl" id="reels">
<div class="rl-vp">
<div class="rl-track" style="animation-duration:{max(28, len(REELS) * 5)}s">{once}{once}</div>
</div>
<div class="rl-lb" id="rl-lb" hidden>
<button class="rl-close" id="rl-close" aria-label="Close">&times;</button>
<div class="rl-frame" id="rl-frame"></div>
</div>
</section>"""


def map_widget(focus=None, compact=False):
    """Hover or tap an area to see what actually governs it there."""
    pins = "".join(
        f'<g class="mp-pin" data-id="{a["id"]}" tabindex="0" role="button" '
        f'aria-label="{a["n"]}">'
        f'<circle class="mp-hit" cx="{a["x"]}" cy="{a["y"]}" r="26"/>'
        f'<circle class="mp-dot" cx="{a["x"]}" cy="{a["y"]}" r="7"/>'
        f'<circle class="mp-ring" cx="{a["x"]}" cy="{a["y"]}" r="13"/>'
        f'<text class="mp-lab" x="{a["x"]}" y="{a["y"] - 20}">{a["n"]}</text>'
        f"</g>"
        for a in MAP_AREAS
    )
    data = json.dumps({a["id"]: {k: a[k] for k in ("n", "r", "price", "pbg", "watch", "url")}
                       for a in MAP_AREAS})
    return f"""<section class="mp{' mp-compact' if compact else ''}" id="map" data-focus="{focus or ''}">
<div class="mp-top">
<h2 class="mp-h">{"Where this sits" if compact else "Where things actually differ"}</h2>
<p class="mp-sub">{"Every regency runs its own spatial rules and its own permit queue. Hover any area for what governs it there." if compact else "Every regency runs its own spatial rules and its own permit queue. Hover an area (or tap it on a phone) to see the rules there."}</p>
</div>
<div class="mp-stage">
<svg viewBox="0 0 1000 470" class="mp-svg" role="img" aria-label="Schematic map of Bali showing investment areas">
<path class="mp-land" d="M932.2 138.3 L946.8 144.3 L962.6 156.0 L974.6 171.1 L978.0 187.5 L974.6 194.7 L960.9 215.1 L956.5 219.3 L953.9 224.9 L952.1 256.8 L947.0 264.1 L929.9 281.4 L926.3 289.8 L918.2 303.1 L899.7 336.2 L884.8 350.4 L876.9 360.5 L880.2 373.3 L879.3 379.4 L880.5 383.8 L885.1 384.4 L888.9 377.2 L893.7 374.6 L896.4 378.5 L901.7 379.9 L906.6 384.2 L913.7 386.0 L903.9 399.6 L886.7 402.3 L880.5 400.2 L866.6 409.9 L854.5 410.0 L848.7 406.0 L857.1 395.8 L860.2 386.6 L865.0 376.0 L858.2 373.6 L844.7 374.7 L834.1 382.7 L834.1 394.1 L835.9 408.3 L836.3 424.3 L830.6 422.2 L830.3 411.4 L826.6 406.5 L822.6 406.2 L818.7 411.8 L814.8 412.5 L808.9 402.8 L805.0 401.0 L797.6 402.5 L781.9 408.8 L774.8 409.9 L772.3 408.8 L769.5 404.8 L766.8 403.9 L762.1 404.9 L756.7 409.0 L753.7 409.9 L750.3 407.5 L742.8 396.4 L738.1 392.4 L731.9 391.2 L712.5 390.8 L710.7 396.8 L706.2 399.8 L700.6 399.2 L695.2 394.7 L699.9 392.9 L702.8 390.0 L703.3 386.8 L700.9 383.8 L697.0 382.9 L689.2 385.8 L685.2 386.6 L683.5 389.1 L685.2 402.5 L680.9 404.9 L676.5 404.9 L672.4 403.4 L669.3 401.0 L667.0 397.2 L663.7 387.7 L660.8 383.8 L655.6 380.2 L653.6 380.6 L651.3 382.6 L645.3 383.8 L638.6 382.5 L613.2 368.3 L601.5 366.5 L597.1 355.9 L597.9 346.7 L599.2 337.9 L605.4 327.7 L613.9 330.2 L618.2 327.7 L620.3 331.1 L621.6 336.6 L623.6 340.4 L649.5 339.9 L655.2 337.3 L661.4 332.9 L665.5 335.1 L669.5 335.3 L678.1 337.5 L685.6 331.6 L689.5 331.8 L692.4 338.3 L695.8 342.5 L700.6 335.5 L704.9 333.0 L706.6 328.6 L693.6 323.1 L694.8 305.9 L697.9 291.4 L698.7 265.8 L694.7 242.0 L684.5 233.2 L680.1 209.9 L689.3 197.1 L697.2 193.6 L709.2 194.5 L712.5 193.2 L714.5 190.6 L717.3 183.4 L719.6 180.2 L726.1 175.3 L738.4 168.6 L743.8 164.5 L780.8 126.8 L787.7 122.0 L825.2 107.5 L832.5 107.2 L845.3 114.2 L875.6 122.4 L893.0 125.2 L899.4 128.3 L907.1 133.7 L914.6 136.1 L932.2 138.3 Z M509.8 144.1 L523.7 156.6 L539.8 167.5 L549.4 180.5 L543.9 199.0 L539.6 203.3 L526.2 214.3 L518.5 218.8 L508.3 229.9 L503.9 233.5 L474.2 235.8 L469.8 237.8 L466.8 247.5 L459.7 253.4 L403.6 273.9 L386.3 285.2 L373.1 299.9 L363.9 316.9 L357.7 323.4 L348.5 326.0 L340.4 329.3 L336.6 337.1 L337.5 346.5 L343.8 354.7 L346.9 351.9 L345.0 350.1 L341.2 343.3 L348.8 340.0 L351.1 347.7 L350.0 367.7 L347.3 372.1 L340.8 376.2 L333.2 379.2 L327.3 380.7 L317.5 381.2 L308.0 380.8 L299.2 378.5 L291.5 373.6 L291.2 367.2 L299.8 360.8 L318.3 351.9 L323.0 346.2 L327.7 336.8 L329.5 326.7 L317.0 301.3 L306.9 297.0 L295.0 287.6 L289.5 281.4 L287.2 275.3 L283.9 268.9 L276.2 262.8 L261.4 253.6 L232.4 226.8 L221.5 219.3 L167.2 193.2 L150.3 190.0 L101.6 190.3 L87.2 185.2 L74.6 175.1 L64.1 163.2 L30.5 114.5 L22.0 73.8 L23.9 62.5 L36.0 60.2 L45.7 60.6 L51.1 64.5 L60.2 76.4 L66.7 78.9 L73.3 77.0 L84.3 69.1 L90.6 73.8 L99.5 76.0 L115.8 77.7 L123.4 79.3 L192.6 103.8 L207.3 98.4 L245.4 98.5 L261.4 95.2 L278.3 82.8 L308.6 53.1 L323.9 45.8 L332.4 45.7 L341.7 47.5 L350.3 51.1 L363.9 60.1 L392.7 66.2 L461.2 95.2 L474.9 104.4 L487.3 115.8 L509.8 144.1 Z M481.1 303.0 L490.6 305.5 L497.3 315.4 L500.9 325.2 L508.4 334.0 L511.9 346.3 L497.2 362.5 L485.5 359.0 L462.4 342.9 L455.5 334.4 L449.6 332.7 L447.0 330.7 L448.3 327.3 L463.1 308.4 L467.5 304.7 L474.8 306.2 L481.1 303.0 Z"/>
<g class="mp-regency">
<text x="215" y="175">BALI</text><text x="800" y="215">LOMBOK</text>
</g>
{pins}
</svg>
<aside class="mp-card" id="mp-card" aria-live="polite">
<p class="mp-empty">Pick an area.</p>
</aside>
</div>
<p class="mp-fine">Coastline from Natural Earth (public domain). Land prices are leasehold per are (100&nbsp;m&sup2;) and move street by street. Permit figures are PBG from empty land.</p>
<script>window.MAP_DATA={data}</script>
</section>"""


def calc_widget():
    """The interactive model. Shared by the home page and the tool page, so the
    markup and the field IDs calc.js depends on stay in one place."""
    return f"""<div class="calc-wrap">
<form id="calc" class="calc-form" onsubmit="return false">

<fieldset class="fs">
<legend>What you are buying</legend>
{choice("tenure", "What you are buying", [("lease", "Leasehold"), ("hgb", "HGB / Hak Pakai"), ("freehold", "Freehold-equivalent")],
        "Leasehold is a contract for a fixed number of years, at the end it returns nothing unless the agreement contains an enforceable extension. HGB and Hak Pakai are registered rights, time-limited but renewable, commonly 30 years plus a 20-year extension and a 30-year renewal, each step subject to approval. Freehold-equivalent means the value does not run down. Hak Milik is not available to foreigners, so this mainly models an Indonesian-held title or a comparison case.")}
{choice("asset", "Property type", [("villa", "Villa"), ("apartment", "Apartment"), ("guesthouse", "Guesthouse")],
        "This only sets sensible starting numbers for rate, occupancy and running costs. Change any field and your value is kept.")}
{choice("revmode", "How it earns", [("nightly", "Nightly rental"), ("monthly", "Long-term rental")],
        "Nightly means short-term accommodation, which is a licensed business activity and attracts OTA commission and PB1. Long-term means a genuine residential tenancy. Different legal activity, far lower costs, and it does not need an accommodation licence.")}
{field("years", "Years remaining on the right", "25",
       "The number of years you actually get. This drives the amortisation. It is the single most important input on the page and the one most often glossed over in a sales pitch.", "1", "term-only")}
{field("residual", "Value left at the end (%)", "0",
       "What the asset is still worth to you when the term expires, as a percentage of what you put in. A plain lease is 0. It reverts to the landowner. HGB defaults to 60% on the assumption renewal succeeds but costs money and carries risk. Set it to 0 to see the worst case.", "5", "term-only")}
</fieldset>

<fieldset class="fs">
<legend>Capital in</legend>
{field("price", "Purchase price or lease premium (USD)", "300000",
       "The headline number, what you hand over for the property or the lease.", "1000")}
{field("build", "Build or renovation (USD)", "0",
       "Construction or refurbishment. Leave at zero if you are buying something finished.", "1000")}
{field("ffe", "Furniture, pool, setup (USD)", "35000",
       "Furniture, fittings and equipment. Routinely underestimated, a villa fit-out to rentable standard is rarely trivial.", "1000")}
{field("tx", "Transaction costs (%)", "7",
       "BPHTB (buyer's transfer tax, around 5% on a titled transfer), notary and PPAT fees, legal due diligence and agent commission. Budget an extra margin for contingencies.", "0.5")}
</fieldset>

<fieldset class="fs">
<legend>Revenue</legend>
{field("adr", "Average nightly rate (USD)", "180",
       "Your average achieved rate across the whole year, not your high-season headline rate.", "5", "nightly-only")}
{field("occ", "Occupancy (%)", "65",
       "Nights sold as a percentage of nights available, across a full year. Bali low season is real; sustained figures above 75% are unusual.", "1", "nightly-only")}
{field("rent", "Monthly rent (USD)", "2200",
       "What a long-term tenant pays each month.", "50", "monthly-only")}
{field("vacancy", "Vacancy (%)", "8",
       "Share of the year with no tenant, including gaps between tenancies.", "1", "monthly-only")}
{field("growth", "Annual revenue growth (%)", "3",
       "How much you expect rate or rent to rise each year. Applied to the projection charts, not to the first-year figures.", "0.5")}
</fieldset>

<fieldset class="fs">
<legend>Costs</legend>
{field("ota", "OTA commission (%)", "16",
       "What Airbnb, Booking.com and the other platforms take off the top. Typically 15–20% once you account for the mix.", "1", "nightly-only")}
{field("pb1", "PB1 regional tax (%)", "10",
       "The regional tax on accommodation revenue, collected from the guest and remitted by the operator. It is not optional and it is not income to you.", "1")}
{field("mgmt", "Management fee (%)", "20",
       "What a management company charges, usually on net room revenue after platform commission. Verify the base. A fee on gross is a materially different number.", "1")}
{field("opex", "Staff, utilities, upkeep (USD / month)", "1200",
       "Villa staff, power, water, pool and garden, internet, supplies, repairs. Staffing is the big line and it does not scale down in low season.", "50")}
{field("capex", "Refurbishment reserve (%)", "5",
       "Money set aside for the refit a rental property needs every few years. Almost never shown in a yield projection, which is why projections look better than reality.", "1")}
{field("tax_rate", "Income tax (%)", "22",
       "Tax on profit. 22% is the standard Indonesian corporate rate for a PT PMA. Personal rates and small-business regimes differ, use your actual figure.", "1")}
</fieldset>
</form>

<aside class="calc-out">
<h2 class="calc-h">Result</h2>
{out("o_invested", "Total capital in")}
<div class="calc-sep">First trading year</div>
{out("o_gross", "Gross revenue")}
{out("o_netrev", "After platform + PB1")}
{out("o_noi", "Net operating income")}
{out("o_tax", "Income tax")}
{out("o_net", "Net profit")}
<div class="calc-sep">Return</div>
{out("o_grossyield", "Gross yield", "what gets advertised")}
{out("o_netyield", "Net yield", "what you keep")}
{out("o_amort", "Amortisation", "value lost per year")}
{out("o_real", "Real return", "after amortisation")}
{out("o_payback", "Capital returned in")}
{out("o_break", "Break-even")}
{out("o_endpos", "Position at end of term")}
<div class="calc-warn" id="o_warn"></div>
</aside>
</div>

<section class="charts">
<figure class="chart">
<figcaption><h2>Do you get your money back?</h2>
<p>Cumulative position across the term. You start at minus your capital, and the line is where you stand each year. Anything below zero at the end is a loss, whatever the yield said.</p></figcaption>
<div id="chart_cum"></div>
</figure>

<figure class="chart">
<figcaption><h2>Where a year of revenue goes</h2>
<p>The advertised yield is the whole bar. What reaches you is the last segment.</p></figcaption>
<div id="chart_split"></div>
</figure>

<figure class="chart" id="chart_value_wrap">
<figcaption><h2>What the right itself is worth</h2>
<p>A time-limited right depreciates towards its residual as the clock runs down. This is the cost nobody puts in the projection, and on a lease it ends at zero.</p></figcaption>
<div id="chart_value"></div>
</figure>
</section>"""


def calculator():
    return f"""{head("Bali Villa ROI Calculator: Net Yield After Every Cost", CALC_DESC, "/calculator/")}
{nav()}
<main class="wrap calc-page">
<p class="eyebrow">Tool</p>
<h1>What does this property actually return?</h1>
<p class="standfirst">{CALC_INTRO}</p>
{calc_widget()}

<div class="prose calc-notes">
<h2>How this differs from the yield you were quoted</h2>
<p>Most Bali villa yields are quoted gross: annual revenue divided by purchase price. That figure ignores OTA commission, the 10% PB1 regional accommodation tax, management fees, staffing, refurbishment and income tax. Once those are applied, an advertised 12% commonly lands between 4% and 6%.</p>
<p>On a leasehold there is a further deduction that is almost never shown. A 25-year lease is a wasting asset: you are buying 25 years of use, after which the land and everything built on it revert to the owner unless the lease contains an enforceable, priced extension clause. Amortising the premium over the remaining term is the only way to compare a leasehold against a freehold purchase honestly.</p>
<p>The defaults above are deliberately middle-of-road, not optimistic. Change them to your actual numbers. If a seller's projection cannot survive being typed into this page, that is the answer.</p>
<h2>What this does not model</h2>
<p>Capital appreciation, currency movement, financing costs, and the risk that the property cannot legally be operated as short-term accommodation at all. That last one is not a rounding error, <a href="{BASE}/company/pt-pma-kbli-closure-bali/">Bali closed the villa and homestay business classifications to new foreign-owned companies in July 2026</a>, and zoning determines whether nightly rental is permitted on the plot before any of these numbers matter.</p>
</div>
{share_bar("Bali property ROI calculator", "/calculator/")}
{cta("Want me to read the seller's projection?",
     "If you have a yield sheet from an agent or developer, send it to me with the location and the title type. I'll tell you which assumptions break first, the occupancy, the lease term, the licence, or the zoning. ",
     "Message me on WhatsApp")}
</main>
{footer(f'<script src="{BASE}/calc.js" defer></script><script src="{BASE}/reels.js" defer></script>')}"""


def search_page():
    return f"""{head("Search", "Search every answer on Bali Off Script: ownership, visas, companies, tax, zoning, permits, rental returns and where to buy across Bali.", "/search/")}
{nav()}
<main class="wrap section">
<p class="eyebrow">Search</p>
<h1>Find an answer</h1>
<form class="page-search" onsubmit="return false">
<input type="search" id="q" placeholder="Try: leasehold extension, PT PMA capital, Uluwatu" aria-label="Search" autofocus>
</form>
<p class="hits" id="hits"></p>
<ul class="cards" id="results"></ul>
</main>
{footer()}"""


def _bio_cover(img, short, label="Free PDF"):
    return (f'<span class="cov" style="background-image:url({BASE}/kai/covers/{img}.jpg)"><span class="k">{label}</span>'
            f'<span class="t">{short}</span><span class="by">Kai</span></span>')


def _bio_feat(img, short, title, text, b, path, delay, label="Free PDF"):
    return (f'<a class="feat rise" style="animation-delay:{delay}s" data-b="{b}" href="{BASE}{path}">'
            f'{_bio_cover(img, short, label)}<div><strong>{title}</strong><p>{text}</p>'
            f'<em>Get the free PDF &rarr;</em></div></a>')


def _bio_shelf(shelf):
    """(guide key, cover, title on the cover, GA4 button name) for each small book."""
    import guides as G
    return "\n".join(
        f'<a class="bk rise" style="animation-delay:{.3 + n * .03:.2f}s" data-b="{b}" href="{BASE}{G.GUIDES[k]["path"]}">'
        f'{_bio_cover(img, short)}</a>' for n, (k, img, short, b) in enumerate(shelf))


def _bio_page(path, title, desc, where, brand, feats, books, about):
    """The link-in-bio page itself: /opportunities/ (K1, K2) and /lombok/ (K4) are the same page with another
    place. One button on top that opens WhatsApp straight to Kai, the free guides as books, About, and the same
    button following the screen. The WhatsApp message says where the person came from: Instagram, or the website
    when the visit came from one of our pages."""
    from urllib.parse import quote

    # Headline, small line, and the end of the WhatsApp message (sendable as it is).
    go_b, go_s = "Message me on WhatsApp", "Buying, building, selling or stuck with a deal? I reply myself."
    ask = f"I have a question about property in {where}."
    msg_ig = f"Hi Kai, I found {brand} on Instagram. {ask}"
    msg_web = f"Hi Kai, I was reading balioffscript.com. {ask}"
    wa = f"https://wa.me/{LEAD_WHATSAPP}?text="
    wa_icon = ('<svg viewBox="0 0 24 24" fill="none" stroke="#ffd60a" stroke-width="2" stroke-linecap="round" '
               'stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-12.6 7.3L3 20.5l1.8-5.2A8.4 8.4 0 1 1 21 11.5z"/></svg>')
    page = path.strip("/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">{robots_meta(path)}
<link rel="canonical" href="{SITE_URL}{path}">
<meta name="theme-color" content="#0f1113">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/kai-hero.jpg">
<link rel="icon" href="{BASE}/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="{BASE}/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{BASE}/kai/bio.css">
{analytics()}</head>
<body class="has-fix">
<main class="wrap">

<section class="me rise">
  <div class="ph"><img src="{BASE}/kai/kai-round.jpg" alt="Kai" width="90" height="90"></div>
  <h1 class="nm">Kai <span>&middot; Property advisor in {where}</span></h1>
  <p class="ln">I help you buy and build without losing money.</p>
</section>

<a class="go rise" id="wa" style="animation-delay:.08s" data-b="whatsapp" target="_blank" rel="noopener"
   href="{wa}{quote(msg_ig)}" data-web="{wa}{quote(msg_web)}">
  <div><b>{go_b}</b><span>{go_s}</span></div>
  <i>{wa_icon}</i>
</a>

<h2 class="rise" style="animation-delay:.14s">Free guides</h2>
{feats}
<div class="shelf">
{books}
</div>

<h2 class="rise" style="animation-delay:.5s">About Kai</h2>
<div class="abt rise" style="animation-delay:.55s">
{about}
  <a data-b="about" href="{BASE}/about/">More about me &rarr;</a>
</div>
<p class="ft">{brand}</p>
</main>
<a class="fix" id="fix" data-b="whatsapp_sticky" target="_blank" rel="noopener"
   href="{wa}{quote(msg_ig)}" data-web="{wa}{quote(msg_web)}"><b>{go_b}</b><i>{wa_icon}</i></a>
<script>
(function(){{
  var w=document.getElementById("wa"),f=document.getElementById("fix"),r=document.referrer;
  if(r&&r.indexOf(location.host)>-1&&r.indexOf("/{page}")<0)
    document.querySelectorAll("a[data-web]").forEach(function(a){{a.href=a.getAttribute("data-web");}});
  if(window.IntersectionObserver)new IntersectionObserver(function(e){{f.classList.toggle("on",!e[0].isIntersecting);}}).observe(w);
  var q=location.search;if(q)document.querySelectorAll(".feat,.bk").forEach(function(a){{a.href+=q;}});
  document.addEventListener("click",function(e){{var a=e.target.closest("a[data-b]");
    if(a&&window.gtag)gtag("event","bio_click",{{button:a.getAttribute("data-b"),page:"{page}"}});}});
}})();
</script>
</body>
</html>"""


def opportunities_page():
    """The link in bio of K1 @bali.offscript and K2 @balioffscript (Kai, 9 Dec 2026: the dark and yellow look of
    K3's /kai/, one button on top that opens WhatsApp straight to Kai, the free guides as books). The look is
    assets/kai/bio.css, shared with /kai/. Every guide opens its own page, whose form collects name, email and
    WhatsApp. The article buttons across the site ("Find the right one") also land here, so the WhatsApp message
    says where the person came from: Instagram, or the website when the visit came from one of our pages.
    The old 3-question form and the "Get expert advice" box left the page; lead.js still serves the guide forms.

    Kai, 9 Dec 2026, after the conversion audit ("change these things"): the line under the name is the bio's own
    sentence (the K1 and K2 bio reads "I help you buy and build without losing money"), Where to Buy comes before
    the Buyer's Kit (the most opened guide), the button follows the screen while the guides scroll (.fix in
    bio.css), and the row that sent people to the articles is gone.
    Kai, same day, on the first screenshots: ONE button for everything he does ("this button should bring us
    advisory work also"), so it no longer says "Where would I buy" ("crap") and never asks for a budget ("people
    don't do that"). No proof line with a number ("wtf is 150 people asked me") and no "Tap a book. Leave your
    email" line. The About part is his own words made short: he does a lot of things, is experienced and well
    connected, and has made a lot of good deals for people. The photo is assets/kai/kai-round.jpg: the hero photo
    zoomed out and moved down so his head clears the ring, with a thinner dark line inside the ring."""
    import guides as G

    # The same button names as /kai/, so the two pages compare.
    # Kai, 9 Dec 2026: buyers first, every part one small step on; visas are one guide among the others, last.
    books = _bio_shelf([("own", "own", "Owning Property as a Foreigner", "guide_ownership"),
                        ("rent", "rental", "The Rental Income Guide", "guide_rental"),
                        ("build", "build", "The Villa Build Guide", "guide_build"),
                        ("compare", "compare", "Bali vs Dubai vs Thailand vs Vietnam", "guide_compare"),
                        ("move", "moving", "Moving to Bali", "guide_moving"),
                        ("visa", "visa", "The Bali Visa Guide", "guide_visa")])
    kit = _bio_feat("kit", "The Bali Buyer's Kit", "The Bali Buyer's Kit",
                    "The checklist, 20 questions, 12 lease clauses and 15 red flags. Everything I check before anyone signs.",
                    "guide_kit", K.LANDING["en"], .24)
    areas = _bio_feat("areas", "Where to Buy in Bali", "Where to Buy in Bali",
                      "Land prices, who rents there and the catch in every area worth buying in.",
                      "guide_areas", G.GUIDES["areas"]["path"], .2)
    about = ("  <p>I&rsquo;m Kai. Swedish, living in Bali.</p>\n"
             "  <p>I help foreigners buy, build and sell property here, and I go through deals before they sign. "
             "I know the developers, the notaries and the builders on this island.</p>\n"
             "  <p>I&rsquo;ve done this long enough to know which deals hold up and which don&rsquo;t, and I&rsquo;ve "
             "helped a lot of people into good ones. Whatever you&rsquo;re planning, ask me first.</p>")
    return _bio_page(
        path="/opportunities/", title="Kai | Bali property advisor",
        desc=("Message Kai on WhatsApp, or get his free Bali guides: the Buyer's Kit, visas, ownership, "
              "rental income, areas and building."),
        where="Bali", brand="Bali Off Script", feats=f"{areas}\n{kit}", books=books, about=about)


def lombok_page():
    """The link in bio of K4 @lombokoffscript (Kai, 15 Dec 2026: "same like opportunities that we have for K1 and
    K2", another URL at the end, made the same way, the guides in the same style, the UK WhatsApp number).
    It is /opportunities/ through _bio_page() with Lombok as the place. The Lombok Buyer's Kit leads (lombok.py,
    live since 15 Dec 2026); the other books are still the Bali guides whose rules are national (ownership,
    building, visas). The Bali-only ones (areas, rental income, moving, the country comparison) are left out.
    Kai, same day, on the first version ("Why does it say Bali Buyer's Kit? Why don't you change it to Lombok?"):
    no guide on this page says Bali. A guide is only called a Lombok guide once its Lombok edition exists: the pages
    and PDFs behind the other three are the Bali ones, shown without the island in their name.
    The About leaves out
    "I know the developers, the notaries and the builders on this island": Kai said that about Bali.
    Unlisted like /partnership/ (noindex, not in the sitemap): it is a second copy of the link page."""
    import lombok as LK
    books = _bio_shelf([("own", "own", "Owning Property as a Foreigner", "guide_ownership"),
                        ("build", "build", "The Villa Build Guide", "guide_build"),
                        ("visa", "visa", "The Visa Guide", "guide_visa")])
    name, cov, kit_path = (("The Lombok Buyer's Kit", "lombok-kit", LK.KIT["path"]) if LK.KIT_LINKED
                           else ("The Buyer's Kit", "kit", K.LANDING["en"]))
    kit = _bio_feat(cov, name, name,
                    "The checklist, 20 questions, 12 lease clauses and 15 red flags. Everything I check before anyone signs.",
                    "guide_kit", kit_path, .2)
    about = ("  <p>I&rsquo;m Kai. Swedish, living in Indonesia.</p>\n"
             "  <p>I help foreigners buy, build and sell property in Bali and Lombok, and I go through deals "
             "before they sign.</p>\n"
             "  <p>I&rsquo;ve done this long enough to know which deals hold up and which don&rsquo;t, and I&rsquo;ve "
             "helped a lot of people into good ones. Whatever you&rsquo;re planning in Lombok, ask me first.</p>")
    return _bio_page(
        path="/lombok/", title="Kai | Lombok property advisor",
        desc=("Message Kai on WhatsApp about property in Lombok, or get his free guides: the Buyer's Kit, "
              "ownership, building and visas."),
        where="Lombok", brand="Lombok Off Script", feats=kit, books=books, about=about)

DEAL_CHECK_ITEMS = [
    ("The land and the owner", "Who really owns it, checked at the land office, and whether anything is registered against it."),
    ("Everyone who has to sign", "Spouse, heirs, co-owners. A sale one of them never agreed to can be undone."),
    ("The lease", "How many years you really get, and whether the extension is written down with a price."),
    ("Zoning and use", "Whether you can live there, rent it out, or build what you are being sold."),
    ("Permits", "Building permit and certificate of use for what is actually standing, not just the plans."),
    ("The road in", "A legal right of way, wide enough for a car and a builder's truck."),
    ("The contract and payments", "Both language versions, the handover date, late penalties and who holds your money."),
    ("The numbers", "What is really left each year after every cost, against the price and the years you get."),
]
DEAL_CHECK_FAQ = [
    ("How much does a deal check cost?",
     "It depends on the deal. A villa lease is a different job from land with a company behind it. Message me what "
     "you are looking at and I tell you the price on WhatsApp before I start, so there are no surprises."),
    ("Do I still need a notary or a lawyer?",
     "Yes. I am not a lawyer and I do not replace your notary. I am the second pair of eyes before you get there, so "
     "you walk in knowing what to ask for."),
    ("What if the deal is fine?",
     "Then you sign knowing it is fine, and often with a better clause or price, because you know what to ask for."),
    ("What do I need to send?",
     "Whatever you have: the listing, the certificate or a photo of it, the draft lease or contract, any permits you "
     "were shown, and the price. If you have nothing yet, the listing link is enough to start."),
]


def deal_check_page():
    """Kai, 18 Oct 2026: the advisory. People about to buy send him the deal on WhatsApp; he quotes the price there.
    The Buyer's Kit, the guides, the checklist, /check/ and the Instagram 'DM me CHECK' reels all point here."""
    from urllib.parse import quote
    title = "Bali Deal Check: Before You Sign"
    desc = ("Send Kai the Bali villa, land or off-plan deal you are about to sign. He checks the land, owner, lease, "
            "zoning, permits, contract and numbers.")
    wa = f"https://wa.me/{LEAD_WHATSAPP}?text=" + quote("Hi Kai, I'd like you to check a Bali deal before I sign. Here's what I'm looking at: ")
    items = "".join(f"<li><strong>{h}.</strong> {t}</li>" for h, t in DEAL_CHECK_ITEMS)
    faq = "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in DEAL_CHECK_FAQ)
    schema = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": "Bali Deal Check", "serviceType": "Property due diligence review",
         "provider": {"@type": "Person", "name": AUTHOR, "jobTitle": AUTHOR_ROLE, "url": SITE_URL + "/about/"},
         "areaServed": {"@type": "Place", "name": "Bali, Indonesia"}, "url": SITE_URL + "/deal-check/", "description": desc},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                            for q, a in DEAL_CHECK_FAQ]}]}, ensure_ascii=False).replace("</", "<\\/")
    page_head = head(title, desc, "/deal-check/").replace("</head>", f'<script type="application/ld+json">{schema}</script>\n</head>', 1)
    end_cta = cta("Looking at something right now?",
                  "Send me the listing and the documents you have. I'll tell you on WhatsApp what I'd check and what it "
                  "costs, before I start.", "Send me your deal").replace(f'href="{BASE}/opportunities/"', f'href="{wa}"')
    return f"""{page_head}
{nav()}
<main class="wrap article">
<p class="eyebrow">Before you sign</p>
<h1>Send me the deal before you sign</h1>
<p class="standfirst">I go through it like it is my own money, and tell you straight: worth it, walk away, or what to fix first.</p>
<p><a class="btn btn-wa" href="{wa}">{wa_logo()}<span>Send me your deal on WhatsApp</span></a></p>

<div class="prose">
<h2>What I check</h2>
</div>
<section class="chk"><ul class="chk-list">{items}</ul></section>

<div class="prose">
<h2>How it works</h2>
<ol>
<li><strong>Message me on WhatsApp</strong> with the listing and whatever documents you have.</li>
<li><strong>I tell you what it takes and what it costs</strong> before I start. Nothing is charged until you say yes.</li>
<li><strong>You get a straight answer</strong>: what is solid, what breaks, and exactly what to ask the seller, developer or notary.</li>
</ol>
<p>Most bad Bali deals do not fail on price. They fail because one link in the chain was never checked: the owner, the lease, the zoning or the permits. None of that shows in a photo of a villa.</p>
<h2>Questions</h2>
{faq}
</div>

{end_cta}
</main>
{footer()}"""


# Kai, 1 Nov 2026: the partnership page for developers and builders. Real numbers only. Profiles and followers
# come from the Graph API (pulled 1 Nov); the 30-day views are what Kai's Instagram app shows on 1 Nov.
PP_PROFILES = [
    {"img": "k1.jpg", "user": "bali.offscript", "name": "Kai | Bali Property", "posts": "97", "followers": "16.9K",
     "following": "444", "views": "2.7M",
     "bio": ["🇸🇪 Swedish in Bali", "🏝️ Your trusted eyes on the ground in Bali", "📩 DM me before you sign",
             "👇🏼 Opportunities + free guides"]},
    {"img": "k2.jpg", "user": "balioffscript", "name": "Kai | Bali Property", "posts": "144", "followers": "7,831",
     "following": "119", "views": "2.2M",
     "bio": ["🏝️ Your trusted eyes on the ground.", "📩 DM me before you sign", "👇🏼 Opportunities + free guides"]},
    {"img": "k3.jpg", "user": "kaitalksproperty", "name": "Kaitalksproperty", "posts": "372", "followers": "975",
     "following": "122", "views": "2.1M",
     "bio": ["🏝️ Your trusted eyes on the ground.", "Main: @bali.offscript",
             "🏡 Helping foreign investors find the best deals", "👇🏼 Opportunities + free guides"]},
]

PP_PROBLEMS = [
    ("Agents list you next to 50 other projects.", "They push whatever sells easiest that week. Yours waits.",
     "We push one project: yours."),
    ("You paid for ads and got clicks, not buyers.", "Cheap leads, wrong budgets, people who never reply.",
     "Ads made from your renders and site footage, aimed at real foreign buyers."),
    ("Leads message at 2 a.m. from Europe.", "Nobody answers until morning. By then they've asked three other developers.",
     "Every lead gets a fast answer, in their time zone."),
    ("Your team chases people who were never going to buy.", "Days lost on calls with no budget behind them.",
     "We check budget, timing and cash before anyone gets on a call."),
    ("Buyers don't trust Bali.", "Leasehold, permits, PT PMA. If nobody explains it clearly, they walk.",
     "Our audience learns how to buy safely from us. They arrive ready."),
    ("Construction moves faster than sales.", "Off-plan runs on pre-sales. Slow sales means slow cash.",
     "A steady flow of qualified buyers, and the numbers every week."),
]

PP_STEPS = [
    ("15-minute call", "We look at your project, your prices and your papers."),
    ("Setup", "You send your material and connect your ad account. We check the papers."),
    ("Ads live", "We build the ads and the whole funnel around your project."),
    ("Buyers", "We answer, qualify, meet and close, online or on site. Numbers every week."),
]

PP_FAQ = [
    ("Whose ad account is it?", "Yours. You pay Meta directly and we run the ads inside it as your partner. "
                                "We never hold your money."),
    ("What do you need from us?", "Renders, videos, floor plans, prices, the payment plan, and the land and "
                                  "building papers."),
    ("Why do you check our papers?", "Our audience trusts us to bring them clean projects. That trust is why they buy."),
    ("Do you work with builders?", "Yes. We bring you people who have land, or are buying it, and want to build."),
    ("What does it cost?", "A monthly fee, your ad budget and commission when a unit sells. The exact numbers "
                           "depend on your project, so we go through them on the call."),
    ("What are your own buyers?", "People who find us on Instagram, not through your ads. We send the ones who fit "
                                  "your project to you, at no extra fee and the same commission."),
    ("Will you send our buyers to other projects?", "No. Only if a buyer says no to yours and you agree in writing. "
                                                    "Then you earn 1% of that sale."),
]

PP_JOURNEY = [
    ("Ads", "Made from your renders and footage"),
    ("Leads", "Answered fast, in their time zone"),
    ("Qualifying", "Budget, timing and cash checked"),
    ("Meetings", "Online, or on site when they fly in"),
    ("Closing", "Through to reservation and deposit"),
]

PP_CSS = """
body.pp{background:#fbfaf7;color:#121417;font-family:'Public Sans',-apple-system,sans-serif}
.pp *{box-sizing:border-box}.pp a{text-decoration:none}
.pp-w{max-width:1120px;margin:0 auto;padding:0 20px}
.pp-bar{position:sticky;top:0;z-index:20;background:rgba(18,20,23,.92);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid rgba(255,255,255,.08)}
.pp-bar .pp-w{display:flex;align-items:center;justify-content:space-between;height:64px}
.pp-logo{font-family:Fraunces,serif;font-size:1.25rem;color:#fff}.pp-logo span{color:#c9a96e}
.pp-btn{display:inline-flex;align-items:center;gap:.6rem;background:#1f7a4d;color:#fff!important;font-weight:700;border-radius:999px;padding:1rem 1.6rem;font-size:1.05rem;transition:transform .15s,background .15s;box-shadow:0 8px 24px rgba(31,122,77,.28)}
.pp-btn:hover{background:#23905a;transform:translateY(-1px)}.pp-btn svg{width:1.3rem;height:1.3rem}
.pp-btn.sm{padding:.6rem 1.1rem;font-size:.9rem;box-shadow:none}.pp-btn.sm svg{width:1.05rem;height:1.05rem}
.pp-hero{background:radial-gradient(1200px 500px at 85% -10%,#2b3a33 0,transparent 60%),#121417;color:#fff;padding:96px 0 88px}
.pp-eye{font-family:'IBM Plex Mono',monospace;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;color:#c9a96e;margin:0 0 1.2rem}
.pp-hero h1{font-family:Fraunces,serif;font-weight:600;font-size:clamp(2.5rem,5.6vw,4.4rem);line-height:1.04;letter-spacing:-.02em;margin:0 0 1.4rem;max-width:15ch;color:#fff}
.pp-hero h1 em{font-style:normal;color:#c9a96e}
.pp-sub{font-size:clamp(1.1rem,1.6vw,1.3rem);line-height:1.55;color:#c8ccd1;max-width:36rem;margin:0 0 2.2rem}
.pp-note{font-size:.9rem;color:#8b9198;margin:1rem 0 0}
.pp-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.1);border-radius:16px;overflow:hidden;margin-top:3.5rem;max-width:760px}
.pp-stats div{background:#16191d;padding:1.3rem 1.4rem}.pp-stats b{display:block;font-family:Fraunces,serif;font-size:2rem;font-weight:600;color:#fff}
.pp-stats span{font-size:.88rem;color:#9aa0a6}
.pp-sec{padding:96px 0}.pp-sec.alt{background:#f2f0ea}
.pp-h2{font-family:Fraunces,serif;font-weight:600;font-size:clamp(2rem,3.6vw,2.9rem);line-height:1.1;letter-spacing:-.015em;margin:0 0 .8rem;color:#121417}
.pp-lead{font-size:1.15rem;line-height:1.55;color:#4c545e;max-width:40rem;margin:0 0 3rem}
.pp-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.pp-card{background:#fff;border:1px solid #e8e6e1;border-radius:18px;padding:1.6rem 1.5rem 1.4rem;display:flex;flex-direction:column}
.pp-card .n{font-family:'IBM Plex Mono',monospace;font-size:.78rem;color:#b08d4f;margin-bottom:.9rem}
.pp-card h3{font-size:1.14rem;line-height:1.35;margin:0 0 .5rem;color:#121417;font-weight:700}
.pp-card p{margin:0;color:#5b636c;line-height:1.5;font-size:.98rem}
.pp-fix{margin-top:auto!important;padding-top:1.1rem;color:#1f5f3f!important;font-weight:600;display:flex;gap:.55rem}
.pp-fix:before{content:"";flex:0 0 1.15rem;height:1.15rem;margin-top:.12rem;border-radius:50%;background:#1f7a4d url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='white' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 12.5l4 4 8-9'/%3E%3C/svg%3E") center/70% no-repeat}
.pp-card .rule{height:1px;background:#eeece7;margin:1.1rem 0 0}
.igc-row{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px;align-items:stretch}
.igc{display:flex;flex-direction:column;background:#fff;border-radius:22px;box-shadow:0 1px 2px rgba(0,0,0,.05),0 18px 40px rgba(18,20,23,.08);border:1px solid #ebe9e4;overflow:hidden;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#000}
.igc-top{display:flex;align-items:center;justify-content:center;gap:.3rem;padding:.9rem 1rem .5rem;font-weight:700;font-size:1.02rem}
.igc-top svg{width:.8rem;height:.8rem}
.igc-head{display:flex;align-items:center;gap:1.1rem;padding:.6rem 1.1rem .4rem}
.igc-av{width:78px;height:78px;border-radius:50%;object-fit:cover;flex:0 0 78px}
.igc-name{font-weight:600;font-size:.92rem;margin-bottom:.35rem}
.igc-st{display:flex;gap:1.2rem}.igc-st div{display:flex;flex-direction:column;line-height:1.2}.igc-st b{font-size:1rem}.igc-st span{font-size:.82rem}
.igc-bio{padding:.5rem 1.1rem 0;font-size:.86rem;line-height:1.42}
.igc-link{padding:.25rem 1.1rem .9rem;font-size:.86rem;color:#00376b;font-weight:600;display:flex;align-items:center;gap:.3rem}.igc-link svg{width:.85rem;height:.85rem}
.igc-dash{margin:auto 1.1rem 1.1rem;background:#efefef;border-radius:10px;padding:.7rem .85rem}
.igc-dash span{display:block;font-size:.8rem;font-weight:600}.igc-dash em{font-style:normal;font-size:.8rem;color:#737373}
.igc-dash em b{color:#000}
.pp-facts{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.pp-facts p{margin:0;background:#fff;border:1px solid #e8e6e1;border-radius:999px;padding:.6rem 1.1rem;font-size:.95rem;color:#2d3238}
.pp-facts b{color:#121417}
.pp-steps{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;counter-reset:s}
.pp-step{border-top:2px solid #121417;padding-top:1.2rem}
.pp-step .n{font-family:Fraunces,serif;font-size:2.4rem;color:#c9a96e;line-height:1}
.pp-step h3{font-size:1.15rem;margin:.6rem 0 .4rem}.pp-step p{margin:0;color:#5b636c;line-height:1.5}
.pp-pay{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.pp-pay div{background:#121417;color:#fff;border-radius:18px;padding:1.6rem 1.5rem}
.pp-pay b{display:block;font-family:Fraunces,serif;font-size:1.45rem;font-weight:600;margin-bottom:.5rem;color:#fff}
.pp-pay p{margin:0;color:#b9bec4;line-height:1.5}
.pp-trust{margin-top:22px;background:#fff;border:1px solid #e8e6e1;border-left:4px solid #1f7a4d;border-radius:14px;padding:1.2rem 1.4rem;line-height:1.55;color:#2d3238}
.pp-small{margin-top:1rem;color:#5b636c;font-size:.95rem}
.pp-faq{max-width:760px}
.pp-faq details{border-bottom:1px solid #e1ded7;padding:1.15rem 0}
.pp-faq summary{cursor:pointer;list-style:none;font-weight:700;font-size:1.08rem;display:flex;justify-content:space-between;gap:1rem}
.pp-faq summary::-webkit-details-marker{display:none}.pp-faq summary:after{content:"+";font-weight:400;font-size:1.4rem;line-height:1;color:#b08d4f}
.pp-faq details[open] summary:after{content:"–"}.pp-faq details p{margin:.7rem 0 0;color:#4c545e;line-height:1.55}
.pp-end{background:radial-gradient(900px 400px at 15% 120%,#2b3a33 0,transparent 60%),#121417;color:#fff;padding:96px 0}
.pp-end .pp-w{display:flex;align-items:center;gap:2.2rem;flex-wrap:wrap}
.pp-end img{width:120px;height:120px;border-radius:50%;object-fit:cover;border:3px solid #c9a96e}
.pp-end h2{font-family:Fraunces,serif;font-weight:600;font-size:clamp(2rem,3.6vw,2.8rem);margin:0 0 .5rem;color:#fff}
.pp-end p{margin:0 0 1.5rem;color:#c8ccd1;font-size:1.1rem}
.pp-foot{background:#0d0f11;color:#7d838a;font-size:.85rem;padding:26px 0 90px}.pp-foot a{color:#c8ccd1}
.pp-mail{margin:1rem 0 0!important;font-size:.95rem!important;color:#9aa0a6!important}.pp-mail a{color:#c9a96e}
.pp-dock{display:none}
.pp-jr{background:#16191d;color:#fff;padding:56px 0 64px;border-top:1px solid rgba(255,255,255,.06)}
.pp-jr ol{list-style:none;margin:1.6rem 0 0;padding:0;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));position:relative}
.pp-jr ol:before{content:"";position:absolute;left:10%;right:10%;top:25px;height:2px;background:linear-gradient(90deg,#c9a96e,#1f7a4d)}
.pp-jr li{display:flex;flex-direction:column;align-items:center;text-align:center;padding:0 .6rem;position:relative}
.pp-jr .dot{width:52px;height:52px;flex:0 0 52px;border-radius:50%;background:#121417;border:2px solid #c9a96e;color:#c9a96e;font-family:Fraunces,serif;font-weight:600;font-size:1.25rem;display:flex;align-items:center;justify-content:center;margin-bottom:.9rem;position:relative;z-index:1}
.pp-jr li:last-child .dot{background:#1f7a4d;border-color:#1f7a4d;color:#fff;box-shadow:0 0 0 6px rgba(31,122,77,.18)}
.pp-jr b{display:block;font-size:1.1rem;color:#fff}.pp-jr span{display:block;color:#9aa0a6;font-size:.9rem;line-height:1.4;margin-top:.3rem}
.pp-bonus{background:#121417;color:#fff;border-radius:24px;padding:3rem 2.6rem;position:relative;overflow:hidden;border:1px solid #2a2e33}
.pp-bonus:after{content:"";position:absolute;right:-120px;top:-120px;width:360px;height:360px;border-radius:50%;background:radial-gradient(circle,rgba(201,169,110,.22),transparent 70%)}
.pp-bonus h2{font-family:Fraunces,serif;font-weight:600;font-size:clamp(1.9rem,3.4vw,2.7rem);line-height:1.1;margin:0 0 1rem;color:#fff;max-width:20ch}
.pp-bonus>p{color:#c8ccd1;font-size:1.12rem;line-height:1.6;max-width:40rem;margin:0 0 2rem}
.pp-brow{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:rgba(255,255,255,.1);border-radius:16px;overflow:hidden;position:relative;z-index:1}
.pp-brow div{background:#1a1d21;padding:1.2rem 1.3rem}.pp-brow b{display:block;font-family:Fraunces,serif;font-size:1.35rem;font-weight:600;color:#c9a96e}
.pp-brow span{color:#b9bec4;font-size:.92rem}
@media (max-width:900px){.pp-grid,.igc-row,.pp-pay,.pp-brow{grid-template-columns:1fr}.pp-steps{grid-template-columns:1fr 1fr}.igc{max-width:440px}}
@media (max-width:620px){.pp-jr ol{grid-template-columns:1fr;gap:1.1rem}
.pp-jr ol:before{left:25px;right:auto;top:26px;bottom:26px;width:2px;height:auto;background:linear-gradient(180deg,#c9a96e,#1f7a4d)}
.pp-jr li{flex-direction:row;text-align:left;gap:1rem;padding:0}.pp-jr .dot{margin:0}.pp-jr span{margin-top:.1rem}
.pp-bonus{padding:2.2rem 1.4rem}
.pp-hero{padding:64px 0 60px}.pp-sec,.pp-end{padding:64px 0}.pp-steps{grid-template-columns:1fr}
.pp-stats{grid-template-columns:1fr}.pp-stats div{padding:1rem 1.2rem}.pp-bar .pp-btn.sm span{display:none}
.pp-dock{display:block;position:fixed;left:0;right:0;bottom:0;z-index:30;padding:12px 16px calc(12px + env(safe-area-inset-bottom));background:rgba(251,250,247,.94);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-top:1px solid #e8e6e1}
.pp-dock .pp-btn{width:100%;justify-content:center}}
"""


def ig_card(p):
    chev = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"><path d="M6 9l6 6 6-6"/></svg>')
    link = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round">'
            '<path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1"/><path d="M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/></svg>')
    return f"""<div class="igc">
<div class="igc-top">{p['user']}{chev}</div>
<div class="igc-head"><img class="igc-av" src="{BASE}/ig/{p['img']}" alt="@{p['user']}" loading="lazy">
<div><div class="igc-name">{p['name']}</div><div class="igc-st"><div><b>{p['posts']}</b><span>posts</span></div>
<div><b>{p['followers']}</b><span>followers</span></div><div><b>{p['following']}</b><span>following</span></div></div></div></div>
<div class="igc-bio">{'<br>'.join(p['bio'])}</div>
<div class="igc-link">{link}balioffscript.com/opportunities</div>
<div class="igc-dash"><span>Professional dashboard</span><em><b>{p['views']}</b> views in the last 30 days</em></div>
</div>"""


def partnership_page():
    """Kai, 1 Nov 2026: the sales page for developers and builders. We run the whole journey for them: ads, leads,
    qualifying, calls, site visits, closing. Unlisted (noindex, not in the sitemap or the nav): Kai sends the link.
    No price on the page on purpose: the model is shown, the numbers come on the call."""
    from urllib.parse import quote
    title = "Partner with Bali Off Script"
    desc = "For Bali developers and builders: we bring the buyers and close them. Ads, leads, qualifying and closing."
    wa = f"https://wa.me/{LEAD_WHATSAPP}?text=" + quote("Hi Kai, I saw your partnership page. I'd like to talk about our project: ")
    btn = lambda label, cls="": f'<a class="pp-btn {cls}" href="{wa}">{wa_logo()}<span>{label}</span></a>'
    problems = "".join(
        f'<div class="pp-card"><div class="n">{i:02d}</div><h3>{h}</h3><p>{pain}</p><div class="rule"></div>'
        f'<p class="pp-fix">{fix}</p></div>' for i, (h, pain, fix) in enumerate(PP_PROBLEMS, 1))
    steps = "".join(f'<div class="pp-step"><div class="n">{i}</div><h3>{h}</h3><p>{t}</p></div>'
                    for i, (h, t) in enumerate(PP_STEPS, 1))
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in PP_FAQ)
    cards = "".join(ig_card(p) for p in PP_PROFILES)
    journey = "".join(f'<li><div class="dot">{i}</div><div><b>{h}</b><span>{t}</span></div></li>'
                      for i, (h, t) in enumerate(PP_JOURNEY, 1))
    page_head = head(title, desc, "/partnership/", body_class="pp").replace("</head>", f"<style>{PP_CSS}</style>\n</head>", 1)
    return f"""{page_head}
<header class="pp-bar"><div class="pp-w"><a class="pp-logo" href="{BASE}/"><span>Bali</span> Off Script</a>{btn("Talk to Kai", "sm")}</div></header>

<section class="pp-hero"><div class="pp-w">
<p class="pp-eye">For Bali developers and builders</p>
<h1>We bring you buyers. <em>And we close them.</em></h1>
<p class="pp-sub">Ads, leads, follow-up, calls and closing. One team runs the whole journey, so you can get back to building.</p>
{btn("Book a 15-minute call")}
<p class="pp-note">On WhatsApp. We take 3 projects at a time.</p>
<div class="pp-stats"><div><b>7M</b><span>views in the last 30 days</span></div><div><b>25.7K</b><span>followers on 3 accounts</span></div><div><b>100%</b><span>organic, no ads</span></div></div>
</div></section>
<section class="pp-jr"><div class="pp-w"><p class="pp-eye">The whole journey, done for you</p><ol>{journey}</ol></div></section>

<section class="pp-sec"><div class="pp-w">
<h2 class="pp-h2">The problems we fix</h2>
<p class="pp-lead">If you sell off-plan in Bali, you know these.</p>
<div class="pp-grid">{problems}</div>
</div></section>

<section class="pp-sec alt"><div class="pp-w">
<h2 class="pp-h2">Buyers already follow us</h2>
<p class="pp-lead">7 million views in 30 days, all organic. No ads. Now imagine your project with ads behind it.</p>
<div class="igc-row">{cards}</div>
<div class="pp-facts"><p><b>1.2M views</b> on one reel about what buyers forget to check</p><p><b>We already sell</b> for developers in Bali</p></div>
</div></section>

<section class="pp-sec"><div class="pp-w"><div class="pp-bonus">
<p class="pp-eye">Only for partners</p>
<h2>Our own buyers, on top of your ads.</h2>
<p>Every month our Instagram brings us buyers who never saw your ads. We only show them our partners' projects. When a buyer fits yours, we send them to you.</p>
<div class="pp-brow"><div><b>No extra fee</b><span>It comes with the partnership</span></div><div><b>Same commission</b><span>As buyers from your ads</span></div><div><b>7M views a month</b><span>Where these buyers come from</span></div></div>
</div></div></section>

<section class="pp-sec alt"><div class="pp-w">
<h2 class="pp-h2">How it works</h2>
<p class="pp-lead">From the first call to your first reservations.</p>
<div class="pp-steps">{steps}</div>
</div></section>

<section class="pp-sec"><div class="pp-w">
<h2 class="pp-h2">How we get paid</h2>
<p class="pp-lead">Simple, and tied to your sales.</p>
<div class="pp-pay"><div><b>A monthly fee</b><p>For the ads, the funnel and the team. Fixed, no surprises.</p></div>
<div><b>Your ad budget</b><p>Paid by you, straight to Meta. We never hold your money.</p></div>
<div><b>Commission</b><p>Only when a unit sells. The same rate, whether the buyer came from your ads or our own audience.</p></div></div>
<div class="pp-trust"><b>Your buyers stay yours.</b> We never push them to another project. Only if a buyer says no to yours and you agree, and then you earn 1% of that sale.</div>
<p class="pp-small">Exact numbers on the call, because every project is different.</p>
</div></section>

<section class="pp-sec alt"><div class="pp-w">
<h2 class="pp-h2">Questions</h2>
<div class="pp-faq">{faq}</div>
</div></section>

<section class="pp-end"><div class="pp-w">
<img src="{BASE}/{AUTHOR_PHOTO}" alt="Kai">
<div><h2>Want buyers for your project?</h2><p>15 minutes on WhatsApp. You'll know if it fits.</p>{btn("Book a 15-minute call")}<p class="pp-mail">Or email <a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
</div></section>
<footer class="pp-foot"><div class="pp-w">Bali Off Script · <a href="{BASE}/">balioffscript.com</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></div></footer>
<div class="pp-dock">{btn("Book a 15-minute call")}</div>
</body></html>"""


def simple(slug, title, body):
    return f"""{head(title, meta_desc(title, body), f"/{slug}/")}
{nav()}
<main class="wrap article">
<h1>{title}</h1>
<div class="prose">{md(body)}</div>
{kit_box(slug)}
{cta()}
{share_bar(title, f"/{slug}/")}
</main>
{footer()}"""


# ---------------------------------------------------------------- run

LANG_HOME = {"fr": "Français", "de": "Deutsch", "nl": "Nederlands", "sv": "Svenska", "no": "Norsk", "es": "Español"}


def auto_schema(path, html):
    """SEO audit, 18 Oct 2026: every indexable page carries structured data. Pages that don't write their own
    (calculator, check, opportunities, guides index, checklist, legal and contact pages) get a WebPage + breadcrumb."""
    if "application/ld+json" in html or "</head>" not in html or re.search(r'name="robots" content="noindex', html):
        return html
    import html as _h
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', html)
    lang = (re.search(r'<html[^>]*\blang="([a-zA-Z-]+)"', html) or [None, "en"])[1]
    name = _h.unescape(t.group(1)).split(" | ")[0].strip() if t else SITE_NAME
    url = SITE_URL + path
    parts = [p for p in path.strip("/").split("/") if p]
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"}]
    for i, p in enumerate(parts):
        label = name if i == len(parts) - 1 else LANG_HOME.get(p, p.replace("-", " ").capitalize())
        crumbs.append({"@type": "ListItem", "position": i + 2, "name": label, "item": SITE_URL + "/" + "/".join(parts[:i + 1]) + "/"})
    graph = [{"@type": "WebPage", "@id": url, "url": url, "name": name, "inLanguage": lang,
              "description": _h.unescape(d.group(1)) if d else "",
              "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": SITE_URL + "/"}},
             {"@type": "BreadcrumbList", "itemListElement": crumbs}]
    if path == "/calculator/":
        graph.append({"@type": "WebApplication", "name": name, "url": url, "applicationCategory": "FinanceApplication",
                      "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return html.replace("</head>", f'<script type="application/ld+json">{data}</script>\n</head>', 1)


def write(path, html):
    full = os.path.join(OUT, path.strip("/"), "index.html") if path != "/" else os.path.join(OUT, "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(auto_schema(path, html))


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)

    pages = sorted(
        (parse(os.path.join(CONTENT, f)) for f in os.listdir(CONTENT) if f.endswith(".md")),
        key=lambda p: p.get("order", "99"),
    )

    ALL_PAGES.extend(pages)

    for p in pages:
        sib = [s for s in pages if s["category"] == p["category"]][:5]
        write(f'/{p["category"]}/{p["slug"]}/', article(p, sib))

    for k in CATEGORIES:
        cat_pages = [p for p in pages if p["category"] == k]
        write(f"/{k}/", category(k, cat_pages))

    live = {f'/{p["category"]}/{p["slug"]}/' for p in pages}
    for old, new in REDIRECTS.items():
        assert old not in live, f"{old} is both a page and a redirect"
        assert new in live, f"redirect target {new} does not exist"
        write(old, redirect_page(new))

    write("/", home(pages))
    write("/calculator/", calculator())
    write("/about/", about_page())
    write("/check/", check_page())
    write("/deal-check/", deal_check_page())
    write("/partnership/", partnership_page())   # unlisted: noindex, not in the sitemap
    write("/all/", all_page(pages))
    write("/search/", search_page())
    write("/opportunities/", opportunities_page())
    write("/lombok/", lombok_page())             # K4 link page, unlisted: noindex, not in the sitemap
    write("/disclaimer/", simple("disclaimer", "Disclaimer", DISCLAIMER))
    write("/privacy/", simple("privacy", "Privacy policy", PRIVACY))
    write("/checklist/", simple("checklist", "Due diligence checklist", CHECKLIST))
    me = sys.modules[__name__]
    import langs as L
    kit_alts = L.alternates(me, {"en": K.LANDING["en"], **{l: K.LANDING[l] for l in L.live(me)}}) if L.live(me) else ""
    write(K.LANDING["en"], K.landing(me, "en",
          head_fn=lambda t, d, pth: head(t, d, pth).replace("</head>", kit_alts.lstrip("\n") + "\n</head>", 1) if kit_alts else head(t, d, pth),
          nav_html=nav(), footer_html=footer()))
    for lang in K.LANGS:
        if os.path.exists(os.path.join(K.KIT_SRC, f"{lang}.md")):
            write(f"/kit/{K.TOKEN}/{lang}/", K.doc_page(me, lang))
    import guides as G
    for gk, g in G.GUIDES.items():
        write(G.doc_path(gk), G.doc_page(me, gk, pages))
        write(g["path"], G.landing(me, gk, head, nav(), footer(), K.box(me, "en", "landing-" + gk, gk)))
    write("/guides/", G.index_page(me, head, nav(), footer()))
    __import__("lombok").build(me)               # the Lombok guides: unlisted, like /lombok/
    # Kai's Studio from anywhere (14 Oct 2026): studio.balioffscript.com, behind Cloudflare Access (his email only).
    # /studio and /crm are just short ways in.
    studio = "https://studio.balioffscript.com/"
    for short in ("/studio/", "/crm/"):
        write(short, f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Studio</title>
<meta http-equiv="refresh" content="0;url={studio}"><script>location.replace("{studio}")</script></head>
<body style="font-family:sans-serif;padding:24px"><a href="{studio}">Open the Studio</a></body></html>""")

    # Language sections: their own pages, written for each market (langs.py).
    import langs as L
    lang_urls = L.build(me)

    index = [{
        "t": p["question"],
        "s": p["summary"],
        "u": f'{BASE}/{p["category"]}/{p["slug"]}/',
        "c": CATEGORIES[p["category"]][0],
        "b": re.sub(r"[#*`|>\-]", " ", p["body"])[:2000],
    } for p in pages]
    open(os.path.join(OUT, "search-index.json"), "w", encoding="utf-8").write(json.dumps(index))

    urls = ["/", "/about/", "/all/", "/calculator/", "/check/", "/search/", "/opportunities/",
            "/checklist/", "/disclaimer/", "/privacy/", "/deal-check/", K.LANDING["en"], "/guides/"] + \
           [g["path"] for g in __import__("guides").GUIDES.values()] + [f"/{k}/" for k in CATEGORIES] + \
           [f'/{p["category"]}/{p["slug"]}/' for p in pages] + [u for u, _ in lang_urls]

    # lastmod is how Google decides what is worth recrawling. Articles carry
    # their own verified date; everything else moves when the build does.
    today = __import__("datetime").date.today().isoformat()
    # Kai, 29 Nov 2026: a page whose text was edited after its verified date reports the edit date, so Google
    # recrawls the pages we improve.
    import datetime as _dt
    def _edited(p):
        f = os.path.join(CONTENT, p["slug"] + ".md")
        d = _dt.date.fromtimestamp(os.path.getmtime(f)).isoformat() if os.path.exists(f) else ""
        return max(p.get("verified", today), d)
    mod = {f'/{p["category"]}/{p["slug"]}/': _edited(p) for p in pages}
    mod.update({u: d for u, d in lang_urls})

    sm = "".join(
        f"<url><loc>{SITE_URL}{u}</loc><lastmod>{mod.get(u, today)}</lastmod></url>"
        for u in urls if indexable(u))
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    # Answer engines are a real referral source now. A wildcard allow already
    # permits them, but several read named rules, so they are listed by name.
    ai_agents = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot",
                 "anthropic-ai", "Claude-Web", "PerplexityBot", "Google-Extended",
                 "Applebot-Extended", "CCBot", "Bingbot", "Amazonbot"]
    robots = "User-agent: *\nAllow: /\n\n"
    for a in ai_agents:
        robots += f"User-agent: {a}\nAllow: /\n\n"
    robots += f"Sitemap: {SITE_URL}/sitemap.xml\n"
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(robots)

    write_llms(pages, lang_urls)

    # Web app manifest, so the favicon set is used on home screens too.
    open(os.path.join(OUT, "site.webmanifest"), "w", encoding="utf-8").write(json.dumps({
        "name": SITE_NAME, "short_name": "Off Script",
        "icons": [{"src": f"{BASE}/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": f"{BASE}/icon-512.png", "sizes": "512x512", "type": "image/png"}],
        "theme_color": "#16191d", "background_color": "#faf8f4", "display": "standalone",
        "start_url": f"{BASE}/",
    }))
    # Stops GitHub running Jekyll over the output. Without it the build breaks.
    open(os.path.join(OUT, ".nojekyll"), "w").write("")

    # GitHub reads docs/CNAME as "serve this site at this domain". This script
    # wipes docs/ on every run, so the file GitHub writes when you set a custom
    # domain in Settings > Pages would be destroyed by the next build. Writing
    # it from DOMAIN keeps it surviving rebuilds. No DOMAIN, no file — pointing
    # Pages at a domain that doesn't resolve takes the site offline.
    if DOMAIN:
        open(os.path.join(OUT, "CNAME"), "w").write(DOMAIN + "\n")

    for f in os.listdir(ASSETS):
        src, dst = os.path.join(ASSETS, f), os.path.join(OUT, f)
        if os.path.isdir(src):
            shutil.copytree(src, dst, dirs_exist_ok=True)   # reels/, kit/
        else:
            shutil.copy(src, dst)

    print(f"Built {len(pages)} answers + {len(CATEGORIES)} sections into docs/")


def write_llms(pages, lang_urls):
    """llms.txt: a plain map of the site for answer engines (ChatGPT, Claude,
    Perplexity). AI assistants already send more visitors than Google does."""
    lines = [f"# {SITE_NAME}", "",
             f"> {TAGLINE} Written by {AUTHOR}, {AUTHOR_ROLE}, based in Bali. Every answer names the "
             "regulation it relies on and the date it was last checked. General information, not legal "
             "or tax advice.", "",
             "Foreigners cannot hold freehold (Hak Milik) in Indonesia. The lawful routes are leasehold, "
             "Hak Pakai with residency, and HGB through a PT PMA. Advertised Bali villa yields are gross; "
             "the site shows the net figure after platform, management, staff, tax and lease amortisation.", "",
             "## Start here", "",
             f"- [Can foreigners own property in Bali?]({SITE_URL}/ownership/)",
             f"- [The Bali Buyer's Kit, free due diligence checklist]({SITE_URL}{K.LANDING['en']})",
             f"- [Return calculator]({SITE_URL}/calculator/)",
             f"- [About {AUTHOR}]({SITE_URL}/about/)", ""]
    for k, (name, blurb) in CATEGORIES.items():
        lines += [f"## {name}", "", blurb, ""]
        for p in [q for q in pages if q["category"] == k]:
            lines.append(f'- [{p["question"]}]({SITE_URL}/{k}/{p["slug"]}/): {p["summary"]}')
        lines.append("")
    if lang_urls:
        lines += ["## Other languages", ""]
        for code, name, href in live_langs():
            if code != "en":
                lines.append(f"- [{name}]({SITE_URL}{href})")
        lines.append("")
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write("\n".join(lines))


DISCLAIMER = """
Bali Off Script publishes general information about Indonesian property, immigration and tax rules. It is not legal advice, tax advice, or financial advice, and reading it does not create an advisor relationship.

Indonesian regulations change frequently and are applied inconsistently between regencies and between individual government offices. A rule that held last quarter in Badung may be administered differently this quarter in Tabanan. Figures on this site, minimum property values, capital thresholds, tax rates, visa income requirements, are the ones in force when the page was written, and they move.

Before you sign anything, transfer any money, or rely on any structure described here, verify it with a licensed Indonesian notary or PPAT, an Indonesian lawyer, and a registered tax consultant. Engage your own, not the seller's.

Treat every figure here as a starting point for your own checking rather than a current fact. Indonesian thresholds, rates and requirements are revised regularly.
"""

PRIVACY = """
Last updated: 6 October 2026.

This page explains what Bali Off Script collects, why, and what happens to it.

## What we collect

**When you fill in a form** (the buyer's kit or the opportunities form) we receive what you type: your name, phone number and, if you give them, your email, budget, timeline, what you are looking for and your language. We use it only to reply to you and to send what you asked for.

**When you visit the site** we use Google Analytics to count visits and see which pages are read. It uses cookies and does not tell us who you are.

## Where it is kept

Form answers are stored in a private Google Sheet and sent as an email alert to us. Nobody else has access. We do not sell, rent or share your details with anyone, and we do not use them for advertising.

You can ask us at any time to see, correct or delete what we hold about you.

## Our own tools and Google data

We run an internal tool, called Bali Off Script, to manage our own YouTube channel and read our own Google Analytics. It signs in with Google only on our own accounts, to upload our videos and read our statistics. That data stays on our own computer, is never shared or sold, and is not used to train AI models. Our use of information received from Google APIs follows the [Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy), including the Limited Use requirements.

## Contact

For anything about your data, email truston.agency@gmail.com.
"""

CHECKLIST = """
Print this. Take it to viewings. If a seller or agent gets defensive about any line on it, that is the answer.

## Before you pay a deposit

- Original certificate sighted, SHM, SHGB or SHP, not a photocopy, not a photo
- Certificate verified at the local BPN office by your own notary
- Land physically walked with GPS against the cadastral drawing
- Zoning confirmed on GISTARU or at the regency planning office, not from the agent
- Zoning permits your intended use (pink for commercial rental; yellow and green do not)
- No hak tanggungan (mortgage or lien) registered against the title
- No dispute, no overlapping certificate, no sertifikat ganda
- Seller identity confirmed against KTP and family card
- Spouse consent obtained where land is joint marital property
- All heirs identified and consenting where the land came through inheritance
- PBB (annual land tax) receipts current, no arrears

## Before you sign

- Access road confirmed as legal right of way, in writing, with width recorded
- Setbacks checked, beach, river, cliff, and any temple or sacred-site buffer
- PBG (building permit) exists for every structure on the plot
- SLF (fitness certificate) issued
- If leasehold: extension clause is unconditional, priced or formula-based, and binds the owner's heirs and successors
- If leasehold: transfer and sublease rights are explicit
- If buying a company: full corporate, tax and licensing due diligence, and confirmation the LKPM reports are filed
- Your own notary or PPAT engaged, not the one the seller brought

## Before you complete

- Funds moving by bank transfer only, never cash
- BPHTB and seller's PPh calculated and provably paid before the deed
- Deed executed in front of a PPAT, not a private agreement
- Registration at BPN confirmed, and you hold the receipt
- Every promise made verbally by the agent is written into the deed, or it does not exist

> If you are being told to move fast, that is the pressure working. Nothing legitimate in Indonesian land transfer requires you to skip a step.
"""


if __name__ == "__main__":
    main()
