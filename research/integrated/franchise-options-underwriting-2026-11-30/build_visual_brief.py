#!/usr/bin/env python3
"""Visual investment brief drawn from the reviewed, unweighted cases."""
from pathlib import Path
import json
import html
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output'
W, H = 650, 900
NAVY = '#142B42'
TEAL = '#007C83'
GOLD = '#B76C13'
RED = '#AA3D36'
INK = '#243849'
MUTED = '#5A6A77'
LIGHT = '#EDF3F5'
CREAM = '#F8F6F1'


def read(name):
    return json.loads((ROOT / name).read_text())


def pct(value):
    return f'{value * 100:.1f}%'


def main():
    OUT.mkdir(exist_ok=True)
    pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
    pdfmetrics.registerFont(TTFont('DVB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
    pdfmetrics.registerFontFamily('DV', normal='DV', bold='DVB')
    cp, sj, vi, fi = [read(p) for p in ['control_print/results.json', 'sjs/results.json', 'discovery/vimta/results.json', 'fiem/results.json']]
    c = canvas.Canvas(str(OUT / 'franchise_options_brief_2026-11-30.pdf'), pagesize=(W, H))
    c.setTitle('Investment: promises, rights and funded cash')
    c.setAuthor('Investment research')
    page = 0

    def para(text, x, y, width, size=10.5, leading=None, color=INK, bold=False):
        style = ParagraphStyle('p', fontName='DVB' if bold else 'DV', fontSize=size,
            leading=leading or size * 1.45, textColor=HexColor(color), spaceAfter=0)
        p = Paragraph(text, style)
        _, height = p.wrap(width, H)
        assert y - height >= 44, f'Page {page} overflow: {text[:75]}'
        p.drawOn(c, x, y - height)
        return y - height

    def start(kicker, title, subtitle):
        nonlocal page
        if page:
            c.showPage()
        page += 1
        c.setFillColor(HexColor(CREAM))
        c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(HexColor(TEAL))
        c.rect(0, H - 10, W, 10, fill=1, stroke=0)
        para(kicker.upper(), 38, H - 35, W - 76, 9, color=TEAL, bold=True)
        y = para(title, 38, H - 60, W - 76, 25, 30, NAVY, True)
        y = para(subtitle, 38, y - 12, W - 76, 10.2, 14.5, MUTED)
        c.setStrokeColor(HexColor('#CFD8DE'))
        c.line(38, 37, W - 38, 37)
        c.setFillColor(HexColor(MUTED))
        c.setFont('DV', 7.5)
        c.drawString(38, 23, '30 Nov 2026 completed-close reference | Unweighted research scenarios')
        c.drawRightString(W - 38, 23, f'{page} / 8')
        return y - 24

    def box(title, body, x, y, width, height, accent=TEAL):
        c.setFillColor(white)
        c.roundRect(x, y - height, width, height, 8, fill=1, stroke=0)
        c.setFillColor(HexColor(accent))
        c.roundRect(x, y - height, 5, height, 2, fill=1, stroke=0)
        t = para(title, x + 16, y - 13, width - 30, 11.4, 15.5, accent, True)
        t = para(body, x + 16, t - 8, width - 30, 10, 14)
        assert t >= y - height + 10, f'Box overflow {title}'

    def section(title, text, y):
        y = para(title, 38, y, W - 76, 13.5, 18, NAVY, True)
        y = para(text, 38, y - 8, W - 76, 10.4, 15)
        return y - 20

    def table(headers, rows, y, widths, row_height=43):
        x = 38
        c.setFillColor(HexColor(NAVY))
        c.roundRect(x, y - 34, sum(widths), 34, 4, fill=1, stroke=0)
        for header, width in zip(headers, widths):
            para(header, x + 9, y - 9, width - 18, 9.4, 12, '#FFFFFF', True)
            x += width
        y -= 34
        for n, row in enumerate(rows):
            c.setFillColor(white if n % 2 == 0 else HexColor(LIGHT))
            c.rect(38, y - row_height, sum(widths), row_height, fill=1, stroke=0)
            x = 38
            for text, width in zip(row, widths):
                t = para(str(text), x + 9, y - 10, width - 18, 9.5, 13)
                assert t >= y - row_height + 5, f'Table overflow {text}'
                x += width
            y -= row_height
        return y - 20

    def source(text, y):
        return para(text, 38, y, W - 76, 8.2, 11.5, MUTED)

    def sjs_return(scenario, years):
        return next(v['irr'] for v in sj['valuations'][scenario] if v['multiple'] == 24 and v['horizon'] == years)

    y = start('Deeper exploration', 'Promises, rights and funded cash',
        'The goal: find businesses that can become substantially more valuable, and establish what that future delivers to each existing shareholder.')
    y = section('What changed in this pass',
        'The research now distinguishes reusable capabilities from temporary technology access, and profitable growth from growth that continually consumes cash. One earlier candidate is downgraded. Two new leads are added, with FIEM taken through a full funded case.', y)
    cards = [
        ('SJS', 'Promise: more qualified content per vehicle, then local display engineering.<br/><b>New finding:</b> five-year India licence and essential components controlled by BOE.', 'WAIT at ₹2,169.60'),
        ('Control Print', 'Promise: recurring consumables and service around qualified coding installations.<br/><b>New finding:</b> weak subsidiaries can consume finite financing.', 'Downgraded to WAIT at ₹623.80'),
        ('Vimta', 'Promise: trusted testing, research capacity and biologics capability.<br/><b>New finding:</b> instruments and specialist staff remain substantial recurring costs.', 'WAIT at ₹480.35'),
        ('FIEM', 'Promise: engineering and more lighting content per vehicle.<br/><b>New finding:</b> licensed sensors stop in March 2028. Lighting can still compound.', 'WAIT at ₹2,094.50 pre-news close'),
    ]
    for title, body, verdict in cards:
        box(title + ' | ' + verdict, body, 38, y, W - 76, 96)
        y -= 108
    source('Jash remains a bounded exploration lead: qualified water-control equipment, with overseas execution and cash collection still decisive. Full cases and source references follow.', y)

    y = start('Case 1 | SJS', 'The promise is bigger than displays',
        'Printing, coatings, moulded decoration, customer design access and manufacturing discipline can expand qualified content per vehicle.')
    y = section('A genuine capability path, with contractual dependence',
        'The executed December 2025 filing grants a five-year India licence. If it began at signing, renewal falls around late 2030. The company’s larger 2031 display ambition and ten-year value therefore depend on renewal or alternative rights. Missing renewal terms are ordinary uncertainty, not an allegation of wrongdoing. [S1]', y)
    y = table(['What is known', 'What must still become true'], [
        ('₹65 crore initial machinery, plus building ROU', 'More capacity requires equipment, space, rent and working capital.'),
        ('BOE supplies essential components', 'SJS retains enough contribution after supplier terms and OEM pricing.'),
        ('Existing customer and process capability', 'Display qualification, yield and reliable paid shipments follow.'),
    ], y, [230, 344], 58)
    y = section('The striking result',
        'At measured display economics, the new display business adds approximately zero ten-year entry value at the 10% comparison return. Higher sales alone do not establish attractive shareholder value. The favourable case needs stronger core compounding and better display contribution. [M1]', y)
    y = table(['Funded path', '5-year IRR', '10-year IRR'], [
        ('Measured adoption', pct(sjs_return('measured_adoption', 5)), pct(sjs_return('measured_adoption', 10))),
        ('Capability compounds', pct(sjs_return('capability_compounds', 5)), pct(sjs_return('capability_compounds', 10))),
    ], y, [300, 137, 137], 41)
    y = section('Next decisive evidence',
        'Paid display programmes, retained contribution after purchased components, actual plant funding, and the licence renewal boundary. The current price requires more than commissioning a plant.', y)
    source('Basis: 24x next-year owner cash after funding continuing growth, with 0.5% entry/exit cost. SJS’s H1 property-sale cash is retained in the balance but excluded from recurring profit. [S2, M1]', y)

    y = start('Case 2 | Control Print', 'Protecting the core is a capital decision',
        'The qualified installed base offers repeat demand. New projects are only valuable if their losses and capital needs remain bounded.')
    y = section('Why the earlier label changes',
        'The prior conditional candidate relied on management stopping weak options. Newly examined disclosures show continuing subsidiary loans, overdue interest and ordered machines that must be taken. These are older facts newly incorporated, not a new default event. [C1-C3]', y)
    y = table(['Continued-support stress', 'Financing assumption', 'Plan exhausts cash'], [
        ('No external funding', 'No new debt or equity', 'Year 2'),
        ('Restricted credit', '₹35 crore ceiling, no equity', 'Year 3'),
        ('Higher credit ceiling', '₹57 crore ceiling, no equity', 'Year 4'),
        ('Credit plus finite equity', '₹35 crore + ₹25 crore gross equity', 'Year 4'),
    ], y, [175, 263, 136], 47)
    y = section('A feasible retreat does not guarantee an attractive return',
        'A costed staged retreat, including committed spending and restructuring, preserves the working core with about ₹4.2 crore peak debt and no new equity. It earns about 10.6% over ten years. With adverse core economics, the retreat still survives but earns about -2.3%. [M2]', y)
    box('Decision | WAIT at ₹623.80',
        'Retain the franchise on the research list. Reconsider when the consolidated support envelope and cash-loss trajectory establish a credible limit, or the price compensates for the remaining risk.', 38, y, W - 76, 101, GOLD)
    y -= 120
    source('Credit limits are scenario ceilings, not confirmed drawable cash or permission to fund overseas losses. Zero recovery after failure is a severe modeling convention. The inherited working case still reproduces at 12.9% / 11.9%, but does not settle the capital-allocation risk. [C2, M2]', y)

    y = start('Case 3 | Vimta', 'Scientific trust can compound',
        'Customer qualification, testing capability and biologics can deepen the business. The cost of renewing that capability remains material.')
    y = section('What is promising',
        'Biologics began generating modest revenue in Q2. The installed research platform can support a broader customer offering. Commercial discussions, qualification and first revenue are steps forward, though they do not yet establish mature returns. [V1]', y)
    box('The constraint is renewal spending',
        'Management’s FY27 ₹80 crore capex plan includes ₹45-50 crore maintenance. New buildings do not remove instrument replacement. Management also says productivity largely offsets specialist wage inflation. [V1]', 38, y, W - 76, 111)
    y -= 130
    y = section('What the model now pays for',
        'Replacement instruments, growth equipment, later building spend, working capital, commercial effort and ongoing incentives. An unresolved capital advance receives no free funding credit in the main case. Current option disclosures replace a less precise annual roll-forward. [V2, M3]', y)
    vw = vi['scenarios']['working']['horizons']
    vs = vi['scenarios']['successful_scope_expansion']['horizons']
    vc = next(x for x in vi['sensitivities'] if x['variant'] == 'working_constant_starting_owner_cash_multiple')
    y = table(['Conditional path', '5-year IRR', '10-year IRR'], [
        ('Working, 22x exit owner cash', pct(vw['5']['irr_after_assumed_transaction_costs_before_personal_tax']), pct(vw['10']['irr_after_assumed_transaction_costs_before_personal_tax'])),
        ('Working, unchanged current multiple', pct(vc['five_year_irr']), pct(vc['ten_year_irr'])),
        ('Successful scope expansion', pct(vs['5']['irr_after_assumed_transaction_costs_before_personal_tax']), pct(vs['10']['irr_after_assumed_transaction_costs_before_personal_tax'])),
    ], y, [310, 132, 132], 43)
    y = section('Decision | WAIT at ₹480.35',
        'The capability is credible. Current price requires a strong conversion of capacity into collected owner cash, or continued willingness to pay a high owner-cash multiple. Next evidence: paid study growth, client replacement, maintenance needs and collections.', y)
    source('Successful-scope headline uses its stated 26x exit. At the working 22x exit its ten-year return is about 10.6%. These are unweighted assumptions, not expected returns. No realized investment outcome has been added. [M3]', y)

    y = start('Case 4 | FIEM', 'Own the design capability, price the expiry',
        'A fresh full case: more lighting content per vehicle and deeper engineering participation, with a known end to one licensed product line.')
    y = section('Adoption has an observable signal',
        'The refreshed TVS Radeon owner manual specifies full LED lighting. This independently supports the end-product trend. FIEM’s supply relationship remains an issuer claim. Four-wheelers add an avenue for growth, but management does not promise a higher margin simply because the vehicle is larger. [F1-F3]', y)
    y = table(['Information clock', 'Implication'], [
        ('30 Nov close: ₹2,094.50', 'Reference price before the same-day disclosure.'),
        ('After close: termination signed/filed', 'Mutual consent, not proof of commercial failure.'),
        ('31 Mar 2028: sensor manufacture ends', 'All scenarios stop the revenue and fund an exit allowance.'),
    ], y, [230, 344], 47)
    y = section('Small revenue does not prove small profit exposure',
        'FY26 sensor sales were ₹54.24 crore, about 1.94% of standalone net sales. Product contribution is undisclosed. The model tests lost profit while preserving historical group earnings, and does not assume a replacement licence or insurance windfall. [F4, M4]', y)
    fw = fi['scenarios']['working_adoption']['horizons']
    y = table(['Working operating path', '5-year IRR', '10-year IRR'], [
        ('22x future sustainable owner cash', pct(fw['5']['irr']), pct(fw['10']['irr'])),
        ('Unchanged starting 29.28x multiple', pct(fw['5']['constant_starting_multiple']['irr']), pct(fw['10']['constant_starting_multiple']['irr'])),
    ], y, [310, 132, 132], 43)
    y = section('Decision | WAIT, high research priority',
        'The continuing franchise can compound. The next test is collected cash after capacity, inventory and receivables funding. Working-case entry values at a 12% comparison return are roughly ₹1,770-1,780, not a price target or automatic buy level. [M4]', y)
    source('All four main FIEM paths remain funded without borrowing. The customer/quality stress still loses shareholder value. Survival and an attractive investment are separate tests. A fresh post-news quote is needed before any later action.', y)

    y = start('Exploration | Jash', 'Strategic restraint is evidence too',
        'Bounded discovery case at ₹531.50. No full valuation or buy conclusion is claimed.')
    box('The capability worth investigating',
        'Qualified water-control products, engineering know-how and overseas distribution can make Jash useful on infrastructure projects where specifications and reliability matter. The test is subsidiary returns and order-to-cash conversion.', 38, y, W - 76, 108)
    y -= 129
    y = section('A management decision with substance',
        'Management rejects chasing large data-centre vessels as a core business, describing the market as largely fabrication-led and competitive. It would accept work against spare capacity. This is evidence of a stated boundary, not proof of superior returns. [J1]', y)
    y = table(['Promise', 'Counterevidence that must be resolved'], [
        ('US distribution and manufacturing scale', 'Rodney Hunt still lost about ₹4 crore in H1.'),
        ('Large order book', 'About ₹46 crore shipped goods had not met delivery/title-transfer revenue conditions.'),
        ('Future operating leverage', '21-23% target EBITDA needs overseas scale, while H1 margin was much lower.'),
        ('Expanded capacity', 'US facility was not yet contracted at the call. Meaningful contribution was expected later.'),
    ], y, [215, 359], 57)
    y = section('Research disposition',
        'WAIT_FOR_FUNDED_SUBSIDIARY_RETURNS. Obtain the signed group cash-flow bridge, capital commitments, customer milestones and economics of the US operation before a full entry-price conclusion. This is a specific next underwriting task, not a request for the user to do the work.', y)
    source('Sources: November5 earnings call, filedNovember 12, and H1 investor presentation. Guidance is attributed management expectation. Jash and FIEM were absent from the retained forecast-roster sets, which does not prove they were never discussed elsewhere. [J1-J2]', y)

    y = start('Decision discipline', 'Credit uncertainty without demanding certainty',
        'A useful framework must recognize emerging capability and still distinguish the share price from the size of the opportunity.')
    y = table(['Question', 'How this pass handles it'], [
        ('Is a commercial term missing?', 'Model a range or expiry. Missing evidence is not misconduct.'),
        ('Can the business fund the future?', 'Pay equipment, working capital, people, leases and incentives. Cap financing.'),
        ('Does valuation drive the answer?', 'Show unchanged-multiple returns alongside the selected exit valuation.'),
        ('Is there an actual governance finding?', 'Evaluate its scope separately. Growth cannot excuse a material integrity concern.'),
    ], y, [206, 368], 58)
    y = section('Opportunity cost stays in the picture',
        'The official30November Nifty50 close was26,150.55 with a reported21.3x P/E. CCIL’s page observed 30 November still showed27November data, including6.64% for a364-day bill and7.28% for a9-10year government bond. Those alternatives have different reinvestment, duration and tax risks. A single-stock WAIT is not an all-market cash recommendation. [K1-K2]', y)
    y = section('Keep the comparison honest',
        'Control Print preserves its earlier EBIT-multiple model without investor friction. SJS, Vimta and FIEM use funded owner-cash terminal values with 0.5% entry/exit costs. They are conditional scenarios with different assumptions, not a standardized expected-return ranking.', y)
    box('What earns the next research hour',
        'SJS: retained display economics and rights.<br/>Control Print: a finite support envelope.<br/>Vimta: study revenue and cash returns on instruments.<br/>FIEM: collections, content and sensor contribution.<br/>Jash: overseas profit and customer cash milestones.', 38, y, W - 76, 127)

    y = start('Evidence and reproducibility', 'Source map and calculation limits',
        'The complete case notes, assumptions, annual cash paths and reviews are maintained in the associated research packet. Originals are preserved in the source archive.')
    sources = [
        ('S1', 'SJS executed TLA, 18 Dec 2025, signed issuer filing', 'https://bsmedia.business-standard.com/_media/bs/data/announcements/bse/18122025/c128384e-41dc-451a-9802-b495a6ec0244.pdf'),
        ('S2', 'SJS signed H1 results, November 2026', 'https://www.sjsindia.com/Docs/FY2627/Q2/FY27Q2FCFV1.pdf'),
        ('B1', 'BOE Varitronix 2026 interim presentation, slides4-5,14', 'https://www.boevx.com/RessReleasesPDF/IR_PPT_eng211026.pdf'),
        ('C1', 'Control Print FY26 annual report, CARO and commitments', 'https://controlprint.com/wp-content/uploads/Annual-Report-2025-2026.pdf'),
        ('C2', 'ICRA 13 Mar 2026 and CRISIL 1 Sep 2026 credit reports', 'https://www.icra.in/Rating/GetRationalReportFilePdf?id=141578'),
        ('C3', 'Control Print October29 call, filedNovember3', 'https://nsearchives.nseindia.com/corporate/CONTROLPR_03112026161656_Intimation_sd.pdf'),
        ('V1', 'Vimta October 30 earnings call, capex and commercial progress', 'https://nsearchives.nseindia.com/corporate/VIMTALABS_04112026152100_Reg_30.pdf'),
        ('V2', 'Vimta FY26 annual and September / November share disclosures', 'https://vimta.com/wp-content/uploads/2026/07/36th-Annual-Report-2026.pdf'),
        ('F1', 'FIEM signed H1 statements, November 12', 'https://nsearchives.nseindia.com/corporate/FIEMIND_12112026161248_FIEMINDBMOutcome121126.pdf'),
        ('F2', 'FIEM November 13 earnings call', 'https://nsearchives.nseindia.com/corporate/FIEMIND_17112026175403_FIEMINDConCallTranscriptQ2FY27.pdf'),
        ('F3', 'TVS Radeon LED owner manual, product-feature corroboration', 'https://www.tvsmotor.com/-/media/UserManual2026/310-manuals/TVS-Radeon/TVS-Radeon-with-LED-Headlamp.pdf'),
        ('F4', 'FIEM signed sensor termination, November 30', 'https://nsearchives.nseindia.com/corporate/FIEMIND_30112026161440_FiemTAATermintaion301126.pdf'),
        ('J1', 'Jash November5 earnings call, filedNovember 12', 'https://jashindia.com/wp-content/uploads/2026/11/CALL-TRANSCRIPT-05-11-2026.pdf'),
        ('J2', 'Jash H1 FY27 investor presentation', 'https://nsearchives.nseindia.com/corporate/JASH_04112026195240_Jash_Q2FY27_Final.pdf'),
        ('K1', 'NSE 30 November equity and index close originals', 'https://archives.nseindia.com/content/indices/ind_close_all_30112026.csv'),
        ('K2', 'CCIL indicative yields, observed 30 Nov, displayed 27 Nov', 'https://dr.ccilindia.com/web/ccil/tenorwise-indicative-yields'),
    ]
    for key, label, url in sources:
        y = para(f'<b>{key}</b> <link href="{html.escape(url, quote=True)}" color="{TEAL}">{html.escape(label)}</link>', 38, y, W - 76, 9.3, 13.2) - 8
    y -= 5
    y = section('M1-M4: reproducible models, not observed future outcomes',
        'M1 SJS, M2 Control Print, M3 Vimta and M4 FIEM refer to each case’s assumptions, calculator and output files. Python3.12.14 reproduces the current outputs. Numerical drafts and review corrections are retained. There are no assigned probabilities, realized return claims, new independent validation evidence or live trades.', y)
    source('Review boundaries: public documents and selected financial/contractual scopes. Customer satisfaction, undisclosed contract economics and future financing are not independently established merely because a source is archived. Captures, mirrors and identical files are deduplicated by hash.', y)
    c.save()
    print(OUT / 'franchise_options_brief_2026-11-30.pdf')


if __name__ == '__main__':
    main()
