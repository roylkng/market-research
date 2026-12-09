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
    text(c, '9 DECEMBER 2026', WIDTH-155, HEIGHT-30, 9, False, MUTED)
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
    w = json.loads((ROOT/'wartsila/results.json').read_text())
    t = json.loads((ROOT/'tencent/results.json').read_text())
    wi = json.loads((ROOT/'wartsila/inputs.json').read_text())
    ww = w['core']['working']['horizons']
    tw = t['paths']['working']['horizons']
    ti = json.loads((ROOT/'tencent/inputs.json').read_text())
    c = canvas.Canvas(str(output), pagesize=(WIDTH, HEIGHT), invariant=1)
    c.setTitle('Customer value and funded cash | Investment research | 9 December 2026')
    c.setAuthor('Investment research project')
    header(c, 1, 'Follow the need. Underwrite the cash.',
           'Goal: find durable businesses whose customer value can become attractive cash returns for the existing shareholder.')
    table(c, [
        ['Full case', 'Reference price', 'Working 5-year', 'Working 10-year', 'Current decision'],
        ['<b>Wärtsilä</b>', 'EUR 25.55<br/>8 December close', pct(ww['5']['cash_irr']), pct(ww['10']['cash_irr']), 'Active underwriting<br/>Wait for price or delivery evidence'],
        ['<b>Tencent</b>', 'HKD 347.60<br/>9 December secondary close', pct(tw['5']['variants']['funded_cash']['irr']), pct(tw['10']['variants']['funded_cash']['irr']), 'Active underwriting<br/>Wait for AI capital-return evidence or price'],
    ], [140, 145, 110, 110, BODY-505], M, 450, 10)
    box(c, M, 306, (BODY-18)/2, 110, 'WÄRTSILÄ: DELIVERY AND SERVICE',
        'Customer use is established. The open issue is lifetime contribution after capacity investment, advances, warranty exposure and service obligations.', size=10.5)
    box(c, M+(BODY+18)/2, 306, (BODY-18)/2, 110, 'TENCENT: DISTRIBUTION AND COMPUTE',
        'The ecosystem is valuable. Continued growth must also pay for infrastructure, compute contracts, content, minority claims and employee dilution.', size=10.5)
    text(c, 'Ten-year working result changes with the eventual sale valuation', M, 174, 12, True)
    dotline(c, 'Wärtsilä / EUR', ww['10']['cash_irr']*100, ww['10']['alternative_irr']*100, M, 134, BODY)
    dotline(c, 'Tencent / HKD', tw['10']['variants']['funded_cash']['irr']*100, tw['10']['variants']['current_analytical_cash_ebitda']['irr']*100, M, 84, BODY)
    paragraph(c, 'Teal: funded-cash sale convention. Orange: retain current analytical operating multiple. Different cash definitions and currencies prevent a simple cross-company ranking.', M, 57, BODY, 8)
    c.showPage()

    header(c, 2, 'Wärtsilä: attractive mechanism, demanding price',
           'Real operating assets and long service contracts support demand. Future service contribution and capacity returns remain conditional.')
    rows = w['core']['working']['annual']
    uses = [
        ('Cash capex', sum(r['total_cash_capex'] for r in rows)/1000, 'bn'),
        ('Growth working capital', sum(r['growth_working_capital'] for r in rows), 'm'),
        ('Existing-advance runoff', sum(r['advance_runoff'] for r in rows), 'm'),
        ('Nonlease debt repaid', sum(r['nonlease_debt_repaid'] for r in rows), 'm'),
    ]
    card_width = (BODY-36)/4
    for i, (label, value, unit) in enumerate(uses):
        box(c, M+i*(card_width+12), 451, card_width, 96, label,
            f'<b>EUR {value:,.2f}{unit}</b><br/>Funded in the ten-year working path', size=10)
    left_width = 355
    box(c, M, 335, left_width, 134, 'CUSTOMER EVIDENCE',
        '<b>Carnival, historical 2017 agreement:</b> about USD1bn over 12 years, 78 vessels and 402 engines. Shared incentives also leave performance risk with the supplier.<br/><br/><b>AGL:</b> an operating engine plant confirms a real reliability job. Its output does not establish standalone investment payback.', size=10)
    right_x = M+left_width+20
    table(c, [
        ['Unweighted path', '5-year', '10-year'],
        *[[name.title(), pct(w['core'][name]['horizons']['5']['cash_irr']), pct(w['core'][name]['horizons']['10']['cash_irr'])] for name in ('adverse','working','success')],
    ], [154, 94, BODY-left_width-20-248], right_x, 335, 10)
    table(c, [
        ['What must hold', 'Evidence that would change the decision'],
        ['Marine / Energy margins approach 14% / 18% on the new accounting basis.', 'Comparable post-IFRS18 results, retained equipment contribution and paid lifecycle service economics.'],
        ['Capital needs fit the modeled envelope. Existing advances remain partly replenished.', 'Post-Valo cash bridge, remaining capacity commitments, warranty uses and JV support.'],
    ], [BODY*.49, BODY*.51], M, 180, 9.5)
    paragraph(c, f'Illustrative 12% return entry references: EUR {ww["5"]["entry_references_for_illustrative_returns"]["0.12"]:.2f} over five years and EUR {ww["10"]["entry_references_for_illustrative_returns"]["0.12"]:.2f} over ten. These are scenario outputs, not a universal hurdle. Sources: S1-S3, S10. Model: M1.', M, 64, BODY, 8.4)
    c.showPage()

    header(c, 3, 'Tencent: the price of building AI capacity',
           'A user base, engagement or token count does not tell us how much cash belongs to shareholders after infrastructure and operating obligations.')
    table(c, [
        ['Q3 2026 reported cash bridge', 'CNY bn', 'Meaning'],
        ['Cash from operations', '2.6', 'Already includes compute-prepayment outflows'],
        ['Cash capex + content + lease payments', '(71.7)', '65.1 + 4.6 + 2.0'],
        ['Reported free cash flow', '<b>(69.1)</b>', 'Real cash spent, distinct from recognized capex'],
        ['FCF excluding compute prepayments', '16.9', 'The CNY86.0bn difference is a timing diagnostic, not cash still available'],
    ], [310, 90, BODY-400], M, 450, 10)
    text(c, 'What changes the ten-year working cash result?', M, 243, 13, True)
    sensitivity = t['sensitivities']
    variants = [
        ('Base cash budget', tw['10']['variants']['funded_cash']['irr']),
        ('Paid refinancing + allocation flexibility', sensitivity['working_capital_allocation_flexibility']['horizons']['10']['variants']['funded_cash']['irr']),
        ('Lower capex budgets, 16% revenue floor', sensitivity['working_25pct_lower_capex_budget_with_16pct_revenue_floor']['horizons']['10']['variants']['funded_cash']['irr']),
        ('Stronger capital efficiency, 12% floor', sensitivity['working_25pct_lower_capex_from_year3']['horizons']['10']['variants']['funded_cash']['irr']),
    ]
    for i, (label, value) in enumerate(variants):
        y = 212-i*33
        text(c, label, M, y, 10)
        x = M+330
        c.setFillColor(TEAL if i == 0 else colors.HexColor('#7BAFAD'))
        c.roundRect(x, y-3, value*2100, 14, 3, fill=1, stroke=0)
        text(c, pct(value), x+value*2100+9, y, 10, True)
    paragraph(c, 'The lower-capex cases retain the same revenue and margins. They require real efficiency or usable spare capacity. Financing flexibility is a combined assumption change, not a measured improvement. A reserve-policy breach is not proof of default.', M, 78, BODY, 9)
    paragraph(c, 'The model charges pre-exit equity dilution. Terminal cash is before later equity awards, which the sale multiple must price. Sources: S4-S6. Model: M2.', M, 45, BODY, 8)
    c.showPage()

    header(c, 4, 'Research the customer’s alternatives',
           'The useful unit is the completed customer job. Adoption only becomes a durable advantage when value survives competition and full lifetime cost.')
    table(c, [
        ['Human need', 'Evidence now established', 'What still separates winners'],
        ['<b>Reliable electricity</b><br/>Serve the required load at the required time.', 'AGL operates engines and a battery. Crusoe selected GE turbines and describes installed Abilene units as backup to the grid. Google has contracted flexible demand.', 'Matched duration, fuel and grid access, permitting, delivered cost and uptime. Orders cannot substitute for paid performance.'],
        ['<b>Convenient meals</b><br/>Complete an affordable order.', 'Yum China uses its own apps and WeChat mini-programs, with multiple payment providers. High digital-order penetration is not Tencent’s share.', 'Restaurant contribution after discounts, delivery fees, labor and store investment. The platform and merchant can earn different returns.'],
        ['<b>Entertainment</b><br/>A game worth returning to and paying for.', 'Nexon renewed a ten-year PC Dungeon&amp;Fighter partnership with Tencent. The franchise later reported declining revenue.', 'Cohort retention, payer behavior, content economics and distribution terms. Renewal supports a mechanism without proving universal growth.'],
    ], [155, 314, BODY-469], M, 451, 9.5)
    top = 182
    box(c, M, top, (BODY-18)/2, 113, 'NEXT FULL QUESTION: GE VERNOVA',
        'Can contracted power demand become attractive common-shareholder cash after factory expansion, service commitments and the group’s other business claims?', size=10.5)
    box(c, M+(BODY+18)/2, top, (BODY-18)/2, 113, 'NEXT FULL QUESTION: YUM CHINA',
        'Does incremental store and customer investment create durable cash after openings, remodels, franchise support, competition and distributions?', size=10.5)
    paragraph(c, 'These are bounded research leads. No current price valuation or purchase recommendation is assigned. Existing Indian cases remain active. HF01-HF12 are unchanged. Primary source map: M3.', M, 59, BODY, 8.3)
    c.showPage()

    header(c, 5, 'Evidence, assumptions and decision limits',
           'The complete calculations, dated revisions, sources and independent arithmetic reviews are retained with the research packet.')
    links = [
        ('S1', 'Wärtsilä Q3 2026 report', 'https://mb.cision.com/Main/15003/4415636/4340370.pdf'),
        ('S2', 'Wärtsilä 2026 capital-markets CFO presentation', 'https://www.wartsila.com/docs/default-source/investors/financial-materials/cmd/w%C3%A4rtsil%C3%A4-cmd-2026-arjen-berends.pdf'),
        ('S3', 'Carnival 2017 sustainability report', 'https://www.carnivalcorp.com/wp-content/uploads/2025/01/2017_Carnival_Sustainability_Report.pdf'),
        ('S4', 'Tencent Q3 2026 HKEX results', 'https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1118/2026111800448.pdf'),
        ('S5', 'Tencent November monthly share return', 'https://www1.hkexnews.hk/listedco/listconews/sehk/2026/1204/2026120401692.pdf'),
        ('S6', 'ECB currency reference page, captured 8 December values', 'https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html'),
        ('S7', 'Crusoe / GE turbine order, July 2025', 'https://www.crusoe.ai/resources/newsroom/ge-vernova-and-crusoe-announce-major-29-unit-gas-turbine-deal'),
        ('S8', 'Yum China 2025 annual report', 'https://www.sec.gov/Archives/edgar/data/1673358/000119312526082824/yumc-20251231.htm'),
        ('S9', 'Nexon Q3 2026 earnings letter', 'https://pdf.irpocket.com/C3659/xoA3/DnNg/CsIh/NJA0.pdf'),
        ('S10', 'AGL FY26 results presentation', 'https://www.agl.com.au/content/dam/digital/agl/documents/about-agl/news-centre/2026/260812-fy26-results-presentation.pdf'),
    ]
    y = 450
    for label, title, url in links:
        paragraph(c, f'<b>{label}</b>  <link href="{url}" color="#007F7A">{title}</link>', M, y, 430, 9.3)
        y -= 25
    repo = 'https://github.com/roylkng/market-research/tree/main/research/integrated/global-cash-and-customer-value-2026-12-09'
    paragraph(c, f'<b>M1 / M2:</b> <link href="{repo}" color="#007F7A">Complete company notes, model inputs, annual cash budgets and review history</link>', M, 188, 430, 10)
    paragraph(c, f'<b>M3:</b> <link href="{repo}/customer-value/README.md" color="#007F7A">Customer sources and competing mechanisms</link>', M, 150, 430, 9.5)
    box(c, 500, 450, WIDTH-500-M, 245, 'READ THE RETURNS CORRECTLY',
        '• Scenarios have no assigned probability.<br/><br/>'
        '• A terminal cash multiple is an assumption. Retaining an operating multiple uses a different denominator.<br/><br/>'
        '• Models include 0.5% entry and exit costs, before personal taxes.<br/><br/>'
        '• EUR and CNY/HKD exposures differ. Constant FX is not a currency forecast.<br/><br/>'
        '• Arithmetic agreement does not validate operating assumptions or future returns.', size=10)
    paragraph(c, '<b>Opportunity cost:</b> MSCI ACWI’s 30 November profile and the observed 7 December US ten-year yield provide market context. Neither index earnings yield nor a long-bond yield is an assured stock return or an INR cash alternative. A company-specific wait does not imply an all-cash portfolio.', M, 124, BODY, 10)
    paragraph(c, '<b>Research corrections retained:</b> Wärtsilä removes disposed-business depreciation and reserves for possible impairment overlap. Tencent funds growth in terminal operating reserves and makes financing and capital-intensity alternatives explicit. Earlier executed versions remain visible.', M, 76, BODY, 9.4)
    c.save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    render(args.output)
    print(args.output)
