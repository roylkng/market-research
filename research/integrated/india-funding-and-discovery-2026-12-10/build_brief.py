"""Build a concise visual research brief from preserved case outputs."""

import argparse
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parent
W, H = landscape(A4)
M = 38
BODY = W - 2 * M
NAVY = colors.HexColor("#142A3D")
TEAL = colors.HexColor("#007F7A")
AMBER = colors.HexColor("#A75A1D")
MUTED = colors.HexColor("#526475")
PALE = colors.HexColor("#EDF3F5")
LINE = colors.HexColor("#D9E3E8")
WHITE = colors.white


def fonts():
    directory = Path("/usr/share/fonts/truetype/dejavu")
    pdfmetrics.registerFont(TTFont("Research", str(directory / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("ResearchBold", str(directory / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFontFamily("Research", normal="Research", bold="ResearchBold", italic="Research", boldItalic="ResearchBold")


def para(value, size=10, color=NAVY):
    return Paragraph(str(value), ParagraphStyle("body", fontName="Research", fontSize=size,
        leading=size * 1.38, textColor=color, alignment=TA_LEFT))


def paragraph(c, value, x, top, width, size=10, color=NAVY):
    obj = para(value, size, color)
    _, height = obj.wrap(width, H)
    obj.drawOn(c, x, top - height)
    if top - height < 37:
        raise ValueError("Paragraph crosses footer: " + str(value)[:70])
    return top - height


def text(c, value, x, y, size=11, bold=False, color=NAVY):
    c.setFillColor(color)
    c.setFont("ResearchBold" if bold else "Research", size)
    c.drawString(x, y, str(value))


def header(c, page, title, subtitle):
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    text(c, "INVESTMENT / INDIA", M, H - 30, 9, True, TEAL)
    text(c, "10 DECEMBER 2026", W - 158, H - 30, 9, False, MUTED)
    text(c, title, M, H - 69, 24, True)
    paragraph(c, subtitle, M, H - 87, BODY, 10.5, MUTED)
    c.setStrokeColor(LINE)
    c.line(M, 31, W - M, 31)
    text(c, "Research judgments and conditional arithmetic. Completed 10 December prices. No trade or allocation.", M, 17, 7.3, False, MUTED)
    text(c, f"{page} / 6", W - M - 27, 17, 8, True, MUTED)


def box(c, x, top, width, height, label, value, color=TEAL, size=10.1):
    c.setFillColor(PALE)
    c.roundRect(x, top - height, width, height, 7, fill=1, stroke=0)
    text(c, label, x + 13, top - 23, 11, True, color)
    bottom = paragraph(c, value, x + 13, top - 36, width - 26, size)
    if bottom < top - height + 10:
        raise ValueError("Box overflow: " + label)


def table(c, rows, widths, x, top, size=9.5, padding=7):
    cells = [[para(cell, size, WHITE if i == 0 else NAVY) for cell in row] for i, row in enumerate(rows)]
    obj = Table(cells, colWidths=widths, hAlign="LEFT")
    obj.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PALE]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), padding),
        ("RIGHTPADDING", (0, 0), (-1, -1), padding),
        ("TOPPADDING", (0, 0), (-1, -1), padding),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padding),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, NAVY),
        ("LINEBELOW", (0, 1), (-1, -1), 0.3, LINE),
    ]))
    _, height = obj.wrap(sum(widths), H)
    obj.drawOn(c, x, top - height)
    if top - height < 40:
        raise ValueError("Table crosses footer")
    return top - height


def source(c, label, url, x, top, width):
    return paragraph(c, f'<link href="{url}" color="#007F7A">{label}</link>', x, top, width, 8.3, MUTED)


def load(name):
    return json.loads((ROOT / name).read_text())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fonts()
    d = load("discovery/execution/v002/results.json")
    v = load("vintage/execution/v001/results.json")
    pr = load("pricol/execution/v001/results.json")
    c = canvas.Canvas(str(args.output), pagesize=(W, H), pageCompression=1)
    c.setTitle("India: new leads and funding evidence | 10 December 2026")
    c.setAuthor("Investment research")

    header(c, 1, "New leads and funding evidence", "Three fresh businesses screened. Three existing questions deepened. Research priority is separate from a purchase decision.")
    rows = [
        ["Company", "Close", "What changed", "Research decision"],
        ["Sharda Motor", "₹1,143.80", "Cash-generating core plus new licensed products. Headline growth and working-capital cash need normalization.", "Deepen first among the three new leads"],
        ["Vintage Coffee", "₹157.33", "Issued shares and remaining warrant cash reconciled. Plant funding, customer terms and compliance follow-up remain.", "Watch with funding conditions"],
        ["Pricol", "₹635.45", "Parent guarantee authorization and subsidiary accounts show real existing support. Future entity finance remains unassigned.", "Retain conditional purchase thesis"],
        ["CMS Info Systems", "₹212.08", "Historical guidance and acquisition documents sharpen recurring-spend and settlement questions.", "Retain conditional cash case"],
        ["Stylam Industries", "₹3,269.50", "Control changed. Expansion is consuming cash, with a precise classification correspondence to reconcile.", "Resolve cash and ramp economics"],
        ["Shivalik Bimetal", "₹1,258.90", "Operating growth is absorbing inventory funding. Proposed bonus has no enterprise-value effect.", "Watch cash conversion"],
    ]
    end = table(c, rows, [126, 79, 373, BODY - 578], M, 455, 9.4, 8)
    paragraph(c, "<b>Strategic judgment:</b> Sharda offers the highest marginal learning value in this new three-company screen. It is not yet a fully funded purchase case. Vintage's expansion needs a financing and ownership bridge. Pricol and CMS retain their earlier conditional status. None of these judgments implies an all-market cash allocation.", M, end - 17, BODY, 10.1)
    c.showPage()

    header(c, 2, "Sharda: growth that owners can keep", "A qualified auto supplier with financial assets and adjacent-product options. The key is value added and cash after all future investment.")
    text(c, "H1 FY27 growth, issuer figures", M, 451, 12, True)
    for i, (name, value, shade) in enumerate([("Reported revenue", 44, MUTED), ("Value-added sales", 18, TEAL), ("EBITDA", 14.8, TEAL)]):
        y = 419 - i * 46
        text(c, name, M, y + 7, 10)
        c.setFillColor(shade)
        c.roundRect(M + 135, y, value / 50 * 168, 18, 3, fill=1, stroke=0)
        text(c, f"{value:g}%", M + 143 + value / 50 * 168, y + 4, 10, True, shade)
    paragraph(c, "Catalyst pass-through inflates the revenue comparison. Q2 value-added growth was 27%, while H1 was 18%. The 7 December HEDA licence adds capability without a disclosed customer award or quantified return.", M, 300, 353, 9.8)
    h = d["sharda_historical"]["ttm_to_20260930"]
    table(c, [["Trailing cash diagnostic", "₹ crore"], ["CFO less gross capex and full lease cash", f"{h['selected_cash_cr']:.2f}"], ["Working-capital movement within it", f"{h['working_capital_cash_release_cr']:.2f}"], ["After removing that movement", f"{h['selected_cash_ex_wc_movement_cr']:.2f}"]], [276, 90], M + 400, 449, 10, 8)
    paragraph(c, "The last line is a historical diagnostic. It does not pay for a proven future growth plan. Selected September financial assets are ₹1,313.14 crore. A ₹200 crore difference between March investment disclosures remains unreconciled.", M + 400, 278, 366, 9.8)
    text(c, "Cash required by today's price", M, 214, 12, True)
    get = lambda m, p: next(z for z in d["sharda_reverse_requirements"] if z["horizon_years"] == 10 and z["growth_rate"] == .1 and z["terminal_multiple"] == m and z["terminal_treasury_credit_cr"] == 1000 and z["payout_fraction"] == p)
    table(c, [["Ten-year reverse illustration", "16× terminal cash", "20× terminal cash"], ["Full annual distribution: required F0", f"₹{get(16, 1)['required_f0_cr']:.2f} crore", f"₹{get(20, 1)['required_f0_cr']:.2f} crore"], ["Half distributed, half retained: required F0", f"₹{get(16, .5)['required_f0_cr']:.2f} crore", f"₹{get(20, .5)['required_f0_cr']:.2f} crore"]], [386, 190, BODY - 576], M, 199, 9.8, 6)
    paragraph(c, "Illustration: 10% required return and 10% growth in fully funded cash. ₹1,000 crore treasury at exit. 0% retained-cash interest. Treasury and retained cash must remain unspent after growth funding. 0.5% entry/exit costs, before personal tax. F0 is an unknown initial cash base. Exit multiples and payouts are sensitivities.", M, 98, BODY, 8.5, MUTED)
    source(c, "Source: November earnings call", "https://nsearchives.nseindia.com/corporate/SHARDACHIRAG_20112026164743_Transcript20112026.pdf", M, 52, BODY)
    c.showPage()

    header(c, 3, "Vintage: shares, cash and the plant", "Ownership is now clearer. A funded forecast still needs executable finance, commercial customer terms and the cost of any extra dilution.")
    table(c, [["Ownership / financing fact", "Amount"], ["Issued shares", "146.49 million"], ["Existing warrants, if exercised", "+5.00 million shares"], ["Known-warrant denominator", "151.49 million shares"], ["Future exercise receipts, conditional", "₹58.20 crore"], ["Earlier monitored issue proceeds", "₹191.33 crore already used"]], [223, 139], M, 451, 9.8, 7)
    box(c, M, 232, 362, 167, "Separate evidence questions", "H1 operating cash ₹51.16 crore did not cover ₹99.35 crore capital cash and ₹4.91 crore finance cash.<br/><br/>Paid exchange fines and a predecessor's information-deficient rating require follow-up. Neither establishes fraud or current default. The proposed ₹325 crore fundraising is not received capital.", AMBER, 9.6)
    b = next(z for z in v["funding_sensitivities"] if z["id"] == "full_future_exercise_100_net_operating_cash")
    table(c, [["Illustrative construction budget", "₹ crore"], ["September cash carried forward, assumed", "56.54"], ["November upfront warrant receipt", "15.99"], ["Future full warrant exercise, conditional", "58.20"], ["Net cash after existing obligations, assumed", "100.00"], ["Plant 330 + assumed working capital 80 and reserve 25", "435.00"], ["Residual finance before its costs", f"{b['residual_additional_funding_before_its_costs']:.2f}"]], [302, 80], M + 384, 451, 9.2, 6)
    box(c, M + 384, 226, 382, 161, "What the price requires", "At an illustrative 12% return and 20× terminal cash, year-three fully distributable group cash must be ₹162.83 crore for a five-year horizon or ₹166.71 crore for ten years.<br/><br/>No distributions in years 1-2. Cash grows 6% after year 3. Known warrants only. Further equity raises the cash needed per original share. This is a reverse requirement, not a forecast.", TEAL, 9.4)
    source(c, "Source: November H1 results, with full source inventory in the companion archive", "https://nsearchives.nseindia.com/corporate/VINTAGE_04112026114217_BMOUTCOME04112026.pdf", M, 51, BODY)
    c.showPage()

    header(c, 4, "Pricol: support exists, allocation matters", "Newly examined historical evidence strengthens financeability. It does not turn guarantees into cash or allocate funding after the proposed demerger.")
    table(c, [["Measure", "Date / entity", "₹ crore", "Interpretation"], ["Cash", "March / P3PL", "3.31", "Historical cash on hand"], ["Borrowings", "March / P3PL", "140.76", "Debt already outstanding"], ["Rated bank facilities", "October / P3PL", "230.00", "Includes used capacity"], ["Maximum described guarantee envelope", "May / parent support for P3PL", "400.00", "Authorization, not a lender commitment"]], [185, 191, 76, BODY - 452], M, 451, 10, 8)
    text(c, "September liquidity is not yet assigned to future entities", M, 242, 12, True)
    table(c, [["Reporting scope", "Cash (₹ cr)", "Debt (₹ cr)"], ["Group", "120.74", "510.80"], ["Parent", "4.68", "379.20"], ["Arithmetic residual", "116.06", "131.60"]], [181, 90, 92], M, 223, 9.8, 7)
    box(c, M + 386, 228, 380, 160, "Evidence that changes the question", "P3PL generated ₹61.26 crore of FY26 operating cash while paying ₹101.54 crore of gross PPE cash. Actual credit supported investment and principal was repaid.<br/><br/>The scheme moves business-specific liabilities and allocates general debt by assets. The remaining question is each entity's cash, debt, security, guarantee treatment and lender consent.", TEAL, 10)
    paragraph(c, "March guarantees of ₹230 crore and May's stated existing ₹250 crore remain unreconciled. These amounts do not establish the model's post-split borrowing ceilings. Earlier return paths are unchanged.", M, 106, 363, 8.2, MUTED)
    source(c, "Source: 14 May board guarantee authorization", "https://nsearchives.nseindia.com/corporate/PRICOLLTD_14052026200552_sedisclosure.pdf", M, 51, BODY)
    c.showPage()

    header(c, 5, "CMS: a temporary saving is not a cash regime", "The favorable recurring-spend case remains possible. Existing sources do not establish it as the central replacement and renewal budget.")
    table(c, [["Unchanged prior path", "5-year IRR", "10-year IRR"], ["₹200 crore initial investment budget", "9.77%", "9.60%"], ["₹125 crore for one year, then working budget", "10.08%", "9.70%"], ["₹125 crore recurring initial budget", "15.52%", "12.39%"]], [250, 86, 90], M, 451, 10, 8)
    paragraph(c, "The August call retained ₹125 crore current-year guidance and allowed spending to rise toward ₹200 crore with opportunities. Its historical references do not establish an audited maintenance floor. The recurring budget must be tested against assets, customer ownership and renewal economics.", M, 262, 426, 10.2)
    box(c, M, 160, 426, 95, "Cash classification checked", "The receivable-to-loan conversion and longer estimated equipment life were already in the earlier case. No established double-count error was found. Prior outputs are preserved.", TEAL, 10)
    table(c, [["FSS transaction stages", "What is established"], ["28 March agreement", "Assets and contracts, up to ₹115 crore"], ["March accounts", "₹60 crore advance"], ["November presentation", "Integration and novation complete"], ["January 2027", "Expected final closing, not observed completion"]], [148, 169], M + 449, 451, 9.7, 8)
    paragraph(c, "The statutory ₹149.442 crore H1 asset-payment line and the issuer's roughly ₹50 crore net-capex description still lack a complete cash bridge. Final consideration, receivable settlement and asset-creditor payments must be reconciled without double-counting.", M + 449, 213, 317, 10.1)
    paragraph(c, "Returns above are imported conditional outputs at ₹212.08, with 0.5% entry/exit costs and before personal tax. No new valuation run or investment-validation unit was created by this source follow-up.", M + 449, 111, 317, 8.6, MUTED)
    source(c, "Source: August capital-allocation discussion, PDF 15", "https://nsearchives.nseindia.com/corporate/CMSINFO_13082026184107_Transcript.pdf", M, 51, BODY)
    c.showPage()

    header(c, 6, "Keep the wider search economically honest", "Stylam and Shivalik remain useful different cases. Neither a control transaction nor a corporate action substitutes for cash earned on capital.")
    box(c, M, 450, 372, 226, "Stylam: expansion and classification", "Aica completed 40% ownership and board control. The shareholder sale did not fund Stylam.<br/><br/>H1 operating cash ₹26.67 crore, gross capex ₹90.51 crore and interest ₹1.46 crore leave a selected negative ₹65.30 crore.<br/><br/>Borrowings rose ₹15.1852 crore while other current financial liabilities fell ₹3.3677 crore. Their sum exactly matches an ₹11.8175 crore operating-cash line. This needs reconciliation. It is not a certified correction or misconduct finding.", AMBER, 10)
    box(c, M + 394, 450, 372, 226, "Shivalik: growth must release cash", "H1 operating cash ₹11.90 crore coincided with ₹81.54 crore inventory absorption. Gross capex ₹28.70 crore, interest ₹3.34 crore and lease principal ₹1.43 crore leave negative ₹21.57 crore.<br/><br/>The useful test is cash collected on qualified component and assembly programs, including stock needed to serve them.<br/><br/>The proposed 2:1 bonus remains separate from business value. The ₹1,258.90 reference and 57.60 million shares are pre-bonus.", TEAL, 10)
    text(c, "Next research effort", M, 199, 12, True)
    paragraph(c, "Prioritize Sharda's awarded-program investment, royalties, working capital, treasury holdings and owner distributions. Reopen Vintage on executable finance and customer terms. For Pricol and CMS, resolve the named financing and settlement questions before extending scenario grids again. Existing CCL and RateGain follow-ups remain active.", M, 182, BODY, 10.3)
    text(c, "Original evidence and detailed cases", M, 111, 10.5, True)
    source(c, "Sharda December licence", "https://nsearchives.nseindia.com/corporate/SHARDACHIRAG_07122026162014_PressRelease07122026.pdf", M, 94, 210)
    source(c, "Vintage annual disclosures", "https://nsearchives.nseindia.com/annual_reports/AR_31777_VINCOFE_2025_2026_A_6766904_07092026195516.pdf", M + 235, 94, 230)
    source(c, "Pricol subsidiary accounts", "https://pricol.com/wp-content/uploads/2026/07/Pricol-Precision-Financials-2026.pdf", M + 500, 94, 266)
    source(c, "Official 10 December price archive", "https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261210_F_0000.csv.zip", M, 73, 300)
    source(c, "Full case notes, calculations, corrections and source inventory", "https://github.com/roylkng/market-research/tree/main/research/integrated/india-funding-and-discovery-2026-12-10", M + 324, 73, 442)
    paragraph(c, "Checks improve numerical reliability. They do not establish calibrated stock returns or investment skill.", M, 51, BODY, 8.1, MUTED)
    c.save()
    print(args.output)


if __name__ == "__main__":
    main()
