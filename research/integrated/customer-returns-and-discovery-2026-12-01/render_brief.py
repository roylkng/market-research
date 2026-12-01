#!/usr/bin/env python3
"""Render the reviewed investment brief without modifying any model input."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('previous_brief',ROOT.parent/'option-economics-2026-12-01/render_brief.py')
old=importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
Brief,W,H,M,CW=old.Brief,old.W,old.H,old.M,old.CW
NAVY,INK,MUTED,TEAL,BLUE,AMBER,RED,LINE,PALE,PALETEAL,PALEAMBER=old.NAVY,old.INK,old.MUTED,old.TEAL,old.BLUE,old.AMBER,old.RED,old.LINE,old.PALE,old.PALETEAL,old.PALEAMBER


def read(path):
    return json.loads((ROOT/path).read_text())


def pct(x):
    return f'{100*x:.1f}%'


def money(x):
    return f'₹{x:,.0f}'


def table(b,headers,rows,widths,top,row_h=40,font=9):
    x=M
    for head,w in zip(headers,widths):
        b.para(head,x+8,top,w-16,8,11,TEAL,True,30)
        x+=w
    top-=28
    for i,row in enumerate(rows):
        if i%2==0:
            b.rect(M,top-row_h+3,CW,row_h,PALE,3)
        x=M
        for text,w in zip(row,widths):
            b.para(str(text),x+8,top-5,w-16,font,font*1.35,max_h=row_h-10)
            x+=w
        top-=row_h
    return top


def note(b,title,text,top=124,fill=PALETEAL):
    b.rect(M,top-66,CW,66,fill)
    b.text(title,M+13,top-19,9,TEAL,True)
    b.para(text,M+13,top-27,CW-26,8.5,11.5,max_h=31)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output-dir',required=True)
    args=parser.parse_args()
    out=Path(args.output_dir).resolve()
    out.mkdir(parents=True,exist_ok=True)
    rate=read('rategain/refresh-results.json')
    tips=read('tipsmusic/results.json')
    india=read('indiamart/results.json')
    poly=read('polymedicure/results.json')
    pdf=out/'investment-customer-returns-2026-12-01.pdf'
    b=Brief(pdf)
    b.c.setTitle('Customer value and owner returns | Investment research | 1 December 2026')

    b.page_start('Decision board','Customer value must become owner cash','Deeper underwriting of RateGain, Tips Music and Poly Medicure, plus IndiaMART, Shaily and CarTrade discovery.')
    table(b,['Company / close','Current disposition','What matters most'],[
        ['RateGain  |  ₹654.65','Conditional candidate','Repeat buyers support product usefulness. Incremental customer profit and group cash capture still need proof.'],
        ['Tips Music  |  ₹777.80','Price / cohort evidence','Older-catalogue monetization drives value. New release counts do not establish cash returns on rights.'],
        ['IndiaMART  |  ₹1,557.90','Conditional discovery','Treasury protects funding. Supplier retention, normal selling expense and advance duration determine owner returns.'],
        ['Poly Medicure  |  ₹1,586.90','Disclosure review gate','A same-year zero-recall disclosure and manufacturer withdrawal notice need reconciliation. Growth valuation also matters.'],
        ['Shaily  |  ₹3,437.60','Priority capability lead','Reusable device platforms are promising. Establish customer funding, qualified utilization and unit cash economics.'],
        ['CarTrade  |  ₹2,503.70','Transaction economics lead','Landmark confirms the OLX partnership. Inventory ownership and working capital determine the value capture.'],
    ],[172,155,CW-327],435,47,8.7)
    note(b,'Main change','The strongest question is now who earns the incremental profit, after paying for customer acquisition, content, capacity and cash tied up in growth.',top=123)
    b.sources('Prices: official NSE completed close, 1 Dec 2026. Decisions are company-specific. No allocation or trade is inferred.')

    b.page_start('01  RateGain','A useful service is not yet a proven cash moat','Working operating model retained. New evidence tests customer contribution, billing capture and commercial embedding.')
    w=(CW-24)/3
    b.card(M,298,w,128,'Public offer','15% commission','Sojern bills after completed stays. It funds the media campaign. Public terms do not establish every negotiated contract.',PALETEAL)
    b.card(M+w+12,298,w,128,'Billing scope','Fractional attribution','Contractual attributable revenue can be lower than full booking value shown on the dashboard. Dashboard ROAS is not the billing base.')
    b.card(M+2*(w+12),298,w,128,'Independent evidence','Repeat campaign buyer','Liverpool awarded a distinct Christmas campaign to the same Sojern supplier. This supports reuse, not contractual SaaS retention.')
    b.section('Illustrative hotel break-even',M,276)
    b.para('Assume 50% room contribution before marketing and an 18% avoided OTA fee. At a 15% Sojern fee, genuinely new demand must be 30% of attributed booking value if there is no OTA diversion. With 25% shifted from the same hotel’s OTA bookings, that threshold falls to 21%.',M,261,CW,10,14,max_h=45)
    table(b,['Working path at current price','Five years','Ten years'],[
        ['18x funded owner cash at exit',pct(rate['cases']['working']['5']['cagr']),pct(rate['cases']['working']['10']['cagr'])],
        ['Current 17.04x entry multiple retained',pct(rate['current_entry_multiple_unchanged']['working']['5']['cagr']),pct(rate['current_entry_multiple_unchanged']['working']['10']['cagr'])],
        ['Entry illustration for a 12% preference',money(rate['cases']['working']['5']['reverse_price_12pct']),money(rate['cases']['working']['10']['reverse_price_12pct'])],
    ],[CW-230,115,115],201,32,9)
    b.sources('Sources: Sojern pricing and portal billing docs, Liverpool procurement, Cloudbeds / SiteMinder docs, NSE filings. Hotel inputs are assumptions.')

    b.page_start('02  Tips Music','The older catalogue carries the investment case','New rights are fully expensed and cash-funded. Producer advances, promotion, taxes and working capital remain real costs.')
    b.card(M,299,245,126,'Working funding','₹85cr new rights','Year one also pays about ₹27cr promotion. Rights budgets continue growing. No content-cost addback or separate catalogue asset value is used.',PALETEAL)
    b.card(M+257,299,CW-257,126,'Capital allocation','A purchase-vintage cash record is missing','FY26 rights expense was ₹38.48cr, while producer advances increased from ₹17.13cr to ₹36.07cr. Management’s four-to-five-year payback target is not an audited cohort return.')
    rows=[]
    for key,label in [('working','Working, common 30x cash'),('success','Success, common 30x cash'),('stress','Stress, common 30x cash')]:
        h=tips['cases'][key]['horizons'];rows.append([label,pct(h['5']['irr']),pct(h['10']['irr'])])
    rows.append(['Working with current 41.27x retained',pct(tips['cases']['working']['same_entry_multiple']['5']['irr']),pct(tips['cases']['working']['same_entry_multiple']['10']['irr'])])
    table(b,['Scenario / valuation','Five years','Ten years'],rows,[CW-230,115,115],272,32,9)
    note(b,'Decisive stress','With older-catalogue revenue flat, working returns fall to −2.2% / 2.8%, despite continued new-rights spending. Related-party rights and advances require contract-level return discipline.',top=117,fill=PALEAMBER)
    b.sources('Sources: FY26 annual report, H1 FY27 statements and October call. Unreconciled contract-liability note is flagged in the full case.')

    b.page_start('03  IndiaMART','Cash protects the business, not the stock return','A full funded case now separates premium customer retention, selling expense, advances, strategic investment and treasury income.')
    w=(CW-24)/3
    b.card(M,298,w,128,'Treasury after earmarks','₹3,233cr','Reported cash, current investments, deposits and financial-institution deposits. Separate strategic investments are excluded.',PALETEAL)
    b.card(M+w+12,298,w,128,'After claims and cushion','₹2,935cr','A ₹150cr realization cushion and ₹148cr tax, employee and contingent-claim prefunding are analyst valuation choices.')
    b.card(M+2*(w+12),298,w,128,'After operating reserve','₹1,821cr excess','Retain ₹100cr plus 50% of ₹2,029cr customer advances. The reserve can earn income, but cannot also be paid out.')
    b.para('Paid suppliers fell by 615 in Q2. Buyers and enquiries also declined. The premium cohort can remain valuable, but Gold / Platinum counts are stagnant too. Working web margin is 33%, with renewed spending funded. A separate 40% margin sensitivity keeps the strongest efficiency case visible.',M,286,CW,9.6,13.5,max_h=43)
    table(b,['Cash-return path, 20x terminal convention','Five years','Ten years'],[
        ['Working, including required-reserve income',pct(india['cases']['working']['horizons']['5']['irr']),pct(india['cases']['working']['horizons']['10']['irr'])],
        ['Success: retained value and renewed supplier growth',pct(india['cases']['success']['horizons']['5']['irr']),pct(india['cases']['success']['horizons']['10']['irr'])],
        ['Working with 40% web EBITDA margin',pct(india['sensitivities']['keep_40_percent_web_margin']['5']['irr']),pct(india['sensitivities']['keep_40_percent_web_margin']['10']['irr'])],
        ['Working entry for a 12% preference',money(india['cases']['working']['horizons']['5']['reverse_entry_prices']['12']),money(india['cases']['working']['horizons']['10']['reverse_entry_prices']['12'])],
    ],[CW-230,115,115],221,31,8.7)
    b.sources('Sources: audited September interim notes, October deck / call, FY26 annual report. Reserves, future growth and margins are assumptions.')

    b.page_start('04  Poly Medicure','Growth needs a quality and disclosure reconciliation','The device capability is valuable to investigate. A cheaper valuation cannot answer a material reporting discrepancy.')
    b.card(M,299,(CW-14)/2,127,'Primary report','FY26: zero safety recalls','The standalone sustainability report lists zero voluntary and zero forced safety recalls. This is an entity and reporting-period claim.',PALEAMBER,AMBER)
    b.card(M+(CW+14)/2,299,(CW-14)/2,127,'Manufacturer notice','13 January 2026 withdrawal','Poly’s own notice orders withdrawal of affected blood-set batches in the UK and Ireland. NHS calls the action a product recall. No serious harm was reported at that date.',PALEAMBER,AMBER)
    b.para('Scope or terminology could explain the mismatch. That explanation is unresolved, so it remains a purchase-review gate. The later May 2026 notice belongs to FY27 and is assessed separately. Neither notice establishes a group-wide product ban.',M,280,CW,9.6,13.2,max_h=41)
    table(b,['Working operations, alternative exit convention','Five years','Ten years'],[
        ['30x cash after continued growth investment',pct(poly['scenarios']['working']['horizons']['5']['after_cost_irr']),pct(poly['scenarios']['working']['horizons']['10']['after_cost_irr'])],
        ['30x cash after growth normalizes to 5%',pct(poly['scenarios']['working']['normalized_growth_cash_sensitivity']['0.05']['5']['after_cost_irr']),pct(poly['scenarios']['working']['normalized_growth_cash_sensitivity']['0.05']['10']['after_cost_irr'])],
        ['Current 30.31x EV / EBITDA retained',pct(poly['scenarios']['working']['unchanged_ev_ebitda']['5']['after_cost_irr']),pct(poly['scenarios']['working']['unchanged_ev_ebitda']['10']['after_cost_irr'])],
    ],[CW-230,115,115],214,32,8.8)
    b.sources('Sources: FY26 BRSR p53, manufacturer FSN 13 Jan, NHS ICN3217, H1 accounts / call. Valuation conventions differ, so these are not price targets.')

    b.page_start('05  Continued exploration','Two different routes from capability to profit','Both discoveries have original issuer evidence and a relevant counterparty or competitor check. Neither is a completed stock valuation.')
    col=(CW-22)/2
    b.rect(M,99,col,326,PALETEAL)
    b.rect(M+col+22,99,col,326,PALE)
    b.text('SHAILY ENGINEERING PLASTICS',M+16,402,10,TEAL,True)
    b.para('Reusable device platforms',M+16,387,col-32,17,22,NAVY,True,max_h=45)
    b.para('<b>Evidence.</b> Healthcare was 55% of Q2 revenue and grew 78%. Proprietary platform contracts and pen-device scaling suggest reusable engineering and qualification capability.<br/><br/><b>Do not jump stages.</b> The new line still required qualification at the October call. Abu Dhabi incorporation does not establish an operating 75-million-pen plant. Several new devices still need partners or trials.<br/><br/><b>Competitive check.</b> Ypsomed reported 17.5% delivery-systems growth and 30 new projects. A strong incumbent is still investing.<br/><br/><b>Decision variable.</b> Customer-funded capacity, binding volumes, platform fees and cash returns per qualified line.',M+16,348,col-32,9.3,13,max_h=232)
    x=M+col+38
    b.text('CARTRADE TECH',x,402,10,TEAL,True)
    b.para('Digital reach meets physical execution',x,387,col-32,17,22,NAVY,True,max_h=45)
    b.para('<b>Evidence.</b> Landmark’s own exchange filing confirms the OLX partnership and phased online-to-offline rollout. This is stronger evidence than an uncontracted product ambition.<br/><br/><b>Economic fork.</b> CarTrade said working-capital participation and revenue sharing were still being decided. More transaction income can require more inventory funding.<br/><br/><b>Do not equate metrics.</b> User traffic, adjusted EBITDA and a ₹1,000cr profit ambition do not establish funded cash returns.<br/><br/><b>Decision variable.</b> Who owns the vehicle, who funds it, days to sale, contribution after inspection and reconditioning, and customer conversion.',x,331,col-32,9.3,13,max_h=216)
    b.sources('Sources: Shaily October deck / call and Nov6 filing, Ypsomed Nov11 update, CarTrade October call, Landmark Sept24 filing.')

    b.page_start('06  Expectations in the price','The exit assumption can dominate the conclusion','Working operations are held fixed in each row. These are unweighted illustrations, not calibrated expected returns.')
    table(b,['Company','Cash-based convention: 5y / 10y','Current valuation convention retained: 5y / 10y'],[
        ['RateGain',f"18x owner cash<br/><b>{pct(rate['cases']['working']['5']['cagr'])} / {pct(rate['cases']['working']['10']['cagr'])}</b>",f"17.04x same owner-cash basis<br/><b>{pct(rate['current_entry_multiple_unchanged']['working']['5']['cagr'])} / {pct(rate['current_entry_multiple_unchanged']['working']['10']['cagr'])}</b>"],
        ['Tips Music',f"30x owner cash<br/><b>{pct(tips['cases']['working']['horizons']['5']['irr'])} / {pct(tips['cases']['working']['horizons']['10']['irr'])}</b>",f"41.27x normalized owner cash<br/><b>{pct(tips['cases']['working']['same_entry_multiple']['5']['irr'])} / {pct(tips['cases']['working']['same_entry_multiple']['10']['irr'])}</b>"],
        ['IndiaMART',f"20x owner cash including required float income<br/><b>{pct(india['cases']['working']['horizons']['5']['irr'])} / {pct(india['cases']['working']['horizons']['10']['irr'])}</b>",f"27.17x normalized owner cash / float basis<br/><b>{pct(india['cases']['working']['unchanged_entry_multiple']['5']['irr'])} / {pct(india['cases']['working']['unchanged_entry_multiple']['10']['irr'])}</b>"],
        ['Poly Medicure',f"30x cash after continued growth investment<br/><b>{pct(poly['scenarios']['working']['horizons']['5']['after_cost_irr'])} / {pct(poly['scenarios']['working']['horizons']['10']['after_cost_irr'])}</b>",f"30.31x EV / EBITDA, a different metric<br/><b>{pct(poly['scenarios']['working']['unchanged_ev_ebitda']['5']['after_cost_irr'])} / {pct(poly['scenarios']['working']['unchanged_ev_ebitda']['10']['after_cost_irr'])}</b>"],
    ],[120,310,CW-430],428,58,9)
    note(b,'Opportunity cost is real, but risk differs','CCIL’s 30 November indicative 9–10-year government-security yield was 7.3146%. Stocks require business and valuation risk beyond that dated benchmark. No universal 12% or 15% hurdle is imposed.',top=151)
    b.sources('Returns include 0.5% entry and exit costs, before personal taxes. Terminal multiples and future business paths are assumptions.')

    b.page_start('07  Evidence and next decisions','Research priorities are now narrower and more useful','The complete case notes, executable assumptions and review records accompany this visual brief through the research repository.')
    table(b,['Priority','Evidence that could change the decision'],[
        ['1. RateGain','Customer contribution after attribution and commission, plus group cash conversion. Retention of the acquired MarTech business must be established on its own scope.'],
        ['2. Tips / IndiaMART','Tips: catalogue and new-rights cash by purchase vintage. IndiaMART: retained premium-supplier economics and Silver renewal recovery after selling costs.'],
        ['3. Poly Medicure','Reconcile the same-year recall disclosure, then measure acquisition integration and device cash returns after capacity and working capital.'],
        ['4. Shaily / CarTrade','Shaily: qualified line utilization and customer funding. CarTrade: executed inventory / revenue-sharing terms and realized transaction contribution.'],
    ],[150,CW-150],430,47,9)
    b.section('Primary source links',M,194)
    links=[
        ('Sojern pricing and billing', 'https://www.sojern.com/pricing'),
        ('Tips FY26 annual report','https://nsearchives.nseindia.com/annual_reports/AR_30260_TIPSMUSIC_2025_2026_A_8665065_08082026133307.pdf'),
        ('IndiaMART detailed interim statements','https://nsearchives.nseindia.com/corporate/INDIAMART_27102026152536_FinancialStatementsOct2026.pdf'),
        ('Poly manufacturer safety notice','https://azuksappnpdsa01.blob.core.windows.net/datashare/3217-Poly-Medicure-Field-Safety-Notice-29-January-2026.pdf'),
        ('Landmark / OLX counterparty filing','https://nsearchives.nseindia.com/corporate/LANDMARK_24092026083226_PressReleaseOLX.pdf'),
        ('CCIL indicative yields','https://www.ccilindia.com/en/tenorwise-indicative-yields'),
    ]
    for i,(title,url) in enumerate(links):
        x=M+(CW/2)*(i%2)
        y=178-(i//2)*27
        b.para(f'<link href="{escape(url)}" color="#007F7B">{escape(title)}</link>',x,y,CW/2-20,9,12,max_h=23)
    b.para('Verification: four calculators reproduce five output files, with 121 annual cash rows checked. Four dependent research records were added with zero new independent market trials. Arithmetic review does not validate commercial forecasts.',M,89,CW,8.2,11,max_h=27)
    b.sources('All original sources retain their period, entity and claim scope. No portfolio, frozen protocol, schedule or live-capital change.')
    b.c.save()
    subprocess.run(['pdftoppm','-f','1','-l','1','-scale-to','1800','-png','-singlefile',str(pdf),str(out/'investment-customer-returns-overview')],check=True)
    subprocess.run(['pdftoppm','-scale-to','1200','-png',str(pdf),str(out/'review-page')],check=True)
    print(json.dumps({'pdf':str(pdf),'overview':str(out/'investment-customer-returns-overview.png'),'pages':b.page,'lowest_body_y':b.min_body_y},indent=2))


if __name__=='__main__':
    main()
