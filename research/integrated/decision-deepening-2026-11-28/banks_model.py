#!/usr/bin/env python3
"""Bank equity scenarios as of 2026-11-28. All monetary inputs are INR crore.

Run directly to reproduce banks.json. This is an analyst scenario model, not a
forecast calibrated to probabilities. Accounting equity and regulatory CET1 are
separate stocks. Borrowings/deposits are operating funding, not industrial debt
to subtract from equity value. No subsidiary SOTP or surplus capital is added.
"""
import copy
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    "nse_close": {"url": "https://nsearchives.nseindia.com/content/cm/BhavCopy_NSE_CM_0_0_0_20261127_F_0000.csv.zip", "locator": "Official CM bhavcopy, TradDt 2026-11-27, EQ rows, ClsPric", "local": "research_evidence/cms/nse_27nov2026.zip", "sha256": "bcccf336c474fc1ba098a210dc13eba11a2d20f2b5cbc99ec1720ca4dddf7124", "status": "Original ZIP independently hashed and parsed. URL verified against collector receipt."},
    "icici_results": {"url": "https://nsearchives.nseindia.in/corporate/ICICI2022_17102026152039_NSEBSE17102026.pdf", "local": "research_evidence/banks/icici_q2_results.pdf", "locator": "PDF pp3-5 standalone PAT, EPS, book and balance sheet. Published 17 Oct 2026."},
    "icici_deck": {"url": "https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/Q2-2027-investor-presentation.pdf", "local": "research_evidence/banks/icici_deck.pdf", "locator": "Slides7-9 earnings,12-15 funding/loans,23 retail risk,35 standalone capital,57 consolidated capital."},
    "icici_call": {"url": "https://www.icici.bank.in/content/dam/icicibank/india/managed-assets/docs/about-us/2027/transcript-for-earnings-call-held-on-oct-17-2026.pdf", "local": "research_evidence/banks/icici_call.pdf", "locator": "pp2-7 FCNR, normalized credit cost, capital and life-insurance purchase. Q&A FCNR/NIM discussion."},
    "icici_annual": {"url": "https://www.icici.bank.in/content/dam/icicibank/managed-assets/docs/investor/annual-reports/2026/ICICI-BankAR2025-2026.pdf", "local": "research_evidence/banks/icici_annual.pdf", "locator": "Printed pp123/226 RBI agricultural provision,128 borrower/group concentration,174 deposit concentration,242-244 remuneration safeguards."},
    "icici_pillar3": {"url": "https://www.icici.bank.in/content/dam/icicibank/missing-assets/basel-pillar-3-disclosure-september-30-2026.pdf", "local": "research_evidence/banks/icici_pillar3.pdf", "locator": "Consolidated capital/risk disclosures, especially p10. Do not use consolidated RWA with standalone earnings."},
    "icici_reconciliation": {"url": "https://www.icici.bank.in/content/dam/icicibank/missing-assets/capital-reconciliation-template-september-30-2026.pdf", "local": "research_evidence/banks/icici_capital_recon.pdf", "locator": "pp1-4 consolidated regulatory deductions and accounting/regulatory scope reconciliation."},
    "icici_lcr": {"url": "https://www.icici.bank.in/content/dam/icicibank/missing-assets/consolidated-lcr-disclosures-sept-2026.pdf", "local": "research_evidence/banks/icici_lcr.pdf", "locator": "p2 consolidated LCR123.75%."},
    "icici_nsfr": {"url": "https://www.icici.bank.in/content/dam/icicibank/missing-assets/consolidated-nsfr-disclosures-sept-2026.pdf", "local": "research_evidence/banks/icici_nsfr.pdf", "locator": "p1 dates, p4 Sep26 NSFR125.24%, June26 121.35%."},
    "icici_nov_shares": {"url": "https://nsearchives.nseindia.in/corporate/ICICIBANK1_27112026103857_Lettertoexchange.pdf", "local": "research_evidence/banks/icici_allotment_27nov.pdf", "locator": "p1 907815 options allotted27Nov. No complete current issued-share total stated."},
    "hdfc_results": {"url": "https://www.sec.gov/Archives/edgar/data/1144967/000119312526424680/d166042dex99.htm", "local": "research_evidence/banks/hdfc_q2_sec.html", "locator": "Unaudited standalone results/EPS, balance sheet, standalone notes13-14, news release Capital Adequacy. Published17Oct2026."},
    "hdfc_deck": {"url": "https://www.hdfc.bank.in/content/dam/hdfcbankpws/in/en/pdf/about-us/financial-results/2026-2027/quarter-2/q2fy27-earnings-presentation.pdf", "locator": "Slides5-6 balance/capital/liquidity,9-11 funding and FCNR,14-15 margins/costs,18-20 asset quality,30-31 ROE/book,33-36 concentration/RWA.", "status": "Official PDF read via web text. Direct original download returned403. Screenshot tool returned text placeholders, so no visual verification claimed for these charts."},
    "hdfc_annual": {"url": "https://www.sec.gov/Archives/edgar/data/1144967/000119312526322004/d88195d20f.htm", "local": "research_evidence/banks/hdfc_annual_sec.html", "locator": "FY26 Form20F, printed pp15-16 retail lending definitions/unsecured,142-143 largest borrowers, Risk Factors, Dividends, HDBFS IPO and merger. USD/USGAAP passages not used as standalone Indian-GAAP valuation inputs."},
    "hdfc_bonus": {"url": "https://www.sec.gov/Archives/edgar/data/1144967/000119312525191696/d22509dex99.htm", "local": "research_evidence/banks/hdfc_bonus_2025.html", "locator": "28Aug2025 allotment,1:1 bonus on27Aug record date, face value1 unchanged."},
    "hdfc_nov_shares": {"url": "https://nsearchives.nseindia.com/corporate/HDFCBANK3_17112026135613_SELetterESOP17112026.pdf", "local": "research_evidence/banks/hdfc_allotment_17nov.pdf", "locator": "p1 17Nov2026 issued count15433823746 after1412278 option/RSU shares."},
    "hdfc_review": {"url": "https://links.sgx.com/FileOpen/SGXSEintimation26062026.ashx?App=Announcement&FileID=894551", "local": "research_evidence/banks/hdfc_review_sgx.pdf", "locator": "AnnexureA pp2-3. Bank-commissioned legal review, former chair not interviewed, no substantiation in reviewed records/interviews."},
    "hdfc_ceo": {"url": "https://www.sec.gov/Archives/edgar/data/1144967/000119312526411204/d881815dex99.htm", "local": "research_evidence/banks/hdfc_ceo_sec.html", "locator": "Anup Bagchi MD/CEO effective27Oct2026 to26Oct2029. Fresh transition, not prior team track record."},
    "hdfc_cfo": {"url": "https://www.sec.gov/Archives/edgar/data/1144967/000119312526289283/d105641dex99.htm", "local": "research_evidence/banks/hdfc_cfo_sec.html", "locator": "29June2026 disclosure. Puneet Sharma CFO-designate1Sep2026, CFO effective1Dec2026."},
    "dfsa": {"url": "https://www.dfsa.ae/public-register/firms/hdfc-bank-limited", "local": "research_evidence/banks/dfsa_hdfc.html", "locator": "Restrictions section, checked28Nov2026. New-client restrictions from25Sep2025 remain listed."},
    "rbi_fcnr": {"url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13468", "local": "research_evidence/banks/rbi_fcnr.html", "locator": "8June2026, facility for3-5year deposits, swaps aligned to tenor."},
    "rbi_fcnr_close": {"url": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=63378", "local": "research_evidence/banks/rbi_fcnr_close.html", "locator": "14Aug2026, mobilization ends31Aug, swaps by11Sep2026."},
    "rbi_dsib": {"url": "https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=64025", "local": "research_evidence/banks/rbi_dsib.html", "locator": "23Nov2026 DSIB list, HDFC extraCET1.4pp, ICICI.2pp."},
    "rbi_dividend": {"url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13319", "web_accessible_alias": "https://www.rbi.org.in/scripts/notificationuser.aspx/searchnew/searchnew/NotificationUser.aspx?Id=13319", "local": "research_evidence/banks/rbi_dividend_2026.html", "locator": "10Mar2026 Directions effectiveFY27, paras4,7,8 Table1,11 and13. AdjustedPAT, previous-FY CET1/DSIB bucket,75%PAT aggregate cap, eligibility restrictions."},
}

BANKS = {
    "ICICIBANK": {
        "price":1593.40,"isin":"INE090A01021","face_value":2,
        "book":360593.47,"book_components":[1435.96,2862.86,356294.65],
        "issued_shares_q2":717.98,"q2_pat":14843.03,"q2_basic_eps":20.68,"q2_diluted_eps":20.45,
        "fy26_pat":50146.64,"h1_fy26_pat":25127.10,"h1_fy27_pat":29647.53,
        "cet1":326233.0,"rwa":2037568.0,"other_regulatory_capital":13639.0,
        "capital_source":"icici_deck","capital_precision":"Reported standalone amount, includes period profit after assumed/proposed dividend.",
        "assets":2725286.54,"loans":1831579.85,"deposits":2049874.18,"borrowings":204552.66,"nnpa":5706.22,
        "dsib":0.002,"reg_cet1_floor":0.082,"reg_total_floor":0.117,
        "previous_fy_cet1":0.1635,"base_roe":0.16,"base_payout":0.20,"base_rwa_growth":0.12,
        "prior_exit_pb":2.8,"stress_rwa_growth":[0.16,0.1926,0.241,0.30],
        "adverse":{"roe":0.11,"payout":0.20,"rwa_growth":0.08,"exit_pb":1.8},
        "favorable":{"roe":0.18,"payout":0.20,"rwa_growth":0.14,"exit_pb":3.3},
        "facts":{"deposit_growth":0.271,"deposit_growth_ex_fcnr":0.17,"loan_growth":0.30,"loan_growth_ex_fcnr":0.241,"fcnr_usd_billion":18,"casa_eop":0.361,"casa_average":0.358,"cost_of_deposits":0.045,"nim":0.0418,"reported_roa":0.0226,"reported_average_book_roe":0.166,"gnpa_ratio":0.012,"nnpa_ratio":0.003,"normalized_credit_cost_issuer":0.005,"reported_credit_cost":0.002,"personal_loans":141905,"credit_cards":53091,"contingency_provisions":13100,"agricultural_regulatory_provision":1283,"consolidated_lcr":1.2375,"consolidated_nsfr":1.2524},
        "source_ids":["icici_results","icici_deck","icici_call","icici_annual","icici_pillar3","icici_reconciliation","icici_lcr","icici_nsfr","icici_nov_shares"]
    },
    "HDFCBANK": {
        "price":857.25,"isin":"INE040A01034","face_value":1,
        "book":584254.27,"book_components":[1541.86,5107.81,577604.60],
        "issued_shares_q2":1541.86,"latest_disclosed_issued_shares":1543.3823746,"latest_share_date":"2026-11-17",
        "q2_pat":19509.96,"q2_basic_eps":12.66,"q2_diluted_eps":12.63,
        "fy26_pat":74671.29,"h1_fy26_pat":36796.49,"h1_fy27_pat":38569.68,
        "cet1":3179300*0.1705,"rwa":3179300.0,"other_regulatory_capital":3179300*(0.1887-0.1705),
        "capital_source":"hdfc_results","capital_precision":"CET1 amount is an estimate: explicit released RWA times17.05%, lower edge of reported17.1% rounding. TotalCAR18.87% from results. Deck65% RWA/assets is definition-unreconciled. Sensitivity uses both coherent starting states.",
        "assets":4577759.77,"loans":3219500.0,"deposits":3327448.93,"borrowings":489017.54,"nnpa":11850.86,
        "dsib":0.004,"reg_cet1_floor":0.084,"reg_total_floor":0.119,
        "previous_fy_cet1":0.173,"base_roe":0.14,"base_payout":0.25,"base_rwa_growth":0.10,
        "prior_exit_pb":2.1,"stress_rwa_growth":[0.14,0.163,0.20,0.24],
        "adverse":{"roe":0.10,"payout":0.20,"rwa_growth":0.08,"exit_pb":1.4},
        "favorable":{"roe":0.16,"payout":0.25,"rwa_growth":0.12,"exit_pb":2.5},
        "facts":{"deposit_growth":0.188,"loan_growth":0.163,"casa_eop":0.316,"nim_total_assets":0.0316,"nim_interest_earning_assets":0.0332,"cost_of_funds_including_equity":0.044,"reported_roa":0.0178,"reported_average_book_roe":0.135,"gnpa_ratio":0.0111,"nnpa_ratio":0.0037,"reported_credit_cost":0.0044,"gross_npa_current":35809.70,"gross_npa_prior_quarter":35846.35,"fcnr_leverage_loans":54800,"retail_assets_growth_ex_fcnr":0.091,"retail_assets_growth":0.169,"lcr":1.13,"nsfr":1.18,"prior_year_lcr":1.20},
        "source_ids":["hdfc_results","hdfc_deck","hdfc_annual","hdfc_bonus","hdfc_nov_shares","hdfc_review","hdfc_ceo","hdfc_cfo","dfsa"]
    }
}

ASSUMPTIONS = {
    "dilution":0.005,"capital_eligibility_of_retention":0.95,
    "operating_cet1_floor":0.135,"operating_total_floor":0.145,
    "other_capital_runoff_years":5,"terminal_book_growth":0.06,
    "terminal_rwa_growth":0.06,"terminal_market_return":0.10,
    "required_returns":[0.08,0.10,0.12],"horizons":[5,10],
    "tax_for_stress":0.25,"capital_stress_loan_loss":0.01,"nim_stress_on_total_assets":0.0025,
    "scope":"Standalone Indian-GAAP common equity, no separate subsidiaries or capital-release add-on.",
    "no_probabilities":True,
    "payout_timing":"Annual model periods from Sep26 accounting anchor. First bucket uses March26 actual CET1. Later buckets use previous modeled annual CET1. Not an actual dividend-permission opinion for a particular fiscal year.",
    "terminal":"Mature terminal cash flow uses6% book/RWA growth and retained-profit identity, but caps payout under the FY27 RBI formula. If cap binds, extra retained earnings temporarily increase book growth. No external capital is inserted. Terminal value discounted at10%, independently of investor8/10/12 preference.",
    "capital":"95% of retained profit enters CET1, remaining5% models additional regulatory deductions. Other capital runs off linearly over5 years as a conservative assumption, not instrument-specific contractual maturity. Both are sensitivities, not observed forecasts.",
    "share_claims":"Starting diluted claim proxy is max(current disclosed issued, Q2 PAT / rounded diluted EPS). It is a conservative proxy, not an exact end-date fully diluted capitalization. Option reserve included in accounting equity, future option exercise proceeds zero. Additional annual dilution0.5%. Current issued-share bridge for ICICI is incomplete. An extra1% claim sensitivity quantifies this limitation."
}

def dividend_bucket(cet1_ratio, dsib):
    adjusted = cet1_ratio - dsib
    for upper, fraction in [(0.08,0),(0.10,.2),(0.12,.3),(0.14,.4),(0.16,.5),(0.17,.6),(0.18,.7),(0.19,.8),(0.20,.9)]:
        if adjusted <= upper + 1e-12:
            return fraction
    return 1.0

def share_proxy(b):
    return max(b["issued_shares_q2"],b.get("latest_disclosed_issued_shares",0),b["q2_pat"]/b["q2_diluted_eps"])

def project(b, roe, payout, growth, horizon, eligibility=.95):
    book,cet1,rwa,loans,dep,shares = [b[k] for k in ["book","cet1","rwa","loans","deposits"]]+[share_proxy(b)]
    prev_ratio=b["previous_fy_cet1"]
    rows=[]
    for y in range(1,horizon+1):
        opening=book
        profit=roe*opening
        loans*=1+growth
        dep*=1+growth
        rwa*=1+growth
        nnpa=b["nnpa"]*(loans/b["loans"])
        adjusted_pat=max(0,profit-.5*nnpa)
        legal_limit=min(.75*profit,dividend_bucket(prev_ratio,b["dsib"])*adjusted_pat)
        requested=payout*profit
        dividend=min(requested,legal_limit)
        retained=profit-dividend
        book+=retained
        cet1+=eligibility*retained
        other=b["other_regulatory_capital"]*max(0,1-y/ASSUMPTIONS["other_capital_runoff_years"])
        shares*=1+ASSUMPTIONS["dilution"]
        ratio=cet1/rwa
        total=(cet1+other)/rwa
        ext=max(0,ASSUMPTIONS["operating_cet1_floor"]*rwa-cet1,ASSUMPTIONS["operating_total_floor"]*rwa-cet1-other)
        legal_ext=max(0,b["reg_cet1_floor"]*rwa-cet1,b["reg_total_floor"]*rwa-cet1-other)
        rows.append({"year":y,"opening_book":opening,"pat":profit,"dividend":dividend,"payout_requested":payout,"payout_actual":dividend/profit,"rbi_bucket_fraction":dividend_bucket(prev_ratio,b["dsib"]),"rbi_limit":legal_limit,"book":book,"shares":shares,"bvps":book/shares,"dps":dividend/shares,"cet1":cet1,"rwa":rwa,"cet1_ratio":ratio,"total_ratio":total,"loans":loans,"deposits":dep,"nnpa_assumed":nnpa,"funding_ratio":loans/dep,"operating_buffer_equity_gap":ext,"regulatory_minimum_equity_gap":legal_ext,"average_book_roe":profit/((opening+book)/2),"roe_assumed":roe,"payout_cap_bound":dividend+1e-8<requested,"modeled_post_dividend_legal_capital_ok":legal_ext<1e-8})
        prev_ratio=ratio
    return rows

def mature_terminal(b,last,roe,eligibility=.95,market_return=None):
    """Dividend PV at terminal date with legal payout limit. Closed-form tail.

    Last period's aggregate book divided by last claims anchors value. Dividends
    accrue to an existing claim after further dilution. Tail after120 years is
    included only once caps have ceased binding, with the stated stable formula.
    """
    book,cet1,rwa,loans,shares=[last[k] for k in ["book","cet1","rwa","loans","shares"]]
    prev_ratio=cet1/rwa
    k=ASSUMPTIONS["terminal_market_return"] if market_return is None else market_return
    g=ASSUMPTIONS["terminal_book_growth"]
    d=ASSUMPTIONS["dilution"]
    value=0.0
    transition=[]
    desired_payout=max(0,1-g/roe)
    for t in range(1,121):
        profit=book*roe
        loans*=1+ASSUMPTIONS["terminal_rwa_growth"]
        rwa*=1+ASSUMPTIONS["terminal_rwa_growth"]
        nnpa=b["nnpa"]*loans/b["loans"]
        adj=max(0,profit-.5*nnpa)
        bucket=dividend_bucket(prev_ratio,b["dsib"])
        legal_limit=min(.75*profit,bucket*adj)
        dividend=min(desired_payout*profit,legal_limit)
        retained=profit-dividend
        book+=retained
        cet1+=eligibility*retained
        shares*=1+d
        value+=(dividend/shares)/(1+k)**t
        if t<=8:
            transition.append({"terminal_year":t,"payout_target":desired_payout,"payout_paid":dividend/profit,"previous_cet1_ratio":prev_ratio,"rbi_bucket_fraction":bucket,"cap_bound":dividend+1e-7<desired_payout*profit})
        prev_ratio=cet1/rwa
    tail_pb=(roe-g)/((1+d)*(1+k)-(1+g))
    if abs(dividend/profit-desired_payout)>1e-8:
        raise ValueError("Terminal payout has not stabilized. No uncapped tail allowed.")
    value+=tail_pb*(book/shares)/(1+k)**120
    return {"value_per_existing_share":value,"equivalent_exit_pb":value/last["bvps"],"unconstrained_gordon_pb":tail_pb,"target_payout":desired_payout,"transition":transition}

def discounted(cf,r):
    return sum(v/(1+r)**(i+1) for i,v in enumerate(cf))

def irr(price,cf):
    lo,hi=-.95,2.0
    for _ in range(150):
        mid=(lo+hi)/2
        if discounted(cf,mid)>price:lo=mid
        else:hi=mid
    return (lo+hi)/2

def valuation(b,rows,terminal_value):
    cf=[r["dps"] for r in rows]
    cf[-1]+=terminal_value
    return {"irr":irr(b["price"],cf),"cashflows":cf,"terminal_value":terminal_value,"terminal_fraction_undiscounted":terminal_value/sum(cf),"entry_prices":{str(int(h*100)):discounted(cf,h) for h in ASSUMPTIONS["required_returns"]},"fully_funded_at_operating_buffers":max(r["operating_buffer_equity_gap"] for r in rows)<1e-8}

def bank_result(b):
    s=share_proxy(b)
    bvp=b["book"]/s
    out={"anchors":{"diluted_claim_proxy":s,"issued_bvps_q2":b["book"]/b["issued_shares_q2"],"diluted_bvps_proxy":bvp,"entry_pb":b["price"]/bvp,"ttm_pat":b["fy26_pat"]-b["h1_fy26_pat"]+b["h1_fy27_pat"],"loan_deposit_ratio":b["loans"]/b["deposits"],"initial_cet1_ratio":b["cet1"]/b["rwa"]},"horizons":{},"capital_growth_diagnostics":[]}
    for years in ASSUMPTIONS["horizons"]:
        rows=project(b,b["base_roe"],b["base_payout"],b["base_rwa_growth"],years)
        term=mature_terminal(b,rows[-1],b["base_roe"])
        v={"base_path":rows,"mature_terminal":term,"mature_value":valuation(b,rows,term["value_per_existing_share"]),"prior_exit_comparison":valuation(b,rows,b["prior_exit_pb"]*rows[-1]["bvps"]),"no_multiple_change":valuation(b,rows,out["anchors"]["entry_pb"]*rows[-1]["bvps"])}
        for scenario in ["adverse","favorable"]:
            cfg=b[scenario]
            path=project(b,cfg["roe"],cfg["payout"],cfg["rwa_growth"],years)
            v[scenario]={"inputs":cfg,"path":path,"valuation":valuation(b,path,cfg["exit_pb"]*path[-1]["bvps"])}
        v["reverse_required_exit_pb"]={str(int(h*100)):(b["price"]-discounted([r["dps"] for r in rows],h))*(1+h)**years/rows[-1]["bvps"] for h in ASSUMPTIONS["required_returns"]}
        v["extra_one_percent_claims"]={h:p/1.01 for h,p in v["mature_value"]["entry_prices"].items()}
        v["terminal_market_return_sensitivity"]={str(int(k*100)):valuation(b,rows,mature_terminal(b,rows[-1],b["base_roe"],market_return=k)["value_per_existing_share"]) for k in [.08,.10,.12]}
        out["horizons"][str(years)]=v
    for growth in [b["base_rwa_growth"]]+b["stress_rwa_growth"]:
        rows=project(b,b["base_roe"],b["base_payout"],growth,10)
        out["capital_growth_diagnostics"].append({"rwa_growth_assumption":growth,"interpretation":"RWA growth stress, not an assertion that loans and RWA have equal risk density.","first_operating_buffer_gap_year":next((r["year"] for r in rows if r["operating_buffer_equity_gap"]>0),None),"first_regulatory_minimum_gap_year":next((r["year"] for r in rows if r["regulatory_minimum_equity_gap"]>0),None),"year5":rows[4],"year10":rows[9]})
    # Separate one-year shock, not added again to adverse ROE scenarios.
    pretax_credit=b["loans"]*ASSUMPTIONS["capital_stress_loan_loss"]
    pretax_margin=b["assets"]*ASSUMPTIONS["nim_stress_on_total_assets"]
    aftertax=(pretax_credit+pretax_margin)*(1-ASSUMPTIONS["tax_for_stress"])
    out["separate_one_year_stress"]={"additional_credit_loss_pretax":pretax_credit,"nim_loss_pretax":pretax_margin,"aftertax_equity_loss":aftertax,"book_loss_fraction":aftertax/b["book"],"cet1_after_loss_same_rwa":(b["cet1"]-aftertax)/b["rwa"],"assumptions":"Additional1% credit charge on disclosed advances plus25bp NIM loss on total assets,25% assumed tax relief. ICICI NIM denominator differs, so the margin calculation is a common asset-based shock proxy, not a forecast of issuer NII. No provision release offsets, no RWA migration or tax-asset deduction stress. Not a solvency certification."}
    out["capital_eligibility_sensitivity"]={str(e):{"year10_cet1":project(b,b["base_roe"],b["base_payout"],b["base_rwa_growth"],10,e)[-1]["cet1_ratio"]} for e in [.90,.95,1.0]}
    if b["isin"]=="INE040A01034":
        alt=copy.deepcopy(b)
        alt["rwa"]=.65*b["assets"]
        alt["cet1"]=.1705*alt["rwa"]
        alt["other_regulatory_capital"]=(.1887-.1705)*alt["rwa"]
        altpath=project(alt,b["base_roe"],b["base_payout"],b["base_rwa_growth"],10)
        altterm=mature_terminal(alt,altpath[-1],b["base_roe"])
        out["unreconciled_rwa_definition_sensitivity"]={"description":"Separate coherent state using rounded deckRWA/assets65%, same17.05%CET1 ratio. No claim this is the true amount.","rwa":alt["rwa"],"year10_cet1":altpath[-1]["cet1_ratio"],"mature_10year_value":valuation(alt,altpath,altterm["value_per_existing_share"])}
    return out

def build():
    for b in BANKS.values():
        if abs(sum(b["book_components"])-b["book"])>.011:
            raise ValueError("Accounting book bridge does not reconcile")
    decisions={
        "ICICIBANK":{"status":"CONDITIONAL_BUY_10Y_8PCT","horizon_years":10,"investor_return_preference":0.08,"price":1593.40,"funding_gate":"PASS for12% central RWA growth, not an extrapolation of current loan growth","integrity_gate":"PASS_WITH_ADVERSE_EVIDENCE: agricultural classification provision is retained, no company-wide veto established by reviewed evidence","other_preferences":{"5_year_8_10_12":"WAIT_PRICE","10_year_10_12":"WAIT_PRICE"},"conditions":["Opening-book ROE16% with normal credit costs","Deposit and RWA growth12% with stated capital eligibility","Terminal required market return10% and mature growth6%","No material new regulatory or conduct finding","No guaranteed margin of safety or calibrated probability"],"dated_change":"28Nov narrows prior broad conditional candidate to an explicit10-year8% conditional BUY. Prior fixed exit2.8x is no longer the sole value anchor."},
        "HDFCBANK":{"status":"WATCH_EVIDENCE_GATE","horizon_years":10,"economic_qualification_at_return_preference":0.08,"price":857.25,"funding_gate":"PASS for10% central RWA growth with bounded initial capital estimates","integrity_and_succession_gate":"NOT_CLOSED: live DFSA new-client restrictions, bounded commissioned review, new CEO and pending CFO handover","other_preferences":{"5_year_8_10_12":"WAIT_PRICE","10_year_10_12":"WAIT_PRICE"},"promotion_conditions":["Consistent disclosures and capital allocation under new CEO/CFO","Credible evidence on scope/remediation of DFSA matter","Recurring earnings/funding remain consistent with14% opening-book ROE and10% growth","Price or economics provide room for remaining uncertainty"],"dated_change":"28Nov preserves positive10-year8% conditional economics but separates it from purchase status because the evidence gate remains open."}
    }
    review={"date":"2026-11-28","reviewer":"root analyst agent, separate from bank model author","scope":["Complete banks_model.py and banks.md","Current RBI payout buckets and source checks","Economic and arithmetic consistency"],"result":"No material arithmetic concern identified. Coverage-status presentation and explicit disposition clarified after review.","limitations":"Review is not validation of future economics, terminal market return, or exhaustive regulatory clearance."}
    return {"schema":"bank_equity_decision_scenarios_v1","research_date":"2026-11-28","price_date":"2026-11-27","accounting_date":"2026-09-30","prior_model_head":"99fbd1f24448bea90246912f530cdfe357e9ae2a","sources":SOURCES,"assumptions":ASSUMPTIONS,"banks":BANKS,"decisions":decisions,"independent_review":review,"results":{k:bank_result(v) for k,v in BANKS.items()}}

if __name__=="__main__":
    output=build()
    (HERE/"banks.json").write_text(json.dumps(output,indent=2)+"\n")
    for symbol,r in output["results"].items():
        print(symbol,"price",BANKS[symbol]["price"],"dilutedBV",round(r["anchors"]["diluted_bvps_proxy"],3))
        for y,v in r["horizons"].items():
            m=v["mature_value"]
            print(y,"matureIRR",round(m["irr"]*100,3),"PB",round(v["mature_terminal"]["equivalent_exit_pb"],5),"entry",{h:round(p,2) for h,p in m["entry_prices"].items()},"funded",m["fully_funded_at_operating_buffers"])
