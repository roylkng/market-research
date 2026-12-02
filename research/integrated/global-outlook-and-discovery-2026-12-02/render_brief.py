#!/usr/bin/env python3
"""Render the global outlook and company decisions from the reviewed packet."""
import argparse
import importlib.util
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "brief_layout", ROOT.parent / "capability-economics-2026-12-02/render_brief.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
W, H, M, CW = base.W, base.H, base.M, base.CW
NAVY, INK, MUTED, TEAL, BLUE, AMBER, RED = base.NAVY, base.INK, base.MUTED, base.TEAL, base.BLUE, base.AMBER, base.RED
PALE, PALETEAL, PALEAMBER, LINE, WHITE = base.PALE, base.PALETEAL, base.PALEAMBER, base.LINE, base.WHITE
REPO = "https://github.com/roylkng/market-research/tree/main/research/integrated/global-outlook-and-discovery-2026-12-02"


def read(name):
    return json.loads((ROOT / name).read_text())


def pct(x):
    return f"{100*x:.2f}%"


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
        self.text("02 DEC 2026 IST", W-M-100, H-48, 8.3, MUTED)
        self.para(title, M, H-69, CW, 24, 29, NAVY, True, 60)
        self.para(subtitle, M, H-111, CW, 9.2, 13, MUTED, max_h=29)
        self.c.setStrokeColor(LINE)
        self.c.line(M, 38, W-M, 38)
        self.text("Research judgments and unweighted conditions. Before personal tax.", M, 23, 7.2, MUTED)
        self.text("No trades or allocation changes", M+420, 23, 7.2, MUTED)
        self.text(f"{self.page:02d} / 10", W-M-38, 23, 7.2, MUTED)

    def metric(self, label, value, note, x, y, width):
        self.card(x, y, width, 92, label, value, note)

    def cash_bars(self, rows, x, top, width, unit, maximum):
        label_w = 118
        bar_w = width-label_w-72
        self.text(unit, x, top, 8, MUTED)
        for i, (label, value, color) in enumerate(rows):
            y = top-28-i*33
            self.text(label, x, y+2, 9, INK)
            self.c.setFillColor(color)
            self.c.rect(x+label_w, y, bar_w*abs(value)/maximum, 13, fill=1, stroke=0)
            self.text(f"{value:,.2f}", x+label_w+bar_w*abs(value)/maximum+7, y+2, 9, color, True)


def make(out):
    o = read("outlook/inputs.json")
    g = read("global-discovery/results.json")
    gi = read("global-discovery/inputs.json")
    p = read("pricol/results.json")
    r = read("rishabh/results.json")
    pdf = out / "global-investment-outlook-2026-12-02.pdf"
    b = Brief(pdf)
    b.c.setTitle("Global investment outlook | Capabilities, financing and owner returns | 2 December 2026")
    b.c.setSubject("A global outlook, eight overseas discoveries and deeper Pricol and Rishabh underwritings")
    col = (CW-28)/3

    b.page_start("The outlook", "Productive growth, costly capital", "A 5 to 10 year view of the world, translated into business questions and specific research priorities.")
    b.para("<b>My central view:</b> useful AI, electrification and industrial efficiency will expand productive capacity. Profits will depend on customer payback, competition and the capital needed to deliver that capacity. I favour capabilities that can grow cash per diluted share through several demand cycles.", M, 440, CW, 13, 18, max_h=78)
    for i, (label, value, note) in enumerate([
        ("Physical systems", "Electricity + efficiency", "Power quality, controls, service and measurement have demand beyond AI."),
        ("Digital systems", "Useful AI + distribution", "Separate customer value from the return on the infrastructure that supplies it."),
        ("Ownership", "Funded growth per share", "Include renewal, working capital, debt, dilution and the entry price."),
    ]):
        b.metric(label, value, note, M+i*(col+14), 259, col)
    b.table(["Horizon", "Working view", "What can overturn it"], [
        ["12 to 24 months", "Uneven expansion with energy and financing pressure.", "A sustained energy shock or a capex retrenchment can overwhelm otherwise sound demand."],
        ["5 to 10 years", "Constructive on useful capability, selective on ownership price.", "Rapid broad productivity gains can justify stronger profit growth and sustained valuations."],
    ], [105, 302, CW-407], top=237, row_h=54, size=9.5)
    b.para("<b>Concrete progress:</b> Pricol advances to active underwriting. Wärtsilä is a constructive new global lead. TSMC demonstrates present AI-related cash capture. Rishabh's product promise remains under separate financial and control review.", M, 94, CW, 9.2, 12.5, max_h=30)
    b.source_links([("Full outlook and evidence", REPO+"/outlook"), ("Company cases", REPO)])

    b.page_start("Price and opportunity cost", "India is one opportunity set among several", "MSCI profiles display 30 November 2026 data. Sector mix, earnings estimates and shareholder rights differ.")
    chart_x = M+100
    chart_w = 290
    for i, row in enumerate(o["indices"]):
        y = 416-i*38
        b.text(row["name"], M, y+2, 10, INK)
        b.c.setFillColor(TEAL if row["name"]=="India" else BLUE)
        b.c.rect(chart_x, y, row["forward_pe"]/24*chart_w, 17, fill=1, stroke=0)
        b.text(f"{row['forward_pe']:.2f}x", chart_x+row["forward_pe"]/24*chart_w+7, y+3, 10, INK, True)
    b.text("Forward price / earnings", chart_x, 145, 9, MUTED)
    b.text("MSCI World covers developed markets.", M, 126, 8.3, MUTED)
    x=M+470
    b.para("<b>Do not rank returns by P/E.</b><br/>India trades above Europe and Japan on this measure. China and Brazil trade lower. Different business mixes, cyclicality, capital needs and legal claims make cheapness a question to investigate.", x, 438, CW-470, 10.2, 14.7, max_h=122)
    b.para("<b>Global expansion remains plausible.</b><br/>IMF October forecasts: 3.1% growth in 2026 and 3.4% in 2027. OECD September forecasts: 2.9% and 3.0%. These vintages are not averaged. The December OECD release is still ahead.", x, 294, CW-470, 9.5, 13.4, max_h=101)
    b.para("<b>Cash has an opportunity cost.</b><br/>The captured FRED page reports a 4.93% ten-year US Treasury yield for 30 November. It is a dated nominal yield, not a guaranteed sale return or an after-tax INR return.", x, 180, CW-470, 9.5, 13.4, max_h=79)
    b.para("Hypothetical 10% diluted EPS growth for ten years: 5.63% price CAGR if P/E moves from 30x to 20x, 10.00% at 30x, 13.21% at 40x. Dividends excluded. Valuation persistence and compression are both assumptions.", M, 103, 430, 8.7, 12, max_h=39)
    b.source_links([("MSCI profiles and dates", REPO+"/outlook/source-manifest.json"), ("IMF", o["macro"]["imf_october_forecast"] and "https://www.imf.org/-/media/files/publications/weo/2026/october/english/text.pdf"), ("FRED yield", "https://fred.stlouisfed.org/series/DGS10")])

    b.page_start("Regional map", "Search by capability and economic exposure", "Research directions are not country allocations. A listing address does not identify every customer, currency or financing exposure.")
    b.table(["Region", "Where I would search", "The material obstacle"], [
        ["United States", "Distribution, useful AI, software and healthcare", "Monetization, capex, dilution and entry expectations"],
        ["Europe", "Electrical systems, automation and industrial service", "Energy, project delivery and acquisition financing"],
        ["Japan", "Precision, automation and intellectual property", "Product cycles, capital deployment and currency"],
        ["Taiwan / Korea", "Advanced manufacturing and semiconductor capability", "Capacity cycles, concentrated customers and geopolitics"],
        ["China", "Digital distribution and industrial capability", "Competition, shareholder rights and new capital intensity"],
        ["India", "Instruments, manufacturing content and distribution", "Funding, valuation, execution and control quality"],
        ["Southeast Asia", "Power reliability, supply chains, logistics and finance", "Unit economics, credit, currency and capital access"],
        ["Latin America", "Commerce, payments and industrial exporters", "Credit costs, currency and capital allocation"],
        ["Middle East / Africa", "Power, water, logistics and essential services", "Funded demand, counterparties and cash collection"],
        ["Canada / Australia", "Resources, infrastructure and specialized services", "Cyclicality, sustaining investment and financing"],
    ], [130, 318, CW-448], top=445, row_h=30, size=9)
    b.para("<b>Hidden concentration:</b> a US cloud buyer, a Taiwanese foundry, a European power supplier and an Indian data-centre supplier may depend on the same investment budget. Geographic spread alone can leave the underlying risk concentrated.", M, 103, CW, 9.3, 13, max_h=30)
    b.source_links([("Regional reasoning and limits", REPO+"/outlook/README.md"), ("Eight global company sources", REPO+"/global-discovery/source-manifest.json")])

    b.page_start("AI and cash capture", "A buyer and a supplier can have different outcomes", "These are separate accounting scopes and currencies. They illustrate value capture, not a direct valuation comparison.")
    half=(CW-36)/2
    b.section("TSMC | Q3 2026", M, 440)
    tv=gi["reported"]["tsmc"]["values"]
    b.cash_bars([("Operating cash",tv["q3_cfo"],BLUE),("Capital spend",-tv["q3_capex"],AMBER),("Reported FCF",tv["quarterly_reported_fcf_twd_billion"][-1],TEAL)],M,416,half,"NT$ billion",1000)
    b.para(f"<b>Real cash generation.</b> TTM reported CFO less capex is NT${g['tsmc_diagnostic']['ttm_reported_fcf_twd_billion']:,.2f}bn. At the $378.32 ADS reference, the calculated cash yield is {100*g['tsmc_diagnostic']['reported_ttm_fcf_yield_proxy']:.2f}% using the Q3 diluted count proxy and December 1 FX.", M, 277, half, 10, 14, max_h=85)
    b.para("One ADS represents <b>five ordinary shares</b>. The case still needs normal utilization, new-node and overseas costs, replacement spending and a separate geopolitical assessment. Strong capability does not establish cheapness.", M, 178, half, 9.5, 13.5, max_h=70)
    x=M+half+36
    b.section("Tencent | Q3 2026", x, 440)
    tt=gi["reported"]["tencent"]["values"]
    b.cash_bars([("Operating cash",tt["q3_cfo"],BLUE),("Capex payments",-tt["q3_capex_cash_payments"],AMBER),("Reported FCF",tt["q3_reported_fcf"],RED)],x,416,half,"RMB billion | FCF also pays content and leases",80)
    b.para("<b>Compute prepayments are real cash.</b> Reported FCF is −RMB69.1bn. Excluding RMB86bn of prepayments produces +RMB16.9bn, a timing diagnostic rather than distributable owner cash. The mature franchise may still fund valuable new services.", x, 277, half, 10, 14, max_h=85)
    b.para("At HK$350, a 12% five-year return with assumed HK$5.30 annual dividends and a 25x exit requires sustainable year-five owner cash near <b>RMB20.04 per share</b>. This is a reverse requirement, not a forecast of cash recovery.", x, 178, half, 9.5, 13.5, max_h=70)
    b.source_links([("TSMC Q3 management report", "https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2026-10/f83780000ddc0c3b48e57a87eab6814c4ab35058/3Q26%20ManagementReport.pdf"), ("Tencent Q3", "https://www.tencent.com/wp-content/uploads/2026/11/E700_3Qresults.pdf"), ("Calculation limits", REPO+"/global-discovery")])

    b.page_start("New global leads", "Wärtsilä and MercadoLibre merit full cash cases", "These are bounded earnings and dividend calculations. Future growth financing has not yet been demonstrated.")
    b.section("Wärtsilä | €25.50 on 1 December", M, 440)
    b.para("Dispatchable power, vessel efficiency and service create several demand routes. Nine-month comparable EBIT rose 12%. Order book rose 22% to €9.876bn. Current growth is equipment-led. Service sales fell 1% organically.", M, 421, half, 10, 14, max_h=58)
    b.table(["Nine-month cash bridge", "€ million"], [["Operating cash", "1,087"],["Less working-capital source", "−551"],["Less net capital spend", "−134"],["Residual diagnostic", "402"]], [half-100,100],x=M,top=347,row_h=26,size=9)
    b.para("The residual is before unsplit owner claims and includes discontinued operations. Customer advances rose €667m. That increase is not subtracted again. Reported net cash is not automatically surplus.", M, 205, half, 9.2, 12.7, max_h=52)
    b.para("<b>Five-year illustration:</b> 10% aggregate profit growth, 0.25% annual dilution, 50% payout and 24x exit give <b>11.95% EUR IRR</b>. At 18x, it falls to <b>6.10%</b>. The 12% conditional entry is €25.45. Constant FX is not a currency forecast.", M, 139, half, 9.5, 13, max_h=67)
    x=M+half+36
    b.section("MercadoLibre | $1,551.04 on 1 December", x, 440)
    b.para("Commerce, logistics, payments and lending reinforce distribution. The return depends on customer retention, delivery economics and credit performance after the funding needed to support growth.", x, 421, half, 10, 14, max_h=58)
    b.table(["Nine-month cash bridge", "$ million"], [["Residual before net fintech funding", "−2,276"],["Net fintech borrowing", "+2,719"],["Issuer adjusted FCF", "443"]], [half-100,100],x=x,top=347,row_h=32,size=9)
    b.para("Borrowing is part of a lender's economics. The pre-funding residual is neither industrial FCF nor proof of a poor franchise. Funding tenor, liquidity, required capital and mature credit losses need a separate model.", x, 205, half, 9.2, 12.7, max_h=52)
    b.para("<b>Five-year illustration:</b> annualized nine-month EPS of $35, 20% aggregate profit growth, 0.5% annual dilution and a 30x exit give <b>10.22% USD IRR</b>. A 12% return needs about 21.94% profit growth, or a conditional entry near $1,432 at 20% growth.", x, 139, half, 9.5, 13, max_h=67)
    b.source_links([("Wärtsilä interim report", "https://mb.cision.com/Main/15003/4415636/4340370.pdf"), ("MELI sources and definitions", REPO+"/global-discovery/source-manifest.json"), ("Complete conditions", REPO+"/global-discovery/inputs.json")])

    b.page_start("Pricol | Deeper underwriting", "The growth case is credible. Financing is decisive.", "₹611.85 completed NSE close, 1 December. Proposed separation and transaction remain conditional.")
    pf=p["cases"]["working"]["funding"]
    primary=sum(v["gross_equity_raised"] for v in pf.values())
    capex=sum(v["total_capex"] for v in pf.values())
    for i,(label,value,note) in enumerate([
        ("Hypothetical primary equity",f"₹{primary:,.0f}cr","Required by the working path. No commitment is assumed proven."),
        ("Ten-year cash capital spend",f"₹{capex:,.0f}cr","Includes maintenance, expansion and technology investment."),
        ("Secondary sale to company", "₹0", "Promoter consideration does not finance either business."),
    ]): b.metric(label,value,note,M+i*(col+14),350,col)
    rows=[(name.title(),*[100*p["cases"][name]["horizons"][str(n)]["central_illustration"]["annual_irr"] for n in (5,10)]) for name in ["working","success","adverse"]]
    b.return_chart(rows,M,325,445,row_h=55,min_v=0,max_v=32)
    b.para("<b>Central exit:</b> 16x Autotech and 14x retained EBITDA after cash rent. Independent pools pay debt, tax, capex, working capital, separation and dilution.<br/><br/>Working legacy ownership falls to <b>88.80%</b> in Autotech and <b>93.78%</b> in retained Pricol. Removing primary equity exhausts the assumed financing plan.",M+470,320,CW-470,9.8,13.8,max_h=143)
    b.para(f"<b>Multiple sensitivity:</b> retaining the current annualized-H1 blended convention gives {pct(p['cases']['working']['horizons']['10']['current_h1_multiple_retained']['annual_irr'])} over ten years. The growth case is not solely a rerating thesis. About 96% of ten-year receipts remain terminal equity value.",M,127,445,9.2,12.6,max_h=52)
    b.para("<b>Joint margin/valuation stress:</b> −2 percentage points and 12x/10x exits give 6.12% / 8.12%.<br/><br/><b>Decision:</b> active underwriting, purchase evidence incomplete. Resolve carve-out balances, committed funding and customer utilization.",M+470,159,CW-470,9.3,13,max_h=82)
    b.source_links([("Full Pricol case and funding ledger", REPO+"/pricol"), ("Signed scheme", "https://pricol.com/wp-content/uploads/2026/08/Scheme-of-Arrangement-signed.pdf"), ("Independent review", REPO+"/reviews/pricol-independent.md")])

    b.page_start("Rishabh | Deeper underwriting", "Instrument capability meets group-level constraints", "₹600.80 completed NSE close, 1 December. The product franchise, loss support and control quality need separate judgments.")
    b.para("<b>Capability evidence:</b> the issuer describes a data-centre integration project using PROMOTIC with Rishabh/Lumel instruments. TME added a new Lumel network meter in November. These support integration and distribution capability, while project profitability and recurring revenue remain unproven.",M,440,CW,10.5,14.5,max_h=62)
    rw=r["scenarios"]["working"]["horizons"]
    b.table(["Working operating path, different exits", "5-year INR IRR", "10-year INR IRR"], [
        ["25x owner cash funding 5% continued growth",pct(rw["5"]["normalized_owner_cash"]["irr"]),pct(rw["10"]["normalized_owner_cash"]["irr"])],
        ["25x owner cash funding continued faster growth",pct(rw["5"]["continued_growth_owner_cash"]["irr"]),pct(rw["10"]["continued_growth_owner_cash"]["irr"])],
        ["Entry 16.08x adjusted-EBITDA market-mark sensitivity",pct(rw["5"]["entry_adjusted_ebitda_multiple"]["irr"]),pct(rw["10"]["entry_adjusted_ebitda_multiple"]["irr"])],
    ],[CW-240,120,120],top=358,row_h=38,size=9.2)
    b.para("The EBITDA mark is a generous convention using consolidated adjusted earnings before a full rent/minority bridge. It is not owner cash. The working model pays ₹1,126cr of capex over ten years. Solar/EMS mix and finite die-casting support matter. PROMOTIC runtime licences are perpetual per computer, so SaaS economics are not assumed.",M,200,CW*.57,9.4,13.1,max_h=79)
    b.rect(M+CW*.61,102,CW*.39,99,PALEAMBER)
    b.para("<b>Separate control gate</b><br/>FY26 audit notes report missing database-level change logs and differences between bank collateral statements and books. Existing logs showed no tampering encountered. No fraud allegation is made. Subsequent remediation is unverified.",M+CW*.61+13,188,CW*.39-26,9.1,12.7,max_h=83)
    b.para("<b>Decision:</b> focused watch and control review. Stronger product evidence improves the business thesis. It does not settle the return at this price or remedy the control findings.",M,105,CW*.57,9.2,12.5,max_h=37)
    b.source_links([("Full Rishabh case and auditor locators",REPO+"/rishabh"),("TME product evidence","https://www.tme.com/us/en-us/news/about-product/page/84492/new-power-network-parameter-meter-from-lumel/"),("PROMOTIC licence terms","https://www.promotic.eu/en/pmdoc/Licences/LicencePmRuntime.htm")])

    b.page_start("Keep exploring", "Four more capabilities, four different questions", "Common comparison panel uses December 1 closes. Nintendo also has a separately captured December 2 completed Tokyo close.")
    b.table(["Company / Dec 1 price", "Why it belongs in the search", "What still needs to be earned or resolved"], [
        ["Nintendo\n¥8,719", "Games, characters, software and licensing create demand beyond industrial capex.", "32.42x issuer FY27 EPS guidance. Normalize the hardware cycle. Dec2 close ¥8,664 gives 32.22x the same guidance."],
        ["WEG\nR$49.51", "Motors, drives, generation and grid products with global production.", "33.28x annualized nine-month EPS, not TTM or a forecast. New factories must earn a sufficient return."],
        ["Schneider\n€230.20", "Electrical control and industrial software can improve customer efficiency.", "$22.6bn PTC equity acquisition plus actual equity/bond financing changes the owner claim. No stale predeal EV is used."],
        ["Alphabet A\n$299.98", "Distribution, cloud and AI can monetize large customer relationships.", "Normalize investment gains, capex, economic share compensation and preferred claims. Headline P/E does not settle common-share value."],
    ],[136,284,CW-420],top=442,row_h=53,size=9.3)
    b.section("Keep operating currency, USD and INR separate",M,183)
    b.table(["Hypothetical USD return", "INR per USD changes annually", "INR result"],[["8.00%","−3.00%, rupee appreciation","4.76%"],["8.00%","Unchanged","8.00%"],["8.00%","+3.00%, rupee depreciation","11.24%"]],[180,388,CW-568],top=168,row_h=25,header_h=24,size=8.7)
    b.source_links([("All price clocks and security identities",REPO+"/global-discovery/inputs.json"),("Full company limits",REPO+"/global-discovery/README.md"),("Currency arithmetic, no FX forecast",REPO+"/outlook/results.json")])

    b.page_start("What would change the outlook", "Three regimes, observable evidence", "No probabilities are assigned. The central planning view can be wrong in either direction.")
    b.table(["Regime", "Mechanism", "Signals that matter"], [
        ["Faster productivity diffusion", "Useful AI and automation raise cash across industries. Energy constraints ease.", "Mature deployment cohorts monetize, cash after capex improves, earnings gains broaden."],
        ["Uneven expansion with costly capital", "Demand grows while power, working capital and financing absorb part of the gain.", "Orders convert to collected cash, incremental returns hold, financing remains available."],
        ["Capex bust or prolonged energy shock", "Overbuilding, weak payback or disruption causes customers to retrench.", "Cancellations, falling utilization, longer receivable days and unavailable financing."],
    ],[161,299,CW-460],top=442,row_h=66,size=9.8)
    b.para("<b>My central selection rule:</b> seek a useful capability, an identifiable payer, durable differentiation, a financeable growth path and a price that leaves a worthwhile owner return. Check failures in that chain directly. A theme alone cannot supply the missing links.",M,200,CW,11,15.5,max_h=62)
    b.para("<b>Alternatives matter.</b> Bonds carry duration and currency risk. Gold provides no operating cash flow. Commodity producers need through-cycle economics. A pass on one share is not a recommendation to hold all capital in cash. Existing portfolio weights and offshore eligibility remain unestablished.",M,118,CW,9.6,13.5,max_h=42)
    b.source_links([("Scenario reasoning and alternative assets",REPO+"/outlook"),("ECB financial stability review","https://www.ecb.europa.eu/press/financial-stability-publications/fsr/html/ecb.fsr202611~e03b919d36.en.html"),("IEA energy assumptions","https://www.iea.org/reports/world-energy-outlook-2026/executive-summary")])

    b.page_start("Research decisions and evidence", "Continue where the next fact can change the decision", "Research priority reflects unresolved value, not portfolio weight or a numerical prediction of stock performance.")
    b.table(["Research lane", "Next decisive evidence", "Current conclusion"], [
        ["Pricol", "Separate balances, binding primary funding and customer utilization", "A plausible opportunity. Active underwriting, purchase evidence incomplete."],
        ["Wärtsilä", "Service economics and funded order conversion after advances normalize", "Most useful new industrial lead for a full cash case."],
        ["TSMC", "Sustainable cycle cash after replacement and overseas investment", "Verified current cash capture. Price and geopolitical case remain necessary."],
        ["Tencent / MercadoLibre", "Compute commitments / separate lending funding and credit economics", "Strong franchises with distinct capital requirements. Reverse thresholds prepared."],
        ["Rishabh", "Product-family cash, finite HPDC support and verified control remediation", "Focused watch. Capability evidence strengthened, independent gates remain."],
    ],[127,331,CW-458],top=443,row_h=47,size=9.2)
    b.para("<b>What is complete:</b> a dated global view, eight overseas discovery notes, two deeper Indian cases, conditional calculations, original-source manifests and independent reviews. Company scenarios and macro regimes have no calibrated probabilities. Numerical reproduction checks arithmetic, not future investment success.",M,160,CW,9.7,13.6,max_h=56)
    b.para("<b>Evidence map:</b> use the linked repository packet for the complete notes, source URLs and dates, individual company limits, year-by-year financing, valuation grids, author corrections and independent reviews. The common price panel is historical and will need refreshing before any later decision.",M,91,CW,8.7,12,max_h=26)
    b.source_links([("Complete research packet",REPO),("Outlook primary sources",REPO+"/outlook/source-manifest.json"),("Global company originals map",REPO+"/global-discovery/source-manifest.json"),("Independent reviews",REPO+"/reviews")])
    assert b.page == 10
    b.c.save()
    return pdf


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print(make(args.output_dir))
