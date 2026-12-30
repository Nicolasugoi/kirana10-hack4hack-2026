#!/usr/bin/env python3
"""Build NicolasSetsky_Round1.pdf: page 1 answer sheet + board report (<=12 pp).
Requires reportlab. Numbers come from output/results.json (analysis.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / ".pylibs"))
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

R = json.loads(Path("output/results.json").read_text())
CH = Path("output/charts")
def _find_font(linux_path, mpl_name):
    p = Path(linux_path)
    if p.exists():
        return str(p)
    import matplotlib
    return str(Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf" / mpl_name)

pdfmetrics.registerFont(TTFont("DejaVu", _find_font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", _find_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold")

NAVY = colors.HexColor("#14335c"); TEAL = colors.HexColor("#0e7c7b")
RED = colors.HexColor("#c0392b"); LIGHT = colors.HexColor("#eef3f8")
ss = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("t", parent=ss["Title"], fontName="DejaVu-Bold",
                            fontSize=22, leading=26, textColor=NAVY, alignment=TA_LEFT),
    "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontName="DejaVu-Bold",
                         fontSize=14, leading=17, textColor=NAVY, spaceBefore=6, spaceAfter=6),
    "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontName="DejaVu-Bold",
                         fontSize=11, leading=14, textColor=TEAL, spaceBefore=8, spaceAfter=4),
    "body": ParagraphStyle("b", parent=ss["BodyText"], fontName="DejaVu",
                           fontSize=9.5, leading=13.5, spaceAfter=5),
    "small": ParagraphStyle("s", parent=ss["BodyText"], fontName="DejaVu",
                            fontSize=8, leading=10.5, textColor=colors.HexColor("#444444")),
    "cell": ParagraphStyle("c", parent=ss["BodyText"], fontName="DejaVu",
                           fontSize=8.5, leading=11),
    "cellb": ParagraphStyle("cb", parent=ss["BodyText"], fontName="DejaVu-Bold",
                            fontSize=8.5, leading=11),
}
P = lambda t, st="body": Paragraph(t, S[st])


def table(data, widths, header=True, align_right_from=1):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("FONTNAME", (0, 0), (-1, -1), "DejaVu"), ("FONTSIZE", (0, 0), (-1, -1), 8.5),
             ("LEADING", (0, 0), (-1, -1), 11), ("GRID", (0, 0), (-1, -1), 0.4,
              colors.HexColor("#b9c6d4")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
             ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), NAVY),
                  ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                  ("FONTNAME", (0, 0), (-1, 0), "DejaVu-Bold")]
    if align_right_from is not None:
        style.append(("ALIGN", (align_right_from, 0), (-1, -1), "RIGHT"))
    t.setStyle(TableStyle(style))
    return t


def img(name, w=170 * mm):
    from PIL import Image as PILImage
    p = CH / name
    iw, ih = PILImage.open(p).size
    return Image(str(p), width=w, height=w * ih / iw)


story = []

# ---------- Page 1: Answer sheet ----------
story += [P("Hack4Hack Analytics Challenge 2026 — Round 1", "h1"),
          P("Part A · Answer Sheet (40 marks)", "h2"),
          P("<b>Team name:</b> Nicolas Setsky &nbsp;&nbsp; <b>Team code:</b> "
            "<i>Solo entry — no team code issued</i> &nbsp;&nbsp; "
            "<b>Code link:</b> https://github.com/Nicolasugoi/kirana10-hack4hack-2026"),
          Spacer(1, 4 * mm)]
answers = [
    ["Q", "What to give", "Your answer"],
    ["A1", "Clean delivered orders (integer)", "473,660"],
    ["A2", "October 2026 net revenue (₹)", "₹24,441,777"],
    ["A3", "CM per order: Sep 2026 · Nov 2026 (₹)", "₹18.13 · −₹69.92"],
    ["A4", "July cohort size · 30-day repeat %", "7,297 · 71.50%"],
    ["A5", "Repeat % late first order · on-time first order", "58.52% · 71.75%"],
    ["A6", "store_id · first week above 25% (Monday)", "B03 · 2026-09-07"],
    ["A7", "rider_ids · accounts · ₹ refunded",
     "RD1598, RD6214, RD8567, RD9255 · 126 · ₹2,064,098"],
    ["A8", "Conv % v4.9 · v5.0 · within-city diff (pp) · better/worse",
     "10.227% · 7.731% · +0.736 pp · better"],
    ["A9", "% by existing customers · avg gmv Aug–Sep · Oct–Nov",
     "67.31% · ₹432.09 · ₹388.13"],
    ["A10", "CAC google · meta · referral · influencer · cheapest · most expensive",
     "₹224.82 · ₹181.06 · ₹115.74 · ₹3,711.42 · referral · influencer"],
]
story.append(table([[P(c, "cellb" if i == 0 else "cell") for c in row]
                    for i, row in enumerate(answers)],
                   [14 * mm, 72 * mm, 84 * mm], align_right_from=None))
story += [Spacer(1, 5 * mm),
          P("<b>Cleaning basis (all Part A):</b> exact duplicate rows removed; QA test "
            "accounts and lab store S000 removed; Pune stores P01–P03 amounts from "
            "15 Sep 2026 divided by 100 (new POS records paise — median GMV jumps "
            "₹390 → ₹34,500 overnight; refunds always rupees, untouched). All months "
            "IST. Clean delivered orders unless stated. Code reproduces every number "
            "from the raw CSVs.", "small"),
          PageBreak()]

# ---------- Report p1: executive summary ----------
story += [P("Kirana10: growing fast, losing money on every order", "title"),
          P("Board report for Ananya Rao, CEO · Round 1 · All figures clean data, IST, "
            "finance cost model. Kirana10 data is fictional/synthetic, generated for "
            "this challenge.", "small"), Spacer(1, 3 * mm),
          P("The short answer", "h1"),
          P("The growth is mostly real; the profit is not. Clean delivered GMV grew "
            "₹1.94 crore (Apr) → ₹3.53 crore (Nov), <b>+81.6%</b>, on 45,572 → 89,033 "
            "delivered orders. But contribution margin (CM) fell from <b>+₹29.78/order "
            "in April</b> and <b>+₹18.13 in September</b> to <b>−₹74.19 in October</b> "
            "and <b>−₹69.92 in November</b>. November alone lost <b>₹62.3 lakh</b> of "
            "contribution on 89,033 orders. One decision explains most of it: "
            "<b>FEST50</b>. It put a flat ₹150 discount on 55.6% of November orders, "
            "lifted average discount from ₹15.69 to ₹96.91 per order, and accounts for "
            "<b>−₹81.23 of the −₹88.05</b> September→November CM collapse. Two smaller "
            "leaks were already running before October: a <b>Hyderabad refund ring</b> "
            "(126 accounts, 4 riders, ₹20.6 lakh refunded since August) and "
            "<b>store B03</b>, late on 68.6% of November deliveries since the week of "
            "7 September. The new app is innocent: <b>v5.0 converts better than v4.9 "
            "in every city</b> (+0.736 pp weighted); the headline gap is rollout mix. "
            "And the most expensive marketing channel, <b>influencer at ₹3,711 per "
            "October signup — 32× referral</b> — buys customers who behave no better "
            "than anyone else's."),
          P("Verdicts at a glance", "h2")]
verdicts = [
    ["Question", "Verdict", "Number"],
    ["Trust the dashboard?", "Direction yes, level no. It counts cancelled, duplicate and test orders.",
     "Nov GMV overstated ₹17.6 lakh (+5.0%); orders +4,381"],
    ["Why did margin collapse?", "FEST50 discount, then smaller baskets. Refunds/rider are secondary in the bridge.",
     "−₹81.23 discount of −₹88.05 total"],
    ["Roll back app v5.0?", "No. Better within every city; Simpson's paradox from low-conversion cities first.",
     "+0.67 to +0.77 pp per city"],
    ["Hyderabad refunds 'noise'?", "No. Organised ring: 9 devices, 126 accounts, 4 riders.",
     "₹2,064,098; 74% of their orders refunded"],
    ["Next marketing rupee?", "Referral first (₹115.74 CAC), then meta/google. Stop influencer.",
     "Influencer ₹3,711.42, same quality"],
    ["Store operations?", "B03 broke in week of 7 Sep; every other store ≤6.7% late in Nov.",
     "B03 68.6% late, 17.8 min avg"],
]
story.append(table([[P(c, "cell") for c in row] for row in verdicts],
                   [38 * mm, 82 * mm, 50 * mm], align_right_from=None))
story += [Spacer(1, 3 * mm),
          P("<b>What to do Monday:</b> end or re-cap FEST50, freeze the refund ring, "
            "stop influencer spend, staff B03, finish the v5.0 rollout only after "
            "unit margin is positive again. Ranked plan with ₹ impact on page 12.", "body"),
          PageBreak()]

# ---------- p2 dashboard ----------
gap = R["B_dashboard"]["gap"]
story += [P("1 · Can we trust the dashboard?", "h1"),
          P("The dashboard says GMV grew ₹2.04 crore (Apr) → ₹3.70 crore (Nov), +81%. "
            "Rebuilding from the raw export, those two numbers reproduce <b>exactly</b> "
            "as the sum of GMV over <b>every row</b> in orders.csv — cancelled orders, "
            "ingestion duplicates, QA test accounts and the lab store included, with "
            "Pune's paise amounts already converted. So the dashboard is not inventing "
            "growth; it is counting things that are not sales. Clean delivered GMV is "
            "₹1.94 crore → ₹3.53 crore, <b>+81.6%</b>: the growth rate survives, the "
            "level is overstated by about 5% every month."),
          img("gmv_dashboard_clean.png"), Spacer(1, 2 * mm)]
rows = [["", "April 2026", "November 2026"],
        ["Dashboard GMV / orders", "₹20,400,902 / 47,886", "₹37,021,190 / 93,414"],
        ["− Cancelled orders", "−₹795,544 / −1,877", "−₹1,468,123 / −3,676"],
        ["− Exact duplicate rows (retries)", "−₹130,698 / −303", "−₹198,343 / −507"],
        ["− QA accounts + lab store S000", "−₹57,956 / −134", "−₹88,549 / −198"],
        ["= Clean delivered GMV / orders", "₹19,416,703 / 45,572", "₹35,266,176 / 89,033"],
        ["Overstatement", "₹984,199 (+5.1%)", "₹1,755,014 (+5.0%)"]]
story.append(table([[P(c, "cellb" if i in (0, 5) else "cell") for c in r]
                    for i, r in enumerate(rows)], [70 * mm, 50 * mm, 50 * mm]))
story += [Spacer(1, 3 * mm),
          P("<b>Confidence: high.</b> This is an exact tally: "
            "the lines are mutually exclusive (duplicates and test traffic removed "
            "before cancelled orders) and sum to the dashboard total (rounded to "
            "the nearest ₹). "
            "Cancellation rate is stable at ~4.0% of clean orders all eight months, "
            "so cancellations inflate the level, not the trend. Duplicates (2,886 "
            "exact rows over the period) and test traffic do the same. What the "
            "dashboard misses is that October's order surge "
            "(58,386 → 82,858 clean delivered, +41.9% in one month) was bought with "
            "discount, which GMV cannot see. GMV is before discount by definition; "
            "net revenue tells the story: ₹2.44 crore in October on ₹3.25 crore GMV. "
            "Section 9 separates how much of the +81.6% clean growth is durable "
            "versus rented by FEST50."),
          PageBreak()]

# ---------- p3 data problems ----------
story += [P("2 · Four data problems, priced", "h1"),
          P("<b>(a) Pune paise.</b> Stores P01–P03 switched POS on 15 September. From "
            "that morning every amount is 100×: median GMV ₹390 → ₹34,500, FEST50 "
            "discount cap ₹150 → 15,000, delivery fee ₹40 → 4,000. 21,321 orders are "
            "affected. Uncorrected, November GMV reads ₹39.94 crore — 11× reality. "
            "The dashboard evidently converts units (its ₹3.70 crore matches the "
            "converted total), but any analyst joining raw orders to refunds without "
            "the fix will conclude Pune is the whole company. Refunds were never "
            "converted and always record rupees, as the data team said."),
          P("<b>(b) Duplicates.</b> 2,886 exact duplicate rows (0.58% of the export), "
            "spread across all months — the ingestion retries the engineers 'think "
            "are fine'. November: 507 rows, ₹198,343 of phantom GMV. They also "
            "double-count refunds if refunds are joined before deduplication."),
          P("<b>(c) Test traffic.</b> 240 QA accounts placed 2,532 orders; lab store "
            "S000 took 1,774 of them, the rest hit real Bengaluru stores B01/B02/B04 "
            "with coupon TESTFREE. November impact is small (198 orders, ₹88,549) "
            "but it contaminates store-level conversion and coupon reports for B01, "
            "B02 and B04 if not removed."),
          P("<b>(d) Timezone.</b> All timestamps are UTC; the business reports IST. "
            "Orders between 18:30–24:00 UTC (00:00–05:30 IST, 4.54% of daily "
            "orders) belong to the next IST day. Across the eight month boundaries "
            "626 clean delivered orders (0.13%) jump month between UTC and IST — "
            "137 orders / ₹50,937 GMV at Oct→Nov and 77 / ₹29,027 at Sep→Oct. "
            "On UTC months, October net revenue is overstated by ₹16,723 (+0.07%) "
            "and November GMV understated by ₹50,937 (−0.14%). Every number in "
            "this report uses IST months and Monday-start weeks."),
          P("None of these four explains the margin collapse. Once Pune paise is "
            "converted, duplicates and test traffic add only 0.8% (₹286,892) to "
            "November GMV, while cancelled orders account for the other 4.2% "
            "(₹1,468,123) of the 5.0% overstatement. UTC-to-IST conversion "
            "shifts a further −₹50,937 (−0.14%). They matter because each one "
            "silently corrupts a "
            "different downstream decision: Pune unit economics, refund joins, "
            "Bengaluru store scorecards, and month-end finance closes. Fixes are "
            "simple pipeline guards: deduplicate by order_id on load, flag 100× "
            "store-level amount jumps, exclude QA/S000 from reporting views, and "
            "convert timestamps to IST at ingestion. The engineering work takes "
            "days and settles boardroom debates over whose numbers are right."),
          P("Clean data reveals a business cliff, not a data artefact", "h2"),
          img("cm_monthly.png"),
          P("CM per order was already eroding before FEST50 — ₹29.78 (Apr) → ₹18.13 "
            "(Sep) — as WELCOME100 volume grew and the refund ring started in August.", "small"),
          PageBreak()]

# ---------- p4 bridge ----------
story += [P("3 · The margin bridge: September → November", "h1"),
          P("CM per clean delivered order fell <b>₹18.13 → −₹69.92</b>, a collapse of "
            "<b>₹88.05</b>. The waterfall below is an exact decomposition of the "
            "finance cost model — every bar is a difference of monthly means, "
            "summing to −₹88.05 with no residual."),
          img("bridge.png"), Spacer(1, 2 * mm)]
b = R["B_bridge"]
U = lambda x: x.replace("-", "−")
rows = [["Component (₹/order)", "Sep", "Nov", "Change"],
        ["GMV (basket)", U(f"{b['sep']['gmv']:.2f}"), U(f"{b['nov']['gmv']:.2f}"), U(f"{b['delta']['gmv']:+.2f}")],
        ["Discount", U(f"{b['sep']['discount']:.2f}"), U(f"{b['nov']['discount']:.2f}"), U(f"{b['delta']['discount']:+.2f}")],
        ["Delivery fee", U(f"{b['sep']['delivery_fee']:.2f}"), U(f"{b['nov']['delivery_fee']:.2f}"), U(f"{b['delta']['delivery_fee']:+.2f}")],
        ["COGS (76% of GMV)", U(f"{b['sep']['cogs']:.2f}"), U(f"{b['nov']['cogs']:.2f}"), U(f"{b['delta']['cogs']:+.2f}")],
        ["Rider payout", U(f"{b['sep']['rider']:.2f}"), U(f"{b['nov']['rider']:.2f}"), U(f"{b['delta']['rider']:+.2f}")],
        ["Packaging", "−6.00", "−6.00", "0.00"],
        ["Payment gateway", U(f"{b['sep']['gateway']:.2f}"), U(f"{b['nov']['gateway']:.2f}"), U(f"{b['delta']['gateway']:+.2f}")],
        ["Refunds", U(f"{b['sep']['refunds']:.2f}"), U(f"{b['nov']['refunds']:.2f}"), U(f"{b['delta']['refunds']:+.2f}")],
        ["<b>Contribution margin</b>", "<b>18.13</b>", "<b>−69.92</b>", "<b>−88.05</b>"]]
story.append(table([[P(c, "cell") for c in r] for r in rows],
                   [62 * mm, 36 * mm, 36 * mm, 36 * mm]))
story += [Spacer(1, 3 * mm),
          P("<b>Reading it:</b> discount is 92% of the collapse (−₹81.23). Baskets "
            "shrank ₹430.54 → ₹396.10 (−₹34.44 GMV), partly offset by lower COGS "
            "(+₹26.17), net −₹8.27 — customers split baskets to reuse the coupon "
            "(section 4). Slower delivery cost −₹1.44 (10.53 → 11.49 minutes, B03 "
            "plus volume). Refunds <i>improved</i> +₹1.66 per order only because "
            "FEST50 volume diluted a ring that was still taking ₹6.5 lakh in "
            "November; in level terms refunds are −₹10.29 on every November order. "
            "Gateway +₹1.72 is mechanical (1.8% of a smaller net revenue). Delivery "
            "fee fell −₹0.49 because FEST50's ₹299 minimum basket meant no FEST50 "
            "order paid the ₹25/₹40 small-basket fee charged under ₹199."),
          PageBreak()]

# ---------- p5 FEST50 ----------
story += [P("4 · Verdict: FEST50 bought orders at a loss", "h1"),
          img("fest50.png"), Spacer(1, 2 * mm),
          P("FEST50 ran from 1 October: nominally 50% off, in practice a <b>flat "
            "₹150</b> on essentially every redemption (mean discount ₹150.00 in both "
            "months; every redemption hits the ₹150 cap). It was used on <b>46,773 October orders "
            "(56.4%)</b> and <b>49,504 November orders (55.6%)</b>. Total discount "
            "given: <b>₹1.44 crore</b> in two months. A FEST50 order loses "
            "<b>₹122.35 (Oct)</b> and <b>₹118.76 (Nov)</b> of contribution; a "
            "no-coupon November order makes +₹14.85. The campaign did not need to be "
            "this deep to work: at September's discount level November CM would have "
            "been roughly +₹10/order instead of −₹70 (after 1.8% gateway on the "
            "recovered net revenue; +₹18 if baskets also recover to September size)."),
          P("<b>Who used it?</b> Existing customers. <b>67.31%</b> of FEST50 orders "
            "came from customers who had already ordered before 1 October — people "
            "Kirana10 did not need to buy. Those customers' average basket fell from "
            "<b>₹432.09 (Aug–Sep) to ₹388.13 (Oct–Nov)</b>, −10.2%, while their order "
            "count spiked in October (54,096 orders from 17,799 active customers) "
            "then fell back in November (39,849 from 14,210). That is basket "
            "splitting and pull-forward, not new demand: the same households "
            "ordering smaller, more often, at ₹150 off each time. Items per order "
            "fell 4.86 (Sep) → 4.47 (Nov) company-wide."),
          P("<b>Did it at least recruit?</b> New customers (first order Oct–Nov) "
            "placed 74,882 orders at CM −₹57.5 each: 42.0% on FEST50 (34.9% in "
            "October, 46.0% in November), 31.9% on WELCOME100, 24.0% with no "
            "coupon and 2.1% on SAVE30. WELCOME100 is itself loss-making "
            "(−₹57.51/order in "
            "November, ₹93.18 average discount on 12,167 orders). October signups "
            "generated −₹214 to −₹225 of CM per signup by 30 November across every "
            "channel. Acquisition at negative unit margin is not an investment "
            "unless retention later repays it, and the customers FEST50 'recruited' "
            "were two-thirds already yours."),
          P("<b>Verdict: end FEST50 in current form.</b> Confidence high — the "
            "discount is directly observed, not inferred. If a festive mechanic is "
            "needed, cap it at ₹50 with a ₹499 minimum basket so it rewards larger "
            "baskets instead of splitting, and exclude customers who ordered in the "
            "prior 30 days. Expected CM improvement versus November: ending FEST50 outright "
            "gains <b>₹69–73 lakh/month</b> if 0–30% of FEST50 orders vanish; "
            "replacing it with a flat ₹50 cap alone gains <b>₹49–52 lakh/month</b> "
            "on the same volume response. At current baskets that cap still "
            "loses ₹12/order excluding the fraud ring, which is why the ₹499 "
            "minimum basket matters: at a ₹499 basket the capped order turns "
            "CM-positive (~+₹6/order at the ₹499 floor, and ~+₹41/order across "
            "actual ₹499+ baskets). "
            "Losing a non-ring FEST50 order saves ₹110.65 versus "
            "November, but forfeits the ~₹37/order it would make at full price, "
            "so retention still beats churn — the saving is large either way."),
          PageBreak()]

# ---------- p6 ring ----------
story += [P("5 · Verdict: Hyderabad refunds are an organised ring", "h1"),
          img("refunds.png"), Spacer(1, 2 * mm),
          P("Ops is wrong: this is not noise. <b>126 customer accounts</b>, created "
            "August–September 2026 in Hyderabad (pincodes 500032/500081), share just "
            "<b>9 device_ids</b> — 5 to 22 accounts per device, where normal accounts "
            "almost never share (the only other device with 5+ accounts has zero "
            "refunds). They order only from stores H02/H03, baskets average ~₹740 "
            "against ~₹410 normal, and <b>74% of their 4,194 delivered orders were "
            "refunded</b>, always reason 'item_missing', averaging <b>₹661 — 88% of "
            "basket value</b>. Everyone else: 2.9% of orders refunded, ₹111 average, "
            "spread across five reasons. Total refunded to the ring: "
            "<b>₹2,064,098</b> (Aug ₹1.90L, Sep ₹5.07L, Oct ₹7.15L, Nov ₹6.51L)."),
          P("<b>Inside help:</b> 84% of ring orders (3,538 of 4,194) were delivered "
            "by four riders — <b>RD1598, RD6214, RD8567, RD9255</b> — who handle only "
            "15% of other H02/H03 orders. Each of the four shows a 27–29% refund "
            "rate on ~2,500 deliveries; the next-highest rider anywhere is ~5%. "
            "Whether the riders collude or dispatch is being gamed, the routing is "
            "not chance. Their CM including refunds: the ring's orders lost "
            "₹6.56 lakh in November alone, and H02/H03 show CM of −₹132/−₹126 per "
            "order against −₹58 to −₹75 at every other store."),
          P("<b>Verdict: freeze first, investigate second.</b> Block the 126 accounts "
            "and 9 devices, suspend the four riders from H02/H03 pending review, and "
            "cap 'item_missing' refunds above ₹300 without photo evidence. Saving at "
            "November run-rate: <b>~₹6.56 lakh/month</b> in total CM — the ring's "
            "November orders took ₹8.88 lakh net revenue against ₹7.99 lakh COGS "
            "and ₹0.93 lakh rider/packaging/gateway (CM ≈ −₹0.05 lakh before "
            "refunds), so the ₹6.51 lakh of refunds is essentially the whole loss; "
            "do not add COGS and rider on top. Confidence: very "
            "high on the accounts (device sharing + refund signature is unambiguous); "
            "high on rider involvement, though the mechanism — collusion vs dispatch "
            "manipulation — needs ops/HR to establish before disciplinary action."),
          PageBreak()]

# ---------- p7 app ----------
story += [P("6 · Verdict: do not roll back app v5.0", "h1"),
          P("Headline conversion, 1 Sep–30 Nov: <b>v4.9 10.227%</b> (1,312,093 orders / "
            "12,830,056 sessions) vs <b>v5.0 7.731%</b> (385,139 / 4,981,769). The "
            "product team is seeing a Simpson's paradox: v5.0 launched on "
            "1 September in Jaipur, Lucknow and Pune — our three lowest-converting "
            "cities (4–7%) — and only reached Bengaluru, Delhi, Hyderabad and Mumbai "
            "(10–12%) on 15 October. Within <b>every</b> city, v5.0 converts better:"),
          img("app.png"), Spacer(1, 2 * mm),
          P("Weighted by each city's v5.0 sessions, v5.0 is <b>+0.736 percentage "
            "points</b> better — about +7% relative. The city effects are tightly "
            "clustered (+0.67 to +0.77 pp) across 17.8 million sessions — "
            "consistent with a real product gain. Caveat: this is "
            "observational — within a city, early adopters may differ — but the "
            "consistency across seven cities and the staggered rollout make a "
            "harmful v5.0 very unlikely. Confidence: high."),
          P("<b>Value, sequenced correctly:</b> November still had 4.02 million v4.9 "
            "sessions, but session counts cannot be multiplied into orders: the app "
            "file records 600,344 orders_placed in November against 89,033 clean "
            "delivered orders (6.7× — conversion questions only, per the data "
            "team). Rescaled to orders.csv by city v4.9 share and relative "
            "conversion uplift, finishing the rollout adds <b>~4,200 orders/month "
            "(+4.7%)</b> at November scale, ~3,100 at a post-FEST50 baseline of "
            "~65,000. At November's CM of −₹69.92, those extra orders <i>lose</i> "
            "~₹2.9 lakh/month — more volume currently destroys value. "
            "At a restored CM of +₹25/order the same rollout is worth "
            "<b>~₹1.0 lakh/month</b> (~₹0.75 lakh at 65,000 orders). Finish the "
            "rollout, but after the discount "
            "fix, and judge the app team on within-city conversion, never the "
            "blended headline during a staggered launch."),
          PageBreak()]

# ---------- p8 stores ----------
story += [P("7 · Store operations: one broken store, one expensive lesson", "h1"),
          img("b03.png"), Spacer(1, 2 * mm),
          P("<b>B03 (Bengaluru)</b> was a normal store until the week of "
            "<b>7 September 2026</b>: late share ~3%, average delivery 10.4 minutes. "
            "That week it jumped to 55.7% late and 16.8 minutes, and it has stayed "
            "broken — <b>68.6% late in November</b> (2,128 of 3,102 orders), 17.8 "
            "minutes average, against ≤6.7% late at every other store. Nothing about "
            "demand changed: B03 volume is flat (~700 orders/week all year). What "
            "stands out is staffing: B03 has <b>7 pickers, the fewest of any store</b> "
            "(next lowest 9; median 13), on 2,800 sq ft. Our picker headcount "
            "snapshot is today's figure with no history, so we cannot prove pickers were cut in "
            "September — but a step-change in one week with flat volume is a "
            "capacity or process break, not demand. Direct cost is small "
            "(~₹9.70/order extra rider time ≈ ₹30,000/month); the real cost is "
            "retention, below. <b>Fix: audit B03 staffing/process this week; "
            "restore to ~12 pickers or cut its catchment.</b>"),
          P("<b>Lateness destroys repeat.</b> Customers whose first delivered order "
            "(Apr–Aug cohort) was late repeat within 30 days at <b>58.52%</b>, versus "
            "<b>71.75%</b> if it was on time — a <b>13.2 pp</b> gap on a cohort where "
            "the July baseline repeat rate is 71.50% (7,297 customers). Every late "
            "first order therefore costs roughly 0.13 of a repeat customer. "
            "B03's 2,128 late November orders include 437 late first orders (of "
            "630 first orders at B03), i.e. ~58 new customers lost to repeat each "
            "month. Repeat orders are hurt too: Apr–Aug repeat orders (a customer's second order or later) that "
            "were late reorder within 30 days at 66.82% versus 81.27% on time "
            "(−14.5 pp), and 829 further unique B03 customers took a late repeat "
            "order in November. Fixing B03 therefore protects roughly "
            "<b>170–180 unique customer relationships a month</b> in its "
            "catchment — worth far more than the rider minutes, once "
            "margin is positive. Confidence: high on the gap (large cohort, "
            "consistent definition); the causal share is likely most of it, since "
            "lateness here is store-driven, not customer-chosen."),
          P("One spike is not B03: July late share jumped to 5.40% (Jun 3.08%, Aug "
            "3.11%) because all five Mumbai stores ran 12.6–15.1% late that month "
            "— a city-wide disruption that self-resolved in August, unlike B03's "
            "persistent internal break. Elsewhere operations are stable: promised-15 share flat at ~15%, "
            "cancellation ~4.0%, delivery minutes outside B03 ~11.3 in November versus "
            "10.3 in April — mild volume pressure from FEST50, worth watching if "
            "discount-driven volume returns."),
          PageBreak()]

# ---------- p9 marketing ----------
story += [P("8 · Where the next marketing rupee goes", "h1"),
          img("cac.png"), Spacer(1, 2 * mm),
          P("October CAC (spend ÷ October signups credited to the channel): "
            "<b>referral ₹115.74</b> (₹229,638 / 1,984), <b>meta_ads ₹181.06</b> "
            "(₹431,819 / 2,385), <b>google_ads ₹224.82</b> (₹641,183 / 2,852), "
            "<b>influencer ₹3,711.42</b> (₹961,258 / 259). Influencer launched in "
            "September, spent ₹15.9 lakh over Sep–Nov for 728 signups, and October "
            "was its biggest month. The customers are indistinguishable: October "
            "signups placed 3.74–3.91 orders each by 30 November and generated "
            "−₹214 to −₹225 CM per signup <b>regardless of channel</b> — influencer "
            "customers are not better, they are just 16–32× more expensive. "
            "Confidence: high; spend and signups are directly counted, and quality "
            "parity holds across all four channels."),
          P("<b>No brand halo either.</b> October influencer spend rose 3.5× over "
            "September to ₹9.61 lakh, 85% of it in Bengaluru (₹2.86L), Delhi "
            "(₹2.70L) and Mumbai (₹2.59L), where CAC hit ₹5,197–₹5,735 against "
            "₹1,311–₹1,439 in the other four cities. Yet organic signups grew "
            "only +39% Sep→Oct in those three cities (2,178 → 3,028 organic signups) "
            "versus +44% elsewhere (1,228 → 1,771) — no "
            "measurable halo lift to justify the premium."),
          P("<b>Channel quality before FEST50 tells the same story.</b> For "
            "Apr–Aug signups (orders through September), referral CM/order "
            "looked worst at ₹14.99 versus google_ads ₹22.21 — but 58 of the "
            "126 refund-ring accounts (46%) had registered via referral. "
            "Removing the ring, all four Apr–Aug channels (google, meta, "
            "referral, organic) are near-identical: 30-day repeat 71.1–71.3% "
            "and CM/customer ₹115–₹118. Keep referral first, "
            "but add per-device signup limits when scaling it, or the ring re-enters "
            "through the cheapest door."),
          P("<b>Verdict:</b> stop influencer now (saves ₹3.6–9.6 lakh/month at "
            "Sep–Nov run-rates). Put the next rupee into referral, then meta, then "
            "google — in that order — but only once CM per order is positive; at "
            "−₹69.92, every acquired customer who orders destroys value, so the "
            "correct October marketing budget was close to zero. One caveat: "
            "channel attribution is last-touch credit as recorded by marketing; if "
            "influencer spend is really brand spend, judge it as brand spend with "
            "brand metrics, not as acquisition."),
          P("Also note the quiet leak beside FEST50: <b>WELCOME100</b> cost ₹93.18 "
            "average discount on 12,167 November orders (CM −₹57.51 each). It is "
            "properly first-order-only (63,925 customers, one use each; no "
            "standalone abuse outside the Hyderabad ring, where 123 of 126 "
            "accounts used it once each), but at current basket sizes it cannot "
            "pay back. Capping at ₹50 with a minimum basket saves ~₹5.2 "
            "lakh/month at November volume (₹5.25 lakh discount, ₹5.19 lakh "
            "after gateway); pausing outright saves ₹11.3 lakh of discount, "
            "≈₹7.0 lakh of CM if those first orders vanish entirely."),
          PageBreak()]

# ---------- p10 growth quality ----------
story += [P("9 · How much growth is real — and what kind?", "h1"),
          P("Clean delivered orders: 45,572 (Apr) → 46,042 (Jun) → 55,624 (Aug) → "
            "58,386 (Sep) → 82,858 (Oct) → <b>89,033 (Nov)</b>. "
            "April–September growth (+28% orders) came with new stores (L02 Jun, "
            "M05 Jul, B05 Aug, H04 Sep) and steady signup growth, at positive but "
            "eroding CM. October's +41.9% jump is FEST50. November's further +7.5% "
            "is FEST50 plus new-customer WELCOME100 volume. Active customers rose "
            "18,075 → 34,998 and orders per active customer spiked in October "
            "(2.24 → 2.63; 2.90 among existing customers) from FEST50 basket-"
            "splitting before slipping back in November (2.54), while basket size "
            "(₹431 → ₹396) and net revenue per order (₹417 → ₹301) fell."),
          table([[P(c, "cellb" if i == 0 else "cell") for c in r] for i, r in enumerate([
              ["Growth decomposition", "Orders/mo", "Clean GMV", "CM/mo"],
              ["Apr 2026 base (21 stores)", "45,572", "₹1.94 cr", "+₹13.6L"],
              ["Sep 2026: +4 stores, organic base", "58,386", "₹2.51 cr", "+₹10.6L"],
              ["Oct–Nov total (incl. FEST50/WELCOME100 surge)", "82,858 → 89,033", "₹3.25 → 3.53 cr", "−₹61.5L → −₹62.3L"],
          ])], [62 * mm, 36 * mm, 36 * mm, 36 * mm]),
          Spacer(1, 3 * mm),
          P("So: the <i>customer base</i> growth is real; the <i>order</i> growth "
            "since October is substantially rented. If FEST50 ends, expect orders to "
            "fall back toward 60–70k/month initially — that is the honest baseline "
            "to plan capacity and marketing against, and at positive CM it is worth "
            "more than 89k loss-making orders. September's economics (58,386 orders "
            "× ₹18.13 = ₹10.6 lakh CM) beat November's (89,033 × −₹69.92 = "
            "−₹62.3 lakh) by ₹72.9 lakh in a single month."),
          P("<b>What we did not find:</b> no standalone WELCOME100 abuse outside "
            "the Hyderabad ring (123 of its 126 accounts used it, ₹12,300; strictly "
            "one use per account), "
            "no SAVE30 anomaly, no cancellation spike, no payment-mix shift (COD "
            "flat ~17.7%), no second broken store, no second refund ring (next "
            "device cluster is a 7-account household with zero refunds). The "
            "problems are few, large and fixable."),
          P("<b>Limits:</b> CM uses finance's cost model (COGS 76% of GMV etc.), not "
            "audited costs; picker history is unavailable, so B03's cause is "
            "inferred; app and lateness effects are observational, though both have "
            "staggered/store-driven variation supporting causality; marketing credit "
            "is last-touch."),
          PageBreak()]

# ---------- p11 plan ----------
story += [P("10 · The 90-day plan, ranked by priority", "h1")]
plan = [
    ["#", "Action (owner)", "Monthly ₹ impact*", "Measure"],
    ["1", "<b>End FEST50 as-is.</b> Replace with ≤₹50 cap, ₹499 min basket, "
          "exclude ordered-in-last-30-days. (Growth/Finance)",
     "+₹49–52L CM (₹50 cap) to +₹69–73L CM (end it)",
     "Discount/order back under ₹25; CM/order weekly; orders vs 60–70k baseline"],
    ["2", "<b>Freeze refund ring.</b> Block 126 accounts + 9 devices; suspend "
          "RD1598/RD6214/RD8567/RD9255 from H02/H03 pending review; photo "
          "evidence for item_missing >₹300. (Ops/Trust)",
     "+~₹6.6L CM (ring blocked)",
     "H02/H03 refund rate → ~3%; ring-device orders = 0"],
    ["3", "<b>Stop influencer; cap WELCOME100 at ₹50 + min basket.</b> "
          "Reallocate to referral/meta only after CM > 0. (Marketing)",
     "+₹3.6–9.6L opex (below CM) + ~₹5.2L CM (in CM)",
     "CAC by channel monthly; CM per signup cohort"],
    ["4", "<b>Fix B03.</b> Audit staffing/process; restore ~12 pickers or shrink "
          "catchment; promise 15 min until late <10%. (Ops)",
     "+~₹0.3L direct; ~170–180 customers/mo protected",
     "B03 late share weekly → <10%, then ~3%"],
    ["5", "<b>Finish v5.0 rollout — after margin fix.</b> Judge on within-city "
          "conversion. Fix dashboard guards (deduplication, QA/S000, cancelled, paise "
          "unit check, IST) in parallel. (Product/Data)",
     "+~₹1.0L CM at +₹25/order (negative until then)",
     "Within-city conversion +0.7 pp held; dashboard = clean GMV"],
]
story.append(table([[P(c, "cell") for c in r] for r in plan],
                   [8 * mm, 72 * mm, 42 * mm, 48 * mm], align_right_from=None))
story += [Spacer(1, 3 * mm),
          P("*Impacts are versus November run-rate and overlap (e.g. ending FEST50 "
            "shrinks the base other savings apply to); do not sum the top ends. "
            "Combined simulation on November orders: ending FEST50 (action 1) + "
            "freezing the ring (+₹6.56L, in CM) + capping WELCOME100 at ₹50 "
            "(+₹5.19L, in CM) moves CM from −₹62.3 lakh to <b>+₹15.7L to "
            "+₹21.0L/month (+₹21–24/order)</b> if 30% to 0% of FEST50 orders "
            "vanish; even if 50% vanish, CM stays +₹12.1L. Stopping influencer "
            "adds a further ₹3.6–9.6L/month of marketing opex saving below the "
            "CM line, not counted above.", "small"),
          P("<b>Sequence:</b> Week 1: actions 1–3 decisions and B03 audit; Weeks "
            "2–4: new coupon rules live, ring investigation, dashboard guards; "
            "Month 2: v5.0 rollout completes, referral programme scaled with CAC "
            "guardrail (pause any channel above ₹250 CAC); Month 3: re-test a "
            "capped festive mechanic as a controlled experiment (holdout cities, "
            "CM/order as primary metric, not GMV). <b>Guardrail for every growth "
            "decision until CM/order is positive for four straight weeks: no "
            "campaign whose expected discount exceeds ₹25/order.</b>"),
          PageBreak()]

# ---------- p12 appendix ----------
story += [P("Appendix · Method and reproducibility", "h1"),
          P("<b>Cleaning.</b> Exact duplicate rows removed (2,886). QA accounts "
            "(customer_id prefix QA; 240 accounts, 2,532 orders) removed, "
            "including lab store S000's 1,774 orders, which are a subset of the "
            "QA total, not additive. Pune P01–P03 amounts from 15 Sep 2026 IST "
            "divided by 100 (21,321 orders; evidence in section 2). These counts "
            "are totals after deduplication including cancelled orders; delivered-only "
            "they are 2,434 QA (1,710 S000) and 20,514 Pune paise orders. Refunds "
            "untouched (always rupees). All months IST; weeks Monday-start; 'late' = "
            "delivered > promised + 5. Clean delivered orders: 473,660."),
          P("<b>Margin.</b> Finance cost model exactly as specified: net revenue "
            "(GMV − discount + delivery fee) − 76% GMV − (₹32 + ₹1.50×minutes) − ₹6 "
            "− 1.8% gateway on UPI/card − refunds on the order (order's month). "
            "Cancelled orders excluded."),
          P("<b>Cohorts.</b> Repeat = next clean delivered order ≤720 hours after "
            "first; signup on/after 1 Apr 2026 IST. July cohort 7,297, repeat "
            "71.50%. Apr–Aug first-order cohort: late 58.52% vs on-time 71.75%."),
          P("<b>Ring detection.</b> Device-sharing screen (≥5 accounts/device) → "
            "refund-rate and amount signature → rider routing concentration. "
            "126 accounts, 9 devices, riders RD1598/RD6214/RD8567/RD9255, "
            "₹2,064,098 refunded. Thresholds are far from any normal account "
            "(next-highest refund total outside the ring is ~₹1,000)."),
          P("<b>App.</b> app_sessions_daily only, Sep–Nov, conversion = "
            "orders_placed/sessions; within-city differences weighted by v5.0 "
            "sessions (+0.736 pp). Rollout: Jaipur/Lucknow/Pune 1 Sep, other cities "
            "15 Oct."),
          P("<b>Code.</b> analysis.py reproduces Part A and every Part B metric from "
            "the raw CSVs and writes output/results.json; make_charts.py and "
            "make_report.py rebuild the charts and this PDF. Assumptions are stated "
            "in code comments. Data is fictional/synthetic, generated for this "
            "challenge; no external data used."),
          Spacer(1, 4 * mm),
          P("— Nicolas Setsky (solo entry)", "body")]

doc = SimpleDocTemplate("output/NicolasSetsky_Round1.pdf", pagesize=A4,
                        leftMargin=15 * mm, rightMargin=15 * mm,
                        topMargin=14 * mm, bottomMargin=14 * mm,
                        title="Kirana10 Board Report — Hack4Hack Round 1",
                        author="Nicolas Setsky")


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("DejaVu", 7.5); canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(15 * mm, 9 * mm,
                      "Hack4Hack Analytics Challenge 2026 · Round 1 · Kirana10 (fictional data)")
    canvas.drawRightString(195 * mm, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("built output/NicolasSetsky_Round1.pdf")
