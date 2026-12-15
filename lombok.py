"""The Lombok guides of K4 @lombokoffscript (Kai, 15 Dec 2026: "Why does it say Bali Buyer's Kit? Why don't you
change it to Lombok?"). Same builder, form and look as the Bali kit (kit.py); the words, pictures and facts are Lombok's.

The kit's text is kit/lombok-en.md. Nothing under /lombok/ is in Google's index or the sitemap (build.NOINDEX_SECTIONS).

A new Lombok guide goes live in this order, or people get the Bali kit by email (it happened to the visa guide on 8 Dec):
  1. the PDF is online,
  2. its exact title has a line in TOPIC_PDF in apps-script/Code.gs, deployed to the website's deployment and tested,
  3. only then the link page points to it (KIT_LINKED below).

Where the kit's numbers come from (checked 15 Dec 2026):
- Old papers (girik, pipil) not proof since 2 Feb 2026: PP 18/2021; ATR/BPN via detik d-8231486, PwC Indonesia.
- Hak Pakai house in NTB: min Rp 3 billion, Kepmen ATR/BPN 1241/SK-HK.02/IX/2022 (table at hukumonline lt5715b58ae2a3a);
  max 2,000 m2, Permen ATR/BPN 18/2021 art. 186. $170,000 = Rp 3 billion at about Rp 17,500.
- Villa and homestay codes kept for Indonesian small businesses: Perpres 10/2021 as amended by 49/2021, Annex II (national).
- 34 certificates in the Sekaroh forest: Jakarta Post, 19 Oct 2016. Pink Beach lies in Sekaroh: Unram JBT journal.
- Gili Trawangan, 65 ha of the province, no private title: Suara NTB 19 Aug 2026; KPK in IDN Times 17 Aug 2024.
  Mains water stopped 2 Sept 2026: Pena NTB 7 Sept 2026 (whether it came back was not confirmed).
- Mandalika: state company ITDC holds the management right (HPL) over about 1,175 ha: Kompas 7 Oct 2024.
- Beach setback: 35 m from the highest tide quoted by Satpol PP Lombok Tengah, reportase7 11 Mar 2026; the 2011 plan's
  35 to 150 m and the Are Guling hearing: Lombok Post 31 Jul 2025; national 100 m: Perpres 51/2016. Sealed pool and
  terrace at Serangan, Selong Belanak: Suara NTB and detikBali 11 Mar 2026.
- 119 villas suspected of having no PBG (a provisional count): Koran Lombok 20 Feb 2026.
- Central Lombok's new plan 2025-2045 waiting for Jakarta: Inside Lombok and Lombok Fokus, 4 Dec 2026.
- Drought list (Kuta, Montong Ajan) and mains water in turns: Koran Lombok 20 and 21 Oct 2026.
- Senggigi hills, study of slope and environment: Suara NTB 7 Apr 2026. Sekotong certificates challenged: Lintas Jatim
  News 2 Nov 2026, Suara NTB 14 Jun 2025. 2018 earthquakes hit the north hardest: setkab.go.id, 10 Aug 2018.
- Land prices: lombokcompass.com (Aug 2026) and nourestates.com (Nov 2026), lowest to highest of the two.
- Worksheet: rate Rp 2,453,812 (two bedrooms) and 38.2% occupancy, AirROI Prabu, 12 months to Oct 2026, at its own
  Rp 17,136 per dollar; booking fee 15.5%, power/internet 5% and supplies 2% from the same page. 61% and $82: Airbtics
  Lombok South, Aug 2026. Staff Rp 5 m a month, upkeep Rp 50 m a year, insurance 0.5%: lombokinvestment.com's model.
  Price: two-bedroom leaseholds around Kuta listed at $168,000 (30 years) to $350,000 (35 years), Dec 2026.
"""

import kit as K

BRAND = "Lombok Off Script"
HOME = "/lombok/"
TAGLINE = "Straight answers on buying and building in Lombok."

# True: the email script's line for the kit is live and tested (15 Dec 2026, 14:33), so /lombok/ shows this kit first.
KIT_LINKED = True

KIT = dict(
    lang="en", src="lombok-en.md", brand=BRAND, alt="Lombok", where="lombok-kit", home=HOME,
    path="/lombok/buyers-kit/", doc=f"/kit/{K.TOKEN}/lombok-en/", pdf=f"/kit/{K.TOKEN}/lombok-buyers-kit-en.pdf",
    # Lower photos and tighter lines than the Bali kit, so a chapter doesn't spill three lines onto an empty page.
    css="""
<style>
.kd-body{font-size:.95rem;line-height:1.5}.kd-body p{margin:0 0 .62rem}.kd-body li{margin-bottom:.3rem}
.kd-body table{font-size:.8rem;line-height:1.35}.kd-body td,.kd-body th{padding:.42rem .6rem}
.kd-ph img{height:35mm}.kd-body .table-wrap{margin:.8rem 0}.kd-body .callout{font-size:.98rem;margin:.9rem 0}
.kd-body .kd-cta a{color:#fff}
</style>""",
    # The landing page: two photos in the strip, and the send button in the site's yellow. style.css gives every
    # .kit-btn the box's own dark colour, so without this it is white text on black (the Bali pages still are).
    page_css="""<style>
.kit-strip{grid-template-columns:1fr 1fr}
.kit-btn{background:var(--sun);color:var(--sun-ink)}.kit-btn:hover{background:#fff;color:var(--ink)}
.kit-land{padding-bottom:0}.foot{margin-top:2.5rem}
</style>
""",
    doc_wa="Hi Kai, I read the Lombok Buyer's Kit and I would like your help with a property.",
    # Web: Kai's own Lombok photos. PDF: his beach on the cover, free-licence Lombok photos above the chapters.
    web_cover="o:lombok-beach-loungers-empty",
    strip=["o:lombok-beach-loungers-empty", "o:lombok-mosque-rinjani-drone-a"],
    cover="/lombok-photos/cover.jpg",
    photos=["1564221937071-06f02e8c0ba8", "1605752660759-2db7b7de8fa9", "1704105677738-2bb9d2d8e8c1",
            "1581773683009-11e0e759e9ad", "/lombok-photos/rinjani.jpg", "1698267703889-06c41f9acba5",
            "1622916542207-68bc6f3149e4", "1542007618896-0e56c92d5591", "/lombok-photos/beach.jpg"],
    ui=dict(
        kicker="Free PDF", title="The Lombok Buyer's Kit",
        pitch="The 20 questions, 12 lease clauses and 15 red flags I go through before anyone signs in Lombok. "
              "And a worksheet that shows what a villa here really earns.",
        points=["The nine things every Lombok deal has to survive",
                "The documents to ask for, and what each one proves",
                "20 questions to ask before you pay a deposit",
                "12 clauses your lease needs",
                "15 red flags, from forest land to Gili Trawangan",
                "What a villa near Kuta really earns, and what land costs by area"],
        name="First name", email="Email", phone="WhatsApp number", btn="Send me the kit",
        fine="Free. Your details stay with me, never sold or shared.",
        done_h="Thank you.",
        # What really happens since 10 Dec 2026: a short email first, the PDF after a YES.
        mailed="I've sent you a short email. Reply YES to it and the kit comes straight back to you. "
               "If you can't see it, look in spam.",
        wa="Message me on WhatsApp",
        wa_msg="Hi Kai, I'm {name}. I just asked for the Lombok Buyer's Kit. Could you help me?",
        id_done="Message me on WhatsApp and I'll help you directly.",
        land_title="The Lombok Buyer's Kit: free PDF",
        land_desc="Free PDF: the documents, 20 questions, 12 lease clauses and 15 red flags to go through before you "
                  "sign for land or a villa in Lombok, and what a villa there really earns.",
        land_h="Check a Lombok property the way I do, before you sign.",
        land_p="The view sells the plot. The paperwork decides whether you can build on it, rent it out or sell it "
               "again. This is the order I check it in.",
        by="By Kai, Property Advisor"),
)


def nav(B):
    """The site's header with the Lombok name, back to the link page. No menu: it only leads to Bali pages."""
    return (f'<header class="masthead">\n<div class="wrap masthead-inner">\n'
            f'<a class="wordmark" href="{B.BASE}{HOME}"><span>Lombok</span> Off Script</a>\n</div>\n</header>')


def footer(B):
    return f"""<footer class="foot">
<div class="wrap foot-inner">
<div>
<p class="foot-mark">{BRAND}</p>
<p class="foot-note">{TAGLINE}</p>
<p class="foot-note"><a href="mailto:{B.EMAIL}">{B.EMAIL}</a></p>
</div>
<div class="foot-links">
<a href="{B.BASE}{HOME}">All Lombok guides</a>
<a href="{B.BASE}/about/">About Kai</a>
<a href="{B.BASE}/disclaimer/">Disclaimer</a>
<a href="{B.BASE}/privacy/">Privacy</a>
</div>
</div>
<div class="wrap foot-legal">
<p>General information, not legal or tax advice. Rules change often and each regency applies them in its own way. Check anything here with your own Indonesian notary, lawyer or tax consultant before you act on it.</p>
</div>
<script src="{B.BASE}/kit.js" defer></script><script src="{B.BASE}/dialpicker.js" defer></script>
</footer>
</body>
</html>"""


def build(B):
    """Writes the kit's landing page and the page its PDF is printed from (tools/make_pdfs.py)."""
    B.write(KIT["path"], K.landing(
        B, "en", head_fn=lambda t, d, p: B.head(t, d, p, card="lombok", site=BRAND),
        nav_html=nav(B), footer_html=footer(B), ed=KIT))
    B.write(KIT["doc"], K.doc_page(B, "en", ed=KIT))
