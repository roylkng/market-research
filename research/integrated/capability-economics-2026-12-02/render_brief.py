#!/usr/bin/env python3
"""Render the compact visual research brief from reviewed calculations."""
from pathlib import Path
import argparse
import importlib.util
import json
import subprocess
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent/'option-economics-2026-12-01/render_brief.py'
spec = importlib.util.spec_from_file_location('prior_brief_layout', BASE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
W, H, M, CW = base.W, base.H, base.M, base.CW
NAVY, INK, MUTED, TEAL, BLUE, AMBER, RED = base.NAVY, base.INK, base.MUTED, base.TEAL, base.BLUE, base.AMBER, base.RED
PALE, PALETEAL, PALEAMBER, LINE, WHITE = base.PALE, base.PALETEAL, base.PALEAMBER, base.LINE, base.WHITE
REPO = 'https://github.com/roylkng/market-research/tree/main/research/integrated/capability-economics-2026-12-02'


def read(name):
    return json.loads((ROOT/name).read_text())


def pct(value):
    return f'{100*value:.2f}%'


def pair(horizons, key='irr'):
    return ' / '.join(pct(horizons[str(n)][key]) for n in (5, 10))


class Brief(base.Brief):
    def page_start(self, section, title, subtitle):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(WHITE)
        self.c.rect(0, 0, W, H, fill=1, stroke=0)
        self.c.setFillColor(TEAL)
        self.c.rect(M, H-47, 28, 4, fill=1, stroke=0)
        self.text(section.upper(), M+38, H-48, 8.5, TEAL, True)
        self.text('02 DEC 2026', W-M-80, H-48, 8.3, MUTED)
        self.para(title, M, H-69, CW, 24, 29, NAVY, True, 60)
        self.para(subtitle, M, H-112, CW, 9.2, 13, MUTED, max_h=28)
        self.c.setStrokeColor(LINE)
        self.c.line(M, 38, W-M, 38)
        self.text('Unweighted scenarios. Arithmetic review does not validate forecasts.', M, 23, 7.2, MUTED)
        self.text('1 Dec NSE closes | Before personal tax', M+390, 23, 7.2, MUTED)
        self.text(f'{self.page:02d} / 08', W-M-38, 23, 7.2, MUTED)

    def table(self, headers, rows, widths, x=M, top=442, row_h=44, header_h=28, size=9):
        self.rect(x, top-header_h, sum(widths), header_h, NAVY, 4)
        left = x
        for title, width in zip(headers, widths):
            self.para(title, left+10, top-8, width-20, 8, 10, WHITE, True, header_h-10)
            left += width
        y = top-header_h
        for index, values in enumerate(rows):
            self.rect(x, y-row_h, sum(widths), row_h-1, PALE if index%2==0 else WHITE, 1)
            left = x
            for value, width in zip(values, widths):
                self.para(str(value), left+10, y-9, width-20, size, size*1.35, max_h=row_h-13)
                left += width
            y -= row_h
        return y

    def source_links(self, entries):
        text = 'Sources: ' + ' | '.join(f'<link href="{escape(url)}" color="#007F7B">{escape(label)}</link>' for label, url in entries)
        self.para(text, M, 66, CW, 7.3, 10, MUTED, max_h=24)


def make(out):
    sh = read('shaily/results.json')
    ca = read('cartrade/results.json')
    rg = read('rategain/results.json')
    di = read('discovery/results.json')
    sw = sh['scenarios']['working']
    cw = ca['scenarios']['working']
    rw = rg['cases']['margin_23%_growth_12%']['horizons']
    r20 = rg['cases']['margin_20%_growth_12%']['horizons']
    pdf = out/'investment-capability-economics-2026-12-02.pdf'
    b = Brief(pdf)
    b.c.setTitle('Capability, funded growth and shareholder value | 2 December 2026')

    b.page_start('Decisions', 'Growth is valuable when owners keep the cash',
                 'Two full underwritings, one sharper candidate test and three fresh discoveries. Completed 1 December prices, assessed 2 December IST.')
    rows = [
        ['<b>RateGain</b><br/>₹654.65', '<b>Conditional candidate</b>', f'Working 5y / 10y: <b>{pair(rw, "cagr")}</b>. At 20% margin: {pair(r20, "cagr")}. Profitable retention must pay for reinvestment.'],
        ['<b>Shaily</b><br/>₹3,437.60', '<b>Pass at this price</b>', f'Working: <b>{pair(sw["returns"]["normalized_cash"])}</b> at 30x normalized cash. Device capabilities merit continued research.'],
        ['<b>CarTrade</b><br/>₹2,503.70', '<b>Pass at this price</b>', f'Working: <b>{pair(cw["years"])}</b> at 25x normalized cash. New transaction volume must create cash after its funding.'],
        ['<b>Pricol</b><br/>₹611.85', '<b>Advance research</b>', 'Value Autotech and retained Pricol separately. The maximum ₹1,663cr promoter sale does not inject cash into the listed business.'],
        ['<b>Rishabh</b><br/>₹600.80', '<b>Advance research</b>', 'Underwrite electrical instruments separately from die casting. Solar and manufacturing services can grow sales while reducing margins.'],
        ['<b>Foseco</b><br/>₹6,238.50', '<b>Pass on simple spread</b>', 'The conditional offer has a long global-deal clock. Tender acceptance and residual-share value matter more than the initial spread.'],
    ]
    b.table(['Business / reference', 'Current decision', 'What changes the investment case'], rows, [137, 149, CW-286], row_h=48, size=9)
    b.para('<b>Valuation matters:</b> preserving current analytical valuations gives Shaily 18.81% / 14.09% and CarTrade 15.26% / 13.20%. Lower working returns partly reflect lower exit prices for cash earnings. These are different valuation conventions, not comparable probabilities.', M, 111, CW, 8.7, 12, max_h=37)
    b.source_links([('Full cases, sources and models', REPO), ('NSE close source', 'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261201_F_0000.csv.zip')])

    b.page_start('Shaily | Funded capability', 'Qualified capacity still needs a cash return',
                 'Working path grows delivered devices from 46m in year one to 178m in year ten. Volume, mix and capacity funding remain assumptions.')
    col = (CW-28)/3
    for i, (label, title, body) in enumerate([
        ('TEN-YEAR WORKING INVESTMENT', '₹2,250cr', 'Maintenance, development, India, Abu Dhabi and later capacity.'),
        ('NEW PROJECT BORROWING', '₹170cr', 'Required in the first two years. The facility is an assumption.'),
        ('CURRENT EV / CORE EBITDA', '51.17x', 'An entry diagnostic. Sustaining it is a separate exit scenario.'),
    ]):
        b.card(M+i*(col+14), 355, col, 87, label, title, body)
    chart = [(name.title(), *[100*sh['scenarios'][name]['returns']['normalized_cash'][str(n)]['irr'] for n in (5, 10)]) for name in ('working', 'success', 'adverse')]
    b.return_chart(chart, M, 326, 455, row_h=58, min_v=-25, max_v=18)
    b.para('<b>30x normalized owner cash</b><br/>The exit funds 5% continuing growth, tax, maintenance, development, working capital and reserves. Debt is deducted once.<br/><br/><b>Stronger growth is already credited.</b> The success case reaches 330m devices in year ten and earns 13.42% over ten years under this convention.', M+480, 319, CW-480, 10, 14, max_h=185)
    b.rect(M, 84, CW, 50, PALEAMBER)
    b.para('<b>Price discipline:</b> the working ten-year entry illustration is ₹1,512 at a 12% return preference, versus ₹3,438 today. This is conditional arithmetic, not a standing order. A severe launch-and-quality case exhausts finite funding in year two.', M+14, 121, CW-28, 9, 12.3, max_h=34)
    b.source_links([('Full Shaily case and assumptions', REPO+'/shaily'), ('Company H1 materials', 'https://www.shaily.com/investors')])

    b.page_start('Shaily | Evidence quality', 'Commercial adoption and product risk coexist',
                 'A usable device platform can expand across molecules. A program association does not establish responsibility for an affected batch.')
    b.table(['Observed evidence', 'What it supports', 'What it does not establish'], [
        ['Shaily names Orbicular’s Canadian semaglutide program and its Neo device role.', 'A specific product-development and manufacturing relationship.', 'The manufacturer of an affected recall lot, root cause or financial liability.'],
        ['Health Canada identifies two Apo-semaglutide pen lots with incorrect dose displays and delivery.', 'Concrete quality and launch-disruption risks for the program.', 'A product-wide ban or proven Shaily misconduct.'],
        ['Apotex’s later Q2 release identifies semaglutide as a contributor to Canadian growth.', 'Commercial adoption continued to contribute during the reported period.', 'Formal closure of the recall or resolution of device responsibility.'],
        ['Shaily reports customer advances and indications for Abu Dhabi utilization.', 'Customers can contribute to working capital and support capacity planning.', 'A disclosed, binding ₹350cr project cofunding or take-or-pay commitment.'],
    ], [CW*.34, CW*.32, CW*.34], row_h=59, size=9)
    b.para('<b>What the deeper work changed</b><br/>The September exchange filing provides the direct diluted share count, 46,231,510. It supersedes a lower reconstructed award bridge. Continued-growth terminal cash now pays for the following year’s required capacity. The dilution effect is small. Funding the following capacity materially lowers the continued-growth return.', M, 159, CW*.58, 9.4, 13, max_h=78)
    b.para('<b>Most valuable next evidence</b><br/>Collected program economics, accepted utilization, binding funding terms and scoped quality resolution. General GLP-1 demand does not answer these questions.', M+CW*.62, 159, CW*.38, 9.4, 13, max_h=78)
    b.source_links([('Health Canada: 2mg lot', 'https://recalls-rappels.canada.ca/en/alert-recall/apo-semaglutide-injection-incorrect-dose-display'), ('Health Canada: 4mg lot', 'https://recalls-rappels.canada.ca/en/alert-recall/apo-semaglutide-injection-incorrect-dose-display-0'), ('Apotex Q2', 'https://www.apotex.com/docs/librariesprovider5/financials-reporting/apotex-q2-2027-results.pdf')])

    b.page_start('CarTrade | Ownership and transaction funding', 'A larger marketplace can still be a costly share',
                 'CarWale, Shriram Automall and OLX provide distinct capabilities. Future transaction economics remain undisclosed and are sensitized.')
    b.table(['Valuation of the same working operations', '5-year return', '10-year return'], [
        ['25x normalized owner cash', pct(cw['years']['5']['irr']), pct(cw['years']['10']['irr'])],
        ['Current analytical forward multiple retained: 74.98x', pct(cw['constant_entry_multiple']['5']['irr']), pct(cw['constant_entry_multiple']['10']['irr'])],
        ['25x, full headline treasury and no NCI cash reserve', pct(ca['sensitivities']['working_upper_cash_ownership_diagnostic']['years']['5']['irr']), pct(ca['sensitivities']['working_upper_cash_ownership_diagnostic']['years']['10']['irr'])],
    ], [CW-260, 130, 130], row_h=36, size=9.1)
    b.card(M, 147, (CW-18)/2, 140, 'INVENTORY ECONOMICS | ILLUSTRATION', '6.40% incremental return', 'Doubling retained fees from 1.5% to 3% creates only ₹5.99cr additional after-tax contribution on ₹93.70cr of inventory cash. This assumes 20,000 cars, ₹6 lakh each, 50% funding and 60 days. Losses reduce the return.', PALETEAL)
    b.card(M+(CW+18)/2, 147, (CW-18)/2, 140, 'ALLOCATION AND CONTROL', 'The 2023 exit matters', 'CarTrade closed the acquired C2B operation after losses already recognized in its acquisition analysis. That supports deliberate scope control. The new OLX / Landmark partnership tests continued capital discipline. Its signed fee, loss and funding split must establish the economics.', PALE)
    b.para('<b>Cash is not all distributable:</b> the parent funds all negative cash. Positive subsidiary cash uses diluted ownership. Options, future compensation, full leases, taxes and reserves are included. Dividend timing remains an assumption. Group PAT and treasury do not establish distributable parent profit.', M, 126, CW, 9.1, 12.5, max_h=40)
    b.source_links([('Full CarTrade cash and ownership case', REPO+'/cartrade'), ('Issuer investor reports', 'https://www.cartradetech.com/investor-relations/')])

    b.page_start('RateGain | Reinvestment test', 'Retention has to repay the margin it consumes',
                 'Year-one revenue ₹3,100cr. Growth below applies in years two through five. Later growth stays 8%. All paths use an 18x exit cash multiple.')
    width = (CW-24)/2
    for index, horizon in enumerate((5, 10)):
        x = M+index*(width+24)
        b.section(f'{horizon}-year annualized return', x, 441)
        rows = []
        for margin in (20, 21, 23, 25):
            values = [f'<b>{margin}%</b>']
            for growth in (8, 12, 15, 18):
                value = rg['cases'][f'margin_{margin}%_growth_{growth}%']['horizons'][str(horizon)]['cagr']
                values.append(pct(value))
            rows.append(values)
        b.table(['Margin', '8%', '12%', '15%', '18%'], rows, [width/5]*5, x=x, top=423, row_h=38, size=8.7)
    b.card(M, 106, width, 112, '20% MARGIN | 12% RETURN PREFERENCE', 'Growth must accelerate', 'Required years 2–5 revenue growth is 21.00% for a five-year holding and 17.27% for a ten-year holding. Years 6–10 still grow 8%. These are reverse calculations.', PALEAMBER)
    b.card(M+width+24, 106, width, 112, 'WHAT TO OBSERVE', 'Retained customer contribution', 'The call acknowledges weak-property churn and plans more commercial investment. Named customer use is useful evidence, but attributed bookings and brand lift do not prove incremental hotel profit.', PALETEAL)
    b.para('The 23% margin / 12% near-term growth path returns around 12%, with the ten-year result slightly below that preference. Reducing margin to 20% represents ₹93cr first-year spending capacity before tax, with no assumed automatic growth benefit.', M, 92, CW, 8.3, 11, max_h=24)
    b.source_links([('November 5 call', 'https://ir.rategain.com/media/v2vb1qmx/rg_transcript-q2-fy26-27.pdf'), ('Named hotel case', 'https://www.sojern.com/customer-success-stories/novotel-milano-linate'), ('Full sensitivity model', REPO+'/rategain')])

    b.page_start('Fresh discovery | Pricol', 'The seller receives cash. The factories need funding.',
                 'Proposed demerger and Warburg transaction remain conditional. Public holders would own one share in each resulting business.')
    for i, (label, title, body) in enumerate([
        ('MAXIMUM PROMOTER CONSIDERATION', '₹1,663cr', 'For the promoter group’s future 38.51% Autotech holding.'),
        ('AUTOMATIC COMPANY PROCEEDS', '₹0', 'A secondary share sale does not inject that consideration into Pricol.'),
        ('H1 SELECTED CASH BRIDGE', '−₹147cr', 'After disclosed capex, capital advances, lease principal and interest.'),
    ]):
        b.card(M+i*(col+14), 355, col, 87, label, title, body)
    b.table(['₹350cr P3L project illustration', 'Project IRR', 'NPV at 12%'], [
        ['8.0% EBITDA margin, 3x asset-turn interpretation', '6.93%', '−₹109.65cr'],
        ['Reported 9.9% margin, 3x interpretation', '10.53%', '−₹33.05cr'],
        ['12.0% margin, 3x interpretation', '14.21%', '+₹51.61cr'],
        ['9.9% margin, 3.25x interpretation', '11.70%', '−₹6.95cr'],
    ], [CW-240, 120, 120], top=331, row_h=34, size=9.1)
    b.para('<b>What the project pays:</b> staged capex, a three-year utilization ramp, working capital, maintenance and tax. It runs for ten operating years and recovers only 90% of final working capital. No continuing-business sale value is assumed. The 9.9% case needs ₹391.52cr peak project funding.', M, 151, CW*.59, 9.1, 12.6, max_h=62)
    b.para('<b>Decision:</b> prioritize a separate valuation of electronics and retained Pricol. Buyer expertise is promising, but future primary capital, debt allocation, product renewal and minority dilution still determine owner value.', M+CW*.63, 151, CW*.37, 9.1, 12.6, max_h=65)
    b.source_links([('Pricol transaction filing', 'https://nsearchives.nseindia.com/corporate/PRICOLLTD_19112026143643_seinvestorpresentation.pdf'), ('Warburg counterparty statement', 'https://warburgpincus.com/2026/11/13/pricol-and-warburg-pincus-jointly-announce-agreement-for-promoter-stake-sale-in-pricol-autotech-limited/'), ('Project model', REPO+'/discovery')])

    b.page_start('Fresh discovery | Foseco and Rishabh', 'The headline conceals different economics',
                 'Foseco needs an operating-value and transaction-clock case. Rishabh needs separate product and loss-support economics.')
    left = 430
    b.section('Foseco: the offer clock', M, 440)
    b.para('Initial offer ₹6,584.60 against ₹6,238.50 close: <b>5.55% spread</b>. Global completion is expected in H1 2028. The 10% annual enhancement ends at the detailed public statement, not automatically at settlement.', M, 421, left, 10, 14, max_h=65)
    b.table(['Hypothetical outcome', 'Annualized return'], [
        ['May 2028 DPS, +90-day settlement, residual ₹5,976.50', '7.21%'],
        ['Same timing, residual ₹4,500', '3.50%'],
        ['Deal fails in May 2028, exit ₹5,976.50', '−3.48%'],
    ], [left-105, 105], top=341, row_h=45, size=9)
    b.para('Successful cases assume 71.30% tender acceptance, calculated if all currently public shares participate. Actual acceptance, timetable, residual price and dividends are unknown. Costs are 0.5% each side. No probability is assigned.', M, 161, left, 9, 12.5, max_h=63)
    x = M+left+26
    width2 = CW-left-26
    b.card(x, 290, width2, 151, 'RISHABH | H1 FY27', 'Look inside the group', 'Electrical / electronics sales: ₹325.5cr, +29.3%. Die casting: ₹85.5cr, −36.6%. The group grew 6.3%. Neither growth rate alone describes the opportunity.', PALETEAL)
    b.para('<b>The cash question</b><br/>Lower-margin solar and manufacturing services can change product mix. A historical selected residual is ₹11.03cr after capex, leases, subsidy refund and the noncash share-cost addback reversal, before minority and principal claims.<br/><br/><b>Advance the EEI case</b>, with a finite limit on die-casting support. Do not treat the adjusted margin as a cash yield.', x, 269, width2, 9.5, 13.4, max_h=172)
    b.source_links([('RHI transaction timing', 'https://www.rhimagnesita.com/rhi-magnesita-announces-recommended-cash-and-share-acquisition-of-vesuvius/'), ('SEBI public announcement', 'https://www.sebi.gov.in/sebi_data/commondocs/dec-2026/Foseco%20India%20Limited-Pa_p.pdf'), ('Rishabh H1 deck', 'https://nsearchives.nseindia.com/corporate/RISHABH_13112026232921_RIL_InvestorPresentation_13112026_Executed.pdf')])

    b.page_start('Research priorities and limits', 'Spend the next unit of research on the decision',
                 'Priority reflects the value of resolving an uncertainty. It is not a forecast ranking or an instruction to allocate capital.')
    b.table(['Priority', 'Decisive question', 'Useful evidence'], [
        ['<b>1. Pricol</b>', 'What is each post-demerger business worth after funding its next products?', 'Debt allocation, primary capital commitments, contracts and per-share cash.'],
        ['<b>2. Rishabh</b>', 'Can the instrument franchise fund renewal and expansion without carrying open-ended die-casting losses?', 'Product-family cash margins, capex, incentive claims and a support limit.'],
        ['<b>3. RateGain</b>', 'Does more sales and customer investment improve profitable retention enough?', 'Collected contribution, new-stack adoption, cash margin and working capital.'],
        ['<b>Focused follow-up</b>', 'Shaily utilization and quality. CarTrade transaction funding. Foseco operating value.', 'Resolve the specific mechanism or price. Do not repeat broad industry narratives.'],
    ], [119, 322, CW-441], row_h=56, size=9)
    b.para('<b>Interpretation</b><br/>A strong capability does not establish an attractive share price. Working and success paths are unweighted assumptions. Terminal valuations materially affect results. Reverse entry values use selected 10%, 12% and 15% comparisons, not a universal hurdle. A pass on one share does not imply an all-market cash allocation.', M, 175, CW*.59, 9.3, 13, max_h=80)
    b.para('<b>Reproducibility</b><br/>Four current calculators reproduce eight outputs and check 308 annual cash rows. Source originals, accounting scope, genuine corrections and independent reviews are retained. These checks add no independent evidence of future stock-selection performance.', M+CW*.63, 175, CW*.37, 9.3, 13, max_h=84)
    b.source_links([('Complete research packet and evidence map', REPO), ('Current research handoff', 'https://github.com/roylkng/market-research/blob/main/INVESTMENT_RESEARCH.md')])
    assert b.page == 8
    b.c.save()
    subprocess.run(['pdftoppm', '-f', '1', '-singlefile', '-scale-to', '2300', '-png', str(pdf), str(out/'investment-capability-economics-overview-2026-12-02')], check=True)
    return pdf


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print(make(args.output_dir))
