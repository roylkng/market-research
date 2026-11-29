from pathlib import Path
from xml.sax.saxutils import escape
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

PACKET=Path(__file__).resolve().parent
OUT=Path.cwd()/'output/pdf'
TMP=Path.cwd()/'tmp/pdfs/continuation'
OUT.mkdir(parents=True,exist_ok=True)
TMP.mkdir(parents=True,exist_ok=True)
for key,name in [('D','DejaVuSans.ttf'),('DB','DejaVuSans-Bold.ttf'),('DI','DejaVuSans-Oblique.ttf')]:
    pdfmetrics.registerFont(TTFont(key,'/usr/share/fonts/truetype/dejavu/'+name))
pdfmetrics.registerFontFamily('D',normal='D',bold='DB',italic='DI',boldItalic='DB')
NAVY=colors.HexColor('#172b3a')
TEAL=colors.HexColor('#077d84')
GREEN=colors.HexColor('#177245')
RED=colors.HexColor('#a8423d')
MUTED=colors.HexColor('#556977')
PALE=colors.HexColor('#edf3f4')
GOLD=colors.HexColor('#a97916')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle('TitleX',fontName='DB',fontSize=25,leading=29,textColor=NAVY,spaceAfter=9))
styles.add(ParagraphStyle('SubX',fontName='D',fontSize=10,leading=14,textColor=MUTED,spaceAfter=12))
styles.add(ParagraphStyle('H2X',fontName='DB',fontSize=13,leading=17,textColor=NAVY,spaceBefore=10,spaceAfter=7))
styles.add(ParagraphStyle('BodyX',fontName='D',fontSize=9.25,leading=13,textColor=NAVY,spaceAfter=7))
styles.add(ParagraphStyle('SmallX',fontName='D',fontSize=7.7,leading=10.6,textColor=MUTED,spaceAfter=5))
styles.add(ParagraphStyle('CellX',fontName='D',fontSize=8.4,leading=11,textColor=NAVY))
styles.add(ParagraphStyle('HeadX',fontName='DB',fontSize=8.1,leading=10.5,textColor=colors.white))
styles.add(ParagraphStyle('MetricX',fontName='DB',fontSize=16,leading=20,textColor=TEAL,alignment=TA_CENTER))
styles.add(ParagraphStyle('MetricLabelX',fontName='D',fontSize=7.5,leading=10,textColor=MUTED,alignment=TA_CENTER))

def p(s,style='BodyX'):return Paragraph(s,styles[style])
def title(t,sub):return [p(t,'TitleX'),p(sub,'SubX')]
def h(t):return p(t,'H2X')
def table(headers,rows,widths):
    data=[[p(escape(str(v)),'HeadX') for v in headers]]
    data += [[p(escape(str(v)),'CellX') for v in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),NAVY),('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),
        ('LINEBELOW',(0,0),(-1,0),0.7,TEAL),
    ]))
    return t
def metrics(items):
    t=Table([[p(v,'MetricX') for v,l in items],[p(l,'MetricLabelX') for v,l in items]],colWidths=[523/len(items)]*len(items))
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),PALE),('TOPPADDING',(0,0),(-1,0),9),('BOTTOMPADDING',(0,1),(-1,1),10),('VALIGN',(0,0),(-1,-1),'TOP')]))
    return t
def sources(items):
    text=' &nbsp; | &nbsp; '.join(f'<link href="{escape(url,quote_entities)}" color="#077d84">{escape(label)}</link>' for label,url in items)
    return [Spacer(1,7),p('<b>Primary sources:</b> '+text,'SmallX')]
quote_entities={'"':'&quot;'}
def pct(x):return f'{100*x:.1f}%'
def money(x,dp=0):return '₹'+f'{x:,.{dp}f}'

def chart_path(name):return TMP/(name+'.png')
def chart(values,labels,name,title_text,unit='₹ crore',figsize=(7.8,2.35)):
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
    fig,ax=plt.subplots(figsize=figsize)
    cols=['#077d84' if x>=0 else '#a8423d' for x in values]
    ax.barh(range(len(values)),values,color=cols,height=.55)
    ax.set_yticks(range(len(values)),labels)
    ax.invert_yaxis()
    ax.axvline(0,color='#8da1ac',lw=.6)
    ax.set_xlabel(unit,color='#556977',fontsize=8)
    ax.set_title(title_text,loc='left',fontweight='bold',color='#172b3a',fontsize=11,pad=12)
    for i,v in enumerate(values):
        # Put negative labels just to the right of zero so they cannot collide
        # with the category labels to the left of a short negative bar.
        ax.annotate(f'{v:,.2f}',(v if v>=0 else 0,i),xytext=(4,0),textcoords='offset points',va='center',ha='left',fontsize=9,color='#172b3a')
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(axis='both',length=0)
    ax.set_xlim(min(0,min(values)*1.20),max(values)*1.18 if max(values)>0 else 1)
    ax.grid(axis='x',alpha=.12)
    ax.set_axisbelow(True)
    fig.tight_layout()
    path=chart_path(name)
    fig.savefig(path,dpi=180,bbox_inches='tight',facecolor='white')
    plt.close(fig)
    return path

def draw_footer(canvas,doc):
    canvas.setStrokeColor(colors.HexColor('#c6d3d8'))
    canvas.line(36,32,A4[0]-36,32)
    canvas.setFillColor(MUTED)
    canvas.setFont('D',7)
    canvas.drawString(36,21,'Investment research | 29 November 2026 | Reference closes: 27 November')
    canvas.drawRightString(A4[0]-36,21,str(doc.page))

def scenario_table(c):
    return table(['Annual shareholder return','Adverse','Central','Favorable'],[
        ['Five years']+[pct(c['scenarios'][s]['5']['irr']) for s in ['adverse','central','favorable']],
        ['Ten years']+[pct(c['scenarios'][s]['10']['irr']) for s in ['adverse','central','favorable']],
    ],[202,107,107,107])

def entry_table(c):
    return table(['Central path: return preference','8%','10%','12%'],[
        ['Five-year maximum entry']+[money(c['central_entry_prices']['5'][str(r)]) for r in [8,10,12]],
        ['Ten-year maximum entry']+[money(c['central_entry_prices']['10'][str(r)]) for r in [8,10,12]],
    ],[202,107,107,107])

def build():
    data=json.loads((PACKET/'decision_register.json').read_text())
    cs={c['symbol']:c for c in data['cases']}
    assert set(cs)=={'GANDHITUBE','MPSLTD','ROTO','MAYURUNIQ'},'All four completed cases required'
    g=json.loads((PACKET/'gandhi.json').read_text())
    m=json.loads((PACKET/'mps.json').read_text())
    r=json.loads((PACKET/'roto.json').read_text())
    ev=json.loads((PACKET/'evidence_manifest.json').read_text())
    story=[]
    story+=title('What survives deeper research?', 'Four funded investment cases, eight discovery screens, ten distinct companies. Two earlier leads deepened and two fresh names fully valued.')
    story.append(p('<b>The decision standard:</b> cash per share after funding growth, plus evidence that the shareholder can retain the value. A low reported P/E or a strong quarter is only a starting observation.'))
    story.append(table(['Company','Close','Central 5y','Central 10y','Decision'],[
        [c['name'],money(c['price'],2),pct(c['scenarios']['central']['5']['irr']),pct(c['scenarios']['central']['10']['irr']),c['short_status']]
        for c in [cs[s] for s in ['MAYURUNIQ','GANDHITUBE','MPSLTD','ROTO']]
    ],[126,75,69,70,183]))
    labels=['Mayur','Gandhi','MPS','Roto']
    keys=['MAYURUNIQ','GANDHITUBE','MPSLTD','ROTO']
    fig,ax=plt.subplots(figsize=(7.7,2.5))
    x=list(range(4))
    ax.bar([i-.17 for i in x],[100*cs[s]['scenarios']['central']['5']['irr'] for s in keys],width=.32,color='#70b5bd',label='Five-year central')
    ax.bar([i+.17 for i in x],[100*cs[s]['scenarios']['central']['10']['irr'] for s in keys],width=.32,color='#077d84',label='Ten-year central')
    ax.axhline(7.4130142,color='#a97916',linestyle='--',lw=1.2,label='Near-10y sovereign: 7.41% annual effective')
    ax.axhline(0,color='#899ca6',lw=.6)
    ax.set_xticks(x,labels)
    ax.set_ylabel('Annual return, %')
    ax.legend(frameon=False,fontsize=7.8,loc='lower left',bbox_to_anchor=(0,1.01),ncol=2)
    for s in ax.spines.values():s.set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis='y',alpha=.12)
    ax.set_axisbelow(True)
    fig.tight_layout()
    path=chart_path('central_comparison')
    fig.savefig(path,dpi=180,bbox_inches='tight')
    plt.close(fig)
    story.append(Spacer(1,10))
    story.append(Image(str(path),width=523,height=185))
    story.append(p('<b>These are scenarios, not probabilities.</b> The sovereign line is an indicative yield conversion, not an executable quote or a measured expected equity premium. All returns are gross nominal, before personal tax, fees and slippage.'))
    story.append(h('What the extra work changed'))
    story.append(p('<b>MPS:</b> the original annual report corrects a provisional cash-flow figure by ₹90 crore. <b>Gandhi:</b> working-capital release and financial assets must be separated from manufacturing value. <b>Roto:</b> the current price fails the funded base economics. <b>Mayur:</b> the most promising new screen now has a complete price and disruption case.'))
    story.append(p(f"{ev['complete_original_unique_bytes_count']} distinct source-byte captures reverified. Complete receipts, case notes, models and selected source-page renders accompany this brief.",'SmallX'))
    story.append(PageBreak())

    # Mayur: narrative is filled from the completed reviewed register, not a draft.
    c=cs['MAYURUNIQ']
    story+=title('Mayur Uniquoters',c['short_status']+' | '+money(c['price'],2)+' reference close')
    story.append(metrics([(pct(c['scenarios']['central']['10']['irr']),'Central ten-year return'),('₹87.95 cr','H1 cash after selected investment uses'),('12 November','Jaitpura Line 3 fire')]))
    story.append(Spacer(1,10))
    for text in c['brief_paragraphs']:story.append(p(text))
    story.append(h('Funded outcomes and entry sensitivities'))
    story.append(scenario_table(c))
    story.append(Spacer(1,9))
    story.append(entry_table(c))
    story.append(h('What changes the decision'))
    story.append(p(c['next_decisive_check']))
    story.append(p(c['key_model_assumptions'],'SmallX'))
    story+=sources(c['primary_links'])
    story.append(PageBreak())

    c=cs['GANDHITUBE']
    story+=title('Gandhi Special Tubes','Watch price and cycle | '+money(c['price'],2)+' reference close')
    story.append(metrics([('13.06×','Reported TTM P/E'),('43.58%','TTM core EBIT margin'),('₹137.78 cr','Opening surplus credited in central case')]))
    story.append(Spacer(1,10))
    story.append(p('High operating profitability and repeated capital returns are real positives. The current valuation is still sensitive to margin durability, replacement spending and the eventual realization of retained financial assets.'))
    path=chart([60.5759,59.2405,41.0173],['Reported H1 CFO','After capex, leases and interest','Remove working-capital release'],'gandhi_cash','A cash bridge, not a recurring annual forecast')
    story.append(Image(str(path),width=523,height=154))
    story.append(p('The last bar retains actual cash tax, including tax linked to financial income. It is a diagnostic. The forecast instead taxes core EBIT explicitly and funds working capital, capacity and operating cash.','SmallX'))
    story.append(scenario_table(c))
    story.append(Spacer(1,8))
    story.append(entry_table(c))
    story.append(p('<b>Critical dependence:</b> 38.79% of central ten-year exit equity is retained financial surplus. If only half that surplus is recognized, modeled return falls to about 6.3%. The central case reduces core EBIT margin to 38%, funds 2.5%-of-sales maintenance and separate growth investment, and uses 12 times continuing funded cash.'))
    story.append(p('<b>Evidence limits:</b> audit-trail gaps, an unexplained vehicle PPE-table inconsistency, unquantified customer concentration and unproven succession execution. Only ₹20.69 lakh traded on the observed day. A price near ₹770 reopens a 10% central preference, with these evidence questions still active.'))
    story+=sources(c['primary_links'])
    story.append(PageBreak())

    c=cs['MPSLTD']
    story+=title('MPS','Wait for price and durability | '+money(c['price'],2)+' reference close')
    story.append(metrics([('₹196.80 cr','Verified FY26 operating cash'),('₹182.34 cr','TTM selected cash before acquisitions'),('About 4.5%','Q2 growth excluding newly acquired Unbound')]))
    story.append(Spacer(1,10))
    story.append(p('The original annual report corrects the earlier provisional FY26 CFO from ₹106.80 crore to ₹196.80 crore. This is a research-source correction, not an issuer restatement. It materially improves the cash evidence. It does not settle what future acquisitions earn for each share.'))
    hist=m['model']['historical_cash_bridge']['fy26']
    path=chart([hist['cfo'],hist['selected_cash_before_acquisitions'],hist['selected_cash_after_acquisitions']],['FY26 operating cash','After capex and full cash financing uses','After acquisition cash'],'mps_cash','A large cash engine with a large acquisition bill')
    story.append(Image(str(path),width=523,height=154))
    story.append(scenario_table(c))
    story.append(Spacer(1,8))
    story.append(entry_table(c))
    story.append(p('The central case funds ₹300 crore of acquisitions over five years and ₹500 crore over ten, all software/PPE spending, leases, working capital and dilution. H1-normalized and full-scope TTM sensitivities lower ten-year return to about 7.0% and 6.8%. Acquisition-cohort cash growth is assumed after its own reinvestment.'))
    story.append(p('<b>Durability questions:</b> core research grows while AJE and legacy education weaken. Goodwill impairment, customer-advance writebacks, higher staff turnover and audit-trail limitations temper a simple compounder thesis. The pending parent merger replaces and cancels equal shares, with no modeled windfall.'))
    story+=sources(c['primary_links'])
    story.append(PageBreak())

    c=cs['ROTO']
    story+=title('Roto Pumps','Pass at current price, separate evidence gate | '+money(c['price'],2)+' close')
    story.append(metrics([('31.15×','Reported TTM owner P/E'),('42.9%','Trade working capital / TTM sales'),('₹6 cr','Disclosed South African embezzlement')]))
    story.append(Spacer(1,10))
    story.append(p('New products and the earnings recovery create a plausible business opportunity. The shareholder must finance the factories, inventory and collections that growth requires. The current price needs a much stronger combination than the base case supports.'))
    rd=r['derived_diagnostics']
    rfirst=r['model_results']['scenarios']['base']['horizons']['5']['rows'][0]
    path=chart([rd['ttm_cfo_cr'],rd['ttm_selected_cash_residual_cr'],rfirst['owner_cash_before_financing_cr']],['TTM reported operating cash','TTM selected residual, classifications open','First-year base cash before financing'],'roto_cash','Profit growth is not yet a funded shareholder return')
    story.append(Image(str(path),width=523,height=154))
    story.append(p('The TTM residual charges reported capex, cash leases, interest and a goodwill/NCI cash line whose classification remains open. First-year model cash is a separate forward assumption, not a reported result.','SmallX'))
    story.append(scenario_table(c))
    story.append(Spacer(1,8))
    story.append(entry_table(c))
    story.append(p('The base case funds a ₹9.6 crore first-year lease cash floor and an extra ancillary-liquidity allowance. A conditional ₹1.43 crore gross equity raise closes its small funding gap. This is hypothetical financing, not an announced issue or a discovered actual shortfall. Lower entry prices also change the modeled issue dilution.'))
    story.append(p('<b>Separate gate:</b> the FY26 report describes repayments and control repairs after the South African loss, but does not quantify the recovered balance. Certain overseas financial information was not audited by those subsidiaries’ independent auditors. The consolidated opinion remains unmodified. Growth and a cheaper price cannot establish evidence closure.'))
    story+=sources(c['primary_links'])
    story.append(PageBreak())

    story+=title('What the wider screen ruled in and out','Eight selected names, no full-market claim. Gandhi and Mayur have separate full valuations.')
    screen=data['discovery_screen']
    story.append(table(['Company','Close','TTM P/E','H1 selected cash','Routing / main gate'],[
        [x['name'],money(x['price'],2),f"{x['ttm_pe']:.1f}×",f"{x['selected_cash_h1_cr']:+.1f}",x['status']] for x in screen
    ],[112,72,61,94,184]))
    story.append(p('All cash figures are ₹ crore. P/E uses reported attributable earnings, not normalized free cash. H1 cash is not annualized. Time and Gabriel retain group-to-owner limitations. The source notes and exact bridges are in discovery.md/json.','SmallX'))
    story.append(h('Three traps the screen makes visible'))
    story.append(p('<b>VST:</b> a ₹192.55 crore increase in liabilities/provisions supports the cash-flow number while operating earnings weaken. Removing just that contribution turns the selected cash diagnostic negative. A low multiple does not prove a turnaround.'))
    story.append(p('<b>TCI:</b> use 75,268,642 post-buyback shares and recognize the ₹150 crore post-September cash use together. Heavy capex can create future value, but negative present cash needs demonstrated asset payback.'))
    story.append(p('<b>Gabriel and NESCO:</b> acquisition or project investment competes with shareholder distributions. Financial assets cannot simultaneously fund expansion and be treated as fully distributable surplus.'))
    story.append(h('Scope of the conclusion'))
    story.append(p('The screen determines research priorities and rejects unsupported shortcuts. It does not produce portfolio weights, an all-market cash recommendation or a promise that these are the best ten opportunities. Earlier dated bank, cash-flow and industrial cases remain preserved.'))
    story+=sources([('Official NSE close file','https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip'),('VST signed results','https://www.vsthyd.com/mainsite/documents/unaudited_financial_results_for_the_quarter_ended_30th_sep_2026.pdf'),('TCI buyback filing','https://nsearchives.nseindia.com/corporate/ak_bansal_tcil_com_02112026182258_TCIL.pdf')])
    story.append(PageBreak())

    story+=title('The next decision is concrete','Price improvement and evidence improvement are separate routes.')
    story.append(table(['Company','10% preference: entry 5y / 10y','Highest-value next evidence'],[
        [c['name'],money(c['central_entry_prices']['5']['10'])+' / '+money(c['central_entry_prices']['10']['10']),c['next_decisive_check']]
        for c in [cs[s] for s in ['MAYURUNIQ','GANDHITUBE','MPSLTD','ROTO']]
    ],[105,145,273]))
    story.append(h('What is established'))
    story.append(p('Exact security and price fields, current share actions, signed cash-flow bridges, explicit growth funding, three scenario paths, alternative return preferences and numerical sensitivities. Independent checks covered selected primary tables, cash conservation, share denominators, leases, acquisition cash and terminal asset treatment.'))
    story.append(h('What remains judgment'))
    story.append(p('Long-term growth, normal margins, maintenance needs, acquired cash yields, retained-cash realization and terminal multiples. No scenario probabilities or demonstrated investing edge are claimed. Complete source capture is not the same as independently verifying every management assertion.'))
    story.append(h('Opportunity cost'))
    story.append(table(['CCIL reference, 27 November','Quoted indicative YTM','Annual effective'],[
        ['6.53% GS2031, approximately five years','7.1521%','7.2800%'],
        ['6.94% GS2036, approximately ten years','7.2805%','7.4130%'],
    ],[280,121,122]))
    story.append(p('Annual effective = (1 + quoted YTM / 2)² - 1, with the quote expressed as a decimal. An 8% equity preference is only 0.587 percentage point above the ten-year reference. Bond reinvestment, duration, personal tax and equity uncertainty differ. A scenario spread is not an expected risk premium.','SmallX'))
    story.append(h('Evidence package'))
    story.append(p(f"The accompanying archive contains the four full case notes, their executable calculators and machine-readable results, the bounded screen, review findings, source receipts and {ev['complete_original_unique_bytes_count']} distinct retained original-byte captures. Failed or truncated downloads are explicitly excluded from that count. Prior decisions are preserved, with source corrections recorded as dated superseding evidence."))
    story+=sources([('CCIL dated tenor table','https://dr.ccilindia.com/web/ccil/tenorwise-indicative-yields'),('RBI bond convention','https://m.rbi.org.in/commonman/English/scripts/FAQs.aspx?Id=711')])

    target=OUT/'investment-discovery-continuation-2026-11-29.pdf'
    doc=SimpleDocTemplate(str(target),pagesize=A4,leftMargin=36,rightMargin=36,topMargin=37,bottomMargin=43,title='Investment discovery continuation - 29 November 2026',author='Investment research')
    doc.build(story,onFirstPage=draw_footer,onLaterPages=draw_footer)
    print(target)

if __name__=='__main__':build()
