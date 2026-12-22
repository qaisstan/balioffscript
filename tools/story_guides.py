"""The story guides (22 Dec 2026): the free guides rewritten so each one opens on a real case, gives the reader
something to use the same day, says what Kai would do, and ends on ONE next step (budget and timing for his
13 picks). Phone-sized pages, Kai's own photos, no project or developer names.

    python3 tools/story_guides.py areas          # a DRAFT: HTML + PDF in Bali/data/guides-rewrite/drafts/, nothing live
    python3 tools/story_guides.py areas --live   # after Kai's yes: also writes assets/kit/<token>/ and docs/kit/<token>/

Where every fact comes from: Bali/data/guides-rewrite/SOURCES.md (outside this repo, which is public).
The old short guides (tools/short_guides.py) write the same PDF names: once a guide here is live, don't run the old one for it.
"""
import glob
import html
import json
import os
import shutil
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import kit as K  # noqa: E402

BALI = os.path.dirname(os.path.dirname(ROOT))                      # .../Content system/Bali
DRAFTS = os.path.join(BALI, "data", "guides-rewrite", "drafts")
IMG = os.path.join(BALI, "data", "guides-rewrite", "img")
OUTLINE = os.path.join(BALI, "engine", "fonts", "bali_outline.json")
LIVE = [os.path.join(ROOT, "assets", "kit", K.TOKEN), os.path.join(ROOT, "docs", "kit", K.TOKEN)]
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
WHATSAPP = "447441340188"

e = html.escape


def photo(name, shape="w"):
    """One of Kai's own photos (assets/photos) as a plain JPEG: Chrome stores WebP losslessly in a PDF, which makes it huge."""
    os.makedirs(IMG, exist_ok=True)
    out = os.path.join(IMG, f"{name}-{shape}.jpg")
    if not os.path.exists(out):
        found = (glob.glob(os.path.join(ROOT, "assets", "photos", f"{name}-{shape}[0-9]*.webp"))
                 or glob.glob(os.path.join(ROOT, "assets", "photos", f"{name}-[pw][0-9]*.webp")))
        src = max(found, key=os.path.getsize)
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "80", "-Z", "1200", src, "--out", out],
                       check=True, capture_output=True)
    return "file://" + quote(out)


CSS = """
@page{size:450px 800px;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
:root{--paper:#F7F3EA;--ink:#16191D;--mute:#5E6670;--rule:#E1D8C6;--sun:#FFD60A;--dark:#101214;--catch:#A23B1B;--go:#1B6748;
--serif:"Fraunces",Georgia,serif;--sans:"Inter",-apple-system,"Helvetica Neue",Arial,sans-serif}
html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact;-webkit-font-smoothing:antialiased}
body{font-family:var(--sans);color:var(--ink);font-size:15px;line-height:1.5}
.pg{width:450px;height:800px;position:relative;overflow:hidden;break-after:page;background:var(--paper);padding:38px 30px 52px;display:flex;flex-direction:column;gap:13px}
.pg:last-child{break-after:auto}
.pg.dark{background:var(--dark);color:#F4F1EA}
.k{font-size:10.5px;font-weight:700;letter-spacing:.17em;text-transform:uppercase;color:var(--mute)}
.dark .k{color:var(--sun)}
h1,h2,h3{font-family:var(--serif);font-weight:600;letter-spacing:-.012em}
h1{font-size:46px;line-height:1.02}
h2{font-size:29px;line-height:1.1}
h3{font-size:19px;line-height:1.15}
p{font-size:15px;line-height:1.5}
p.big{font-family:var(--serif);font-size:19.5px;line-height:1.36;font-weight:500}
p.sm{font-size:12.5px;line-height:1.45;color:var(--mute)}
.dark p.sm{color:#A9AFB6}
b{font-weight:700}
.y{background:linear-gradient(transparent 60%,var(--sun) 60%);padding:0 2px}
.dark .y{background:none;color:var(--sun);padding:0}
.ft{position:absolute;left:30px;right:30px;bottom:20px;display:flex;justify-content:space-between;font-size:10px;font-weight:600;letter-spacing:.06em;color:#9A9384}
.dark .ft{color:#6E747B}
/* cover */
.cv{padding:0;justify-content:flex-end;color:#fff;background:var(--dark)}
.cv>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cv .sh{position:absolute;inset:0;background:linear-gradient(180deg,rgba(16,18,20,.28) 0%,rgba(16,18,20,.05) 30%,rgba(16,18,20,.55) 58%,rgba(16,18,20,.96) 88%)}
.cv .br{position:absolute;top:34px;left:30px;font-size:10.5px;font-weight:700;letter-spacing:.3em;text-transform:uppercase}
.cv .in{position:relative;padding:0 30px 44px;display:flex;flex-direction:column;gap:14px}
.cv .tag{align-self:flex-start;background:var(--sun);color:var(--ink);font-weight:700;font-size:10.5px;letter-spacing:.14em;text-transform:uppercase;padding:6px 10px;border-radius:5px}
.cv p{font-size:16.5px;line-height:1.42;color:#ECE8DF}
.cv .by{font-size:12px;color:#BDB8AC;border-top:1px solid rgba(255,255,255,.22);padding-top:13px;margin-top:4px}
/* story */
.st-ph{width:calc(100% + 60px);margin:-38px -30px 6px;height:236px;object-fit:cover;display:block;filter:saturate(.8) brightness(.82)}
.dark p{color:#DAD6CC}
.dark p.big{color:#F6F3EC}
.q{border-left:3px solid var(--sun);padding:2px 0 2px 14px;font-family:var(--serif);font-size:18px;line-height:1.35;font-style:italic}
.q small{display:block;font-family:var(--sans);font-style:normal;font-size:11.5px;color:var(--mute);margin-top:6px;letter-spacing:.02em}
.dark .q small{color:#9BA1A8}
/* boxes */
.do{background:#fff;border:1px solid var(--rule);border-left:4px solid var(--sun);border-radius:10px;padding:13px 15px}
.do .k{color:var(--ink);margin-bottom:5px;display:block}
.vd{background:var(--dark);color:#F4F1EA;border-radius:12px;padding:15px 16px}
.vd .k{color:var(--sun);display:block;margin-bottom:6px}
.vd p{color:#E9E5DC;font-size:14.5px}
.vd .sig{font-family:var(--serif);font-style:italic;font-size:15px;color:var(--sun);margin-top:7px}
/* lists */
.ls{display:flex;flex-direction:column;gap:11px}
.li{display:flex;gap:12px;align-items:flex-start}
.li i{flex-shrink:0;width:25px;height:25px;border-radius:50%;background:var(--ink);color:var(--sun);font-style:normal;font-weight:700;font-size:12.5px;display:grid;place-items:center;margin-top:1px}
.dark .li i{background:var(--sun);color:var(--ink)}
.li div{font-size:14px;line-height:1.43}
.li b{display:block;font-size:15px;line-height:1.3;margin-bottom:1px}
/* rows */
.rows{display:flex;flex-direction:column;border-top:1px solid var(--rule)}
.r{display:grid;grid-template-columns:1fr auto;gap:12px;padding:8px 0;border-bottom:1px solid var(--rule);font-size:13.5px;line-height:1.3;align-items:center}
.r b{white-space:nowrap;font-weight:700}
.r.h{font-size:10px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--mute);padding:6px 0}
.r i{font-style:normal;display:inline-grid;place-items:center;width:19px;height:19px;border-radius:50%;background:var(--ink);color:var(--sun);font-size:10.5px;font-weight:700;margin-right:8px}
/* area */
.ar{display:flex;flex-direction:column;gap:6px}
.ar img{width:100%;height:118px;object-fit:cover;border-radius:10px;display:block}
.ar .nm{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:3px}
.ar .nm h3 i{font-style:normal;display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--ink);color:var(--sun);font-family:var(--sans);font-size:11.5px;font-weight:700;margin-right:8px;vertical-align:3px}
.pr{font-size:11px;font-weight:700;background:var(--sun);border-radius:5px;padding:3px 7px;white-space:nowrap}
.ar p{font-size:13.2px;line-height:1.42}
.ar .c b{color:var(--catch)}.ar .v b{color:var(--go)}
.sep{height:1px;background:var(--rule);margin:3px 0}
/* three */
.tri{display:flex;flex-direction:column;gap:9px}
.tb{background:#fff;border:1px solid var(--rule);border-radius:10px;padding:11px 14px;font-size:13.5px;line-height:1.42}
.tb b{display:block;font-family:var(--serif);font-size:17px;font-weight:600;margin-bottom:2px}
/* cta */
.cta{display:block;background:var(--sun);color:var(--ink);text-decoration:none;font-weight:700;font-size:17.5px;text-align:center;padding:17px;border-radius:12px}
.cs{background:#EFE8D8;border-radius:10px;padding:12px 14px;font-size:13.3px;line-height:1.43}
.cs .k{display:block;color:var(--catch);margin-bottom:4px}
.cs small{display:block;font-size:10.5px;color:var(--mute);margin-top:5px}
.src{font-size:10.5px;color:#8E949B;letter-spacing:.02em}
.no{font-family:var(--serif);font-size:54px;line-height:.9;font-weight:600;color:var(--sun);-webkit-text-stroke:1px var(--ink)}
.cf h2{font-size:25px}
.cf .lb{font-size:10px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--mute);display:block;margin-bottom:3px}
.cf .ck{background:var(--dark);color:#F4F1EA;border-radius:12px;padding:14px 16px}
.cf .ck .lb{color:var(--sun)}
.cf .ck p{color:#F1EEE6;font-size:14.5px;line-height:1.45}
.cf .cost{border-left:3px solid var(--catch);padding-left:12px}
.ws{display:flex;flex-direction:column;border-top:1.5px solid var(--ink)}
.ws div{display:grid;grid-template-columns:1fr 96px;gap:10px;align-items:end;padding:6.5px 0;border-bottom:1px solid var(--rule);font-size:12.6px;line-height:1.3}
.ws div span:last-child{border-bottom:1px solid #8E949B;height:15px}
.ws div.t{font-weight:700;border-bottom:1.5px solid var(--ink)}
.fill{flex:1}
svg{display:block}
"""

FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=Inter:wght@400;500;600;700&display=swap">')


def cover(title, sub, img, small=""):
    return (f'<section class="pg cv"><img src="{img}" alt=""><div class="sh"></div><span class="br">Bali Off Script</span><div class="in">'
            f'<span class="tag">Free guide</span><h1>{title}</h1>{f"<p>{small}</p>" if small else ""}<p>{sub}</p>'
            f'<div class="by">By Kai &middot; balioffscript.com</div></div></section>')


def page(body, cls="", top=None):
    ph = f'<img class="st-ph" src="{top}" alt="">' if top else ""
    return f'<section class="pg {cls}">{ph}{body}<div class="ft"><span>BALI OFF SCRIPT</span><span>{{n}}</span></div></section>'


def head(kicker, title):
    return f'<span class="k">{kicker}</span><h2>{title}</h2>'


def lst(items):
    return '<div class="ls">' + "".join(f'<div class="li"><i>{i + 1}</i><div><b>{a}</b>{b}</div></div>' for i, (a, b) in enumerate(items)) + "</div>"


def rows(hd, items):
    h = f'<div class="r h"><span>{hd[0]}</span><span>{hd[1]}</span></div>' if hd else ""
    return '<div class="rows">' + h + "".join(f'<div class="r"><span>{a}</span><b>{b}</b></div>' for a, b in items) + "</div>"


def do(label, body):
    return f'<div class="do"><span class="k">{label}</span>{body}</div>'


def verdict(body, label="What I&rsquo;d do"):
    return f'<div class="vd"><span class="k">{label}</span>{body}<p class="sig">Kai</p></div>'


def case(label, body, source):
    return f'<div class="cs"><span class="k">{label}</span>{body}<small>{source}</small></div>'


def casefile(n, tag, title, what, cost, check, source, total):
    """One real case on one page: what happened, what it cost, the one check that would have stopped it."""
    return page(f'<div style="display:flex;justify-content:space-between;align-items:flex-end"><span class="no">{n:02d}</span><span class="k">{tag}</span></div>'
                f'<h2>{title}</h2>'
                f'<div><span class="lb">What happened</span>{what}</div>'
                f'<div class="cost"><span class="lb">What it cost</span><p style="font-size:15px">{cost}</p></div>'
                f'<div class="fill"></div>'
                f'<div class="ck"><span class="lb">The one check</span><p>{check}</p></div>'
                f'<p class="src">{source}</p>', "cf")


def sheet(lines):
    return '<div class="ws">' + "".join(f'<div class="{c}"><span>{t}</span><span></span></div>' for t, c in lines) + "</div>"


def boxes(items):
    return '<div class="tri">' + "".join(f'<div class="tb"><b>{a}</b>{b}</div>' for a, b in items) + "</div>"


def area(n, name, price, img, who, catch, mine):
    chip = f'<span class="pr">{price}</span>' if price else ""
    return (f'<div class="ar"><img src="{img}" alt=""><div class="nm"><h3><i>{n}</i>{name}</h3>{chip}</div>'
            f'<p>{who}</p><p class="c"><b>The catch:</b> {catch}</p><p class="v"><b>My verdict:</b> {mine}</p></div>')


def _smooth(pts):
    """A closed, rounded path through the points (Catmull-Rom as beziers), so the coast isn't drawn with a ruler."""
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    n = len(pts)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        d += (f" C{p1[0] + (p2[0] - p0[0]) / 6:.1f},{p1[1] + (p2[1] - p0[1]) / 6:.1f}"
              f" {p2[0] - (p3[0] - p1[0]) / 6:.1f},{p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]:.1f},{p2[1]:.1f}")
    return d + "Z"


def bali_map(dots, w=390):
    """Bali's outline with numbered dots. dots = [(number, lon, lat)]. Schematic, not for navigation."""
    rings = json.load(open(OUTLINE))
    lon0, lon1, lat_n, lat_s = 114.40, 115.74, -8.03, -8.88
    kx = 0.9893                                             # cos(8.4 deg): a degree of longitude is shorter than one of latitude
    sc = w / ((lon1 - lon0) * kx)
    h = (lat_n - lat_s) * sc

    def xy(lon, lat):
        return (lon - lon0) * kx * sc, (lat_n - lat) * sc
    land = "".join(_smooth([xy(*p) for p in ring]) for ring in rings)
    marks = ""
    for n, lon, lat in dots:
        x, y = xy(lon, lat)
        marks += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5" fill="#16191D" stroke="#F7F3EA" stroke-width="1.5"/>'
                  f'<text x="{x:.1f}" y="{y + 3.8:.1f}" text-anchor="middle" font-family="Inter,Arial" font-size="10.5" font-weight="700" fill="#FFD60A">{n}</text>')
    return (f'<svg viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}"><path d="{land}" fill="#E7DFCD" stroke="#CFC5AF" stroke-width="1"/>{marks}</svg>')


def last_page(guide_title):
    """The ONE next step: budget and timing, in exchange for the 13 picks."""
    msg = (f"Hi Kai, I read {guide_title}. My budget is about ... and I want to buy around ... "
           "Please send me your 13 picks with prices.")
    wa = f"https://wa.me/{WHATSAPP}?text={quote(msg)}"
    body = ('<span class="k">One next step</span>'
            '<h2>Tell me your budget and when. I&rsquo;ll send you my 13 picks.</h2>'
            '<p class="big">I keep a short list: thirteen places in Bali, picked by hand.</p>'
            '<p>They run from under $100,000 to villas above $350,000. One page each, with the price and how you pay.</p>'
            '<p>I only need two things from you, so I don&rsquo;t send you places that don&rsquo;t fit:</p>'
            + lst([("Your budget", "A rough number is fine."), ("When you want to buy", "This month, this year, or just looking.")])
            + '<div class="fill"></div>'
            f'<a class="cta" href="{wa}">Send me the 13 picks</a>'
            '<p class="sm" style="text-align:center">Opens WhatsApp with the message ready. Fill in the two blanks and send.</p>'
            '<p class="sm" style="text-align:center;font-size:10.5px">General information, not legal or tax advice. Checked December 2026.</p>')
    return page(body, "dark")


def build(slug, title, pages, live=False):
    out = "".join(p.replace("{n}", str(i + 1)) for i, p in enumerate(pages))
    doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{e(title)}</title>{FONT}<style>{CSS}</style></head>'
           f'<body>{out}</body></html>')
    os.makedirs(DRAFTS, exist_ok=True)
    src = os.path.join(DRAFTS, slug + ".html")
    open(src, "w", encoding="utf-8").write(doc)
    pdf = os.path.join(DRAFTS, f"{title} (draft).pdf")
    import time
    for attempt in (1, 2):                                  # on a full Mac, headless Chrome sometimes hangs or exits with an error
        t0 = time.time()                                    # after the PDF is written: judge by the file, try once more if it isn't there
        try:
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=20000",
                            f"--print-to-pdf={pdf}", "file://" + quote(src)], capture_output=True, timeout=150)
        except subprocess.TimeoutExpired:
            pass
        if os.path.exists(pdf) and os.path.getmtime(pdf) >= t0 - 1 and os.path.getsize(pdf) > 100_000:
            break
    else:
        raise SystemExit(f"{slug}: Chrome did not write the PDF")
    print(slug, "->", pdf, f"{os.path.getsize(pdf) // 1024} KB")
    if live:
        for d in LIVE:
            os.makedirs(d, exist_ok=True)
            shutil.copy(pdf, os.path.join(d, f"bali-{slug}-guide.pdf"))
        print(slug, "LIVE files written (commit and push to publish)")
    return pdf


# ---------------------------------------------------------------- Where to Buy in Bali

def areas():
    T = "Where to Buy in Bali"
    dots = [(1, 115.135, -8.655), (2, 115.085, -8.625), (3, 115.125, -8.815), (4, 115.265, -8.47),
            (5, 115.262, -8.69), (6, 115.035, -8.585), (7, 115.445, -8.48), (8, 115.03, -8.17)]
    return T, [
        cover(T, "Eight areas, the catch in each one, and what I&rsquo;d do with your budget.", photo("kai-rice-terrace-turns-around", "p")),

        page('<span class="k">Bingin Beach &middot; 21 July 2025</span>'
             '<p class="big">On a Monday morning, Bali&rsquo;s governor stood on a cliff and watched 48 buildings start to come down.</p>'
             '<p>Villas, guesthouses, restaurants. Some had been open for decades, on one of the best-known surf beaches on the island.</p>'
             '<p>Nothing was wrong with the area. The problem was under the buildings. It was state land on a cliff, where nobody may build, and there were no permits.</p>'
             '<p>At least seven of the 48 were run with foreign money behind an Indonesian name.</p>'
             '<div class="q">&ldquo;There was no time to prepare.&rdquo;<small>A 22-year-old villa worker, to reporters the next day</small></div>',
             "dark", top=photo("pandawa-beach-view-from-cliff")),

        page(head("The lesson", 'Right area. <span class="y">Wrong land.</span>')
             + '<p class="big">The area decides what you can earn. The plot decides whether you get to keep it.</p>'
             '<p>Most guides stop at the first half. Canggu for this, Ubud for that. You&rsquo;ll get my list too, with prices and the catch in each place.</p>'
             '<p>But a good area never saved a bad plot. Bingin had the view, the surf and the guests. It still came down.</p>'
             '<p>I said it on Instagram in October and I&rsquo;ll say it here:</p>'
             '<div class="q">&ldquo;I&rsquo;d take a smaller place with perfect paperwork over a big one with doubts anywhere.&rdquo;</div>'
             + do("How to use this guide",
                  '<p style="font-size:13.5px">1. Find the area that fits what you want.<br>2. Run the five checks on page 10 tonight.<br>3. Read what I&rsquo;d do with your budget on page 11.</p>')),

        page(head("Before any area", 'Ask the <span class="y">Exit Question</span>.')
             + '<p>Before I look at a map, I ask one thing:</p>'
             '<p class="big">In five years, who buys this from me? And what else can they choose from?</p>'
             '<p>Your return isn&rsquo;t only the rent. It&rsquo;s whether someone wants your place later, when there are newer ones next door.</p>'
             '<p>Nightly rates across Bali fell about 12% in a year (AirDNA, July 2026). The busy areas got more places to stay than guests to fill them. So the question matters more now than it did in 2021.</p>'
             '<div class="tri">'
             '<div class="tb"><b>You want income</b>Buy where guests already go, and buy what they can&rsquo;t find in 400 other listings.</div>'
             '<div class="tb"><b>You want a home</b>Buy for your own days: school, hospital, traffic. Ignore the yield talk.</div>'
             '<div class="tb"><b>You want growth</b>Buy where the next wave is heading, and be ready to wait.</div></div>'),

        page(head("The number to know", 'Land is priced <span class="y">per are, per year</span>.')
             + '<p>One are is 100 m&sup2;. Foreigners lease land, and a lease is quoted per are, per year. So a price only means something with three numbers: the rate, the size and the years.</p>'
             + do("Work it out yourself",
                  '<p style="font-size:13.5px">Rp 20 million per are per year &times; 3 are &times; 25 years = <b>Rp 1.5 billion</b>, about $82,000. That is the land only, before a single wall.</p>')
             + rows(("Asking prices, Sept 2026", "Rp million / are / year"),
                    [("Pererenan, Berawa, Batu Bolong (prime)", "40 to 50+"), ("Inland Canggu, Berawa, Umalas", "30 to 40"),
                     ("Bingin and Uluwatu beaches", "30+"), ("Seseh and Cemagi, beach side", "20 to 30"),
                     ("Pecatu, Balangan", "15 to 25"), ("Ungasan, Pandawa, inland Bukit", "10 to 15"),
                     ("Kedungu, Nyanyi (listings)", "8 to 24"), ("Around Ubud (listings)", "2.5 to 9.5")])
             + '<p class="sm">From an agency price map and public listings. Asking prices: a place to start, not a valuation. Rp 10 million is about $545.</p>'),

        page('<span class="k">Eight areas on one map</span>' + bali_map(dots)
             + rows(None, [("<i>1</i>Canggu: Berawa, Batu Bolong", "p. 7"), ("<i>2</i>Pererenan, Seseh, Cemagi", "p. 7"),
                           ("<i>3</i>Uluwatu and the Bukit", "p. 8"), ("<i>4</i>Ubud and north of it", "p. 8"),
                           ("<i>5</i>Sanur", "p. 9"), ("<i>6</i>The Tabanan coast: Kedungu, Nyanyi", "p. 9"),
                           ("<i>7</i>Sidemen and the east", "p. 9"), ("<i>8</i>The north", "p. 9")])
             + '<p class="sm">The growth moved up the west coast like a wave: Kuta in the 1970s, Seminyak in the 1990s, Canggu in the 2010s, Pererenan and Seseh now. Prices follow it.</p>'),

        page('<span class="k">The west coast</span>'
             + area(1, "Canggu", "Rp 30 to 50m+", photo("palm-road-scooters"),
                    "Surfers, remote workers, young Europeans and Australians. Guests all year and the easiest place to sell again.",
                    "the most crowded villa market on the island, at the highest prices it has ever had.",
                    "great to live in. As an investment, a standard villa here is someone else&rsquo;s exit. I said that in August and I stand by it. I&rsquo;d only buy what the 400 others don&rsquo;t have: a walk to the beach and a real operator.")
             + '<div class="sep"></div>'
             + area(2, "Pererenan, Seseh, Cemagi", "Rp 20 to 50m+", photo("cows-grazing-half-built-houses"),
                    "People who want Canggu without the traffic. Families, and the design crowd.",
                    "parts of this coast are protected rice field, where nothing may be built. Ask for the zoning letter for the exact plot.",
                    "my Crane Rule: if you can see the cranes, you&rsquo;re not early. Here you pay for the location. Fine, on land with the right zoning, close to the beach.")),

        page('<span class="k">The south and the centre</span>'
             + area(3, "Uluwatu and the Bukit", "Rp 10 to 30m+", photo("pandawa-cliff-road-down-to-sea"),
                    "Surfers, couples, people who pay for a view. The widest price range on the island, from the cliffs to the dry inland.",
                    "water. In autumn 2026 homes in Kutuh had no mains water for over three weeks and paid about Rp 200,000 a tanker.",
                    "everyone says Uluwatu is too late. The area was never the question. The plot is. Ask where the water comes from before you ask about the view.")
             + '<div class="sep"></div>'
             + area(4, "Ubud and north of it", "Rp 2.5 to 9.5m", photo("rice-field-farmer-carries-grass"),
                    "Wellness, retreats, long stays. Guests who come for a month, not a weekend.",
                    "no beach, and rice fields everywhere. In January 2025 a foreign-run compound here was closed for good. It stood on farmland.",
                    "Canggu can die. Uluwatu can die. Ubud can&rsquo;t. It was here before tourism. The centre is full, so I look north, toward Tegallalang and Tampaksiring.")),

        page('<span class="k">Calm, and early</span>'
             + '<div class="ar"><div class="nm"><h3><i>5</i>Sanur</h3><span class="pr">Little land left</span></div>'
             '<p>Families, retirees, long stays. A new international hospital opened here in 2025.</p>'
             '<p class="c"><b>The catch:</b> calm, not a scene. Lower peak rates than the west coast.</p>'
             '<p class="v"><b>My verdict:</b> nobody talks about Sanur, and that&rsquo;s the point. For a home it&rsquo;s the steadiest answer on the island.</p></div>'
             '<div class="sep"></div>'
             '<div class="ar"><div class="nm"><h3><i>6</i>The Tabanan coast</h3><span class="pr">Rp 8 to 24m</span></div>'
             '<p>Kedungu and Nyanyi. Surfers, and people priced out of Canggu.</p>'
             '<p class="c"><b>The catch:</b> the toll road that sells this coast was promised for 2025, then 2028. Now it&rsquo;s 2031, and less than half as long.</p>'
             '<p class="v"><b>My verdict:</b> price the land on the road that exists today. Good for patient money. Not if you need income next year.</p></div>'
             '<div class="sep"></div>'
             '<div class="ar"><div class="nm"><h3><i>7</i>Sidemen and the east</h3><span class="pr">Early</span></div>'
             '<p>Rice valleys under Mount Agung, an hour from Ubud.</p>'
             '<p class="c"><b>The catch:</b> few guests yet, and a long drive to everything.</p>'
             '<p class="v"><b>My verdict:</b> Sidemen is what Ubud was 15 years ago. Buy only what you&rsquo;d happily keep for ten.</p></div>'
             '<div class="sep"></div>'
             '<div class="ar"><div class="nm"><h3><i>8</i>The north</h3><span class="pr">Lowest prices</span></div>'
             '<p>Lovina, Munduk, Pemuteran. Where people will live, not visit.</p>'
             '<p class="c"><b>The catch:</b> the big north airport plan was shelved for a small airfield.</p>'
             '<p class="v"><b>My verdict:</b> never pay today for a plan. If it comes, it&rsquo;s a bonus.</p></div>'),

        page(head("Do this tonight", 'Five checks from your <span class="y">sofa</span>.')
             + '<p>Before you fall for a listing, take the pin on the map and run these. All free.</p>'
             + lst([("Look it up on BHUMI", "The land office&rsquo;s own map (bhumi.atrbpn.go.id). Is the plot on it? Do the shape and the type of title match what you were told?"),
                    ("Open InaRISK", "The disaster agency&rsquo;s risk map (search &ldquo;InaRISK BNPB&rdquo;). Flood, landslide and tsunami risk for that spot."),
                    ("Go back ten years", "Google Earth, historical imagery. Was it rice field? How fast is it filling up?"),
                    ("Drive it at 5 pm", "Google Maps, set to 5 pm Bali time. To the beach, the airport and a supermarket."),
                    ("Count your rivals", "Search the same street on Airbnb. How many look like yours, and are their calendars empty next month?")])
             + do("Then ask the seller three things",
                  '<p style="font-size:13.5px">Where does the water come from? Who owns the road in? What is the zoning, in writing?</p>')),

        page(head("My verdict", 'What I&rsquo;d do with <span class="y">your budget</span>.')
             + '<div class="tri">'
             '<div class="tb"><b>Under $150,000</b>A good villa in a good area doesn&rsquo;t exist at this price. An apartment or a hotel-run home near the beach does. I&rsquo;d take that over a cheap villa far from everything.</div>'
             '<div class="tb"><b>$150,000 to $300,000</b>Most mistakes happen here. It buys a small place in the right spot or a big one in the wrong spot. I&rsquo;d buy small and close.</div>'
             '<div class="tb"><b>$300,000 and up</b>Now you can choose. I&rsquo;d pay for what can&rsquo;t be copied: a real view, or a beach you can walk to.</div>'
             '<div class="tb"><b>To live here</b>Rent for one rainy season first. The area that suits a holiday is rarely the one that suits a life.</div>'
             '</div>'
             + '<p class="big" style="font-size:17px">At every budget: a long lease in a good-enough area beats a short one in the famous area. Clean papers beat both.</p>'),

        last_page(T),
    ]


# ---------------------------------------------------------------- Owning Property in Bali as a Foreigner

def own():
    T = "Owning Property in Bali as a Foreigner"
    return T, [
        cover(T, "Whose name is on the paper, the three legal ways to hold a home here, and the checks before you pay.",
              photo("kai-temple-steps", "p")),

        page('<span class="k">Denpasar &middot; October 2026</span>'
             '<p class="big">An American says he paid about $956,000 for a villa in Bali. His name is not on the land.</p>'
             '<p>His lawyers laid the payments out for reporters: about $507,000 for the land and about $448,000 to build on it. Five bedrooms and a 27-metre pool, near the south coast.</p>'
             '<p>The land certificate is in his wife&rsquo;s name. A foreigner can&rsquo;t hold freehold, so hers went on the paper.</p>'
             '<p>They divorced. Then he found the villa advertised for sale, at Rp 26 billion, and went to court.</p>'
             '<p class="sm">No court has ruled, and her side wasn&rsquo;t in the report. These are his lawyers&rsquo; claims. NusaBali, 16 October 2026.</p>',
             "dark", top=photo("villa-white-pool-walk")),

        page(head("The lesson", 'The name on the paper <span class="y">wins first</span>.')
             + '<p class="big">He may still win. But look where he has to stand to do it: in a courtroom, holding bank transfers, against a certificate.</p>'
             '<p>That is the whole subject of this guide. In Bali you don&rsquo;t own what you paid for. You own what is written down, in your name, in the right kind of document.</p>'
             '<p>Freehold (Hak Milik) is for Indonesian citizens only. The land law of 1960 says a deal that moves freehold to a foreigner, directly or through someone else, is void. Since 2026 Bali&rsquo;s own bylaw (Perda 4/2026) also bans helping to set one up.</p>'
             + do("Do this today",
                  '<p style="font-size:13.5px">Ask one question about any place you&rsquo;re shown: <b>whose name is on the land certificate, and can I see it?</b> If the name is not the person selling to you, stop and find out why.</p>')),

        page(head("Your options", 'Three legal ways, <span class="y">in your own name</span>.')
             + boxes([("1. A lease (leasehold)", "A contract in your own name, signed at a notary, usually 25 to 30 years. Works on any visa. No company. It is not registered at the land office, so the contract itself is your protection."),
                      ("2. Right of use (Hak Pakai)", "A registered right in your own name. You need a stay permit (KITAS or KITAP), and the home must be above a minimum value. Made for a home you live in."),
                      ("3. A company (PT PMA) with building rights", "Your own foreign-owned company holds the right (HGB). It is a real business: capital, yearly accounts, tax filings.")])
             + verdict('<p>For a home or one rental villa: a clean lease. Hak Pakai once you live here on a KITAS. A company only when you will really run a business. Never open one just to hold a house.</p>')),

        page(head("The lease", 'A lease is only as good as its <span class="y">last page</span>.')
             + lst([("What happens at the end", "Unless the contract says otherwise, the building goes to the landowner."),
                    ("The extension", "A price and a process, written now. Not &ldquo;to be discussed&rdquo;."),
                    ("Selling it on", "You can only pass the lease to a buyer if the deed allows it."),
                    ("If you die", "Your heirs only step in if the lease says it binds them."),
                    ("Who signs", "The owner, the spouse and any co-owners. Not only the person in front of you.")])
             + case("A real one, Ubud",
                    "A couple from Ukraine leased a shop for ten years in 2019 and added two floors. In 2022 the owner sent their builders away. They won in three courts, up to the Supreme Court. In December 2024 they still weren&rsquo;t back in.",
                    "Warta Bali, 15 December 2024")
             + '<p class="sm">Winning in court and getting the keys back are two steps. So write the penalty for ending early into the lease, in rupiah.</p>'),

        page(head("The trap", 'Never buy in <span class="y">someone else&rsquo;s name</span>.')
             + '<p>It has many names: nominee, &ldquo;my Indonesian partner holds it&rdquo;, &ldquo;the lawyer set it up&rdquo;. It always means the same thing. The certificate says someone else, and side papers are supposed to protect you.</p>'
             + case("A real one, next to Canggu",
                    "In 2006 a British investor paid Rp 37.5 billion for nine plots, through a company a lawyer was told to set up. The investor says not one of the nine certificates ever arrived. Two people were sentenced to three years. In August 2025, nineteen years on, the investor was back at Bali police, still without the land or the money.",
                    "Warta Bali, 13 August 2025")
             + rows(None, [("The side papers", "Void in law"), ("If the name-holder sells or borrows", "The paper wins"), ("If the name-holder dies", "It goes to their heirs"), ("Since 2026 in Bali", "Banned by bylaw")])
             + verdict('<p>I would rather you bought nothing than bought this way. A smaller place you really hold beats a bigger one you only paid for.</p>', "My verdict")),

        page(head("Before you pay anything", 'Six checks, <span class="y">in this order</span>.')
             + lst([("The certificate", "Your own notary checks it at the land office (BPN): the owner&rsquo;s name, and that it isn&rsquo;t pledged to a bank or disputed."),
                    ("The zoning", "In writing. Farmland (green zone) gives a villa no legal footing."),
                    ("The building approval (PBG)", "Every building on the plot needs one."),
                    ("The fit-for-use certificate (SLF)", "Without it the building isn&rsquo;t lawfully in use, and it is hard to sell."),
                    ("Everyone who must sign", "Spouses and heirs too."),
                    ("The money trail", "Pay at the notary, into the owner&rsquo;s account, never to a middleman. Keep every receipt.")])
             + '<p class="sm">If a seller says the papers come after the deposit, that tells you everything.</p>'),

        page(head("My verdict", 'What I&rsquo;d do <span class="y">in your place</span>.')
             + boxes([("Buying a home to live in", "Lease it in your own name. Move to Hak Pakai later if you get a KITAS and the home qualifies."),
                      ("Buying one villa to rent out", "A lease in your own name, at least 25 years, with the extension priced in the contract. Let a manager with the right permits run it."),
                      ("Married to an Indonesian", "Sign a marriage agreement at a notary before you buy. Then ask the notary how your own right is written down. Not later."),
                      ("Several villas, or a real business", "A PT PMA, with an accountant from day one.")])
             + '<p class="big" style="font-size:17px">And in every case: your own notary, paid by you. Never the seller&rsquo;s.</p>'),

        last_page(T),
    ]


# ---------------------------------------------------------------- The Bali Visa Guide

def visa():
    """The figures are the ones in the 9 Dec 2026 guide: evisa.imigrasi.go.id, checked 8 Dec 2026 (B1, C1, E33E, E33F, E33G, E33, E28A-C).
    The Global Citizen of Indonesia page: Fragomen 4 Feb 2026 and Business Today 29 Jan 2026 (see SOURCES.md)."""
    T = "The Bali Visa Guide"
    return T, [
        cover(T, "Which visa fits your plan, what each one asks for, and what your visa lets you own.", photo("plane-landing-bali-coast", "p")),

        page('<span class="k">26 January 2026</span>'
             '<p class="big">A new permit opened, and almost nobody noticed. If your mother, father or a grandparent was Indonesian, you can now live here with no end date.</p>'
             '<p>It is called the Global Citizen of Indonesia. It is open to former citizens, their children and grandchildren, and the foreign husbands and wives of Indonesians.</p>'
             '<p>You keep your own passport. You apply online.</p>'
             '<p>It is not a work permit, and it changes nothing about what land you can hold. Stay away from Indonesia for more than a year and it can lapse.</p>'
             '<p class="sm">The money rules differ between reports, so read the current list on evisa.imigrasi.go.id before you apply. Fragomen, 4 February 2026; Business Today, 29 January 2026.</p>',
             "dark", top=photo("penjor-street-road")),

        page(head("The lesson", 'Pick the visa by <span class="y">what you&rsquo;ll do</span>.')
             + '<p class="big">Most people choose a visa by how long it lasts. That is how they end up on the wrong one.</p>'
             + rows(("If you want to", "Look at"), [("Visit and view property", "B1 or C1"), ("Retire, age 55 or over", "E33E or E33F"),
                                                    ("Work remotely for a foreign employer", "E33G"), ("Live here on savings", "E33 Second Home"),
                                                    ("Run your own company here", "E28A Investor"), ("Stay 5 or 10 years on capital", "Golden visa"),
                                                    ("Indonesian parent or grandparent", "Global Citizen")])
             + do("Do this today",
                  '<p style="font-size:13.5px">Write your plan in one line: &ldquo;I want to ___ in Bali for ___ months a year.&rdquo; Then find that line in the table. That is your visa.</p>')
             + '<p class="sm">Every figure in this guide is from the official site, evisa.imigrasi.go.id, checked on 8 December 2026. Rules change, so check again before you apply.</p>'),

        page(head("Visiting", 'Coming to <span class="y">look first</span>.')
             + boxes([("B1, visa on arrival: 30 days", "Rp 500,000. You can extend it once, for 30 more days."),
                      ("C1, tourist visa: 60 days", "Rp 1,000,000. You apply online before you fly. It can be extended."),
                      ("What you may do", "View property, meet a notary, visit sites. Neither visa lets you work or earn from anyone in Indonesia.")])
             + verdict('<p>Come on a C1 and use all 60 days. Stay in two areas, a month each, before you sign anything. A week of viewings is how people buy in the wrong place.</p>')),

        page(head("Retiring here", 'Two retirement visas, from <span class="y">age 55</span>.')
             + boxes([("E33E Silver Hair: up to 5 years", "A deposit of USD 50,000 in an Indonesian state-owned bank, and an income of USD 3,000 a month. Fee Rp 13,000,000. It can be extended."),
                      ("E33F Retirement: 1 year", "An income of USD 3,000 a month, USD 2,000 in your account over the last 3 months, and a guarantor. Fee Rp 7,000,000.")])
             + '<p>Neither one is a work permit. Owning a villa and receiving the rent isn&rsquo;t work. Running it yourself is, so hire a manager.</p>'
             + verdict('<p>If you have the deposit, take the five years. Renewing every year is where people slip.</p>')),

        page(head("Working remotely", 'The remote worker visa: <span class="y">E33G</span>.')
             + rows(None, [("Income from an employer outside Indonesia", "USD 60,000 a year"), ("In your own account, last 3 months", "USD 2,000"),
                           ("How long", "1 year"), ("Fee", "Rp 7,000,000")])
             + '<p>You need the contract to show it. You may not earn from Indonesian companies or people.</p>'
             + do("The line nobody mentions",
                  '<p style="font-size:13.5px">Spend 183 days or more here in a year and you become an Indonesian tax resident, whatever your visa says. Count your days.</p>')),

        page(head("Living here on capital", 'Second home and <span class="y">golden</span> visas.')
             + rows(("Visa", "What you put in"), [("E33 Second Home, 5 years", "USD 130,000"), ("or an apartment worth", "USD 1M+"),
                                                  ("E28C Golden, 5 years", "USD 350,000"), ("E28C Golden, 10 years", "USD 700,000"),
                                                  ("E28B Golden, own company", "USD 2.5M or 5M"), ("E28A Investor, own company", "Rp 10 bn in shares")])
             + '<p>The Second Home money is a deposit in an Indonesian state-owned bank. Golden visa money goes into government bonds, or shares or funds of listed companies.</p>'
             + '<p><b>A villa purchase doesn&rsquo;t count.</b> The only property route is an apartment of USD 1 million or more.</p>'
             + '<p class="sm">The investor visa (E28A) runs 1 or 2 years, fee Rp 7,000,000 or 9,500,000. Second home, retirement (E33F), investor and golden visas let you bring eligible family.</p>'),

        page(head("The visa and your property", 'Your visa decides what you can <span class="y">own</span>.')
             + lst([("A lease: any visa", "A lease in your own name needs no visa at all."),
                    ("Right of use (Hak Pakai): KITAS or KITAP", "The registered right in your own name needs a stay permit. A visit visa doesn&rsquo;t count."),
                    ("Buying gives you no visa", "A villa purchase alone gives no right to stay."),
                    ("Staying for good", "KITAP, the permanent permit, comes after years in a row on the right KITAS. A late renewal can reset the count.")])
             + verdict('<p>Sort the visa first, then the property. And renew a month early, every time. The people who get stuck are the ones who left it to the last week.</p>')),

        last_page(T),
    ]


# ---------------------------------------------------------------- The Bali Villa Build Guide

def build_guide():
    T = "The Bali Villa Build Guide"
    return T, [
        cover(T, "What to check before you buy a plot, what a build really costs, and how to pay a builder.",
              photo("kai-walks-into-building-site-materials", "p")),

        page('<span class="k">Near Ubud &middot; June 2024</span>'
             '<p class="big">The client had paid more than Rp 9.2 billion. Then they went to look at the villa. It was 22.5% built.</p>'
             '<p>The time in the contract was almost up.</p>'
             '<p>The project had been sold with 3D drawings and a promise: an experienced contractor, good quality, on time. The money went out in stages, to company accounts and personal ones.</p>'
             '<p>In May 2026 Gianyar&rsquo;s court gave the contractor two years for fraud. The go-between who had brought the client in got two years too.</p>'
             '<p>The court heard why the go-between had been so sure of this builder: 15% of every payment came back to them, in cash.</p>'
             '<p class="sm">Gianyar District Court, cases 31 and 32 of 2026, reported by the Supreme Court&rsquo;s news site Dandapala, 15 May 2026.</p>',
             "dark", top=photo("raw-land-plot")),

        page(head("The lesson", 'Whoever recommends the builder <span class="y">can&rsquo;t check the work</span>.')
             + '<p class="big">A build goes wrong in the gap between what you paid for and what is standing there. Your whole job is to keep that gap small.</p>'
             '<p>You do it with three things: payments tied to finished work, someone independent who looks at that work, and a plot that could legally be built on in the first place.</p>'
             + do("Do this today",
                  '<p style="font-size:13.5px">Ask any builder for the stage list before you talk about price: <b>what is finished at each payment, and who signs it off?</b> If the answer is &ldquo;trust me&rdquo;, you have your answer.</p>')
             + '<p>This guide goes in the order the money goes: the land, the permits, the cost, the build.</p>'),

        page(head("Before the plot", 'The zoning colour decides <span class="y">everything</span>.')
             + rows(("Colour on the zoning map", "A villa to rent out?"), [("Green: farmland", "Generally no"), ("Yellow: residential", "Home yes, rental restricted"),
                                                                          ("Pink or red: tourism", "Generally yes, with permits"), ("Orange: mixed", "Depends on the plan")])
             + '<p>Green land is cheap for a reason. Sellers often hint that the zoning can be changed. It can&rsquo;t, not because a buyer asks.</p>'
             + case("A real one, north of Ubud",
                    "A foreign-run compound of apartments, a co-working space and restaurants was closed for good on 20 January 2025. It couldn&rsquo;t show the basic permits, and the regency said the rice fields and farmland had to be given back.",
                    "detikBali, 21 January 2025")
             + '<p class="sm">Get the zoning for your exact plot in writing from the regency before you pay a deposit.</p>'),

        page(head("How much you can build", 'Same land, <span class="y">six times</span> the building.')
             + boxes([("500 m&sup2; in a green zone", "At 10% coverage you may cover 50 m&sup2; of it."),
                      ("500 m&sup2; in a tourism zone", "At 60% coverage you may cover 300 m&sup2;.")])
             + '<p>Four numbers decide what fits on a plot. Ask for all four before you pay an architect:</p>'
             + rows(None, [("KDB", "How much ground you may cover"), ("KLB", "Total floor area allowed"), ("KDH", "How much must stay green"), ("Setbacks", "Distance from road, river, beach")])
             + '<p class="sm">The percentages differ by zone and by regency. These two are examples.</p>'),

        page(head("The permits", 'Two papers you <span class="y">can&rsquo;t skip</span>.')
             + boxes([("PBG: the building approval", "It replaced the old IMB. Your drawings are checked against the zoning and building rules for your plot, before you build."),
                      ("SLF: fit for use", "Issued after an inspection of the finished building. Without it the villa isn&rsquo;t lawfully in use, and it is much harder to sell.")])
             + do("On leased land",
                  '<p style="font-size:13.5px">The permit is usually applied for in the landowner&rsquo;s name. So your lease must give you the right to build, and oblige the owner to sign what the permit needs.</p>')
             + '<p>Building first and &ldquo;fixing the permit later&rdquo; is the most expensive sentence in Bali. Later is when the stop notice comes.</p>'),

        page(head("What it costs", 'Build cost <span class="y">per m&sup2;</span>.')
             + rows(("Standard", "Rp per m&sup2;"), [("Basic local build", "6 to 8 million"), ("Managed, Western standard", "about 10 million"),
                                                    ("Luxury", "about 15 million"), ("High-end", "20 million and up")])
             + '<p>Pool, garden and furniture come on top. So do the architect, the permits, and the power and water connections.</p>'
             + rows(None, [("A 2 to 3 bedroom villa", "8 to 14 months"), ("Keep back for surprises", "10% of the budget")])
             + '<p>The rainy season, about November to March, slows earthworks, concrete and roofing. Nyepi stops the island for a day, and ceremonies pause work.</p>'
             + '<p class="sm">Rough 2026 ranges. Get three quotes on the same drawings and the same list of materials, or you can&rsquo;t compare them.</p>'),

        page(head("Protect your money", 'Five rules for <span class="y">paying a builder</span>.')
             + lst([("Pay for finished work only", "Each payment after a stage you have seen, or your own person has seen. Never ahead."),
                    ("A priced list of everything (BOQ)", "Tied to the drawings. Re-measure the five most expensive lines yourself."),
                    ("Hold some back", "Often 5%, until the defects found after handover are fixed."),
                    ("Nothing verbal", "Every change in writing, priced before it is built."),
                    ("Your own eyes on site", "Someone paid by you, not by the builder. Photos every week.")])
             + '<p class="sm">And pay the company&rsquo;s account, the one named in the contract. Never a personal one.</p>'),

        page(head("My verdict", 'Should you <span class="y">build at all</span>?')
             + boxes([("Your first place in Bali", "I wouldn&rsquo;t build. Buy something finished, or from a builder whose finished villas you can walk through. Learn the island first."),
                      ("You live here, or will be here often", "Building can work. You get the design you want and a full lease from day one."),
                      ("You&rsquo;ll manage it from abroad", "Only with an independent project manager, paid by you, who signs off every payment.")])
             + '<p class="big" style="font-size:17px">Whatever you choose: the land check comes before the architect, and the stage list comes before the first payment.</p>'),

        last_page(T),
    ]


# ---------------------------------------------------------------- NEW: The Bali Case Files

def cases():
    """Ten real cases, each from a named news report or court record (SOURCES.md has every link). Nobody is named:
    private people, and the repo is public. Projects and developers are never named either."""
    T = "The Bali Case Files"
    P = '<p style="font-size:15px;line-height:1.5">'
    C = [
        ("The name on the paper", "$956,000, and his name isn&rsquo;t on the land.",
         P + "An American says he paid about $507,000 for land near the south coast and about $448,000 to build a five-bedroom villa on it. The certificate went in his wife&rsquo;s name, because a foreigner can&rsquo;t hold freehold. They divorced. In October 2026 he found the villa advertised for Rp 26 billion and went to court.</p>",
         "About $956,000 by his lawyers&rsquo; count, now in front of a judge. No ruling yet, and her side wasn&rsquo;t in the report.",
         "Hold your right in your own name: a lease, or a right of use. A marriage agreement helps, but it doesn&rsquo;t put your name on a certificate.",
         "NusaBali, 16 October 2026"),
        ("Paid in full, no papers", "Nine plots. Not one certificate.",
         P + "In 2006 a British investor paid Rp 37.5 billion for nine plots next to Canggu, through a company a lawyer was told to set up. The investor says none of the nine certificates ever arrived, and the money never came back. Two people were sentenced to three years. A third was cleared by the Supreme Court.</p>",
         "Rp 37.5 billion, about $4 million at the time. In August 2025 the investor filed a new police report, nineteen years on.",
         "Money moves at the notary, on the day the right moves to you. Never before. And the lawyer is yours alone, not shared with the seller.",
         "Warta Bali, 13 August 2025"),
        ("The lease the owner cancelled", "They won in three courts. They still can&rsquo;t get in.",
         P + "In 2019 a Ukrainian couple leased a shop in Ubud for ten years, at Rp 165 million a year, and added two floors as the contract allowed. In 2022, when tourists came back, the owner sent their builders away and said the lease was cancelled. The couple won at the district court, the high court and the Supreme Court.</p>",
         "The rent, the cost of two new floors, and no shop. The court ordered the ruling carried out on 1 October 2024. In December 2024 it still hadn&rsquo;t happened.",
         "Write the price of ending early into the lease, in rupiah, and have the whole family sign. A clear penalty gives an owner a reason not to try.",
         "Warta Bali, 15 December 2024"),
        ("The second-hand lease", "He bought a lease that wasn&rsquo;t the seller&rsquo;s to sell.",
         P + "In November 2020 a businessman from Java paid a Dutch villa owner in Sanur Rp 455 million to take over his lease, said to run until 2045. The land lease really ended in 2025. And two months earlier, the seller&rsquo;s partner had taken over the contract and was still living there.</p>",
         "Rp 455 million. The seller promised to pay it back at Rp 50 million a month and didn&rsquo;t. In July 2023 a Denpasar court gave him two years and three months.",
         "Read the original lease with the landowner, not the seller&rsquo;s copy. Check the end date and who holds it today. Get the landowner&rsquo;s consent at a notary before you pay.",
         "Coconuts Bali, 21 July 2023"),
        ("The land was already pledged", "Dozens of buyers. One certificate, sitting in a bank.",
         P + "Dozens of people paid for villas in one project on the Bukit. The villas weren&rsquo;t built. The buyers&rsquo; lawyers then found that the land certificate had been pledged to a bank in 2015, before any sale agreement was signed. Nobody had told the buyers.</p>",
         "The money they had paid, and villas that don&rsquo;t exist. In December 2019 the buyers went to Bali police. This is the buyers&rsquo; side, as reported.",
         "Before a deposit, your notary asks the land office one thing: is this certificate pledged to a bank? It takes days and costs almost nothing.",
         "iNews, January 2020"),
        ("The company went bankrupt", "A 30-year lease. The hotel went bust in year seven.",
         P + "In 2009 an Australian took a 30-year lease on a unit in a hotel being built in Legian. He used it for seven years. Then the company that owned the hotel was declared bankrupt, in 2017 and 2018, with debts that grew to Rp 28 billion. The owner says things of his were taken out of the unit.</p>",
         "23 years of a lease he already paid for. In December 2025 he was in court, arguing that a lease survives a change of owner.",
         "In any hotel or apartment building, ask what the company owes and whether the building is pledged. And have the contract say what happens to your unit if the company fails.",
         "Ultimo Paradiso, 4 December 2025"),
        ("Land nobody may build on", "48 buildings, one morning.",
         P + "On 21 July 2025 the demolition of 48 buildings began at Bingin Beach: villas, guesthouses, restaurants, some open for decades. They stood on state land on a cliff, without permits. Bali&rsquo;s governor came to watch. At least seven were run with foreign money behind an Indonesian name.</p>",
         "Everything that was built. There is no payout for a building that was never legal.",
         "Before you lease, get two things in writing: who owns the land, and what the zoning allows. A cliff, a beach or a riverbank has its own no-build line.",
         "Indonesia Expat, 24 July 2025; The Bali Sun, 23 July 2025"),
        ("Built on farmland", "A whole compound, closed for good.",
         P + "North of Ubud, a foreign-run compound of apartments, a co-working space and restaurants grew for years. The regency called its managers in twice in 2024. They couldn&rsquo;t show the basic permits. It was stopped in November 2024 and closed for good on 20 January 2025. The regency said the rice fields and farmland had to be given back.</p>",
         "The whole business was shut, and the land was to go back to farming.",
         "Buying into someone&rsquo;s project? Ask for the building approval (PBG) and the zoning letter for that exact plot. If they come &ldquo;later&rdquo;, so does your money.",
         "detikBali, 21 January 2025"),
        ("The road in", "The villagers closed the only road.",
         P + "A foreign investor leased 36 are of village land in Gianyar for 25 years. In July 2024 the villagers closed the road to it with a banner. Their problem wasn&rsquo;t the investor. It was their own former village board, which had signed the deal, and nobody could tell them what the rent was.</p>",
         "A project you can&rsquo;t reach. Two days later the banner was still up, and police were watching the road.",
         "Ask who owns the road and who really agreed to your lease. On village or temple land, the whole village has to know the deal, not only the board that signed.",
         "detikBali, 12 July 2024"),
        ("The builder", "Rp 9.2 billion paid. 22.5% built.",
         P + "A client paid more than Rp 9.2 billion in stages for a villa project near Ubud. When they checked the site in June 2024 it was about 22.5% built, and the contract time was nearly over. In May 2026 a court gave the contractor two years for fraud. The go-between who had brought the client in got two years too: 15% of every payment had come back to them in cash.</p>",
         "Most of Rp 9.2 billion, and two years.",
         "Each payment follows a finished stage, signed off by someone you pay. Whoever recommends the builder can&rsquo;t be the one who checks the work.",
         "Gianyar District Court via Dandapala, 15 May 2026"),
    ]
    pages = [
        cover(T, "Ten real cases of people who lost a home in Bali, or nearly did. What happened, what it cost, and the one check that would have stopped it.",
              photo("kai-walks-away-rice-path-mountains", "p")),
        page(head("Read this first", 'Nobody here was <span class="y">stupid</span>.')
             + '<p class="big">They were business owners, investors, couples. Each one missed a single check.</p>'
             '<p>These ten come from court reports and the Bali press. Every one is from a named report. Where a case is still open, I say so, and I say whose version it is.</p>'
             '<p>I left the names out. You don&rsquo;t need them. You need the check.</p>'
             + rows(("The ten", "Page"), [("The name on the paper", "3"), ("Paid in full, no papers", "4"), ("The lease the owner cancelled", "5"),
                                         ("The second-hand lease", "6"), ("The land was already pledged", "7"), ("The company went bankrupt", "8"),
                                         ("Land nobody may build on", "9"), ("Built on farmland", "10"), ("The road in", "11"), ("The builder", "12")])
),
    ]
    pages += [casefile(i + 1, c[0], c[1], c[2], c[3], c[4], c[5], len(C)) for i, c in enumerate(C)]
    pages += [
        page(head("And the water", 'The check nobody thinks of: <span class="y">the tap</span>.')
             + '<p>Not every loss is a court case. In autumn 2026, homes in Kutuh on the Bukit went more than three weeks without mains water. People paid about Rp 200,000 for a tanker every two or three days.</p>'
             '<p class="sm">Bali.live, 15 October 2026</p>'
             + do("The check", '<p style="font-size:13.5px">Ask where the water comes from: mains, a well with a permit, or a truck. Then ask a neighbour the same question.</p>')
             + '<div class="sep"></div>'
             + '<span class="k">And if someone dies</span>'
             + '<p>There is no court case to show you here, so this is the rule instead. A lease only passes to your family if the contract says it binds heirs. And land held in another person&rsquo;s name belongs, on paper, to that person&rsquo;s family when they die.</p>'
             + do("The check", '<p style="font-size:13.5px">Find the word &ldquo;heirs&rdquo; in your lease. If it isn&rsquo;t there, have it added before you sign.</p>')),
        page(head("All ten on one page", 'The <span class="y">checklist</span>.')
             + lst([("Whose name is on the certificate?", "Yours, or a right in your name. Nobody else&rsquo;s."),
                    ("Is the certificate pledged or disputed?", "Your notary asks the land office."),
                    ("What does the zoning allow?", "In writing, for the exact plot."),
                    ("Are the permits there today?", "PBG to build, SLF to use."),
                    ("Who owns the road, and where is the water from?", "Ask the neighbours too."),
                    ("What does the lease say about ending, extending, selling, heirs?", "Four clauses, with numbers."),
                    ("When does the money move?", "At the notary, or after finished work. Never ahead.")])
             + verdict('<p>I&rsquo;d walk away from any place that fails one of these. There is always another villa. There isn&rsquo;t always another $300,000.</p>', "My verdict")),
        last_page(T),
    ]
    return T, pages


# ---------------------------------------------------------------- NEW: What a Bali Villa Really Costs Per Year

def costs():
    T = "What a Bali Villa Really Costs Per Year"
    return T, [
        cover(T, "The bills that aren&rsquo;t in the brochure, with real numbers, and one page to work out your own.",
              photo("kai-villa-window-ricefield", "p")),

        page('<span class="k">Bali &middot; 1 January 2027</span>'
             '<p class="big">On New Year&rsquo;s Day, the minimum wage where most villas are goes from Rp 3.79 million a month to Rp 4.9 million.</p>'
             '<p>That is Badung: Canggu, Seminyak, Uluwatu, the whole Bukit. The province set the number in late 2026.</p>'
             '<p>A villa with two full-time staff pays 13 months of wages a year, because the holiday bonus is the law. So that one decision adds about Rp 29 million a year to the bill. Around $1,570.</p>'
             '<p>Nobody sends the owner a letter about it. It just shows up in the costs.</p>'
             '<p class="sm">Databoks (Katadata), 1 December 2026. The 2026 wage: Governor&rsquo;s decree 1021/03-M/HK/2025.</p>',
             "dark", top=photo("villa-pool-garden")),

        page(head("The lesson", 'The price is one number. <span class="y">The year is another.</span>')
             + '<p class="big">A yield table has two lines: what guests pay, and what the manager takes. A real year has about twelve.</p>'
             '<p>None of them is a scandal. A villa is a small hotel, and hotels have bills. The problem is only when you meet them after you bought.</p>'
             + do("Do this today",
                  '<p style="font-size:13.5px">For any villa you&rsquo;re offered, ask for <b>12 months of real bills and bank statements</b>. Not a projection. If it is new, ask for the same from the manager&rsquo;s nearest villa.</p>')
             + '<p>The next pages go through the year, line by line. Page 9 is a sheet you can fill in.</p>'),

        page(head("Line 1", 'The people: <span class="y">13 months</span> a year.')
             + rows(("Minimum wage, per month", "Rp"), [("Badung, 2026", "3.79 million"), ("Badung, from 1 January 2027", "4.9 million"), ("Denpasar, 2026", "3.50 million")])
             + '<p>On top of the wage come the holiday bonus (THR), one extra month&rsquo;s pay every year, and health and work insurance (BPJS). Both are the law, not a kindness.</p>'
             + do("Work it out",
                  '<p style="font-size:13.5px">One full-time person in Badung in 2027: Rp 4.9 million &times; 13 = <b>Rp 63.7 million a year</b>, about $3,460, before insurance.</p>')
             + '<p>A stand-alone villa often needs a housekeeper, a gardener and a pool person, full or part time. In a managed place the team is shared between many homes.</p>'),

        page(head("Lines 2 to 4", 'Power, water, <span class="y">internet</span>.')
             + rows(None, [("Power, per kWh (homes of 3,500 VA and up)", "Rp 1,699.53"), ("Internet, per month", "Rp 250,000 to 1 million"), ("Water by truck, when the mains fail", "about Rp 200,000 a load")])
             + '<p>The power price is set by the state and didn&rsquo;t move in 2026. What moves is how much you use. Air-con, a pool pump and a water pump run most of the day.</p>'
             + do("Work it out",
                  '<p style="font-size:13.5px">An example: 1,500 kWh in a month &times; Rp 1,699.53 = about <b>Rp 2.5 million</b>. Your real number is on the meter history. Ask for it.</p>')
             + '<p class="sm">Power: energy ministry figures for October to December 2026. Internet: an agency&rsquo;s price list from 2023, so check today&rsquo;s. Water truck: Kutuh, autumn 2026 (Bali.live).</p>'),

        page(head("Lines 5 to 7", 'Every booking gets <span class="y">cut three times</span>.')
             + rows(("Who", "Takes"), [("The platform (Airbnb)", "15.5%"), ("The platform (Booking.com)", "typically 15%"), ("The regency: tax on the stay", "10%"), ("The manager", "usually 15 to 25%")])
             + do("Work it out",
                  '<p style="font-size:13.5px">A guest pays 100. The platform keeps about 15. The regency&rsquo;s tax is 10. The manager takes 15 to 25% of what&rsquo;s left. So <b>roughly 37 to 44 of every 100 is gone</b> before staff, power or repairs.</p>')
             + '<p>Then your own tax on the rent: 10% for a tax resident, 20% for a non-resident. Ask your accountant which one you are.</p>'
             + '<p class="sm">Airbnb&rsquo;s own help pages. Booking.com&rsquo;s rate differs by contract. Manager fees differ too: ask what the percentage is taken from.</p>'),

        page(head("Lines 8 to 10", 'Upkeep, the village, <span class="y">the land tax</span>.')
             + boxes([("Upkeep", "Rain, salt and humidity wear a villa fast. One Bali agency tells owners to set aside 2 to 4% of the year&rsquo;s rental income for routine repairs alone. Big things, like a roof or a pool pump, come on top."),
                      ("The banjar", "Your village&rsquo;s own contribution. Each village sets it. Ask the neighbours what they pay."),
                      ("Land and building tax (PBB)", "By law it can&rsquo;t be more than 0.5% of the assessed value a year. Usually a small bill, but it is yours unless the lease says otherwise.")])
             + '<p class="sm">No number for villa insurance here: prices differ too much by building. Get a quote for your own.</p>'),

        page(head("The line nobody counts", 'Your lease is <span class="y">running down</span>.')
             + '<p class="big">A lease is a clock. Every year, one year of what you paid for is gone.</p>'
             + rows(("What you paid", "Gone every year"), [("$150,000 for 25 years", "$6,000"), ("$250,000 for 25 years", "$10,000"), ("$250,000 for 30 years", "$8,333"), ("$400,000 for 28 years", "$14,286")])
             + '<p>That is $10,000 a year on a $250,000 villa, and it is in no yield table. Your rent has to cover it before you have made anything.</p>'
             + verdict('<p>This is why I look at the years before I look at the pool. Five more years on the lease is worth more than a second living room.</p>')),

        page('<span class="k">Fill this in</span><h2 style="font-size:25px">Your villa, <span class="y">one year</span>.</h2>'
             + sheet([("Nights booked &times; average nightly price", "t"), ("&minus; Platform fee (about 15%)", ""), ("&minus; Regency tax on stays (10%)", ""),
                      ("&minus; Manager (15 to 25%)", ""), ("&minus; Staff: wage &times; 13 &times; people, plus BPJS", ""), ("&minus; Power: kWh &times; Rp 1,699.53 &times; 12", ""),
                      ("&minus; Water and internet", ""), ("&minus; Upkeep (2 to 4% of income, plus big repairs)", ""), ("&minus; Banjar and land tax", ""),
                      ("&minus; Your tax on the rent (10% or 20%)", ""), ("&minus; The lease: price &divide; years", ""), ("= What is really left", "t")])
             + '<p class="sm">Run it twice: once with the nights you&rsquo;re promised, once with half of them. Nightly prices across Bali fell about 12% in a year (AirDNA, July 2026).</p>'),

        page(head("My verdict", 'What I&rsquo;d do with <span class="y">these numbers</span>.')
             + boxes([("If it only works when it&rsquo;s full", "It doesn&rsquo;t work. I&rsquo;d want the sheet to stay positive at half the promised nights."),
                      ("If nobody can show you real bills", "Walk away, or price it as if every cost on this list is at the top of its range."),
                      ("If you want it simple", "Look at managed places where the staff, the pool and the garden are shared between many homes. You share those bills instead of carrying them alone."),
                      ("If you&rsquo;ll live in it", "Skip the yield talk. Add up lines 1 to 4 and 8 to 11. That is your real rent.")])
             + '<p class="big" style="font-size:17px">A villa that earns less than you hoped is fine. One that costs more than you knew is the one that hurts.</p>'),

        last_page(T),
    ]


GUIDES = {"areas": areas, "own": own, "visa": visa, "build": build_guide, "cases": cases, "costs": costs}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for slug in (args or GUIDES):
        title, pages = GUIDES[slug]()
        build(slug, title, pages, live="--live" in sys.argv)
