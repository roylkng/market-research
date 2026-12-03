"""Build the dated visual research brief from reviewed packet outputs."""
import argparse
import hashlib
import json
import math
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

W, H = 720, 900
M = 46
CW = W - 2*M
INK = colors.HexColor('#17313F')
MUTED = colors.HexColor('#526875')
TEAL = colors.HexColor('#137C80')
BLUE = colors.HexColor('#3866A3')
AMBER = colors.HexColor('#A56724')
PALE = colors.HexColor('#EDF4F4')
CREAM = colors.HexColor('#FBF7EE')
LINE = colors.HexColor('#D6E1E4')


def setup_fonts():
    root=Path('/usr/share/fonts/truetype/open-sans')
    for name,filename in [('OS','OpenSans-Regular.ttf'),('OSB','OpenSans-Bold.ttf'),('OSI','OpenSans-Italic.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(root/filename)))
    pdfmetrics.registerFontFamily('OS',normal='OS',bold='OSB',italic='OSI',boldItalic='OSB')


def pct(x):
    return f'{100*x:.1f}%'


def compact_pct(x):
    return f'{100*x:g}%'


def multiple(x):
    return f'{x:.1f}x' if abs(x-round(x)) > 0.04 else f'{x:.0f}x'


def costs(entry, exit, unit='percent'):
    if unit == 'basis points':
        left, right = f'{entry*10000:g}', f'{exit*10000:g}'
    else:
        left, right = compact_pct(entry), compact_pct(exit)
    suffix = ' basis points' if unit == 'basis points' else ''
    return f'{left}{suffix} each' if entry == exit else f'{left}{suffix} at entry and {right}{suffix} at exit'


class Brief:
    def __init__(self,path):
        self.c=canvas.Canvas(str(path),pagesize=(W,H))
        self.c.setTitle('From human needs to funded cash | 3 December 2026')
        self.c.setAuthor('Investment research')
        self.page=0

    def p(self,text,x,y,w,size=11.2,color=INK,bold=False,leading=None):
        style=ParagraphStyle('body',fontName='OSB' if bold else 'OS',fontSize=size,leading=leading or size*1.43,textColor=color)
        para=Paragraph(text,style)
        _,height=para.wrap(w,H)
        if y+height>H-42:
            raise ValueError(f'Page {self.page} text outside content: {text[:75]} at {y+height}')
        para.drawOn(self.c,x,H-y-height)
        return y+height

    def new(self,section,title,subtitle=''):
        if self.page:
            self.c.showPage()
        self.page+=1
        self.c.setFillColor(TEAL)
        self.c.rect(0,H-12,W,12,stroke=0,fill=1)
        self.p('INVESTMENT RESEARCH  /  03 DEC 2026',M,31,CW,8.3,MUTED,True)
        self.p(section.upper(),M,62,CW,9.1,TEAL,True)
        end=self.p(title,M,82,CW,27,INK,True,31.5)
        if subtitle:
            self.p(subtitle,M,end+9,CW,11,MUTED)
        self.c.setStrokeColor(LINE)
        self.c.line(M,42,W-M,42)
        self.c.setFont('OS',8)
        self.c.setFillColor(MUTED)
        self.c.drawString(M,26,'Conditional research. Scenario returns are not calibrated forecasts.')
        self.c.drawRightString(W-M,26,f'{self.page:02d}')

    def box(self,x,y,w,h,title,body,fill=PALE,title_color=TEAL,size=11):
        self.c.setFillColor(fill)
        self.c.roundRect(x,H-y-h,w,h,9,stroke=0,fill=1)
        yy=self.p(title,x+16,y+14,w-32,13,title_color,True)
        end=self.p(body,x+16,yy+7,w-32,size)
        if end>y+h-8:
            raise ValueError(f'Box overflow page {self.page}: {title} at {end}, bottom {y+h}')

    def table(self,headers,rows,widths,y,font=10.2):
        sty=ParagraphStyle('cell',fontName='OS',fontSize=font,leading=font*1.37,textColor=INK)
        hsty=ParagraphStyle('hcell',fontName='OSB',fontSize=font,leading=font*1.35,textColor=colors.white)
        data=[[Paragraph(str(v),hsty) for v in headers]]+[[Paragraph(str(v),sty) for v in row] for row in rows]
        t=Table(data,colWidths=widths,hAlign='LEFT')
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),INK),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),11),('RIGHTPADDING',(0,0),(-1,-1),11),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10),('LINEBELOW',(0,1),(-1,-1),.5,LINE),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F5F8FA')])]))
        _,height=t.wrap(CW,H)
        if y+height>H-45:
            raise ValueError(f'Table overflow page {self.page} at {y+height}')
        t.drawOn(self.c,M,H-y-height)
        return y+height

    def source(self,text,y=809):
        self.p(text,M,y,CW,8.0,MUTED,leading=10.8)

    def bars(self,rows,y,xmin=-12,xmax=16):
        # Each row: label, first value, second value. Consistent annual-percent axis.
        labelw=105
        x0=M+labelw
        span=CW-labelw-42
        def xp(v):return x0+(v-xmin)/(xmax-xmin)*span
        self.c.setFont('OS',8)
        self.c.setFillColor(MUTED)
        for tick in range(int(xmin),int(xmax)+1,4):
            x=xp(tick)
            self.c.setStrokeColor(LINE)
            self.c.line(x,H-y+1,x,H-y-len(rows)*65+12)
            self.c.drawCentredString(x,H-y+10,f'{tick}%')
        for i,(label,a,b) in enumerate(rows):
            top=y+i*65
            self.p(label,M,top+7,labelw-7,10.5,INK,True)
            for j,(v,col) in enumerate([(a,TEAL),(b,BLUE)]):
                val=v*100
                assert xmin<=val<=xmax,(label,val)
                left=min(xp(0),xp(val))
                width=abs(xp(val)-xp(0))
                self.c.setFillColor(col)
                self.c.roundRect(left,H-top-j*23-19,max(width,1),15,3,stroke=0,fill=1)
                self.c.setFont('OSB',9)
                self.c.drawString(xp(val)+5 if val>=0 else xp(val)-35,H-top-j*23-15,pct(v))
        bottom=y+len(rows)*65
        for i,(txt,col) in enumerate([('5-year annual IRR',TEAL),('10-year annual IRR',BLUE)]):
            self.c.setFillColor(col)
            self.c.rect(M+i*210,H-bottom-8,9,9,stroke=0,fill=1)
            self.p(txt,M+15+i*210,bottom-2,190,9,MUTED)
        return bottom+26

    def save(self):
        self.c.save()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--packet',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    r=json.loads((args.packet/'rational/results.json').read_text())
    v=json.loads((args.packet/'veralto/results.json').read_text())
    ri=json.loads((args.packet/'rational/model-inputs.json').read_text())
    vi=json.loads((args.packet/'veralto/inputs.json').read_text())
    rs={x['scenario']:x for x in r['scenarios']}
    rr={x['scenario']:x for x in r['retained_current_valuation']}
    vs=v['scenario_results']
    def rh(name,h,retained=False):return (rr if retained else rs)[name]['horizons'][str(h)]['irr']
    def vh(name,h,retained=False):return vs[name]['retained_current_valuation' if retained else 'common_terminal_convention'][str(h)]['annualized_usd_irr']
    chart_values=[fn(name,h)*100 for fn in [rh,vh] for name in ['adverse','working','success'] for h in [5,10]]
    chart_min=min(-12,4*math.floor((min(chart_values)-1)/4))
    chart_max=max(16,4*math.ceil((max(chart_values)+1)/4))
    rational_multiples=[rs[name]['horizons']['5']['terminal_multiple_forward_funded_cash'] for name in ['adverse','working','success']]
    veralto_multiple=vs['working']['common_terminal_convention']['5']['terminal_multiple']
    veralto_terminal_growth=vs['working']['common_terminal_convention']['5']['terminal_growth_funded']
    grid=vi['assumptions']['terminal_multiple_grid']
    rational_working=ri['scenarios']['working']
    rational_history=ri['historical']['nine_months2026']
    rational_after_capex=rational_history['cfo']-rational_history['gross_capex']
    rational_reconciled_cash=rational_after_capex+rational_history['disposal_proceeds']
    rational_costs=costs(ri['common']['entry_cost_fraction'],ri['common']['exit_cost_fraction'])
    veralto_costs=costs(vi['assumptions']['entry_cost_rate'],vi['assumptions']['exit_cost_rate'],'basis points')
    setup_fonts()
    path=args.output_dir/'human-needs-and-funded-cash-2026-12-03.pdf'
    b=Brief(path)

    b.new('Decision map','Useful need. Paid outcome. Owner cash.','Two funded company cases, three deeper human needs and a clearer research repository.')
    b.box(M,168,CW,104,'Central outlook through 2035','Greater capability spreads unevenly. The strongest research question is who can deliver affordable, reliable outcomes, and how much of that value reaches each current share.')
    y=b.table(['Business','Research disposition','What now matters'],[
        ['Rational',f'Watch at EUR {ri["reference_price"]["price"]:,.2f}','Customer payback, normalized cash and the exit valuation.'],
        ['Veralto',f'Watch at USD {vi["reference_price"]["usd"]:,.2f}','Installed-base cash, acquisition returns and purchase expectations.'],
        ['Geberit','Bounded discovery','Renovation economics and cash after investment and buybacks.'],
        ['Novonesis','Bounded discovery','Customer process savings and funded post-acquisition cash.']], [102,159,CW-261],294)
    b.p('Working-case annual returns',M,y+26,CW,16,INK,True)
    b.table(['Terminal convention','Rational: 5 / 10 years','Veralto: 5 / 10 years'],[
        ['Primary funded cash',f'{pct(rh("working",5))} / {pct(rh("working",10))}',f'{pct(vh("working",5))} / {pct(vh("working",10))}'],
        ['Retain current analytical multiple',f'{pct(rh("working",5,True))} / {pct(rh("working",10,True))}',f'{pct(vh("working",5,True))} / {pct(vh("working",10,True))}']], [238,195,195],y+54)
    b.box(M,684,CW,94,'The material tension','Durable demand can coexist with modest security returns. The retained-multiple sensitivity exposes how much of the case depends on future buyers paying a premium.',CREAM,AMBER)
    b.source('Prices: completed 2 December 2026 secondary closes, with provenance limits. Returns are in EUR for Rational and USD for Veralto, after illustrative dealing friction and before personal taxes. Primary terminal conventions differ by business.')

    b.new('Humanity and everyday life','Capability becomes valuable in use','Three new mechanisms extend the existing global outlook. Regional and observation-year limits remain explicit.')
    b.box(M,163,CW,145,'HOUSING  /  A usable home near opportunity','Supply depends on land, permissions, finance, labour and infrastructure. Cheaper fabrication can help without solving total affordability. OECD evidence is regional, with earlier and mixed observation years. Unoccupied housing is not necessarily available housing.')
    b.box(M,325,CW,145,'FOOD  /  More useful output from the same inputs','Storage, portioning, processing and demand uncertainty matter. UNEP estimates 19% consumer-stage waste for 2022, including inedible parts. That percentage cannot be added to FAO postharvest loss, which covers a different stage and denominator.')
    b.box(M,487,CW,145,'INDEPENDENCE  /  Ability to do desired daily tasks','A WHO-hosted World Rehabilitation Alliance brief describes large potential rehabilitation need using earlier underlying evidence. Devices alone do not establish usable function. Access, support, sustained participation and payment determine delivered benefit.')
    b.p('The unit to measure is the completed job',M,661,CW,16,INK,True)
    b.p('Usable time after checking and cleaning. Food actually consumed. A repaired bathroom. Sustained function. These are closer to human welfare than app activity, equipment shipments or gross revenue.',M,690,CW,12)
    b.source('Sources: OECD housing affordability review, July 2026 [E01], Regions and Cities 2026 [E02], UNEP Food Waste Index 2024 [E03, E14], FAO September 2026 [E04, E13], World Rehabilitation Alliance brief hosted by WHO [E05].')

    b.new('Rational / customer and ownership','A strong kitchen job still needs proof','RATIONAL AG ordinary shares, Xetra RAA, ISIN DE0007010803. Commercial cooking systems, not household appliances.')
    y=b.table(['Evidence','What it supports','What it does not establish'],[
        ['AXA kitchen study','Lower resource use is plausible when equipment and kitchen processes change together.','Equipment-only payback or the average customer outcome.'],
        ['88,000 active online systems in October 2026','Issuer-defined operating engagement, up from 71,000 in 2025.','Digital ARR, paid attach rate or a separate software valuation.'],
        ['November voting pool','Walter Kurtz attributable voting rights reached 39.39%.','A 39.39% economic acquisition or additive, non-overlapping ownership.']], [145,235,CW-380],178,10.8)
    y=b.p('Nine-month cash is more precise than the headline',M,y+24,CW,16,INK,True)
    y=b.table(['EUR million, nine months 2026','Amount'],[
        ['Operating cash flow',f'{rational_history["cfo"]:.3f}'],
        ['Gross cash capex',f'({rational_history["gross_capex"]:.3f})'],
        ['Cash after gross capex',f'{rational_after_capex:.3f}'],
        ['Disposal receipts',f'{rational_history["disposal_proceeds"]:.3f}'],
        ['Reconciled cash, before rounding',f'{rational_reconciled_cash:.3f}']], [465,163],y+13,10.6)
    b.p('The model also funds leases, tax, working capital, maintenance and growth. Tariff refunds and provision changes constrain margin extrapolation. Earlier governance statements retain their original dates.',M,y+18,CW,10.4)
    b.source('Primary company annual and nine-month reports, Capital Markets Day deck, 19 November 2026 voting-right notice and Bavarian-government kitchen study. Exact pages, dates and custody are in the Rational source manifest.',823)

    b.new('Rational / valuation','Growth does not remove price risk',f'EUR {ri["reference_price"]["price"]:,.2f} reference. Annual cash periods, not a calendar-date XIRR forecast.')
    b.p('Funded primary scenarios',M,170,CW,16,INK,True)
    y=b.bars([(name.capitalize(),rh(name,5),rh(name,10)) for name in ['adverse','working','success']],220,chart_min,chart_max)
    b.box(M,y+14,CW,122,'The terminal convention is a major assumption',f'Adverse, working and success use {multiple(rational_multiples[0])}, {multiple(rational_multiples[1])} and {multiple(rational_multiples[2])} next-year funded cash. Valuation changes alongside fundamentals. Retaining the current analytical {r["reference_valuation"]["multiple"]:.1f}x multiple gives working returns of {pct(rh("working",5,True))} and {pct(rh("working",10,True))} over 5 and 10 years.',CREAM,AMBER)
    b.table(['Working path','Funding and limitation'],[
        [f'{compact_pct(rational_working["growth"][0])} then {compact_pct(rational_working["growth"][5])} sales growth',f'Cash-lease operating margin {compact_pct(rational_working["cash_lease_ebit_margin"][0])}. Maintenance, growth capex, working capital and operating cash reserves are funded.'],
        ['No free growth capital','Opening working capital is the reported inventory + receivables - payables balance. Future capital needs are charged explicitly.'],
        ['Reopen condition','Better customer evidence, stronger funded cash or a more attractive price. Governance and execution questions still need resolution.']], [165,463],y+153,10.1)
    b.source(f'Scenario assumptions are analyst choices. Entry and exit friction: {rational_costs}. Personal taxes and actual account/FX costs are excluded. Currency sensitivities and analytical hurdle prices are in the full case. These are not user portfolio policies.',818)

    b.new('Veralto / installed economics','A specific customer confirms repeat demand','Veralto Corporation common stock, NYSE VLTO. Water Quality plus Product Quality and Innovation.')
    b.box(M,170,CW,133,'Customer evidence: Orange County Water District','The January 2026 packet recommends 1,080 Trojan UV lamps for USD 294,534. The installed system has used Trojan lamps since 2008. Switching lamp manufacturer would require revalidation and possibly a permit amendment. This is concrete application-level friction, not proof of a group-wide monopoly.')
    b.table(['Opening cash bridge','How the model treats it'],[
        ['USD 250 million commercial paper','Already in 2 October cash and debt. It is not added again to finance the acquisition.'],
        ['USD 465 million Cleanwater1 purchase','Deducted once after the 5 October close. Subsequent CP repayment is an explicit assumption, not an observed cash balance.'],
        ['Additional claims','Debt maturities and identified legacy obligations are funded. Subsequent operating cash not disclosed is not assumed to have arrived.']], [192,436],325,10.8)
    b.box(M,595,CW,136,'Capital allocation needs its own scorecard','Cleanwater1 has about 25% aftermarket revenue and an approximately 17x tax-benefit-adjusted EBITDA purchase multiple. A proxy ROIC incentive definition excludes qualifying large acquisitions from adjusted invested capital. Track full deal cash returns separately from that adjusted incentive measure.',CREAM,AMBER)
    b.p('Customer budgets remain a counterforce. Other municipal records show purchases can be deferred or negotiated even where compatibility matters.',M,751,CW,10.7)
    b.source('Sources: Veralto Q3 Form 10-Q, acquisition announcement, earnings materials and 2026 proxy. Independent customer sources: OCWD 21 January 2026 packet, Norfolk 7 October 2024 packet and Ann Arbor May 2026 authorization.',817)

    b.new('Veralto / funded valuation','Recurring sales still carry expectations',f'USD {vi["reference_price"]["usd"]:,.2f} reference. No unpaid future acquisitions or stock-compensation add-back.')
    b.p(f'Primary scenarios at {multiple(veralto_multiple)} funded terminal cash',M,170,CW,16,INK,True)
    y=b.bars([(name.capitalize(),vh(name,5),vh(name,10)) for name in ['adverse','working','success']],220,chart_min,chart_max)
    b.box(M,y+14,CW,122,'Retaining today\'s premium changes the answer',f'The current analytical enterprise-value / funded-cash multiple is {v["retained_current_analytical_ev_to_funded_cash_multiple"]:.1f}x. Keeping it produces working returns of {pct(vh("working",5,True))} and {pct(vh("working",10,True))} over 5 and 10 years. Neither set is weighted by calibrated probabilities.',CREAM,AMBER)
    b.table(['What is funded','What remains uncertain'],[
        ['Capex, working capital and cash reserves','Organic growth, price retention and incremental capital efficiency.'],
        ['Debt repayment and legacy obligations','Actual post-quarter cash, acquisition integration and unreported closing adjustments.'],
        [f'{compact_pct(veralto_terminal_growth)} terminal growth',f'The {multiple(veralto_multiple)} multiple is a valuation convention, with a {multiple(min(grid))} to {multiple(max(grid))} sensitivity grid. It is not observed fair value.']], [287,341],y+153,10.4)
    b.source(f'Entry and exit friction: {veralto_costs}. Personal taxes, actual trading/FX costs and investor access constraints are excluded. Debt is deducted once at exit. R&amp;D, rent and economic share pay remain operating costs. Full source and funding bridges accompany the calculator.',818)

    b.new('Continued discovery','Two new leads, two cash challenges','Research priority identifies a useful next question. It is not an expected-return ranking.')
    b.box(M,165,CW,244,'GEBERIT  /  Plumbing, installation and renovation','SIX GEBN, ISIN CH0030170408, CHF quotation.<br/><br/><b>Nine months 2026:</b> sales CHF 2,535 million, currency-adjusted growth 5.7%, issuer FCF CHF 449 million, down 2.8%. Net debt CHF 1,176 million.<br/><br/><b>Critical distinction:</b> the CHF 778 million headline called operating cashflow is EBITDA. H1 statutory CFO was CHF 308.3 million, with CHF 78.6 million gross cash capex.<br/><br/><b>Next evidence:</b> independent installer preference, replacement economics, construction-cycle cash and buyback discipline.',size=10.8)
    b.box(M,430,CW,300,'NOVONESIS  /  Biological production processes','Nasdaq Copenhagen NSIS B, ISIN DK0060336014. Legal issuer Novozymes A/S. DKK share quotation, EUR reporting.<br/><br/><b>Nine months 2026:</b> organic sales growth 7%, CFO EUR 898.0 million and pre-acquisition FCF EUR 557.1 million, down from EUR 668.4 million. Capacity investment absorbs cash.<br/><br/><b>Post-quarter claim:</b> MicroBioGen required EUR 113.7 million cash plus about EUR 33 million deferred. A roughly EUR 35 million step-acquisition gain is non-cash.<br/><br/><b>Control and evidence:</b> issuer page states 25.50% capital and 63.35% votes for Novo Holdings. The quark yield case is vendor-reported for an unnamed customer.<br/><br/><b>Next evidence:</b> paid customer savings, switching economics and full post-acquisition owner cash.',size=10.8)
    b.p('Both remain bounded discovery. Current purchase valuations, complete governance reviews and investor-specific access are not established.',M,751,CW,11)
    b.source('Primary sources: Geberit nine-month and H1 2026 reports and share page [E06-E08]. Novonesis nine-month 2026 report, ownership and product pages, and Nasdaq security notice [E09-E12].')

    b.new('Research discipline and repository','Keep the map useful and falsifiable','Completed maintenance supports the research. It does not create investment evidence.')
    b.table(['Expectation to investigate','What would weaken it'],[
        ['Reliable implementation retains value','Open standards and simpler products remove switching or service friction while margins fall.'],
        ['Renovation remains a distinct demand pool','Budget deferral and weak payback overwhelm replacement and adaptation.'],
        ['Measured process savings drive adoption','Savings disappear after validation, or competition passes all value to buyers.'],
        ['Functional outcomes gain importance','Payer incentives keep rewarding volume, or substitutes reduce need for the service.']], [289,339],175,11)
    b.box(M,505,CW,112,'Repository cleanup completed','Current navigation fell from 132,798 to 21,038 bytes, about 84% smaller. Both complete old handoffs are byte-identical. All 57 prior heading anchors remain. One active Vimta link is repaired. PR 634 passed CI and merged.')
    b.box(M,638,CW,115,'The next research decision','Rational: prove standalone customer payback and normalized cash. Veralto: track deal-level cash and post-acquisition funding. Geberit and Novonesis remain bounded leads. The 12 humanity forecasts issued 2 December remain unresolved.',CREAM,AMBER)
    b.source('Maintenance evidence: repository-maintenance-2026-12-03. Regular cleanup is part of substantive research sessions. No separate scheduled task is created. Qualitative expectations above are not new scored forecasts or alterations to frozen experiments.')

    b.new('Evidence and interpretation','Read the cases with their assumptions','The complete repository packet preserves company notes, original-source manifests, calculations, annual cash paths and reviews.')
    repo='https://github.com/roylkng/market-research/tree/main/research/integrated/funded-needs-and-exploration-2026-12-03'
    links=[
        ('Complete research packet',repo),
        ('Rational cash case and source records',repo+'/rational'),
        ('Veralto cash case and source records',repo+'/veralto'),
        ('Housing, food and independence exploration',repo+'/exploration'),
        ('Merged repository cleanup','https://github.com/roylkng/market-research/pull/634'),
        ('OECD housing affordability review','https://doi.org/10.1787/60b5a398-en'),
        ('UNEP Food Waste Index 2024','https://www.unep.org/resources/publication/food-waste-index-report-2024'),
        ('WHO-hosted rehabilitation brief','https://www.who.int/publications/m/item/rehabilitation--a-non-negotiable-pillar-of-universal-health-coverage'),
        ('Independent OCWD customer evidence','https://www.ocwd.com/wp-content/uploads/BOD_20260121.pdf')]
    yy=172
    for label,url in links:
        yy=b.p(f'<link href="{escape(url,quote=True)}" color="#137C80"><u>{escape(label)}</u></link>',M,yy,CW,12,TEAL,True)+19
    b.box(M,yy+12,CW,167,'How to interpret the evidence','Company disclosures support reported financial facts. Customer evidence supports only its observed application. Scenario assumptions describe conditional paths. Numerical reproduction establishes arithmetic consistency, not forecasting skill. Prices are completed secondary reference closes, not executable offers. Original-byte hashes prove retained payload identity, not the truth of a claim.',CREAM,AMBER,11.2)
    b.p('The larger outlook is an analyst judgment: useful capability will increase, but delivery, affordability and institutions determine who benefits. A correct humanity forecast can still lead to a poor investment if the purchase price, ownership rights or funding are wrong.',M,yy+203,CW,11.5)
    b.save()
    manifest={'pdf':path.name,'pdf_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'pages':b.page,'generator_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'model_files':{str(item):hashlib.sha256((args.packet/item).read_bytes()).hexdigest() for item in [Path('rational/results.json'),Path('rational/model-inputs.json'),Path('veralto/results.json'),Path('veralto/inputs.json')]}}
    (args.output_dir/'build-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('LIBRARY_OUTPUT='+json.dumps(str(path.resolve())))
    print(json.dumps({'pages':b.page,'bytes':path.stat().st_size}))


if __name__=='__main__':
    main()
