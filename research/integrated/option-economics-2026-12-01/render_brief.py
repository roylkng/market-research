#!/usr/bin/env python3
"""Render the dated research brief from reviewed scenario outputs.

Only writes final PDFs/PNGs and rendering intermediates to --output-dir.
No source forecasts, model assumptions or case files are changed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent
W, H = landscape(A4)
M = 38
CW = W - 2 * M
NAVY = colors.HexColor('#152C43')
INK = colors.HexColor('#24384A')
MUTED = colors.HexColor('#63788A')
TEAL = colors.HexColor('#007F7B')
BLUE = colors.HexColor('#4C7BA6')
AMBER = colors.HexColor('#B07820')
RED = colors.HexColor('#B54E4C')
LINE = colors.HexColor('#DAE3E9')
PALE = colors.HexColor('#F2F6F8')
PALETEAL = colors.HexColor('#EDF7F5')
PALEAMBER = colors.HexColor('#FBF5E9')
WHITE = colors.white

for name, file in [('DV', 'DejaVuSans.ttf'), ('DVB', 'DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/dejavu/' + file))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DVB', italic='DV', boldItalic='DVB')


def read(name):
    return json.loads((ROOT / name).read_text())


class Brief:
    def __init__(self, filename):
        self.c = canvas.Canvas(str(filename), pagesize=(W, H))
        self.c.setTitle('Future promise and owner value | Investment research | 1 December 2026')
        self.c.setAuthor('Investment research')
        self.page = 0
        self.min_body_y = 10000

    def text(self, text, x, y, size=10, color=INK, bold=False):
        self.c.setFillColor(color)
        self.c.setFont('DVB' if bold else 'DV', size)
        self.c.drawString(x, y, text)

    def para(self, text, x, top, width, size=10, leading=None, color=INK, bold=False, max_h=None):
        style = ParagraphStyle('p', fontName='DVB' if bold else 'DV', fontSize=size,
                               leading=leading or size * 1.42, textColor=color,
                               alignment=TA_LEFT, spaceAfter=0, splitLongWords=True)
        p = Paragraph(text, style)
        _, h = p.wrap(width, 900)
        if max_h is not None and h > max_h + .1:
            raise ValueError(f'Page {self.page}: text exceeds box: {h:.1f} > {max_h}: {text[:75]}')
        if top - h < 43:
            raise ValueError(f'Page {self.page}: text enters footer: {top-h:.1f}: {text[:75]}')
        p.drawOn(self.c, x, top - h)
        self.min_body_y = min(self.min_body_y, top - h)
        return h

    def rect(self, x, y, w, h, fill=PALE, radius=9, border=None):
        self.c.setFillColor(fill)
        self.c.setStrokeColor(border or fill)
        self.c.roundRect(x, y, w, h, radius, fill=1, stroke=bool(border))

    def page_start(self, section, title, subtitle):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(WHITE)
        self.c.rect(0, 0, W, H, fill=1, stroke=0)
        self.c.setFillColor(TEAL)
        self.c.rect(M, H - 47, 28, 4, fill=1, stroke=0)
        self.text(section.upper(), M + 38, H - 48, 8.5, TEAL, True)
        self.text('01 DEC 2026', W - M - 80, H - 48, 8.3, MUTED)
        self.para(title, M, H - 69, CW, 25, 30, NAVY, True, 62)
        self.para(subtitle, M, H - 113, CW, 9.4, 13.3, MUTED, max_h=29)
        self.c.setStrokeColor(LINE)
        self.c.line(M, 38, W - M, 38)
        self.text('Reviewed calculations, not validated forecasts.', M, 23, 7.2, MUTED)
        self.text('Research only  |  No live-capital change', M + 252, 23, 7.2, MUTED)
        self.text(f'{self.page:02d} / 08', W - M - 38, 23, 7.2, MUTED)

    def badge(self, text, x, y, color=TEAL, fill=PALETEAL, width=None):
        width = width or pdfmetrics.stringWidth(text, 'DVB', 7.4) + 18
        self.rect(x, y, width, 20, fill, 5)
        self.text(text, x + 9, y + 6.2, 7.4, color, True)

    def card(self, x, y, w, h, label, title, body, fill=PALE, color=TEAL):
        self.rect(x, y, w, h, fill)
        compact = h <= 100
        self.text(label.upper(), x + 15, y + h - (17 if compact else 23), 6.8 if compact else 8, color, True)
        title_h = self.para(title, x + 15, y + h - (26 if compact else 35), w - 30,
                            12.5 if compact else 15.2, 16 if compact else 19, NAVY, True, 45)
        self.para(body, x + 15, y + h - (31 if compact else 43) - title_h, w - 30,
                  8.3 if compact else 9.0, 11 if compact else 12.5,
                  max_h=h - title_h - (36 if compact else 55))

    def section(self, title, x, top):
        self.text(title, x, top, 11, NAVY, True)

    def return_chart(self, rows, x, top, w, row_h=58, min_v=-10, max_v=25, show_legend=True):
        label_w = 132
        bar_x = x + label_w
        bar_w = w - label_w - 43
        scale = bar_w / (max_v - min_v)
        zero_x = bar_x - min_v * scale
        if show_legend:
            self.text('5 years', x + 8, top - 6, 7.8, TEAL, True)
            self.text('10 years', x + 61, top - 6, 7.8, BLUE, True)
        chart_top = top - 25
        chart_bottom = chart_top - len(rows) * row_h + 9
        self.c.setStrokeColor(LINE)
        self.c.line(zero_x, chart_bottom, zero_x, chart_top + 5)
        for i, (name, a, b) in enumerate(rows):
            cy = chart_top - i * row_h
            self.para(name, x, cy + 1, label_w - 13, 9.4, 12.5, max_h=31)
            for j, (v, color) in enumerate([(a, TEAL), (b, BLUE)]):
                by = cy - 9 - j * 18
                end = zero_x + v * scale
                self.c.setFillColor(color if v >= 0 else RED)
                self.c.rect(min(zero_x, end), by, max(abs(v * scale), .9), 10, fill=1, stroke=0)
                label = f'{v:.2f}%'
                if v >= 0:
                    self.text(label, end + 5, by + 1, 8.2, color, True)
                else:
                    label_x = end - pdfmetrics.stringWidth(label, 'DVB', 8.2) - 5
                    self.text(label, label_x, by + 1, 8.2, RED, True)

    def sources(self, text):
        self.para(text, M, 62, CW, 7.3, 10, MUTED, max_h=16)

    def source_entry(self, tag, title, url, x, top, w, note=None, gap=12):
        self.para(f'<b>{escape(tag)}  {escape(title)}</b>', x, top, w, 8.8, 11.8, NAVY)
        urltext = f'<link href="{escape(url)}" color="#007F7B">{escape(url)}</link>'
        uh = self.para(urltext, x, top - 15, w, 7.8, 10.6, TEAL)
        return top - 15 - uh - (gap if note is None else 21)


def make(out):
    rg = read('rategain/model-results.json')
    ga = read('garware/results.json')
    kf = read('kfintech/results.json')
    cc = read('fresh/ccl-results.json')
    prices = {'RateGain': rg['common']['price'], 'Garware': ga['reference_price'],
              'KFin': kf['price'], 'CCL': cc['reference_price'], 'FIEM': 2094.5,
              'Tips': 766.25, 'Poly': 1589.60}

    def rgret(name):
        return [100 * rg['cases'][name]['horizons'][str(n)]['cagr'] for n in (5, 10)]

    def garet(name):
        return [100 * ga['paths'][name]['horizons'][str(n)]['published_exit_multiple']['annualized_return'] for n in (5, 10)]

    def kfret(name):
        return [100 * kf['scenarios'][name]['horizons'][str(n)]['multiples']['30.0']['irr'] for n in (5, 10)]

    rwork, gwork, gbound, kwork, ksuccess = rgret('working'), garet('inherited_working'), garet('announced_envelope_three_percent_price_mix'), kfret('working'), kfret('successful_international_scaling')
    pdf = out / 'investment-option-economics-2026-12-01.pdf'
    b = Brief(pdf)

    # 1. Overview
    b.page_start('Decision overview', 'Future promise, priced as owner value',
                 'Credit future demand after funding capability, customer acquisition and ownership. Prices are verified 30 November completed closes.')
    col = (CW - 28) / 3
    y = 294
    cards = [
        ('NEW CONDITIONAL CANDIDATE', 'RateGain', f'₹{prices["RateGain"]:,.2f}', f'{rwork[0]:.2f}% / {rwork[1]:.2f}%', 'Working 5y / 10y at 18x owner cash. Funded growth and employee claims included.'),
        ('RETAINED CONDITIONAL CANDIDATE', 'Garware', f'₹{prices["Garware"]:,.2f}', f'{gwork[0]:.2f}% / {gwork[1]:.2f}%', 'Working 5y / 10y. The bounded capacity path gives 11.37% / 6.86%.'),
        ('RESTORED PRIOR FOLLOW-ON', 'FIEM', f'₹{prices["FIEM"]:,.2f}', '8.2% / 10.1%', 'Conditional policy review. Prior central 5y / 10y at 22x. Full model not re-audited here.')
    ]
    for i, (label, name, price, ret, body) in enumerate(cards):
        x = M + i * (col + 14)
        b.rect(x, y, col, 144, PALETEAL)
        b.text(label, x + 14, y + 124, 6.9, TEAL, True)
        b.text(name, x + 14, y + 99, 19, NAVY, True)
        b.text(price, x + 142, y + 101, 10, MUTED)
        b.text(ret, x + 14, y + 68, 18, TEAL, True)
        b.para(body, x + 14, y + 48, col - 28, 8.7, 12.2, max_h=39)
    b.section('What still needs a better entry or stronger economics', M, 265)
    waits = [
        ('KFin', '₹980.00', 'WAIT', 'Working -0.72% / 7.29% at a common 30x owner-cash exit. Valuation prices substantial growth.'),
        ('CCL', '₹918.90', 'CAPACITY ECONOMICS', 'A bounded project comparison. The next owned plant must beat the contract alternative.'),
        ('Jash', '₹531.50', 'RESTORED WAIT', 'Prior full WAIT decision restored. No fresh valuation or promotion in this pass.')
    ]
    for i, (name, price, status, body) in enumerate(waits):
        yy = 220 - i * 44
        b.c.setStrokeColor(LINE)
        b.c.line(M, yy - 12, W - M, yy - 12)
        b.text(name, M, yy + 3, 11, NAVY, True)
        b.text(price, M + 65, yy + 3, 8.7, MUTED)
        b.text(status, M + 175, yy + 3, 7.7, AMBER, True)
        b.para(body, M + 318, yy + 13, CW - 318, 8.6, 11.8, max_h=27)
    b.para('<b>Keep exploring:</b> Tips Music rights-vintage returns and Poly Medicure organic versus acquisition economics. These are research leads, not completed stock valuations.', M, 106, CW, 9.1, 13, max_h=27)
    b.sources('Unweighted scenarios, not expected returns. Garware uses NOPAT exits, RateGain/KFin owner-cash exits. RateGain and FIEM closes precede their after-close events.')

    # 2. RateGain
    b.page_start('New conditional candidate', 'RateGain: fund the travel-marketing engine',
                 'Reference ₹662.10. The completed close predates the 30 November after-close board event. Latest modeled balance sheet: 30 September.')
    b.section('Funded annualized return', M, 435)
    for label, lx, color in [('5 years', M + 235, TEAL), ('10 years', M + 321, BLUE)]:
        b.c.setFillColor(color)
        b.c.rect(lx, 433, 10, 8, fill=1, stroke=0)
        b.text(label, lx + 16, 434, 8.5, color, True)
    b.return_chart([('Stress', *rgret('stress')), ('Working', *rwork), ('Success', *rgret('success'))], M, 416, 470, 61, -10, 25, show_legend=False)
    b.para('Exit owner-cash multiples: stress 14x / 12x, working 18x / 18x, success 22x / 22x. Includes 0.5% entry/exit costs. Working includes 0.5% annual dilution and no future acquisition revenue.', M, 196, 465, 8.3, 12, MUTED, max_h=36)
    x = M + 505
    b.section('H1 cash is serving claims', x, 435)
    cash_steps = [('Operating cash', 286.586), ('After cash capex', 282.265), ('After leases + interest', 246.943), ('After loan principal', 35.399)]
    for i, (label, val) in enumerate(cash_steps):
        yy = 392 - i * 48
        b.text(label, x, yy + 15, 8.5, MUTED)
        b.c.setFillColor(PALE)
        b.c.rect(x, yy - 1, 225, 11, fill=1, stroke=0)
        b.c.setFillColor(TEAL if i < 3 else AMBER)
        b.c.rect(x, yy - 1, 225 * val / 286.586, 11, fill=1, stroke=0)
        b.text(f'₹{val:,.1f}cr', x, yy - 15, 10, INK, True)
    b.card(M, 81, 365, 87, 'Why it can work', 'One workflow, more paid use',
           'Hotel acquisition, conversion and distribution can reinforce one another. New commercial spending is funded inside the modeled margin.', PALETEAL)
    b.card(M + 379, 81, CW - 379, 87, 'What can consume the upside', 'Growth is not all subscription',
           'MarTech is 80.3% of H1 revenue. Retention metrics cover DaaS and Distribution. Full $29m award pot is reserved as assumed future cash.', PALEAMBER, AMBER)
    b.sources('Sources R1-R5. At unchanged entry 17.22x, working returns are 10.95% / 11.44%. $29m is not a verified remaining payable or universal maximum. No current trade quote.')

    # 3. Garware
    b.page_start('Retained conditional candidate', 'Garware: repeated expansion carries the value',
                 'Reference ₹7,553.50. The old model already funds growth capex. The question is repeated commercial productivity and durable margins.')
    b.section('Same 35x / 30x operating-NOPAT exits', M, 435)
    b.return_chart([('Original working', *gwork), ('Capacity + 3%\nINR realization', *gbound), ('Capacity, flat\nrealization', *garet('announced_envelope_constant_price_mix'))], M, 417, 476, 61, 0, 20)
    b.para('The bounded paths keep the announced physical capacity and allow nominal INR realization, mix and currency gains. A ₹3,500cr revenue envelope is not a forever-fixed sales ceiling.', M, 196, 465, 8.7, 12.4, max_h=39)
    x = M + 510
    b.section('Growth spending is already funded', x, 435)
    for i, (label, val) in enumerate([('Original working, 10y capex', 4801.149), ('Bounded 3% path, 10y capex', 1333.546)]):
        yy = 380 - i * 73
        b.para(label, x, yy + 26, 220, 8.8, 12, MUTED)
        b.text(f'₹{val:,.0f}cr', x, yy, 21, TEAL if i == 0 else BLUE, True)
        b.c.setFillColor(TEAL if i == 0 else BLUE)
        b.c.rect(x, yy - 16, 215 * val / 4801.149, 8, fill=1, stroke=0)
    b.para('<b>Less multiple compression helps.</b> At 40x / 35x, the 3% bounded path gives 14.07% / 8.19%. The operating dependency remains.', x, 256, 220, 9, 13, max_h=65)
    three = (CW - 26) / 3
    b.card(M, 81, three, 87, 'Fresh annual-report fact', '31% customer group', 'One group contributes ~31% of product sales. The customer is not identified.', PALE)
    b.card(M + three + 13, 81, three, 87, 'Project economics', 'Anchor, then repetition', 'The new SCF line has an issuer 2.36-2.62x sales/capex anchor. Later project returns remain unproved.', PALETEAL)
    b.card(M + 2 * (three + 13), 81, three, 87, 'Compliance scope', 'Separate October gate', 'August ETP amendment is positive. It does not close the later boiler issue.', PALEAMBER, AMBER)
    b.sources('Sources G1-G3. Paths are complete counterfactuals, not additive option values. Bounded cases retain favorable 25% EBIT and premium exits. No new purchase clearance.')

    # 4. KFin
    b.page_start('WAIT', 'KFin: credible growth, demanding price',
                 'Reference ₹980.00. International potential is credited after software, leases, tax, compensation, minority claims and future Ascent payments.')
    b.section('A common 30x terminal owner-cash multiple', M, 435)
    b.return_chart([('Slower', *kfret('slower')), ('Working', *kwork), ('Successful\ninternational scaling', *ksuccess)], M, 416, 480, 60, -10, 18)
    b.para('<b>Working ten-year return: 7.3% at 30x versus 14.2% at 60x.</b><br/>60x is demanding. Includes distributions and 0.5% entry/exit costs.', M, 198, 470, 9.0, 12.4, max_h=27)
    x = M + 510
    b.section('Funded Ascent obligation illustration', x, 435)
    b.text('₹850cr', x, 392, 27, TEAL, True)
    b.para('Illustrative remaining acquisition payments. Public documents do not disclose a complete reproducible price formula.', x, 374, 220, 9.3, 13.5, max_h=55)
    bars = [('Year 2', 255), ('Year 3', 280.5), ('Year 4', 314.5)]
    for i, (label, value) in enumerate(bars):
        xx = x + i * 75
        height = value / 314.5 * 66
        b.c.setFillColor([TEAL, BLUE, colors.HexColor('#97B5CD')][i])
        b.c.rect(xx, 226, 48, height, fill=1, stroke=0)
        b.text(f'{value:g}', xx + 2, 226 + height + 5, 8.3, NAVY, True)
        b.text(label, xx + 1, 211, 8, MUTED)
    b.card(M, 81, 365, 87, 'What the model allows', 'A fundable growth path', 'Working capex and software reach ₹2,392cr over 10 years. No assumed new debt or equity is required in the modeled cases.', PALETEAL)
    b.card(M + 379, 81, CW - 379, 87, 'Why the price still matters', 'Valuation drives the WAIT', 'At 30x, an invalid zero-payment diagnostic lifts ten-year working returns only from 7.3% to 7.8%. Funded obligations remain essential.', PALEAMBER, AMBER)
    b.sources('Sources K1-K5, including case K9/K10. Ascent payments are assumptions. SEBI fined KFin ₹10 lakh for a specific due-diligence failure. Remediation still needs checking.')

    # 5. CCL
    b.page_start('Active shortlist | capacity economics', 'CCL: own the factory or buy the output?',
                 'Reference ₹918.90. This is a bounded unlevered project comparison and group reverse valuation, not a funded stock-return forecast.')
    b.section('Hypothetical 6,000-tonne freeze-dried plant', M, 435)
    b.para('₹550cr plant + ₹100cr mature working capital. 85% mature use. 20-year project, staged ramp, 25% tax and 3% annual maintenance.', M, 421, 460, 8.7, 12.3, max_h=38)
    b.text('Project NPV at 12%', M, 380, 9.7, NAVY, True)
    projects = [p for p in cc['project_scenarios'] if p['ebitda_inr_per_kg'] in (180, 220, 260, 300)]
    zx = M + 323
    for i, p in enumerate(projects):
        yy = 348 - i * 40
        b.text(f'₹{p["ebitda_inr_per_kg"]:g}/kg EBITDA', M, yy + 2, 9.2, INK)
        npv = p['npv']
        width = abs(npv) * .65
        b.c.setFillColor(RED if npv < 0 else TEAL)
        b.c.rect(zx - width if npv < 0 else zx, yy, width, 13, fill=1, stroke=0)
        b.text(f'{npv:+.1f}cr', zx + 43, yy + 2, 9, RED if npv < 0 else TEAL, True)
    b.c.setStrokeColor(LINE)
    b.c.line(zx, 223, zx, 370)
    b.para('<b>Zero NPV:</b> ~₹215/kg at 8%, ₹246/kg at 10%, ₹279/kg at 12%. The blended company ₹135-140/kg is not the new plant margin.', M, 208, 465, 8.8, 12.6, max_h=39)
    x = M + 510
    b.section('Two different ₹409cr quantities', x, 435)
    b.rect(x, 308, 220, 107, PALE)
    b.text('₹408.73cr', x + 14, 385, 22, BLUE, True)
    b.para('Annual H1-based cash diagnostic <b>before</b> growth, debt principal and dividends.', x + 14, 365, 192, 9.4, 13.4, max_h=48)
    b.rect(x, 196, 220, 100, PALETEAL)
    b.text('₹409.00cr', x + 14, 267, 22, TEAL, True)
    b.para('Reverse starting owner cash <b>after all funding</b>, for 10% growth, 10% return and 20x exit.', x + 14, 247, 192, 9.4, 13.4, max_h=45)
    b.card(M, 81, 365, 87, 'Contract alternative, assumed', '₹22.95cr cash on ₹50cr capital', 'At ₹60/kg retained EBITDA. Ownership at ₹220/kg adds ₹50.20cr cash for ₹600cr more capital: 8.4% before ramp differences.', PALETEAL)
    b.card(M + 379, 81, CW - 379, 87, 'Financing is a choice', '₹257cr compressed funding need', 'One-year plant/WC spending plus repeated H1 principal and dividends. Staging, retained cash or contracted capacity can change it.', PALEAMBER, AMBER)
    b.sources('Sources C1-C2. Project values and contract spread are analyst assumptions. Cash comparison is FY26 versus six months H1 FY27, not like-for-like growth. NPV chart uses 12%.')

    # 6. Continuity and discovery
    b.page_start('Restored decisions + continued exploration', 'Keep the decision history, keep exploring',
                 'A restored prior follow-on is not a new audit. Fresh distinctions below identify the next high-value research, not new stock valuations.')
    col = (CW - 18) / 2
    b.card(M, 261, col, 177, 'FIEM | restored conditional policy review', '₹2,094.50 before the sensor news',
           'Prior central returns: <b>8.2% / 10.1%</b> at 22x funded owner cash. Lighting design, qualification and content per vehicle remain the mechanism.<br/><br/>The after-close licence termination takes effect 31 March 2028. FY26 sensor revenue was ₹54.24cr, but product profit is unknown. Prior full model was not freshly audited here. [F1]', PALETEAL)
    b.card(M + col + 18, 261, col, 177, 'Jash | restored WAIT', '₹531.50 | preserve the full prior case',
           'Prior working returns: <b>0.1% / 5.4%</b>. Prior strong case: <b>5.6% / 9.7%</b>, at the retained 22x terminal assumption.<br/><br/>The completed WAIT decision is restored. The old executable calculator was not recovered or rerun. No fresh valuation or promotion is claimed in this pass.', PALEAMBER, AMBER)
    b.card(M, 81, col, 170, 'Tips Music | ₹766.25', 'Measure returns by rights vintage',
           'H1 ₹71cr headline content cost includes promotion and royalties. Acquisition/production ₹52.07cr + advertising ₹15.99cr + royalty ₹2.70cr = <b>₹70.77cr</b>.<br/><br/>About 85% of revenue comes from content older than three years, per management. Existing catalogue cash does not establish returns on new rights. [T1-T2]', PALE)
    b.card(M + col + 18, 81, col, 170, 'Poly Medicure | ₹1,589.60', 'Separate organic and acquired growth',
           'H1 consolidated growth of <b>31%</b> includes acquisitions, versus <b>14% organic</b>. PendraCare was EBITDA-negative.<br/><br/>Adoption is visible. Acquisition returns and captive-consumable economics need proof. The call gives conflicting capex totals, so reconcile the cash statement first. [P1]', PALE)
    b.sources('FIEM and Jash statuses are restored prior follow-on conclusions. Tips Music and Poly Medicure are targeted research extensions. No independent market trial was added.')

    # 7-8. Exact primary source URLs, with local case ID mapping.
    b.page_start('Primary source appendix | 1 of 2', 'Candidate evidence and the price record',
                 'Clickable original URLs. Prefixes below map to the local case source IDs. Exact capture custody and scope remain in each case manifest.')
    core_sources = [
        ('R1 = RateGain S1', 'H1 FY27 financial statements', 'https://investors.rategain.com/media/bfmiac3u/rg_obm_051126.pdf'),
        ('R2 = RateGain S3', 'FY26 annual report, employee claims and revenue accounting', 'https://investors.rategain.com/media/uzbfg0iu/rategain-annual-report-fy-2025-26.pdf'),
        ('R3 = RateGain S4', '5 November 2026 earnings call', 'https://ir.rategain.com/media/v2vb1qmx/rg_transcript-q2-fy26-27.pdf'),
        ('R4 = RateGain S5', '30 November after-close financing approval', 'https://nsearchives.nseindia.com/corporate/RATEGAIN_30112026162411_RG_SE_301126.pdf'),
        ('R5 = RateGain S2', 'H1 FY27 mix and retention scope', 'https://investors.rategain.com/media/i3eh1aiv/rategain_05112026171837_rg_investorpresentation051126.pdf'),
        ('G1 = Garware GA1', 'FY26 annual report, PDF 197, customer-group concentration', 'https://nsearchives.nseindia.com/annual_reports/AR_30922_GRWRHITECH_2025_2026_A_13935251_31082026185037.pdf'),
        ('G2 = Garware GA2', '23 October call, capacity, pricing and boiler issue', 'https://nsearchives.nseindia.com/corporate/GRWRHITECH_26102026170338_Intimation_Transcript_Reg_30.pdf'),
        ('G3 = Garware GA4', 'MPCB 3 August 2026 expansion-consent amendment', 'https://www.ecmpcb.in/cms_authorization/download/NmNkMDBkYzFjZTBlZmU2ZjkzZmY1MDBjMjFiN2JhNDcucGRm'),
        ('M1 = official daily price record', 'NSE EQ completed closes, 30 November 2026', 'https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261130_F_0000.csv.zip'),
    ]
    yy = 439
    for entry in core_sources:
        yy = b.source_entry(*entry, M, yy, CW)
    b.para('Returns in the brief are calculated scenarios from the accompanying dated case files. They are not primary-source forecasts, expected returns or automatically executable purchase rules.', M, 91, CW, 8.3, 11.8, MUTED, max_h=26)

    b.page_start('Primary source appendix | 2 of 2', 'Ownership, capacity and the next research',
                 'Company statements establish what was reported. Project returns, funding schedules, terminal multiples and conditional dispositions remain analyst judgments.')
    other_sources = [
        ('K1 = KFin K2', 'H1 FY27 signed financial statements', 'https://investor.kfintech.com/wp-content/uploads/2026/10/Intimation-4.pdf'),
        ('K2 = KFin K5', 'Ascent acquisition completion and remaining ownership', 'https://investor.kfintech.com/wp-content/uploads/2025/10/Completion-of-Acquisition.pdf'),
        ('K3 = KFin K1', 'FY26 annual report, existing options and ownership', 'https://investor.kfintech.com/wp-content/uploads/2026/07/KFin-Technologies_AR_2025-26-1.pdf'),
        ('K4 = KFin K9', 'SEBI adjudication order, 25 November 2026', 'https://www.sebi.gov.in/sebi_data/attachdocs/nov-2026/1795608938293.pdf'),
        ('K5 = KFin K10', 'Issuer penalty disclosure, 25 November 2026', 'https://nsearchives.nseindia.com/corporate/KFINTECHNSE_25112026230044_Intimation.pdf'),
        ('C1 = fresh S2', 'CCL H1 consolidated cash flow, PDF 10', 'https://nsearchives.nseindia.com/corporate/CCL_15102026203337_CCLBMOUTCOME.pdf'),
        ('C2 = fresh S1', 'CCL 16 October call, ownership and contract capacity choices', 'https://nsearchives.nseindia.com/corporate/CCL_21102026175354_transcriptccl.pdf'),
        ('F1 = FIEM disclosure', '30 November after-close sensor licence termination', 'https://nsearchives.nseindia.com/corporate/FIEMIND_30112026161440_FiemTAATermintaion301126.pdf'),
        ('T1 = fresh S10', 'Tips Music 15 October earnings call', 'https://nsearchives.nseindia.com/corporate/TIPSINDLTD_21102026085331_TIPSMUSIC_Q2ECT.pdf'),
        ('T2 = fresh S11', 'Tips Music H1 expense classification', 'https://nsearchives.nseindia.com/corporate/TIPSINDLTD_15102026134723_TIPSMUSIC_Q2RESULTSp.pdf'),
        ('P1 = fresh S12', 'Poly Medicure 5 November earnings call', 'https://nsearchives.nseindia.com/corporate/POLYMED_11112026152544_INTIMATION_TRANSCRIPT_SIGNED.pdf'),
    ]
    yy = 439
    for entry in other_sources:
        yy = b.source_entry(*entry, M, yy, CW, gap=8)
    b.c.save()
    assert b.page == 8

    render = out / 'brief-pages'
    render.mkdir(exist_ok=True)
    subprocess.run(['pdftoppm', '-r', '130', '-png', str(pdf), str(render / 'page')], check=True)
    subprocess.run(['pdftoppm', '-f', '1', '-singlefile', '-r', '170', '-png', str(pdf),
                    str(out / 'investment-overview-2026-12-01')], check=True)
    from pypdf import PdfReader
    reader = PdfReader(str(pdf))
    assert len(reader.pages) == 8
    text = '\n'.join(p.extract_text() for p in reader.pages)
    for expected in [f'{rwork[0]:.2f}%', f'{rwork[1]:.2f}%', '15.76%', '12.77%', '11.37%', '6.86%', '-0.72%', '7.29%', '6.31%', '12.80%', '₹918.90']:
        assert expected in text, f'Missing required number: {expected}'
    assert '\u2014' not in text and '\u2013' not in text and ';' not in text
    audit = {'pdf': str(pdf), 'pages': 8, 'overview_png': str(out / 'investment-overview-2026-12-01.png'),
             'input_hashes': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in
                              ['rategain/model-results.json', 'garware/results.json', 'kfintech/results.json', 'fresh/ccl-results.json']},
             'minimum_body_y': b.min_body_y,
             'status': 'Rendered. Visual inspection required before delivery.'}
    (out / 'brief-render-check.json').write_text(json.dumps(audit, indent=2) + '\n')
    print(json.dumps(audit, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output-dir', default='/workspace/scratch/7b209a17c4b0/deliverables')
    args = parser.parse_args()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    make(output)
