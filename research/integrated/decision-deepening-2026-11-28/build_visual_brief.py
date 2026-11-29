#!/usr/bin/env python3
"""Build the five-page, source-linked decision brief from the completed cases.

Usage:
    python build_visual_brief.py --commit <immutable-research-commit>

The default reference is the working research branch. This script reads, but never
changes, the four cases, their models or the decision register. All quoted model
returns and entry values are reconciled to the underlying case JSON before build.
The PDF is reproducible for the same inputs, font files and commit reference.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


HERE = Path(__file__).resolve().parent
W, H = A4
M = 36
CW = W - 2 * M
INK = "#132C3A"
TEAL = "#087F8C"
GREEN = "#16735D"
RED = "#B55245"
AMBER = "#AD731F"
BLUE = "#396C9B"
MUTED = "#586C77"
LINE = "#D7E2E6"
PALE = "#F2F6F6"
WHITE = "#FFFFFF"
GOLD = "#D4A64B"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def money(x: float, places: int = 0) -> str:
    return f"₹{x:,.{places}f}"


def pct(x: float | None, places: int = 2) -> str:
    return "Not modeled" if x is None else f"{x * 100:.{places}f}%"


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text())


def setup_fonts() -> None:
    for name, fn in [
        ("DejaVu", "DejaVuSans.ttf"),
        ("DejaVu-Bold", "DejaVuSans-Bold.ttf"),
        ("DejaVu-Oblique", "DejaVuSans-Oblique.ttf"),
    ]:
        pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / fn)))
    pdfmetrics.registerFontFamily(
        "DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu-Oblique"
    )
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.labelcolor": MUTED,
            "axes.edgecolor": LINE,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "text.color": INK,
            "figure.facecolor": WHITE,
            "axes.facecolor": WHITE,
            "savefig.facecolor": WHITE,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
            "axes.grid": False,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
        }
    )


class Brief:
    def __init__(self, output: Path, commit: str):
        self.output = output
        self.commit = commit
        self.repo_url = (
            "https://github.com/roylkng/market-research/tree/"
            + quote(commit, safe="")
            + "/research/integrated/decision-deepening-2026-11-28"
        )
        self.register = load("decision_register.json")
        self.market = load("market_prices.json")
        self.banks = load("banks.json")
        self.cams = load("cams.json")
        self.cms = load("cms.json")
        self.industrial = load("industrial.json")
        self.opportunity = load("opportunity_cost.json")
        # Read the complete narrative companions, and retain exact provenance.
        self.input_hashes = {}
        for name in ["banks", "cams", "cms", "industrial"]:
            for ext in ["json", "md"]:
                data = (HERE / f"{name}.{ext}").read_bytes()
                self.input_hashes[f"{name}.{ext}"] = hashlib.sha256(data).hexdigest()
        for ext in ["json", "md"]:
            data = (HERE / f"opportunity_cost.{ext}").read_bytes()
            self.input_hashes[f"opportunity_cost.{ext}"] = hashlib.sha256(data).hexdigest()
        self.cases = {x["symbol"]: x for x in self.register["full_cases"]}
        self.cb = self.cms["model_calculations"]
        self.cc = self.cams["calculations"]
        self.im = self.industrial["model_results"]
        self.sovereign_quote = self.opportunity["benchmarks"]["ten_year"]["quoted_ytm_percent"] / 100
        self.gsec_five_quote = self.opportunity["benchmarks"]["five_year"]["quoted_ytm_percent"] / 100
        self.sovereign_effective = (1 + self.sovereign_quote / 2) ** 2 - 1
        self.icici_gap_pp = (self.cases["ICICIBANK"]["central_annual_return"]["10"] - self.sovereign_effective) * 100
        self.preference_gap_pp = (0.08 - self.sovereign_effective) * 100
        assert math.isclose(self.sovereign_effective * 100,
                            self.opportunity["benchmarks"]["ten_year"]["annual_effective_percent"], abs_tol=1e-12)
        assert math.isclose(self.icici_gap_pp,
                            self.opportunity["comparisons"]["ICICIBANK"]["gap_to_annual_effective_pp"], abs_tol=1e-12)
        assert self.opportunity["market_reference_date"] == self.market["as_of_session"]
        assert self.input_hashes["banks.json"] == self.opportunity["bank_source_sha256"]
        self.sources = self.make_sources()
        self.check_values()
        self.c = canvas.Canvas(
            str(output), pagesize=A4, pageCompression=1, invariant=1
        )
        self.c.setTitle("Investment decisions | 28-29 November 2026")
        self.c.setAuthor("Investment research")
        self.c.setSubject(
            "Five company cases, funded shareholder returns, cash evidence and conditional entry values. "
            f"Research reference: {commit}"
        )
        self.page = 0

    def make_sources(self) -> dict:
        b = self.banks["sources"]
        m = {s["id"]: s for s in self.cms["sources"]}
        c = {s["source_id"]: s for s in self.cams["sources"]}
        s = {s["id"]: s for s in self.industrial["sources"]}
        g = {s["id"]: s for s in self.opportunity["sources"]}
        return {
            "P": self.market["source_bhavcopy"]["url"],
            "G1": g["rate_ccil_tenor"]["url"],
            "G2": g["rate_rbi_conventions"]["url"],
            "B1": b["icici_results"]["url"],
            "B2": b["icici_call"]["url"],
            "B3": b["hdfc_results"]["url"],
            "B4": b["hdfc_deck"]["url"],
            "B5": b["dfsa"]["url"],
            "B6": b["rbi_dividend"]["url"],
            "M1": m["S2"]["url"],
            "M2": m["S3"]["url"],
            "M3": m["S4"]["url"],
            "M4": m["S11"]["url"],
            "C1": c["C1"]["url"],
            "C2": c["C2"]["url"],
            "C3": c["C3"]["url"],
            "S1": s["S1"]["url"],
            "S2": s["S2"]["url"],
            "S3": s["S3"]["url"],
            "S4": s["S13"]["url"],
            "S5": s["S23"]["url"],
            "S6": s["S19"]["url"],
        }

    def check_values(self) -> None:
        prices = {x["symbol"]: x for x in self.market["prices"]}
        for symbol, case in self.cases.items():
            assert prices[symbol]["series"] == "EQ"
            assert case["close_inr"] == prices[symbol]["close_inr"]
            for horizon, value in case["central_annual_return"].items():
                if symbol in self.banks["results"]:
                    actual = self.banks["results"][symbol]["horizons"][horizon]["mature_value"]["irr"]
                elif symbol == "CMSINFO":
                    actual = self.cb["scenarios"]["base"]["implied_annual_return"] if horizon == "5" else None
                elif symbol == "CAMS":
                    actual = self.cc["scenarios"]["base"][horizon]["implied_annual_return"]
                else:
                    actual = self.im["scenarios"]["base"]["horizons"][horizon]["annualized_return"]
                assert (value is None and actual is None) or math.isclose(value, actual, abs_tol=1e-12)
            for horizon, values in case["central_entry_by_return_preference"].items():
                if symbol in self.banks["results"]:
                    actual_values = self.banks["results"][symbol]["horizons"][horizon]["mature_value"]["entry_prices"]
                elif symbol == "CMSINFO":
                    actual_values = self.cb["scenarios"]["base"]["value_at_return_preferences_inr"]
                elif symbol == "CAMS":
                    actual_values = self.cc["scenarios"]["base"][horizon]["value_at_return_preferences_inr"]
                else:
                    raw = self.im["scenarios"]["base"]["horizons"][horizon]["maximum_entry_price_by_return_preference"]
                    actual_values = {str(round(float(k) * 100)): v for k, v in raw.items()}
                for preference, value in values.items():
                    assert math.isclose(value, actual_values[preference], abs_tol=1e-9)
        assert self.banks["decisions"]["ICICIBANK"]["status"] == "CONDITIONAL_BUY_10Y_8PCT"
        assert self.banks["decisions"]["HDFCBANK"]["status"] == "WATCH_EVIDENCE_GATE"
        assert self.im["model_version"] == "1.1"

    def ref(self, key: str, label: str | None = None) -> str:
        return f'<link href="{escape(self.sources[key], {chr(34): "&quot;"})}" color="{BLUE}">{escape(label or "[" + key + "]")}</link>'

    def model_link(self, name: str, label: str) -> str:
        url = self.repo_url.replace("/tree/", "/blob/") + "/" + name
        return f'<link href="{url}" color="{BLUE}">{escape(label)}</link>'

    def para(self, text: str, x: float, top: float, width: float, size: float = 9.5,
             color: str = INK, leading: float | None = None, bold: bool = False,
             align: int = TA_LEFT, maxheight: float | None = None) -> float:
        style = ParagraphStyle(
            "p", fontName="DejaVu-Bold" if bold else "DejaVu", fontSize=size,
            leading=leading or size * 1.36, textColor=colors.HexColor(color),
            alignment=align, spaceAfter=0, spaceBefore=0, allowWidows=0,
        )
        p = Paragraph(text, style)
        _, height = p.wrap(width, H)
        if maxheight is not None and height > maxheight + 0.1:
            raise ValueError(f"Overflow page {self.page}: {height:.1f}>{maxheight}: {text[:110]}")
        p.drawOn(self.c, x, H - top - height)
        return height

    def text(self, text: str, x: float, top: float, size: float = 10, color: str = INK,
             bold: bool = False, align: str = "left") -> None:
        self.c.setFont("DejaVu-Bold" if bold else "DejaVu", size)
        self.c.setFillColor(colors.HexColor(color))
        y = H - top - size
        if align == "right":
            self.c.drawRightString(x, y, text)
        elif align == "center":
            self.c.drawCentredString(x, y, text)
        else:
            self.c.drawString(x, y, text)

    def rect(self, x: float, top: float, width: float, height: float,
             fill: str = PALE, radius: float = 7, stroke: str | None = None) -> None:
        self.c.setFillColor(colors.HexColor(fill))
        self.c.setStrokeColor(colors.HexColor(stroke or fill))
        self.c.roundRect(x, H - top - height, width, height, radius,
                         stroke=int(stroke is not None), fill=1)

    def line(self, x: float, top: float, width: float, color: str = LINE, weight: float = 0.6) -> None:
        self.c.setStrokeColor(colors.HexColor(color))
        self.c.setLineWidth(weight)
        self.c.line(x, H - top, x + width, H - top)

    def image(self, fig, x: float, top: float, width: float, height: float) -> None:
        stream = io.BytesIO()
        fig.savefig(stream, format="png", dpi=220, transparent=False)
        plt.close(fig)
        stream.seek(0)
        self.c.drawImage(ImageReader(stream), x, H - top - height, width=width, height=height)

    def begin(self, section: str, title: str, subtitle: str) -> None:
        self.page += 1
        self.text("INVESTMENT / DECISION BRIEF", M, 24, 8.2, TEAL, True)
        self.text("28-29 NOVEMBER 2026", W - M, 24, 8.2, MUTED, align="right")
        self.line(M, 44, CW)
        self.text(section.upper(), M, 57, 8.6, MUTED, True)
        self.para(title, M, 76, CW, size=23, leading=27, bold=True, maxheight=60)
        title_height = Paragraph(title, ParagraphStyle("tmp", fontName="DejaVu-Bold", fontSize=23, leading=27)).wrap(CW, H)[1]
        self.para(subtitle, M, 83 + title_height, CW, size=9.2, color=MUTED, maxheight=30)

    def end(self) -> None:
        self.line(M, H - 42, CW)
        self.para(
            self.model_link("decision_register.json", "Full cases, models and source receipts")
            + " | " + escape(self.commit[:12] if len(self.commit) == 40 else self.commit),
            M, H - 33, CW - 40, size=7.1, color=MUTED, maxheight=20,
        )
        self.text(f"{self.page} / 5", W - M, H - 33, 7.4, MUTED, align="right")
        self.c.showPage()

    def label(self, label: str, x: float, top: float, color: str = TEAL) -> None:
        self.text(label.upper(), x, top, 8.5, color, True)

    def page_one(self) -> None:
        self.begin("01 / Decision map", "The price must leave room<br/>for the cash assumptions to be wrong", "Official NSE closes on 27 November 2026. Five completed company cases.")
        self.rect(M, 165, CW, 78, fill=INK)
        self.para("ICICI leads this batch, with a narrow modeled premium.", M + 14, 177, CW - 28, 10.2, WHITE, bold=True, maxheight=16)
        self.para(f"{pct(self.cases['ICICIBANK']['central_annual_return']['10'])} ten-year central case vs {pct(self.sovereign_quote)} indicative government YTM. An 8% pass alone is insufficient. A conditional buy requires accepting a modest, unmodeled risk premium.", M + 14, 198, CW - 28, 9.1, WHITE, maxheight=38)

        y = 263
        widths = [111, 75, 57, 67, CW - 310]
        x = [M]
        for width in widths[:-1]:
            x.append(x[-1] + width)
        self.rect(M, y, CW, 31, INK, 4)
        for label, xx, ww in zip(["Company", "Close", "5 years", "10 years", "Conditional action"], x, widths):
            self.para(label, xx + 7, y + 9, ww - 14, 8.3, WHITE, bold=True)
        rows = [
            ("ICICIBANK", "ICICI Bank", "CONDITIONAL BUY", "10 years / 8%, only if the modest, unmodeled risk premium is acceptable.", GREEN),
            ("HDFCBANK", "HDFC Bank", "WATCH", "Economic case qualifies at 10 years / 8%. Conduct and team transition remain gates.", AMBER),
            ("CMSINFO", "CMS Info Systems", "WAIT", "The 10% case has only ₹2.43cr of extra initial cash-capex capacity.", AMBER),
            ("CAMS", "CAMS", "PASS AT THIS PRICE", "Base cash returns fall below all 8-12% preferences across both horizons.", RED),
            ("SHILCTECH", "Shilchar", "PASS AT THIS PRICE", "Demand is supported. Margins, funding and collection terms determine value.", RED),
        ]
        y += 31
        for index, (symbol, name, action, detail, color) in enumerate(rows):
            case = self.cases[symbol]
            if index % 2 == 0:
                self.rect(M, y, CW, 65, PALE, 0)
            self.para(name, x[0] + 7, y + 14, widths[0] - 14, 9.3, bold=True)
            self.text(symbol, x[0] + 7, y + 40, 6.8, MUTED)
            self.para(money(case["close_inr"], 2), x[1] + 4, y + 17, widths[1] - 9, 9.1, align=TA_RIGHT)
            self.para(pct(case["central_annual_return"]["5"]), x[2] + 3, y + 17, widths[2] - 6, 10, bold=True, align=TA_RIGHT)
            val = case["central_annual_return"]["10"]
            self.para(pct(val) if val is not None else "Not<br/>modeled", x[3] + 4, y + 17, widths[3] - 9, 10 if val is not None else 8.1, MUTED if val is None else INK, bold=val is not None, align=TA_RIGHT)
            self.text(action, x[4] + 9, y + 9, 7.5, color, True)
            self.para(detail, x[4] + 9, y + 24, widths[4] - 18, 8.1, maxheight=36)
            self.line(M, y + 65, CW)
            y += 65
        self.para("Returns are modeled annualized shareholder returns, including dividends and an exit value. They are gross nominal INR scenarios, not expected returns or assured yields. No probabilities or universal hurdle are assigned.", M, 631, CW, 8.4, MUTED, maxheight=36)

        cardw = (CW - 20) / 3
        for i, (head, body) in enumerate([
            ("FUND THE GROWTH", "Capex, working capital, leases and bank capital reduce what owners can take out."),
            ("WEIGH THE ALTERNATIVE", f"An 8% preference is only {self.preference_gap_pp:.2f} points above the annual-effective government benchmark. Equity risk needs compensation."),
            ("KEEP THE GATES", "A lower price cannot repair material misconduct or a broken operating case."),
        ]):
            xx = M + i * (cardw + 10)
            self.rect(xx, 674, cardw, 92)
            self.label(head, xx + 11, 686)
            self.para(body, xx + 11, 706, cardw - 22, 8.5, maxheight=47)
        self.para(self.ref("P", "Prices: NSE, 27 Nov 2026") + " | " + self.ref("G1", "Yield: CCIL indicative table, 27 Nov 2026") + ". Convention adjustment and comparison limits appear on page 5.", M, 777, CW, 7.1, MUTED, maxheight=15)
        self.end()

    def page_two(self) -> None:
        self.begin("02 / Banks", "Growth has to be funded", "Recurring economics, regulatory capital and exit valuation must agree.")
        b = self.banks["banks"]
        half = (CW - 16) / 2
        for i, (sym, name, facts) in enumerate([
            ("ICICIBANK", "ICICI Bank", "17.0% deposit growth vs 24.1% loan growth, excluding the special FCNR flows."),
            ("HDFCBANK", "HDFC Bank", "18.8% reported deposit growth vs 16.3% loan growth. A full FCNR deposit bridge is unresolved."),
        ]):
            xx = M + i * (half + 16)
            self.rect(xx, 145, half, 96)
            self.label(name, xx + 12, 156)
            self.para(facts + " " + (self.ref("B2") if i == 0 else self.ref("B3") + " " + self.ref("B4")), xx + 12, 177, half - 24, 9.1, maxheight=54)
        self.label("Funded central assumptions", M, 258)
        self.text("ICICI", M + 324, 258, 8.5, TEAL, True, "right")
        self.text("HDFC", W - M - 12, 258, 8.5, TEAL, True, "right")
        table = [
            ("Loan / deposit ratio, September observed", *(pct(self.banks["results"][s]["anchors"]["loan_deposit_ratio"], 1) for s in ["ICICIBANK", "HDFCBANK"])),
            ("Opening-book return on equity", "16.0%", "14.0%"),
            ("Annual RWA and deposit growth", "12.0%", "10.0%"),
            ("Dividend payout / annual claim dilution", "20% / 0.5%", "25% / 0.5%"),
            ("Year 10 modeled CET1", *(pct(self.banks["results"][s]["horizons"]["10"]["base_path"][-1]["cet1_ratio"], 2) for s in ["ICICIBANK", "HDFCBANK"])),
        ]
        for n, (label, a, h) in enumerate(table):
            yy = 281 + 24 * n
            self.line(M, yy + 21, CW)
            self.text(label, M, yy, 8.7)
            self.text(a, M + 324, yy, 9.1, bold=True, align="right")
            self.text(h, W - M - 12, yy, 9.1, bold=True, align="right")
        self.para("RWA means risk-weighted assets. The lower growth paths fund themselves. At 16% ICICI RWA growth, the model first falls below its operating buffers in year 5. At 14% HDFC growth, the first gap is year 6. These are financing diagnostics, not announced equity issues.", M, 408, CW, 8.5, MUTED, maxheight=37)
        self.label("Same operating case, different exit valuation", M, 465)

        fig, ax = plt.subplots(figsize=(7.2, 2.25))
        fig.subplots_adjust(left=0.055, right=0.985, bottom=0.22, top=0.84)
        categories = [(s, h) for s in ["ICICIBANK", "HDFCBANK"] for h in ["5", "10"]]
        for j, (key, label, col) in enumerate([
            ("mature_value", "Mature franchise", TEAL),
            ("prior_exit_comparison", "Prior fixed exit P/B", GOLD),
            ("no_multiple_change", "Entry P/B retained", "#A5B6BE"),
        ]):
            vals = [self.banks["results"][s]["horizons"][h][key]["irr"] * 100 for s, h in categories]
            xpos = np.arange(4) + (j - 1) * 0.235
            ax.bar(xpos, vals, width=0.21, color=col)
            for xx, v in zip(xpos, vals):
                ax.text(xx, v + .22, f"{v:.1f}", ha="center", va="bottom", fontsize=8, color=INK)
        ax.set_xticks(range(4), ["ICICI 5y", "ICICI 10y", "HDFC 5y", "HDFC 10y"])
        ax.set_yticks([0, 5, 10, 15], ["0%", "5%", "10%", "15%"])
        ax.set_ylim(0, 15.3)
        ax.yaxis.grid(True, color=LINE, linewidth=0.5)
        ax.set_axisbelow(True)
        ax.legend(["Mature franchise", "Prior fixed exit P/B", "Entry P/B retained"], ncol=3, frameon=False, loc="upper center", bbox_to_anchor=(.5, 1.28), fontsize=8.2)
        self.image(fig, M, 484, CW, 166)
        self.para("Mature exit: 6% book growth, 0.5% dilution and 10% terminal market return, with payout caps. Equivalent exit P/B is about 2.20x ICICI and 1.76x HDFC. Prior fixed exits are 2.8x / 2.1x. Raising the terminal market return to 12% cuts ten-year IRRs to <b>5.60% / 5.39%</b>.", M, 653, CW, 8.3, MUTED, maxheight=48)

        self.rect(M, 708, CW, 57, fill="#F8F1E5")
        self.para(f"<b>Risk and evidence gates.</b> ICICI’s central case has only a <b>{self.icici_gap_pp:.2f}-point</b> gap to the annual-effective sovereign benchmark, not an expected risk premium. HDFC also needs DFSA remediation evidence and a consistent new-team record. " + self.ref("G1") + " " + self.ref("G2") + " " + self.ref("B5"), M + 12, 720, CW - 24, 8.4, maxheight=39)
        self.para("Financials: " + self.ref("B1", "B1 ICICI Q2, pp3-5") + ", " + self.ref("B3", "B3 HDFC SEC results") + ". Funding: " + self.ref("B2", "B2 ICICI call") + ", " + self.ref("B4", "B4 HDFC deck, slides6,10,18-20") + ". Payout rule: " + self.ref("B6", "B6 RBI Directions") + ".", M, 776, CW, 6.9, MUTED, maxheight=18)
        self.end()

    def page_three(self) -> None:
        self.begin("03 / CMS and CAMS", "The cash bill changes the conclusion", "Funding the operating assets and software is part of the investment case.")
        self.label("CMS | small changes erase the apparent margin", M, 146)
        self.para("H1 cash capex was <b>₹149.44cr</b>. Management’s ₹50cr net-capex description and ₹100-125cr annual indication do not reconcile directly to that cash outflow. " + self.ref("M1") + " " + self.ref("M3"), M, 165, CW, 9.2, maxheight=40)

        xs = [175, 200, 225, 250]
        ys = [
            self.cb["sensitivities"]["capex_175_grows_6pct"]["implied_annual_return"],
            self.cb["scenarios"]["base"]["implied_annual_return"],
            self.cb["sensitivities"]["capex_225_grows_6pct"]["implied_annual_return"],
            self.cb["sensitivities"]["capex_250_grows_6pct"]["implied_annual_return"],
        ]
        fig, ax = plt.subplots(figsize=(4.45, 2.3))
        fig.subplots_adjust(left=.11, right=.96, bottom=.23, top=.88)
        ax.plot(xs, np.array(ys) * 100, color=TEAL, linewidth=2.4, marker="o", markersize=5)
        ax.axhline(10, color=AMBER, linewidth=1, linestyle=(0, (3, 3)))
        ax.text(249, 10.3, "10% preference", ha="right", fontsize=7.8, color=AMBER)
        for xx, v in zip(xs, ys):
            ax.annotate(f"{v * 100:.2f}%", (xx, v * 100), xytext=(0, 9 if xx != 200 else -16), textcoords="offset points", ha="center", fontsize=8.5, fontweight="bold")
        ax.set_xticks(xs, [f"₹{x}" for x in xs])
        ax.set_xlabel("Initial cash capex, crore", fontsize=8)
        ax.set_yticks([4, 6, 8, 10, 12, 14], [f"{x}%" for x in [4, 6, 8, 10, 12, 14]])
        ax.set_ylim(4, 14)
        ax.set_xlim(168, 257)
        ax.set_title("Five-year annualized return", loc="left", fontsize=8.1, color=MUTED, pad=10)
        ax.yaxis.grid(True, color=LINE, linewidth=.5)
        ax.set_axisbelow(True)
        self.image(fig, M - 4, 214, 326, 180)
        bx = M + 338
        self.rect(bx, 214, CW - 338, 180, fill="#F8F1E5")
        caproom = self.cb["reverse_at_current_price"]["10"]["maximum_initial_capex_growing_6pct_cr"] - 200
        self.text(money(caproom, 2) + "cr", bx + 13, 228, 23, AMBER, True)
        self.para("Extra initial capex room before the base falls below a 10% five-year return.", bx + 13, 262, CW - 364, 8.9, maxheight=53)
        self.line(bx + 13, 320, CW - 364)
        self.para("The ₹200cr starting capex grows 6% annually. Full leases and finance cash start at ₹110cr. All other base inputs are held fixed in this chart.", bx + 13, 331, CW - 364, 8, maxheight=52)
        self.para("The owned-asset replacement-life diagnostic is ₹166-234cr a year. It is <b>not an audited maintenance floor</b>. Contract duration also conflicts between the original HDFC award and annual report. Cash-spending and renewal evidence remain decisive. " + self.ref("M2") + " " + self.ref("M4"), M, 405, CW, 8.4, maxheight=40)
        fss = self.cb["sensitivities"]["unpaid_fss_55_outside_forward_capex_budget"]["implied_annual_return"]
        self.para(f"FSS settlement sensitivity: an extra ₹55cr reserve <i>only if still unpaid and outside the forward capex budget</i> reduces base return to {pct(fss)}. The unpaid amount after H1 is not separately verified. No second deduction is made in the base.", M, 449, CW, 7.8, MUTED, maxheight=33)

        self.line(M, 493, CW)
        self.label("CAMS | TTM cash bridge to September 2026", M, 509)
        t = self.cc["ttm_ending_sep2026"]
        lease = t["lease_principal_cr"] + t["lease_interest_cr"] + t["borrowing_interest_cr"]
        vals = [t["cfo_cr"], -t["all_ppe_software_capex_cr"], -lease, t["selected_cash_cr"], t["cash_dividends_cr"]]
        bottoms = [0, t["cfo_cr"] - t["all_ppe_software_capex_cr"], t["selected_cash_cr"], 0, 0]
        fig, ax = plt.subplots(figsize=(7.2, 2.1))
        fig.subplots_adjust(left=.065, right=.99, bottom=.23, top=.82)
        cols = [BLUE, RED, RED, TEAL, GOLD]
        for i, (v, bottom, col) in enumerate(zip(vals, bottoms, cols)):
            ax.bar(i, abs(v), bottom=bottom, width=.57, color=col)
            top = bottom + abs(v)
            ax.text(i, top + 14, f"{v:,.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_xticks(range(5), ["Operating cash", "PPE + software", "Leases + interest", "Selected cash", "Cash dividends"])
        ax.tick_params(axis="x", labelsize=8)
        ax.set_yticks([0, 200, 400, 600], ["0", "200", "400", "600"])
        ax.set_ylim(0, 620)
        ax.text(-.6, 670, "₹ crore", fontsize=8, color=MUTED)
        ax.yaxis.grid(True, color=LINE, linewidth=.5)
        ax.set_axisbelow(True)
        self.image(fig, M - 3, 528, CW + 3, 155)
        self.para("<b>₹311.62cr is before acquisitions, JV funding and minority claims.</b> The base separately pays those costs, working capital and capex at 10% of revenue for three years, then 8%, with a ₹161.34cr annual capex minimum. Treasury cash is counted once. " + self.ref("C1") + " " + self.ref("C2"), M, 685, CW, 8.5, maxheight=38)
        self.rect(M, 733, CW, 36, fill=PALE)
        multiple = self.cc["reverse"]["10"]["10"]["required_terminal_cash_multiple"]
        self.para(f"<b>At ₹740:</b> the base needs {multiple:.1f}x year-10 owner cash to deliver 10%, versus the modeled 25x exit. The platform’s remaining cost and client fee renewals are the next decisive evidence. " + self.ref("C3"), M + 11, 743, CW - 22, 8.3, maxheight=24)
        self.para("CMS: M1 H1 cash flow pp8-9, M2 annual report pp118-119,126,130, M3 call pp12-14. CAMS: C1 FY26 annual cash flow, C2 H1 pp7-10. All model sensitivities are analyst assumptions.", M, 777, CW, 6.7, MUTED, maxheight=20)
        self.end()

    def page_four(self) -> None:
        self.begin("04 / Shilchar", "Demand is strong.<br/>Scarcity profits need a separate case.", "Growth in orders is useful only if margins, qualification and cash funding hold.")
        half = (CW - 16) / 2
        self.rect(M, 164, half, 113, fill="#EBF4F0")
        self.label("Demand evidence", M + 12, 176, GREEN)
        self.para("<b>₹550cr+</b> order book, per management. Power Grid reported <b>₹33,305cr</b> FY26 cash capex, evidence of sector investment rather than a Shilchar customer order. " + self.ref("S3") + " " + self.ref("S6"), M + 12, 198, half - 24, 9, maxheight=67)
        self.rect(M + half + 16, 164, half, 113, fill="#F8F1E5")
        self.label("Supply response", M + half + 28, 176, AMBER)
        self.para("Voltamp’s new <b>6,000 MVA</b> plant started in October. Waaree RTL reported <b>₹13.52cr</b> of purchases from its transformer affiliate. Capacity and captive sourcing can erode scarcity returns. " + self.ref("S4") + " " + self.ref("S5"), M + half + 28, 198, half - 24, 9, maxheight=67)

        self.label("Profit is not the same as cash available to reinvest", M, 294)
        f = self.industrial["verified_financials"]
        keys = ["fy25", "fy26", "h1fy27"]
        pat = [f[k]["reported_pat"] for k in keys]
        cfo = [f[k]["cfo"] for k in keys]
        fig, ax = plt.subplots(figsize=(4.6, 2.1))
        fig.subplots_adjust(left=.1, right=.98, bottom=.2, top=.79)
        xx = np.arange(3)
        ax.bar(xx - .18, pat, .32, color=BLUE, label="Reported PAT")
        ax.bar(xx + .18, cfo, .32, color=TEAL, label="Operating cash")
        for i, (a, b) in enumerate(zip(pat, cfo)):
            ax.text(i - .18, a + 6, f"{a:.1f}", ha="center", fontsize=8)
            ax.text(i + .18, b + 6, f"{b:.1f}", ha="center", fontsize=8)
        ax.set_xticks(xx, ["FY25", "FY26", "H1 FY27"])
        ax.set_ylim(0, 230)
        ax.set_yticks([0, 100, 200])
        ax.yaxis.grid(True, color=LINE, linewidth=.5)
        ax.set_axisbelow(True)
        ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(.5, 1.37), frameon=False, fontsize=8.3)
        ax.text(-.57, 255, "₹ crore", fontsize=8, color=MUTED)
        self.image(fig, M - 3, 311, 335, 157)
        self.rect(M + 346, 320, CW - 346, 144, fill=PALE)
        self.text("29.2% to 20.8%", M + 358, 335, 12.7, RED, True)
        self.para("FY26 to Q2 FY27 operating EBITDA margin, excluding other income.", M + 358, 358, CW - 370, 8.2, maxheight=45)
        self.para("H1 CFO / PAT was <b>23.1%</b>. Receivables and other assets absorbed cash during expansion. " + self.ref("S1") + " " + self.ref("S2"), M + 358, 405, CW - 370, 8.1, maxheight=49)
        self.para("The chart uses non-overlapping periods, including one half-year. Combined CFO / PAT is 68.0%. Holding LC-backed export receivables for yield can reduce default risk while still consuming cash. " + self.ref("S2") + " " + self.ref("S3"), M, 477, CW, 8.1, MUTED, maxheight=32)

        self.label("Funded alternatives at the ₹3,126.40 close", M, 527)
        widths = [95, 115, 111, 98, CW - 419]
        xpos = [M]
        for width in widths[:-1]:
            xpos.append(xpos[-1] + width)
        for label, x, width in zip(["Scenario", "Sales (₹cr)<br/>Y5 / Y10", "EBITDA margin<br/>Y5 / Y10", "5y return", "10y return"], xpos, widths):
            self.para(label, x + 5, 551, width - 10, 7.8, MUTED, bold=True)
        for j, (key, col) in enumerate([("adverse", RED), ("base", TEAL), ("favorable", GREEN)]):
            yy = 574 + j * 30
            self.rect(M, yy - 4, CW, 30, PALE if key == "base" else WHITE, 0)
            assumptions = self.im["scenario_assumptions"][key]
            h = self.im["scenarios"][key]["horizons"]
            vals = [key.title(), f'{assumptions["revenue_cr"][4]:,.0f} / {assumptions["revenue_cr"][9]:,.0f}',
                    f'{assumptions["ebitda_margin"][4] * 100:.0f}% / {assumptions["ebitda_margin"][9] * 100:.0f}%',
                    pct(h["5"]["annualized_return"]), pct(h["10"]["annualized_return"])]
            for k, (v, x, width) in enumerate(zip(vals, xpos, widths)):
                self.para(v, x + 5, yy + 3, width - 10, 9, col if k == 0 or k > 2 else INK, bold=key == "base")
            self.line(M, yy + 26, CW)
        self.para("Base funds ₹90cr assumed remaining phase-3 spending, maintenance at 1.5% of sales and trade working capital at 30% of sales. The 18x exit applies to after-tax operating earnings. Only cash above the operating reserve is added. No borrowing is needed in the three primary paths.", M, 671, CW, 8.4, MUTED, maxheight=39)
        self.rect(M, 723, CW, 47, fill="#F8F1E5")
        self.para("<b>Reopening tests:</b> rolling CFO / PAT ≥75%, operating margin ≥22%, actual 220 kV approvals, firm orders and a reconciled spending schedule. These are analyst tests. Persistent trade working capital above 40% or margins below 18% would weaken the case.", M + 11, 733, CW - 22, 8.1, maxheight=34)
        self.para("S1 annual pp104-105, S2 H1 pp3-5, S3 call pp3,6,8, S4 Voltamp release p3, S5 Waaree RTL annual p155, S6 Power Grid annual p81. Scenarios are alternatives with no assigned probabilities.", M, 777, CW, 6.8, MUTED, maxheight=20)
        self.end()

    def page_five(self) -> None:
        self.begin("05 / Price and evidence gates", "What would change the decisions?", "Central modeled entry values in rupees. Each column is a separate return preference.")
        yy = 145
        widths = [114, 50, 87, 90, 91, CW - 432]
        xpos = [M]
        for width in widths[:-1]:
            xpos.append(xpos[-1] + width)
        self.rect(M, yy, CW, 29, INK, 4)
        for label, x, width in zip(["Company", "Years", "27 Nov close", "8%", "10%", "12%"], xpos, widths):
            self.para(label, x + 5, yy + 8, width - 10, 7.8, WHITE, bold=True, align=TA_LEFT if x == M else TA_RIGHT)
        yy += 29
        for index, (symbol, name) in enumerate([
            ("ICICIBANK", "ICICI Bank"), ("HDFCBANK", "HDFC Bank"),
            ("CMSINFO", "CMS Info Systems"), ("CAMS", "CAMS"), ("SHILCTECH", "Shilchar"),
        ]):
            case = self.cases[symbol]
            for n, (horizon, values) in enumerate(case["central_entry_by_return_preference"].items()):
                if index % 2 == 0:
                    self.rect(M, yy, CW, 20, PALE, 0)
                vals = [name if n == 0 else "", horizon, money(case["close_inr"], 2) if n == 0 else "",
                        *(money(values[x]) for x in ["8", "10", "12"])]
                for col, (v, x, width) in enumerate(zip(vals, xpos, widths)):
                    color = INK
                    if col > 2:
                        color = GREEN if values[["8", "10", "12"][col - 3]] >= case["close_inr"] else MUTED
                    self.para(v, x + 5, yy + 4.5, width - 10, 8.4, color, bold=(col == 0 or (col > 2 and color == GREEN)), align=TA_LEFT if col == 0 else TA_RIGHT)
                yy += 20
            self.line(M, yy, CW)
        self.para("If either holding horizon must work, use the lower value across horizons. These are conditional present values, not target prices or automatic entry orders. CMS has no separate ten-year funded model.", M, 366, CW, 8.1, MUTED, maxheight=32)
        self.rect(M, 407, CW, 81, fill="#F8F1E5")
        self.label("The government-bond alternative", M + 11, 417, AMBER)
        self.para(f"CCIL indicative YTMs, 27 Nov 2026: <b>6.94% GS 2036: {pct(self.sovereign_quote, 4)}</b> (9-10 years), <b>6.53% GS 2031: {pct(self.gsec_five_quote, 4)}</b> (4-5 years). " + self.ref("G1"), M + 11, 432, CW - 22, 7.9, leading=10.5, maxheight=22)
        self.para(f"Semiannual conversion: (1 + {pct(self.sovereign_quote, 4)} / 2)² - 1 = {pct(self.sovereign_effective, 4)} annual effective, a calculation rather than a quote. Compounding at that pretax rate requires holding to maturity and reinvesting coupons. Early sale adds price risk. Tenors are approximate. These are indicative yields, not executable quotes. " + self.ref("G2"), M + 11, 457, CW - 22, 7.3, leading=9.2, maxheight=28)

        self.label("Primary evidence | click the source names", M, 501)
        source_rows = [
            ("MARKET", self.ref("P", "P: NSE closes, 27 Nov 2026") + " · " + self.ref("G1", "G1: CCIL indicative yields, 27 Nov 2026") + "<br/>" + self.ref("G2", "G2: RBI government-security guide, coupon and YTM convention")),
            ("BANKS", self.ref("B1", "B1: ICICI results, 17 Oct") + " · " + self.ref("B2", "B2: ICICI call, 17 Oct") + " · " + self.ref("B3", "B3: HDFC SEC results, 17 Oct") + "<br/>" + self.ref("B4", "B4: HDFC Q2 deck") + " · " + self.ref("B5", "B5: DFSA restriction register") + " · " + self.ref("B6", "B6: RBI payout rule, 10 Mar")),
            ("CMS", self.ref("M1", "M1: H1 results, 13 Nov") + " · " + self.ref("M2", "M2: FY26 annual report, 27 Aug") + "<br/>" + self.ref("M3", "M3: call transcript, 18 Nov") + " · " + self.ref("M4", "M4: HDFC contract notice, 10 May")),
            ("CAMS", self.ref("C1", "C1: FY26 annual report, 15 Jun") + " · " + self.ref("C2", "C2: H1 results, 29 Oct") + "<br/>" + self.ref("C3", "C3: call transcript, 3 Nov") + ". Actual cash, technology commitments and fee-yield assumptions."),
            ("SHILCHAR", self.ref("S1", "S1: FY26 annual report") + " · " + self.ref("S2", "S2: H1 results, 28 Oct") + " · " + self.ref("S3", "S3: call, filed 3 Nov") + "<br/>" + self.ref("S4", "S4: Voltamp plant") + " · " + self.ref("S5", "S5: Waaree RTL purchases") + " · " + self.ref("S6", "S6: Power Grid capex")),
        ]
        yy = 523
        for label, content in source_rows:
            self.text(label, M, yy + 1, 7.4, TEAL, True)
            h = self.para(content, M + 72, yy, CW - 72, 7.6, MUTED, leading=11.2, maxheight=30)
            yy += max(25, h + 8)

        self.line(M, 681, CW)
        self.label("What this brief does and does not establish", M, 692)
        self.para("Models fund stated reinvestment and count retained cash once. Facts, issuer claims and analyst assumptions are separated in the complete cases. Terminal values remain major drivers. No calibrated probabilities, portfolio weights or live trades are implied. Returns exclude personal taxes, costs, inflation and currency changes.", M, 712, CW, 8.1, maxheight=33)
        self.para("Evidence limits remain explicit: HDFC’s RWA definition and conduct scope, CMS replacement spending and FSS payment reconciliation, CAMS platform cost and renewal terms, and Shilchar qualification and collections. CAMS removes treasury income while retaining historical cash taxes, a conservative unresolved tax allocation. Source access and visual checks are recorded individually, without claiming every source was visually reviewed.", M, 751, CW, 7.35, MUTED, maxheight=40)
        self.end()

    def build(self) -> None:
        self.page_one()
        self.page_two()
        self.page_three()
        self.page_four()
        self.page_five()
        self.c.save()


def render_and_check(output: Path, preview_dir: Path) -> dict:
    import fitz

    doc = fitz.open(output)
    assert len(doc) == 5, f"Expected 5 pages, found {len(doc)}"
    all_text = "\n".join(page.get_text() for page in doc)
    for required in ["1,593.40", "857.25", "210.07", "740.00", "3,126.40", "9.26%", "10.21%", "6.67%", "6.70%", "7.2805%", "7.4130%", "1.84", "CONDITIONAL BUY", "Not"]:
        assert required in all_text, f"Missing PDF text: {required}"
    assert "7.265" not in all_text, "Rejected dynamic yield must not enter the brief"
    assert "\u2014" not in all_text, "No em dashes in product copy"
    # PDF links are checked structurally. Page images still require visual review.
    links = sum(len(page.get_links()) for page in doc)
    assert links >= 40
    preview_dir.mkdir(parents=True, exist_ok=True)
    prefix = preview_dir / "investment-deep-research-2026-11-29"
    poppler = shutil.which("pdftoppm")
    if poppler:
        subprocess.run([poppler, "-r", "120", "-png", str(output), str(prefix)], check=True, capture_output=True)
    else:
        for n, page in enumerate(doc, 1):
            page.get_pixmap(matrix=fitz.Matrix(120 / 72, 120 / 72)).save(f"{prefix}-{n}.png")
    return {"pages": len(doc), "links": links, "bytes": output.stat().st_size,
            "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
            "preview_directory": str(preview_dir)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", default="research/discovery-reset-20261117")
    parser.add_argument("--output", type=Path, default=HERE.parents[3] / "deliverables" / "investment-deep-research-2026-11-29.pdf")
    parser.add_argument("--preview-dir", type=Path)
    args = parser.parse_args()
    args.output = args.output.resolve()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    setup_fonts()
    brief = Brief(args.output, args.commit)
    brief.build()
    preview_dir = args.preview_dir or args.output.parent / "investment-deep-research-previews"
    result = render_and_check(args.output, preview_dir)
    result.update({"output": str(args.output), "research_reference": args.commit,
                   "input_sha256": brief.input_hashes,
                   "visual_review": "Rendered. Inspect all five PNGs before delivery."})
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
