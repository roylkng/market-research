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
    text(c, 'Unweighted scenarios. Stock IRRs include 0.5% entry/exit costs, before personal tax. No trade.', M, 18, 7.5, False, MUTED)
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


def link(c, label, url, x, top, width, size=8.5):
    return paragraph(c, f'<a href="{url}" color="#007F7A">{label}</a>', x, top, width, size)


def bar(c, label, value, x, y, width, low=0, high=16, suffix='%', fill=TEAL, label_width=240):
    left, right = x + label_width, x + width - 58
    def xpos(v):
        return left + (right-left)*(v-low)/(high-low)
    text(c, label, x, y-3, 10.2, True)
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(left, y, right, y)
    zero = xpos(0)
    end = xpos(value)
    c.setFillColor(fill)
    c.roundRect(min(zero,end), y-7, abs(end-zero), 14, 3, fill=1, stroke=0)
    text(c, f'{value:,.2f}{suffix}', right+10, y-3, 9.8, True, fill)


def render(output):
    register_fonts()
    cms = json.loads((ROOT/'cms/execution/v001/results.json').read_text())
    pr = json.loads((ROOT/'pricol/execution/v4/results.json').read_text())
    ccl = json.loads((ROOT/'ccl/execution/v1/results.json').read_text())
    w = cms['main_scenarios']['working']
    def pv(name, years, variant='central_illustration'):
        return pr['cases'][name]['horizons'][str(years)][variant]['annual_irr']
    def funding(name, key):
        return sum(v[key] for v in pr['cases'][name]['funding'].values())
    def npv(name):
        return next(v['npv_cr']['0.1'] for v in ccl['strategies'] if v['strategy'] == name)
    base='https://github.com/roylkng/market-research/blob/main/research/integrated/india-capacity-and-value-2026-12-10/'
    c = canvas.Canvas(str(output), pagesize=(WIDTH,HEIGHT), invariant=1)
    c.setTitle('India: capital choices and shareholder value | 10 December 2026')
    c.setAuthor('Investment research project')

    header(c,1,'India: growth has a funding price',
        'Goal: connect durable customer demand to cash per share after growth, replacement, financing and dilution.')
    table(c,[
        ['Company / 10 Dec close','Completed conclusion','Next decision-changing evidence'],
        ['<b>Pricol / ₹635.45</b><br/>Active conditional thesis','Slower expansion removes modeled primary equity. It still needs new borrowing and earns less.','Entity capital plan matched to customer programs, repayments and dilution.'],
        ['<b>CMS / ₹212.08</b><br/>Conditional cash candidate','The working ten-year return is '+pct(w['values']['10']['irr'])+'. A permanently lighter investment budget improves it.','Recurring equipment spend, collections and contract renewal contribution.'],
        ['<b>CCL / ₹993.10</b><br/>Active shortlist','A temporary bridge must fund the later factory ramp. The project needs stronger contribution at a 10% comparison rate.','Commercial quotations, customer continuity and eligible project finance.'],
        ['<b>Vintage / ₹157.33</b><br/>New discovery lead','Expansion is relevant to competition. No fully diluted shareholder valuation has been established.','Allotment-by-allotment cash and ownership bridge plus remaining project payments.'],
    ],[180,290,BODY-470],M,452,9.5)
    box(c,M,160,BODY,87,'THE CHANGE IN OUR UNDERWRITING',
        'Test the operating choice behind the funding need. Slower growth must earn later. Temporary savings must stay temporary. Delayed capacity must preserve deliveries or count the lost business.',size=12)
    link(c,'Full cases, assumptions, source receipts and independent reviews',base+'README.md',M,56,BODY)
    c.showPage()

    header(c,2,'CMS: the duration of a saving matters',
        'Ten-year annualized return at ₹212.08. Same working operation and primary exit convention unless labeled otherwise.')
    paths=[('₹200cr initial recurring capex',w,TEAL),
        ('₹125cr only in year one',cms['challenges']['year1_capex125_then_normal_budget'],TEAL),
        ('₹125cr recurring initial budget',cms['challenges']['low_capex125_recurring_unverified'],ORANGE),
        ('₹250cr recurring initial budget',cms['challenges']['capex250_recurring'],MUTED)]
    for i,(label,d,fill) in enumerate(paths):
        bar(c,label,d['values']['10']['irr']*100,M,434-i*43,BODY,high=16,fill=fill,label_width=260)
    paragraph(c,'Recurring budgets grow 6% annually through year 5, then 4%. The one-year case returns to the normal ₹200cr-based path in year 2. Orange requires an enduring change in capital intensity, with replacement and service quality intact.',M,273,BODY,9.4)
    cw=(BODY-18)/2
    box(c,M,220,cw,119,'FUNDED CASH DOES NOT PROVE REPLACEMENT',
        'Working owner cash begins at ₹262.78cr. Selected historical cash after capex, leases and customer finance is ₹143.80cr before acquisition cash. Normalization needs an actual cash bridge.',size=10.2)
    box(c,M+cw+18,220,cw,119,'THE OPERATING CASE STILL HAS A PATH',
        'Fixed fees, route density and repricing can support returns even as ATM withdrawals fall. Retaining the current analytical operating valuation gives '+pct(w['retained_operating_valuation']['10']['irr'])+' over ten years.',color=ORANGE,size=10.2)
    paragraph(c,'RBI October bank/card scope: machines +1.12%, debit ATM withdrawals −9.33% by count and −6.96% by value year on year. These are provisional market data, not CMS same-machine activity. Primary working exit: 12x funded owner cash, with surplus credited once. Core paths need no new external capital under their assumptions.',M,85,BODY,8.8)
    link(c,'CMS cash schedules, reverse spending tests and primary RBI / issuer sources',base+'cms/README.md',M,43,BODY,8)
    c.showPage()

    header(c,3,'Pricol: slower growth can reduce dilution',
        'The slower case preserves the initial investment envelopes and delays the revenue and margin benefit with the spending.')
    labels=[('Accelerated working','working_imported'),('Slower 8-year / 6-year programs','paced_8_6_without_primary_equity'),('Flat revenue + reserve bridge','flat_revenue_with_primary_reserve_bridge')]
    rows=[['Capital policy','Primary equity','Gross 10-year debt draws','Five-year IRR','Ten-year IRR']]
    for label,key in labels:
        rows.append([label,f'₹{funding(key,"gross_primary_equity"):,.2f}cr',f'₹{funding(key,"gross_debt_draws"):,.2f}cr',pct(pv(key,5)),pct(pv(key,10))])
    table(c,rows,[224,125,150,130,BODY-629],M,448,9.3)
    paragraph(c,'Gross borrowing includes refinancing of repayments. It is not closing net debt. The model caps are hypothetical, not signed facilities. The flat counterfactual cancels discretionary technology expansion, retains the capacity program and includes a ₹6.99cr reserve bridge. Its commercial feasibility is unproven.',M,303,BODY,9.2)
    cw=(BODY-18)/2
    box(c,M,235,cw,116,'CAPITAL AND CUSTOMER PROGRAMS MOVE TOGETHER',
        'Additional technology spending: ₹1,100cr over 4 → 8 years. Retained capacity: ₹450cr over 3 → 6 years. Maintenance, leases, working capital and calendar-year technology refresh continue.',size=10.2)
    box(c,M+cw+18,235,cw,116,'EXIT VALUE REMAINS CONSEQUENTIAL',
        'Slower ten-year return: '+pct(pv('paced_8_6_without_primary_equity',10))+' at 16x / 14x EBITDA after cash leases. At 12x / 10x it is '+pct(pv('paced_8_6_without_primary_equity',10,'lower_multiple'))+'. About 97.7% of its undiscounted receipts arrive at sale.',color=ORANGE,size=10.2)
    paragraph(c,'The strongest purchase case remains qualified OEM relationships, electronics growth, bank access and potential sponsor capability. An executable plan can clear the funding condition without copying our synthetic equity amount. A secondary promoter sale pays the sellers. An assumed reserve breach is not by itself a default forecast.',M,100,BODY,9.5)
    link(c,'Pricol final v4 model, preserved revisions, facilities and independent reconstruction',base+'pricol/README.md',M,46,BODY,8.2)
    c.showPage()

    header(c,4,'CCL: match the deliveries before comparing plants',
        'Cash-funded project NPV at 10%, ₹ crore. Common 20-year calendar. These are project scenarios, not stock-return forecasts.')
    choices=[('Build now',npv('build_now'),MUTED),('Delay + full delivery bridge',npv('bridge_three_years_then_own'),MUTED),('One-year bridge + faster ramp',npv('bridge_one_year_fast_owned_ramp'),TEAL)]
    favorable=next(v['npv_cr']['0.1'] for v in ccl['margin_grid'] if v['strategy']=='build_now' and v['owner_mature_ebitda_per_kg_inr']==300)
    choices.append(('Build now at ₹300/kg',favorable,TEAL))
    zero_x=M+260+(BODY-58-260)*190/255
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(zero_x,292,zero_x,452)
    text(c,'0',zero_x-3,458,8.5,False,MUTED)
    for i,(label,v,fill) in enumerate(choices):
        bar(c,label,v,M,434-i*42,BODY,low=-190,high=65,suffix='',fill=fill,label_width=260)
    paragraph(c,'Working mature owned EBITDA: ₹220/kg. The ₹300/kg row changes realization and the associated receivables, with other unit costs fixed. Build-now and the full bridge each deliver 92,100 tonnes. The faster-ramp case assumes 60% starting utilization and no extra acceleration cost.',M,275,BODY,9.1)
    cw=(BODY-24)/3
    box(c,M,220,cw,105,'₹280.32 / kg',
        'Mature owned EBITDA needed for build-now zero NPV at 10%.',size=11)
    box(c,M+cw+12,220,cw,105,'3,300 TONNES',
        'Unserved if the bridge lasts one year and the later plant follows its ordinary ramp.',color=ORANGE,size=10.5)
    box(c,M+2*(cw+12),220,cw,105,'₹160.81cr',
        'Modeled mature working capital. Credit eligibility and renewal remain conditional.',size=10.8)
    paragraph(c,'Assumed plant ₹550cr, 6,000 tonnes nameplate, 85% mature utilization, ₹60/kg contract spread before oversight, flat nominal unit economics, annual sustaining spend, full working-capital recovery and zero salvage. Cash tax 25%, no carried losses or extra replacement-depreciation shield. Group credit does not establish a plant loan. Rival supply tests contribution without proving oversupply.',M,98,BODY,9.1)
    link(c,'CCL matched project paths, contribution thresholds, group reverse valuation and competitor evidence',base+'ccl/README.md',M,44,BODY,8.1)
    c.showPage()

    header(c,5,'A new Indian lead: Vintage Coffee',
        'Discovery priority only. The current ₹157.33 price has no fully funded, fully diluted valuation in this packet.')
    cw=(BODY-24)/3
    box(c,M,450,cw,125,'CAPACITY CLAIM',
        'Management describes a first 5,500-tonne freeze-dried project at roughly ₹550cr, with ₹220cr incurred. Letters of intent are not proof of binding volumes.',size=10.3)
    box(c,M+cw+12,450,cw,125,'CASH ACTUALLY RECEIVED',
        'November warrants paid ₹15.99cr upfront. More cash depends on conversion. The earlier ₹191.33cr issue receipts were fully used by September, per its monitoring report.',color=ORANGE,size=10.1)
    box(c,M+2*(cw+12),450,cw,125,'NEXT CAPITAL LEDGER',
        'Reconcile allotments, conversions, diluted shares, usable borrowing and remaining project payments. Then test customer contribution after working capital.',size=10.3)
    table(c,[
        ['Research lane','Evidence that would change the current decision'],
        ['Pricol','Actual entity funding and investment pace matched to qualified customer programs.'],
        ['CMS','A recurring spending and collection bridge that supports replacement and renewal margins.'],
        ['CCL','Commercial plant / bridge economics, customer continuity and project-eligible funding.'],
        ['Vintage','A reconciled capital ledger and binding customer economics before valuation.'],
    ],[130,BODY-130],M,310,9.5)
    paragraph(c,'Source discipline: official NSE completed-session rows, issuer filings, rating reports and RBI tables. Three independently coded reviews reconstruct the shared assumptions. They test arithmetic, not investment skill. Pricol revisions and source acquisition failures remain visible. RateGain, Kirloskar and Ajanta retain their separate dated cases.',M,115,BODY,9.2)
    link(c,'Vintage November call and capital filings',base+'vintage-discovery.md',M,70,BODY/2,8.6)
    link(c,'Original-source inventory and custody scope',base+'source-originals.json',M+BODY/2,70,BODY/2,8.6)
    link(c,'Full research, execution history and reviews',base+'README.md',M,49,BODY/2,8.6)
    link(c,'Official NSE equity archive: 10 December 2026','https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261210_F_0000.csv.zip',M+BODY/2,49,BODY/2,8.6)
    c.showPage()
    c.save()


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    render(args.output)
    print(args.output)
