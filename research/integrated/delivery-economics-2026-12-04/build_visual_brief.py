#!/usr/bin/env python3
"""Render a visual reading aid from the reviewed case outputs.

Requires ReportLab. This script formats saved results and does not run valuations.
Usage: python build_visual_brief.py --output-dir /absolute/output/directory
"""
import argparse
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

W,H=960,600
NAVY=colors.HexColor('#132E3F')
TEAL=colors.HexColor('#087F8C')
BLUE=colors.HexColor('#3D6FA8')
GOLD=colors.HexColor('#B56C16')
RED=colors.HexColor('#A84436')
INK=colors.HexColor('#253849')
MUTED=colors.HexColor('#596B76')
BG=colors.HexColor('#F5F7F8')
LINE=colors.HexColor('#D8E1E6')
WHITE=colors.white
ROOT=Path(__file__).resolve().parent

def register_fonts():
    font_dir=Path('/usr/share/fonts/truetype/liberation')
    paths={'BriefSans':font_dir/'LiberationSans-Regular.ttf','BriefSans-Bold':font_dir/'LiberationSans-Bold.ttf'}
    for name,path in paths.items():
        pdfmetrics.registerFont(TTFont(name,str(path)))
    pdfmetrics.registerFontFamily('BriefSans',normal='BriefSans',bold='BriefSans-Bold')
    return {name:hashlib.sha256(path.read_bytes()).hexdigest() for name,path in paths.items()}

def pct(value):
    return 'Not funded' if value is None else f'{value*100:.2f}%'

def load(name):
    return json.loads((ROOT/name).read_text())

def para(c,text,x,y,w,size=11,color=INK,bold=False,leading=None,max_height=None):
    style=ParagraphStyle('p',fontName='BriefSans-Bold' if bold else 'BriefSans',fontSize=size,leading=leading or size*1.35,textColor=color,spaceAfter=0)
    p=Paragraph(text,style)
    _,height=p.wrap(w,H)
    if max_height is not None and height>max_height+0.1:
        raise ValueError(f'Text overflow {height}>{max_height}: {text[:80]}')
    p.drawOn(c,x,H-y-height)
    return height

def box(c,x,y,w,h,fill=WHITE,stroke=LINE,radius=9):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.roundRect(x,H-y-h,w,h,radius,stroke=1,fill=1)

def line(c,x1,y1,x2,y2,color=LINE,width=1):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x1,H-y1,x2,H-y2)

def base(c,number,title,subtitle,source=''):
    c.setFillColor(BG)
    c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(NAVY)
    c.rect(0,H-8,W,8,fill=1,stroke=0)
    para(c,'INVESTMENT RESEARCH  /  4 DECEMBER 2026',38,25,850,10,TEAL,True)
    para(c,title,38,48,885,27,NAVY,True,max_height=42)
    para(c,subtitle,38,90,885,11,MUTED,max_height=35)
    line(c,38,553,922,553)
    para(c,source,38,563,835,8.0,MUTED,max_height=28)
    para(c,f'{number:02d} / 08',870,565,60,9,MUTED,True)

def card(c,x,y,w,h,kicker,title,body,color=TEAL):
    box(c,x,y,w,h)
    para(c,kicker.upper(),x+16,y+13,w-32,9,color,True)
    para(c,title,x+16,y+33,w-32,16,NAVY,True,max_height=46)
    para(c,body,x+16,y+88,w-32,11,INK,max_height=h-100)

def grid(c,headers,rows,x,y,width,col_widths,row_height=38,font=10.3):
    xs=[x]
    for v in col_widths:
        xs.append(xs[-1]+width*v)
    box(c,x,y,width,32+len(rows)*row_height,WHITE,LINE,5)
    c.setFillColor(NAVY)
    c.rect(x,H-y-32,width,32,fill=1,stroke=0)
    for i,header in enumerate(headers):
        para(c,escape(header),xs[i]+10,y+8,xs[i+1]-xs[i]-20,9.5,WHITE,True,max_height=20)
    for j,row in enumerate(rows):
        top=y+32+j*row_height
        if j%2==1:
            c.setFillColor(colors.HexColor('#EEF3F5'))
            c.rect(x,H-top-row_height,width,row_height,fill=1,stroke=0)
        for i,text in enumerate(row):
            para(c,str(text),xs[i]+10,top+9,xs[i+1]-xs[i]-20,font,INK,bold=i==0,max_height=row_height-12)

def horizontal_bar(c,label,value,max_value,x,y,w,color=TEAL,suffix=''):
    para(c,label,x,y,190,10.5,INK,True,max_height=30)
    c.setFillColor(LINE)
    c.roundRect(x+195,H-y-20,w-250,15,4,fill=1,stroke=0)
    c.setFillColor(color)
    c.roundRect(x+195,H-y-20,max(1,(w-250)*value/max_value),15,4,fill=1,stroke=0)
    para(c,f'{value:g}{suffix}',x+w-48,y-1,50,12,color,True)

def n_value(data,name,horizon,convention):
    values=data['scenario_results'][name]['valuations']
    return next((x for x in values if x['horizon_years']==horizon and x['convention']==convention),None)

def build(out):
    font_hashes=register_fonts()
    g=load('geberit/results.json')
    gi=load('geberit/inputs.json')
    n=load('novonesis/results.json')
    ni=load('novonesis/inputs.json')
    primary='primary_funded_cash_20x'
    retained='retained_current_cash_ebitda_multiple'
    gp=lambda s,h,k:g['scenarios'][s]['horizons'][str(h)]['conventions'][k]['irr_chf']
    nv=lambda s,h,k:n_value(n,s,h,k)['irr'] if n_value(n,s,h,k) else None
    out.mkdir(parents=True,exist_ok=True)
    target=out/'delivered-outcomes-and-owner-cash-2026-12-04.pdf'
    c=canvas.Canvas(str(target),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Delivered outcomes and owner cash | 4 December 2026')
    c.setAuthor('Investment research')

    base(c,1,'Useful technology must earn its investment case.','Global needs, small recurring tasks and the cash left for shareholders.','Sources: reviewed Geberit and Novonesis inputs/results, reference closes 3 Dec 2026. Conditional arithmetic, not expected-return rankings.')
    para(c,'TWO FULL CASES. BOTH WAIT FOR PRICE OR EVIDENCE.',38,138,880,12,TEAL,True)
    card(c,38,168,426,170,'Geberit  |  CHF 586.20','Repairability has value. Price is demanding.','Installer familiarity and parts support are plausible advantages. Current funding details and the disclosed investigation remain unresolved.',TEAL)
    card(c,486,168,436,170,'Novonesis B  |  DKK 454.70','Process productivity needs funded capacity.','New capacity, acquisitions and customer savings require verification. The adverse financing path fails under the stated accelerated schedule.',BLUE)
    para(c,'WORKING TEN-YEAR ANNUALIZED RETURN',38,357,510,10,TEAL,True)
    grid(c,['Case','Primary convention','Retain current valuation'],[['Geberit, CHF',pct(gp('working',10,'primary')),pct(gp('working',10,'retained_current'))],['Novonesis B, DKK',pct(nv('working',10,primary)),pct(nv('working',10,retained))]],38,380,884,[.36,.30,.34],row_height=39)
    para(c,'The valuation convention is a major assumption. Returns are in different quote currencies, before personal tax, and are not directly comparable risk scores.',38,504,884,10.3,MUTED,max_height=35)
    c.showPage()

    base(c,2,'Cooling: affordable comfort and reliable service.','A global requirement becomes valuable only when a person or business can afford the delivered outcome.','Sources: UNEP Global Cooling Watch 2025, physical pp10,41. Kent et al. 2023 publisher abstract and CBE author presentation p15. Cooling sources C01,C12,C13.')
    box(c,38,140,540,270)
    para(c,'INSTALLED COOLING CAPACITY, TW',55,157,490,12,TEAL,True)
    horizontal_bar(c,'2022 model baseline',22,70,55,202,500,BLUE)
    horizontal_bar(c,'2050 baseline pathway',68,70,55,250,500,GOLD)
    horizontal_bar(c,'2050 load reduction',40,70,55,298,500,TEAL)
    para(c,'UNEP scenarios. Capacity is not annual electricity, equipment revenue or shareholder cash. Better design can reduce the capacity needed.',55,345,490,11,MUTED,max_height=52)
    box(c,600,140,322,270)
    para(c,'A SMALL ROUTINE, A MEASURED RESULT',617,157,287,10,TEAL,True)
    para(c,'32%',617,190,270,48,TEAL,True)
    para(c,'less cooling energy in one office study',617,252,280,16,NAVY,True,max_height=48)
    para(c,'35 people, 11 weeks, Singapore. 24 C without fans versus 26.5 C with fans. Reported thermal satisfaction did not worsen.',617,314,280,11,INK,max_height=66)
    grid(c,['Track the outcome','Track the full cost','Track who captures value'],[['Usable hours, comfort and uptime','Purchase, energy, finance and repairs','Customer savings, supplier margin and required capital']],38,433,884,[.33,.34,.33],row_height=66,font=11)
    para(c,'The 32% is a context-specific combined-setting result. It is not a universal household saving or a reduction in all building energy.',38,536,884,8.5,MUTED,max_height=12)
    c.showPage()

    base(c,3,'Geberit: durable use does not settle the price.','Full case | Ordinary SIX-listed equity | Completed secondary reference close: 3 December 2026.','Sources: Geberit annual/interim reports and medium-term goals, G01-G03,G16. Model inputs, results and independent reconstruction. CHF returns include 0.5% entry/exit costs.')
    grid(c,['Scenario','Primary 5y / 10y','Retained-current 5y / 10y'],[[s.title(),pct(gp(s,5,'primary'))+' / '+pct(gp(s,10,'primary')),pct(gp(s,5,'retained_current'))+' / '+pct(gp(s,10,'retained_current'))] for s in ['adverse','working','success']],38,143,884,[.25,.37,.38],row_height=38)
    card(c,38,310,278,182,'Customer mechanism','Repair without major disruption','Parts availability and installer familiarity help. Competitive systems and compatible tools limit a blanket lock-in claim.')
    card(c,335,310,287,182,'Fund the capability','CHF 230m annual investment floor','The model funds the disclosed plan through 2029. This timing assumption is explicit. Growth capital is charged before distributions.')
    card(c,641,310,281,182,'Still open','Maturities and investigation','Synthetic residual debt is not a verified maturity. Accelerating it to 2027 creates a CHF 68.17m adverse reserve gap.',GOLD)
    para(c,'Working terminal conventions: 18.18x next-year funded enterprise cash versus 33.13x retained current cash valuation. Pending investigation does not establish misconduct.',38,510,884,10.2,MUTED,max_height=30)
    c.showPage()

    base(c,4,'Novonesis: future capacity has a cash price.','Full case | Nasdaq Copenhagen B shares | DKK quote, EUR operating model, explicit share-class policy.','Sources: Novonesis FY25/9M26 reports, March2026 Articles, ECB3Dec FX, issuer buyback notice. Reviewed calculator and independent reconstruction. Personal taxes excluded.')
    grid(c,['Scenario','Primary 5y / 10y','Retained-current 5y / 10y'],[['Adverse','Not funded','Not funded'],['Working',pct(nv('working',5,primary))+' / '+pct(nv('working',10,primary)),pct(nv('working',5,retained))+' / '+pct(nv('working',10,retained))],['Success',pct(nv('success',5,primary))+' / '+pct(nv('success',10,primary)),pct(nv('success',5,retained))+' / '+pct(nv('success',10,retained))]],38,143,884,[.25,.37,.38],row_height=38)
    card(c,38,310,278,182,'Capital already matters','2026 modeled capex: 14% of sales','This uses the upper end of guidance. The model funds capacity, R&amp;D, working capital and acquisition claims before owner distributions.')
    card(c,335,310,287,182,'Minority economics','B shares have legal preferences','Dividend and liquidation terms differ from voting rights. Modeled positive distributions clear the thresholds, under an explicit AGM policy assumption.')
    card(c,641,310,281,182,'Adverse funding test','EUR 172.15m requirement in 2028','This uses accelerated assumed repayments and earliest facility expiry. It is a conditional funding failure, not a verified contractual default.',GOLD)
    para(c,'Primary: 20x funded forward cash. Retained: about 19.54x EBITDA after rent and special costs, equivalent to about 35.2x terminal funded cash. These are different denominators.',38,507,884,10.3,MUTED,max_height=35)
    c.showPage()

    base(c,5,'Customer value is stronger evidence when the payer speaks.','Targeted follow-up on Rational and Veralto. Their prior valuations and WAIT decisions are unchanged.','Sources: RUH Bath 13Sep2019 release, NHS England food standards2022, Polk County15Sep2026 approval and attached Hach agreement. Customer follow-up CF01,CF03-CF05.')
    box(c,38,142,426,340)
    para(c,'RATIONAL  /  HISTORICAL CUSTOMER ACCOUNT',55,159,390,10,TEAL,True)
    para(c,'GBP 100,000 kitchen investment',55,192,390,23,NAVY,True,max_height=65)
    para(c,'NHS Bath reported five VarioCookingCentres replacing seven pans and 10% less annual meat purchasing. The release dates to 2019.',55,267,390,12,INK,max_height=66)
    para(c,'What it supports',55,348,390,11,TEAL,True)
    para(c,'A useful customer mechanism. Complete installed cost, repairs, measured utilities and durable whole-kitchen payback remain missing.',55,372,390,12,INK,max_height=74)
    box(c,486,142,436,340)
    para(c,'VERALTO / HACH  /  PUBLIC CUSTOMER RECORD',503,159,402,10,BLUE,True)
    para(c,'USD 180,000 estimated annual expense',503,192,402,23,NAVY,True,max_height=65)
    para(c,'Polk County approved a three-year sole-source agreement. A narrower service proposal totals USD 116,682.86 over three years.',503,267,402,12,INK,max_height=66)
    para(c,'What limits capture',503,348,402,11,BLUE,True)
    para(c,'The attachment includes a 10% volume discount and 90-day service cancellation. Approval is verified. Full execution, payment and supplier margin are not.',503,372,402,12,INK,max_height=80)
    para(c,'Recurring usefulness can coexist with customer bargaining power. A supplier testimonial, customer budget, approved contract and paid cash receipt are separate evidence states.',38,508,884,11,MUTED,max_height=34)
    c.showPage()

    base(c,6,'Two new leads challenge a simple cooling thesis.','Blue Star and Daikin remain bounded discovery leads. No current stock valuation or purchase conclusion was completed for either.','Sources: Blue Star Q2FY27 press/update and NSE H1 filing, cooling C03-C05. Daikin H1FY2026 report/presentation and11Nov2026 architecture announcement, C06-C07,C11.')
    grid(c,['Latest reviewed period','Revenue growth','Margin and basis','What the headline hides'],[['Blue Star Q2FY27','21.0%','EBITDA: 7.6% to 6.9%','Unitary margin: 6.2% to 2.3%.<br/>Asset sale helped reported profit.'],['Daikin H1FY2026','17.4%','Operating profit:<br/>9.9% to 9.3%','Currency and product mix matter.<br/>Buybacks also consume cash.']],38,145,884,[.24,.16,.22,.38],row_height=68,font=11)
    card(c,38,348,426,168,'Blue Star','Find the cash behind the orders','Separate room AC, projects and commercial systems. Reconcile investing outflows, working capital and capacity returns. Order-book scopes were reconciled.')
    card(c,486,348,436,168,'Daikin','Delivery and customer economics remain open','The reference architecture serves a 60 MW IT load. Some components target H2 2027 availability. Paid deployment and returns remain unverified.',BLUE)
    c.showPage()

    base(c,7,'My 2035 outlook: capability grows, delivery stays uneven.','Qualitative expectations derived from this research. No calibrated probabilities or new scored forecasts are claimed.','Analyst synthesis. Evidence anchors: UNEP cooling scenarios, four full-company cases, current customer follow-up and conditional funding models. Existing HF01-HF12 remain prospective.')
    grid(c,['Expectation','Why it could hold','What would weaken it'],[['Affordability governs adoption','A purchase must fit the full bill over its life.','Low-cost alternatives or financing change who captures the saving.'],['Implementation retains value','Installation, workflow and upkeep affect the realized outcome.','Automation or standardization makes implementation cheap and interchangeable.'],['Repairability earns attention','Long-lived assets make access to parts and service useful.','Replacement becomes cheaper, or customers defer upkeep.'],['Capacity growth needs funding','Facilities, working capital and development absorb cash before returns.','Better capital productivity or less intensive designs reduce the requirement.'],['Proof of savings becomes valuable','Customers can compare operating cost, uptime and total effort.','Measurement is weak, benefits are nonfinancial or switching costs dominate.']],38,143,884,[.26,.37,.37],row_height=63,font=10.8)
    para(c,'Human welfare and shareholder returns remain separate outcomes. Better access can benefit society even when competition or a high starting price limits investment returns.',38,508,884,11,MUTED,max_height=34)
    c.showPage()

    base(c,8,'The next work is specific enough to change decisions.','Research priority is determined by missing evidence, not by an assumed return ranking.','Full packet: github.com/roylkng/market-research/tree/main/research/integrated/delivery-economics-2026-12-04 | Models use Python3.12.14. No new trade or schedule.')
    grid(c,['Case','Decisive next evidence'],[['Geberit','Current investigation status and exposure. Actual gross debt, residual maturity and facility headroom. Matched installer economics.'],['Novonesis','Contractual maturity detail, post-acquisition claims and capacity utilization. Named customer savings and full acquisition returns.'],['Rational / Veralto','Whole-life kitchen payback and paid maintenance economics. Acquisitions measured against all capital paid.'],['Blue Star / Daikin','Recurring service economics, complete investing bridges and incremental capacity returns before a priced case.']],38,140,884,[.23,.77],row_height=57,font=10.6)
    para(c,'PRIMARY SOURCE STARTING POINTS',38,427,884,10,TEAL,True)
    urls=[('Geberit annual report and goals','https://reports.geberit.com/annual-report/2025/'),('Novonesis nine-month report','https://backend.novonesis.com/sites/default/files/document/2026-11/Novonesis_2026_27_9M_Interim_report.pdf'),('UNEP Global Cooling Watch 2025','https://wedocs.unep.org/server/api/core/bitstreams/61bbded2-430c-49ea-9118-6eb2f30c1026/content'),('Daikin November cooling architecture','https://www.daikin.com/press/2026/20261111'),('NHS Bath customer release','https://www.ruh.nhs.uk/media/documents/2019_09_13_Kitchens.pdf'),('Full research and evidence ledgers','https://github.com/roylkng/market-research/tree/main/research/integrated/delivery-economics-2026-12-04')]
    for i,(label,url) in enumerate(urls):
        x=38+(i%2)*450
        y=451+(i//2)*24
        para(c,escape(label),x,y,420,10.7,BLUE,True,max_height=18)
        c.linkURL(url,(x,H-y-17,x+420,H-y),relative=0)
    c.save()
    receipt={'issued':'2026-12-04','file':target.name,'pages':8,'purpose':'Visual reading aid, not a separate valuation model','bound_result_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['geberit/results.json','novonesis/results.json']},'embedded_font_sha256':font_hashes,'pdf_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'pdf_bytes':target.stat().st_size,'source_scope':'Exact dates and complete caveats remain in the full cases. Images and charts are generated from cited facts and reviewed results.'}
    (out/'visual-brief-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--output-dir',type=Path,required=True)
    args=ap.parse_args()
    build(args.output_dir)
