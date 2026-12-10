"""Render the reviewed research as a compact vector PDF with ReportLab."""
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
WIDTH, HEIGHT = landscape(A4)
NAVY = colors.HexColor('#142A3D')
TEAL = colors.HexColor('#007F7A')
ORANGE = colors.HexColor('#B65D24')
MUTED = colors.HexColor('#526475')
PALE = colors.HexColor('#EDF3F5')
LINE = colors.HexColor('#D9E3E8')
WHITE = colors.white
M = 38
BODY = WIDTH - 2*M


def register_fonts():
    directory = Path('/usr/share/fonts/truetype/dejavu')
    pdfmetrics.registerFont(TTFont('Research', str(directory/'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont('ResearchBold', str(directory/'DejaVuSans-Bold.ttf')))
    pdfmetrics.registerFontFamily('Research', normal='Research', bold='ResearchBold', italic='Research', boldItalic='ResearchBold')


def p(text, size=10.5, color=NAVY, leading=None):
    return Paragraph(text, ParagraphStyle('body', fontName='Research', fontSize=size,
        leading=leading or size*1.4, textColor=color, alignment=TA_LEFT, spaceAfter=0))


def paragraph(c, text, x, top, width, size=10.5, color=NAVY):
    item = p(text, size, color)
    _, h = item.wrap(width, HEIGHT)
    item.drawOn(c, x, top-h)
    return top-h


def text(c, content, x, y, size=11, bold=False, color=NAVY):
    c.setFillColor(color)
    c.setFont('ResearchBold' if bold else 'Research', size)
    c.drawString(x, y, content)


def header(c, number, title, subtitle):
    c.setFillColor(WHITE)
    c.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
    text(c, 'INVESTMENT / RESEARCH CONTINUATION', M, HEIGHT-30, 9, True, TEAL)
    text(c, '10 DECEMBER 2026', WIDTH-155, HEIGHT-30, 9, False, MUTED)
    text(c, title, M, HEIGHT-70, 25, True)
    paragraph(c, subtitle, M, HEIGHT-87, BODY, 11.3, MUTED)
    c.setStrokeColor(LINE)
    c.line(M, 32, WIDTH-M, 32)
    text(c, 'Conditional research. Unweighted scenarios. Before personal taxes. No trade or allocation.', M, 18, 7.5, False, MUTED)
    text(c, f'{number} / 5', WIDTH-M-25, 18, 8, True, MUTED)


def box(c, x, top, width, height, label, body, color=TEAL, size=11):
    c.setFillColor(PALE)
    c.roundRect(x, top-height, width, height, 8, fill=1, stroke=0)
    text(c, label, x+14, top-24, 11, True, color)
    bottom = paragraph(c, body, x+14, top-37, width-28, size)
    if bottom < top-height+10:
        raise RuntimeError('Text overflows card: '+label)


def table(c, rows, widths, x, top, font=9.5):
    converted = [[p(str(cell), font, WHITE if i == 0 else NAVY) for cell in row] for i, row in enumerate(rows)]
    item = Table(converted, colWidths=widths, hAlign='LEFT')
    item.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, PALE]),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 9),
        ('RIGHTPADDING', (0, 0), (-1, -1), 9),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, 0), (-1, 0), .5, NAVY),
    ]))
    _, h = item.wrap(BODY, HEIGHT)
    item.drawOn(c, x, top-h)
    return top-h


def dotline(c, label, first, second, x, y, width, low=0, high=20):
    labelwidth = 160
    text(c, label, x, y-3, 10.5, True)
    left, right = x+labelwidth, x+width-60
    def point(v):
        return left+(right-left)*(v-low)/(high-low)
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(left, y, right, y)
    c.setStrokeColor(TEAL)
    c.setLineWidth(3)
    c.line(point(first), y, point(second), y)
    for value, fill in ((first, TEAL), (second, ORANGE)):
        c.setFillColor(fill)
        c.circle(point(value), y, 4.5, fill=1, stroke=0)
    text(c, f'{first:.1f}%', point(first)-11, y-20, 9, True, TEAL)
    text(c, f'{second:.1f}%', point(second)-11, y+12, 9, True, ORANGE)


def pct(value):
    return f'{value*100:.2f}%'


def render(output):
    register_fonts()
    aj = json.loads((ROOT/'ajanta/results.json').read_text())
    ki = json.loads((ROOT/'kirloskar/results.json').read_text())
    rg = json.loads((ROOT/'rategain/results.json').read_text())
    aw, kw = aj['core']['working']['horizons'], ki['core']['working']['horizons']
    def rate(case, years):
        return next(r for r in rg['horizon_rows'] if r['case'] == case and r['years'] == years)
    def kp(case, years, variant='cash_20'):
        return ki['core'][case]['horizons'][str(years)]['variants'][variant]['irr']
    c = canvas.Canvas(str(output), pagesize=(WIDTH, HEIGHT), invariant=1)
    c.setTitle('India: customer needs and shareholder cash | 10 December 2026')
    c.setAuthor('Investment research project')

    header(c, 1, 'India: three businesses, three decisions',
        'Goal: find Indian-listed businesses where durable customer needs can become attractive cash returns per share.')
    table(c, [
        ['Company / 9 Dec close', 'Working 5-year', 'Working 10-year', 'Research decision'],
        ['<b>RateGain / ₹650.20</b>', pct(rate('working',5)['new_cagr']), pct(rate('working',10)['new_cagr']), '<b>Conditional purchase candidate.</b><br/>Very little room for disappointment at an illustrative 12% return.'],
        ['<b>Kirloskar Pneumatic / ₹630</b>', pct(kp('working',5)), pct(kp('working',10)), '<b>Active valuation-sensitive watch.</b><br/>Established business, new-product economics still developing.'],
        ['<b>Ajanta Pharma / ₹3,265.40</b>', pct(aw['5']['irr_primary']), pct(aw['10']['irr_primary']), '<b>Wait for price or stronger delivery.</b><br/>Normalize the US windfall and fund branded growth.'],
    ], [211,111,111,BODY-433], M, 450, 10)
    text(c, 'The eventual sale valuation changes the answer', M, 245, 13, True)
    dotline(c, 'RateGain', rate('working',10)['new_cagr']*100, rate('working_retained_current_multiple',10)['new_cagr']*100, M, 207, BODY, 0, 16)
    dotline(c, 'Kirloskar Pneumatic', kp('working',10)*100, kp('working',10,'retain_current_ev_ebitda')*100, M, 155, BODY, 0, 16)
    dotline(c, 'Ajanta Pharma', aw['10']['irr_primary']*100, aw['10']['irr_retained_current_operating_multiple']*100, M, 103, BODY, 0, 16)
    paragraph(c, 'Ten-year annualized returns. Teal uses the selected funded-cash exit convention. Orange retains a dated analytical entry valuation. The connecting line compares conventions, not a confidence interval. Scenarios are unweighted. Different distribution policies and costs prevent a mechanical ranking.', M, 65, BODY, 8.4)
    c.showPage()

    header(c, 2, 'Ajanta: separate enduring brands from a windfall',
        'Recurring medical need can support durable demand. US generic competition and investment still determine how much cash belongs to shareholders.')
    box(c, M, 450, (BODY-18)/2, 125, 'WHAT THE EVIDENCE SUPPORTS',
        'H1 FY27 revenue grew 29%. The branded business has repeat prescription and distribution mechanisms. New field-force investment supports growth, but physician reach and quality qualification do not prove every new product earns its cost.', size=10.2)
    box(c, M+(BODY+18)/2, 450, (BODY-18)/2, 125, 'WHAT MUST BE NORMALIZED',
        'US revenue grew 49% in H1. Management says new competitors entered limited-competition products, and expects only high single-digit US growth for the full year. Institutional procurement and favourable currency also lifted H1.', color=ORANGE, size=10.2)
    table(c, [
        ['Conditional delivery', 'Five-year', 'Ten-year', 'Exit convention'],
        *[[name.title(),pct(aj['core'][name]['horizons']['5']['irr_primary']),pct(aj['core'][name]['horizons']['10']['irr_primary']),'24x next-year cash after continuing growth'] for name in ('adverse','working','success')],
        ['Working, same operating path',pct(aw['5']['irr_retained_current_operating_multiple']),pct(aw['10']['irr_retained_current_operating_multiple']),'Retain current analytical operating valuation'],
        ['Success, retained valuation',pct(aj['core']['success']['horizons']['5']['irr_retained_current_operating_multiple']),pct(aj['core']['success']['horizons']['10']['irr_retained_current_operating_multiple']),'Strong delivery plus a persistent operating premium'],
    ],[180,100,100,BODY-380],M,305,9.3)
    paragraph(c, '<b>Cash is more demanding than the headline profit.</b> H1 operating cash of ₹749.52cr less ₹259.03cr cash capex, ₹3.64cr nonlease interest and ₹3.77cr lease cash leaves ₹483.08cr before further claims. Factoring changes affect receivables comparisons. The model funds growth capex and working capital rather than extrapolating this residual.',M,110,BODY,9.5)
    paragraph(c, 'Tax proceedings and control exceptions remain scoped diligence issues. They are not findings of misconduct. The tax-payment sensitivity does not explain the price gap. The issued-share count reconciles once forfeited capital is separated. Sources: A1-A3, A5, A7 and later regulatory/pledge filings in the case manifest.',M,58,BODY,8.3)
    c.showPage()

    header(c, 3, 'Kirloskar: fund adoption, then ask for proof',
        'Compression and refrigeration solve costly operating problems. A capable supplier must still demonstrate customer savings, reliable delivery and investment returns.')
    rows = ki['core']['working']['annual']
    metrics = [('Ten-year capex',f'₹{sum(r["capex"] for r in rows):,.0f}cr'),('Growth working capital',f'₹{sum(r["change_nwc"] for r in rows):,.0f}cr'),('Assumed project balance','₹300cr, staged')]
    cw=(BODY-24)/3
    for i,(label,value) in enumerate(metrics):
        box(c,M+i*(cw+12),450,cw,83,label,f'<b>{value}</b><br/>Working analytical scenario',size=10)
    table(c,[
        ['Observed evidence','Investment implication'],
        ['NTPC publishes awards for compressor spares and service. Management reports more than 1,060 CNG stations under O&M.','Supports an installed-base and service mechanism. Awards do not establish collections, exclusivity or contribution margins.'],
        ['Zephyros had a sold but uncommissioned customer unit at the October call. Much equipment investment is reusable.','Stage capital with acceptance. Count completed commissioning, power savings, warranties and repeat orders before scaling the thesis.'],
        ['Precision-order delays included documentation that management says should have been corrected earlier.','Separate internal execution from external shipping disruption. Leadership is judged by corrected delivery and returns.'],
    ],[BODY*.5,BODY*.5],M,346,9.2)
    table(c,[
        ['Working case','5-year','10-year'],
        ['20x next-year funded cash',pct(kp('working',5)),pct(kp('working',10))],
        ['Retain current operating valuation',pct(kp('working',5,'retain_current_ev_ebitda')),pct(kp('working',10,'retain_current_ev_ebitda'))],
    ],[BODY-220,110,110],M,162,9.5)
    paragraph(c,'The 20x cash convention implies a materially lower operating valuation. All four core annual paths fund under stated assumptions. Adding reserved cash separately at exit is a convention: excluding required operating cash reduces working returns to 2.34% / 7.23%. Sources: K1-K2, K7, K12, K15 and K17. No PLI subsidy or free capacity is assumed.',M,64,BODY,8.3)
    c.showPage()

    header(c, 4, 'RateGain: eligible, with little margin for error',
        'The travel workflow can create customer value. Retained margins, media and service costs, and competitive alternatives determine the shareholder outcome.')
    box(c,M,450,(BODY-18)/2,106,'THE OPERATING PREMISE',
        'Working receipts retain a 23% margin and 12% early growth. The prior financing-execution gate is cleared. This update changes only the purchase price and interprets new evidence.',size=10.2)
    box(c,M+(BODY+18)/2,450,(BODY-18)/2,106,'THE PRICE CUSHION',
        f'Ten-year illustrative 12% entry reference: <b>₹{rate("working",10)["reverse_price_12pct"]:.2f}</b>.<br/>Official close: <b>₹650.20</b>.<br/>A ₹0.45 gap is not a robust safety margin.',color=ORANGE,size=10.2)
    table(c,[
        ['Same inherited cash model, new entry price','5-year','10-year'],
        ['Working operation, 18x exit',pct(rate('working',5)['new_cagr']),pct(rate('working',10)['new_cagr'])],
        ['Working operation, fixed 16.1913x exit',pct(rate('working_retained_current_multiple',5)['new_cagr']),pct(rate('working_retained_current_multiple',10)['new_cagr'])],
        ['20% margin, 18x exit',pct(rate('reinvestment_20pct_margin_12pct_growth',5)['new_cagr']),pct(rate('reinvestment_20pct_margin_12pct_growth',10)['new_cagr'])],
        ['20% margin, 15x exit',pct(rate('reinvestment_20pct_margin_15x_exit',5)['new_cagr']),pct(rate('reinvestment_20pct_margin_15x_exit',10)['new_cagr'])],
    ],[BODY-220,110,110],M,322,10)
    paragraph(c,'<b>New financing evidence:</b> HDFC acts as lenders’ agent. Its disclosure describes a promoter control undertaking and negative lien, with nil lender voting-share ownership. This is not evidence that HDFC bought equity. Malformed capital fields cannot update the share denominator.',M,133,BODY,10)
    paragraph(c,'<b>Competition has measurable revenue:</b> SiteMinder reports FY26 transaction revenue growth of 30.0%, with capitalized development and billing timing affecting cash. The next RateGain result should connect comparable revenue and margins with collections, media costs, employee claims, interest and debt. Sources: R04-R05, R09-R11.',M,78,BODY,9.5)
    c.showPage()

    header(c, 5, 'Keep the Indian opportunity set open',
        'India is the listing focus. Export revenue, global competitors and foreign-currency risks remain part of the business analysis.')
    table(c,[
        ['Next decision to resolve','Why it matters','What would move the conclusion'],
        ['RateGain operating durability','Closest existing conditional candidate in this packet.','Consistent-perimeter margin and cash conversion, including acquired operations and financing claims.'],
        ['Kirloskar paid adoption and delivery','Strong mechanisms with a wide valuation-dependent return range.','Commissioned customer references, savings after service costs, repeat orders and disciplined capital deployment.'],
        ['CCL capacity economics','Prior credit evidence removes an overly broad liquidity objection.','Match temporary external capacity with owned/JV alternatives, utilization, cash contribution and eligible funding.'],
        ['Pricol primary funding','Prior returns depend on hypothetical new issuer capital and debt.','Verified financing and per-share dilution. A shareholder sale sends cash to the seller.'],
    ],[200,245,BODY-445],M,450,9.2)
    paragraph(c,'<b>Market comparison:</b> 9 December Nifty 500 P/E was 22.71x, capital goods 41.37x and pharma 48.89x. These composition-sensitive ratios are context, not fair-value multiples. The 364-day T-bill cutoff yield was 6.7478% annualized before tax. It cannot be rolled forward as a guaranteed ten-year return. Diversified Indian exposure remains an alternative, with no allocation change implied.',M,205,BODY,9.5)
    paragraph(c,'<b>Method:</b> original filings and prices, explicit analyst scenarios, independent cash reconstructions, preserved corrections and source receipts. No calibrated probabilities or market-return validation. Ajanta and RateGain use 0.5% entry and exit costs. Kirloskar uses 0.25%. Personal taxes are excluded. Annual distributions in the first two new company models represent owner-cash capacity. RateGain retains cash until exit.',M,133,BODY,8.8)
    links = [
        ('Official NSE equity archive','https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261209_F_0000.csv.zip'),
        ('NSE index reference','https://archives.nseindia.com/content/indices/ind_close_all_09122026.csv'),
        ('RBI T-bill auction','https://www.rbi.org.in/scripts/FS_PressRelease.aspx?fn=2757&amp;prid=64156'),
        ('Complete cases, assumptions and reviews','https://github.com/roylkng/market-research/tree/main/research/integrated/india-customer-cash-2026-12-10'),
    ]
    paragraph(c,'<b>Sources and reproducible cases:</b> '+ ' | '.join(f'<link href="{url}" color="#007F7A">{label}</link>' for label,url in links),M,68,BODY,8.5)
    c.showPage()
    c.save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    render(args.output)
