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
    para(c,'INVESTMENT RESEARCH  /  8 DECEMBER 2026',38,25,850,10,TEAL,True)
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

def link(c, text, url, x, y, width=850):
    height=para(c,text,x,y,width,9,TEAL)
    c.linkURL(url,(x,H-y-height,x+width,H-y),relative=0,thickness=0)


def build(out):
    fonts=register_fonts()
    data=load('brief-data.json')
    for relative, expected in data['source_models'].items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==expected, relative
    out.mkdir(parents=True,exist_ok=True)
    target=out/'capability-cash-and-investment-decisions-2026-12-08.pdf'
    c=canvas.Canvas(str(target),pagesize=(W,H),pageCompression=1,invariant=1)
    c.setTitle('Capability, cash and investment decisions | 8 December 2026')
    c.setAuthor('Investment research')
    repo='https://github.com/roylkng/market-research/tree/main/research/integrated/delivery-and-convergence-2026-12-08/'

    base(c,1,'Capability is growing. The cash outcome varies.','Two full cooling cases, a financing milestone at RateGain, and a sharper global outlook.','Read with the full cases. Quote-currency scenario returns are conditional, before personal tax, with no assigned probabilities.')
    card(c,38,141,426,171,'2035 working outlook','More capability. Uneven delivery.','Adoption, affordability, reliable implementation and competition determine who receives the benefit. This is an unweighted scenario.',TEAL)
    card(c,486,141,436,171,'Investment progress','RateGain clears a stale financing barrier.','The original facility is reported repaid. Operating delivery and valuation now carry more decision weight than the exact refinancing rate.',BLUE)
    rows=[]
    for v in data['decision_rows']:
        rows.append([v['company'],v['price'],v['primary_10y'],v['retained_10y'],v['decision_short']])
    grid(c,['Case','7 Dec reference','Working 10y','Retain valuation','Decision'],rows,38,333,884,[.17,.18,.18,.20,.27],row_height=44,font=10.3)
    para(c,'The models use different terminal denominators and cash policies. This table compares assumptions and decisions, not calibrated risk-adjusted returns.',38,505,884,10.3,MUTED,max_height=32)
    c.showPage()

    base(c,2,'Follow each link from invention to owner cash.','A valuable human outcome and an attractive security are separate judgments.','Analytical framework. The arrows describe necessary questions, not an estimated universal causal model.')
    nodes=[(38,145,'1  CAPABILITY','Can it perform the required task?'),(340,145,'2  USE','Does it work repeatedly in real conditions?'),(642,145,'3  CUSTOMER VALUE','Does the full benefit exceed the full bill?'),(642,325,'4  SUPPLIER CAPTURE','Can competition and claims leave a margin?'),(340,325,'5  FUNDED CASH','Is growth funded before cash is counted?'),(38,325,'6  PRICE PAID','Does the security offer enough return?')]
    for x,y,title,body in nodes:
        box(c,x,y,280,132)
        para(c,title,x+16,y+17,248,11,TEAL,True)
        para(c,body,x+16,y+48,248,16,NAVY,True,max_height=66)
    for x1,y1,x2,y2 in [(318,211,340,211),(620,211,642,211),(782,277,782,325),(642,391,620,391),(340,391,318,391)]:
        line(c,x1,y1,x2,y2,TEAL,2)
        c.setFillColor(TEAL)
        p=c.beginPath();p.moveTo(x2,H-y2)
        if x2>x1:p.lineTo(x2-7,H-y2+4);p.lineTo(x2-7,H-y2-4)
        elif x2<x1:p.lineTo(x2+7,H-y2+4);p.lineTo(x2+7,H-y2-4)
        else:p.lineTo(x2-4,H-y2+7);p.lineTo(x2+4,H-y2+7)
        p.close();c.drawPath(p,fill=1,stroke=0)
    para(c,'Counterforce to watch: cheaper and more standardized technology can improve lives while making installation, equipment or software less profitable.',38,487,884,13,INK,True,max_height=44)
    c.showPage()

    base(c,3,'The macro baseline allows growth and fragility.','OECD outlook published 4 December 2026. Forecasts are conditional, not realized annual outcomes.','Source: OECD Economic Outlook 120, Table 1.1, physical PDF page 16. Captured document is labelled preliminary.')
    grid(c,['Economy','2026','2027','2028'],[['World','3.2%','3.3%','3.3%'],['United States','2.5%','2.4%','2.2%'],['Euro area','1.0%','1.1%','1.3%'],['Japan','0.9%','0.8%','0.7%'],['China','4.6%','4.3%','4.1%'],['India, fiscal years','7.5%','6.9%','7.0%']],38,141,504,[.43,.19,.19,.19],row_height=40,font=11)
    card(c,562,141,360,166,'Baseline','AI investment supports demand.','Energy disruption and thinner buffers coexist with growth. A good GDP forecast does not establish a good share purchase.',BLUE)
    card(c,562,323,360,160,'Conditional stress','Joint shocks matter.','OECD simulation lowers 2027 growth by about 0.7 percentage points. It is not a forecast probability.',GOLD)
    para(c,'World uses PPP weights. India uses fiscal years beginning in April. Country periods are not fully aligned, so this is not a ranking.',38,437,504,10.5,MUTED,max_height=44)
    link(c,'Primary forecast table and full methodology','https://www.oecd.org/content/dam/oecd/en/publications/reports/2026/12/oecd-economic-outlook-volume-2026-issue-2_a0662bef/7d1b78b8-en.pdf',38,506,500)
    c.showPage()

    base(c,4,'AI assistance and retained skill need two measures.','A better assisted answer does not tell us everything about future independent judgment.','Source: NBER working paper 34851, revised October 2026. Argentina, September-November 2025. Not peer reviewed.')
    para(c,'EDUCATION-GROUP TASK PERFORMANCE GAP',38,145,540,11,TEAL,True)
    horizontal_bar(c,'Without AI',.548,.60,38,179,515,BLUE,' SD')
    horizontal_bar(c,'With AI',.139,.60,38,230,515,TEAL,' SD')
    para(c,'1,174 adults. GPT-4.1. The immediate unassisted follow-up retained some gain for the lower-education group, but a substantial gap returned.',38,287,510,12,INK,max_height=85)
    para(c,'This does not demonstrate long-term retention. Effort was not independently randomized. Non-completion and grading methods constrain interpretation.',38,390,510,11,MUTED,max_height=75)
    card(c,576,141,346,323,'Routine to explore','Create. Check. Explain.','Write an initial answer. Ask for critique. Verify the decisive claim. Close the tool and explain the result. Revisit later.<br/><br/>Track assisted quality and independent understanding separately. This exact routine is our proposal, not the tested treatment.',TEAL)
    link(c,'Read the working paper and limits','https://www.nber.org/papers/w34851',38,505,500)
    c.showPage()

    b=data['bluestar']
    base(c,5,'Blue Star: growing demand meets price competition.','Full case at the completed 7 December NSE close. Amounts below are INR crore.','Sources: FY2026 annual report, H1FY2027 results, 30 October call and official NSE 7 December bhavcopy. See source ledger.')
    grid(c,['Cash question','Resolved or retained'],[['181.20 vs 169.43','11.77 overdraft reconciles the two figures.'],['104.79 other investing','Treasury purchases and deposits, net of rent.'],['Reported 289.43 net cash','66.64 extension remains unproven and excluded.'],['FY2026 cash conversion','CFO 153.81 versus PAT 527.33. Payables mattered.']],38,143,884,[.30,.70],row_height=43,font=11)
    card(c,38,369,426,162,'Business test','Demand alone cannot protect margins.','Management describes industry capacity at 1.7-2x demand and price increases reversed through offers. Worker fatalities require their own scrutiny.',GOLD)
    card(c,486,369,436,162,b['decision_short'],'Working 10y: '+b['primary_10y'],'Retain current valuation: '+b['retained_10y']+'. '+b['key_limit'],BLUE)
    c.linkURL(repo+'bluestar/',(38,20,860,46),relative=0,thickness=0)
    c.showPage()

    d=data['daikin']
    base(c,6,'Daikin: service potential must fund its expansion.','Full case at JPY 24,130, completed 7 December secondary-source reference close.','Sources: H1 results, integrated report, FUSION30 and 5 November Q&A. Fiscal year ends March 2027. See full case for legal and cash limits.')
    card(c,38,142,426,175,'Customer evidence','Estimated savings, incomplete payback.','Two rooftop units were monitored. Energy savings use a modeled conventional baseline. Daikin funded the study. Complete installed-cost returns and group-wide retention remain unproven.',TEAL)
    card(c,486,142,436,175,'Supplier capture','Solutions are not all high margin.','Management says overall commercial-solutions gross margin is not significantly different from equipment. Some maintenance and parts activities earn more.',GOLD)
    grid(c,['Investment commitment','Decision relevance'],[['JPY 1.3tn five-year capex plan','Fund capability before counting distributable cash.'],['Acquisition and other commitments','Do not distribute the same cash twice.'],['Working 10y: '+d['primary_10y'],'Retain current valuation: '+d['retained_10y']]],38,337,884,[.46,.54],row_height=41,font=11)
    para(c,d['decision_short']+'. '+d['key_limit'],38,507,884,10.5,INK,True,max_height=32)
    c.linkURL(repo+'daikin/',(38,20,860,46),relative=0,thickness=0)
    c.showPage()

    base(c,7,'RateGain: financing progress is real, upside conditional.','The 7 December close of INR 619.30 precedes the 18:20 IST repayment disclosure.','Sources: NSE issuer filings 4, 5 and 7 December and pinned 1-2 December models. CAGR assumes residual cash held until exit and valued at par.')
    grid(c,['Milestone','Current evidence'],[['3 Dec facility signature','Verified in corrected 4 Dec disclosure.'],['HDFC disbursement','Not completed as of 4 Dec. Later exact funding bridge unresolved.'],['Original USD 125m facility','Issuer reports fully repaid 7 Dec.'],['Guarantee and other debt','Release remains unconfirmed. USD 40m facility is separate.']],38,140,884,[.31,.69],row_height=39,font=10.7)
    grid(c,['Operating path','18x primary: 5y / 10y','Retain 16.19x: 5y / 10y'],[['Working margin 23%','13.31% / 12.55%','11.26% / 11.68%'],['Reinvestment margin 20%','9.21% / 10.65%','7.21% / 9.78%']],38,350,884,[.34,.33,.33],row_height=41,font=11)
    para(c,'ACTIVE CONDITIONAL COMPOUNDER. The inherited paths grant no new refinancing savings. Margin, paid retention, capital allocation and valuation matter more than the precise interest rate.',38,487,884,12,INK,True,max_height=45)
    c.linkURL(repo+'convergence/',(38,20,860,46),relative=0,thickness=0)
    c.showPage()

    base(c,8,'Next decisions need fewer unknowns, not more themes.','Keep the global scenarios competing. Use small observations to test their mechanisms.','These are research priorities, not portfolio weights. Existing HF01-HF12 remain prospective. No trades or capital authority are added.')
    grid(c,['Priority','Decisive evidence','What would weaken the case'],[['RateGain','Retention, margin and full cash/debt bridge','Expansion consumes cash or needs a richer exit.'],['Blue Star','Price realization, collections and safe delivery','Capacity competition overwhelms demand growth.'],['Daikin','Incremental investment returns and paid solutions','Capital intensity rises without better customer economics.'],['Everyday adoption','Total cost, repeat use, independent competence','Assisted performance masks upkeep or learning costs.']],38,140,884,[.19,.40,.41],row_height=57,font=11)
    para(c,'Three futures remain plausible',38,423,884,16,NAVY,True)
    para(c,'Broad diffusion with cheaper services. Uneven delivery constrained by skills, infrastructure and finance. Investment disappointment followed by cheaper assets. We have not assigned calibrated probabilities.',38,454,884,12,INK,max_height=50)
    link(c,'Full evidence, model assumptions, countercases and reproducible research',repo,38,515,884)
    c.showPage();c.save()
    receipt={'artifact':target.name,'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'size_bytes':target.stat().st_size,'pages':8,'font_sha256':fonts,'scope':'Formats reviewed stored research. No new valuation executions.'}
    (out/'visual-build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args();build(a.output_dir)
