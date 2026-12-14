from pathlib import Path
from collections import Counter, defaultdict
import argparse, json, hashlib

ROOT = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description='Reproduce the fixed 14 December reviewed packet from retained evidence. This is not an automatic review of new sources.')
parser.add_argument('--repository-root', type=Path, help='Repository containing the previously reviewed market-transitions packet. Auto-detected when this helper is inside that repository.')
args = parser.parse_args()
prior_packet = Path('research/integrated/market-transitions-2026-12-14/broad_market')
REPO = args.repository_root.resolve() if args.repository_root else next((p for p in (ROOT, *ROOT.parents) if (p/prior_packet).is_dir()), None)
if REPO is None or not (REPO/prior_packet).is_dir():
    parser.error('Pass --repository-root pointing to the repository with the retained market-transitions-2026-12-14/broad_market evidence.')
FEED_PATH = ROOT / 'retained-announcements-2026-12-14.json'
FEED = json.loads(FEED_PATH.read_text())
FEED_SHA = hashlib.sha256(FEED_PATH.read_bytes()).hexdigest()
assert FEED_SHA == '111f122cab761b6237f4e25fca9898aced5baf42e237ce7c7a23838882b68ff6', 'This fixed review only applies to the retained source response.'
# Reproduction must not manufacture a later economic review or source observation.
NOW = '2026-12-14T15:07:06.677981+00:00'
IDENTITY = {x['symbol']:x for x in json.loads((ROOT/'selected-identity-cross-check.json').read_text())['records']}
ROW_HASH_RECIPE = "sha256(UTF-8(json.dumps(full_row, sort_keys=True, separators=(',', ':'), ensure_ascii=False))), without a trailing newline"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def row_hash(row):
    return hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def fact(page, text):
    return {'page':page,'text':text,'claim_status':'issuer_reported_in_retained_primary_original'}

REVIEWS = [
  dict(i=138, question='Has the existing LNG supply interruption gained a specific forward volume consequence?',
    mechanism='supplier_to_terminal_to_offtaker', direction='adverse', stage='FORWARD_SUPPLY_SCHEDULE_REDUCED',
    disposition='RETAIN_PRIOR_WATCH_CAPITAL_ALLOCATION_ADD_SUPPLY_NORMALIZATION_GATE',
    selection_reason='Generic General Updates title contains a specific adverse 2027 supply change and a cross-company mechanism.',
    facts=[fact(1,'QatarEnergy\'s annual delivery program for contract year 2027 applies a one-third cut to annual contract quantity. The issuer attributes this to damage to supplier production facilities.'),
           fact(1,'Existing force majeure continues. Petronet seeks restored contracted volumes and offers additional regasification slots to offtakers. It cannot estimate the financial impact.')],
    change='Add a dated 2027 contracted-supply reduction to the existing capital-allocation watch. Do not treat continuing force majeure or old vessel claims as newly discovered risk.',
    do_not_infer='A one-third contract-quantity cut is not a one-third decline in total throughput, revenue, earnings or stock value.',
    prior_state='The exact 19 November project note already classified Petronet WATCH_CAPITAL_ALLOCATION with no fair value or expected return. It already knew the vessel arbitration, low reported lease cash and resilient regasification throughput.',
    prior_refs=[{'path':'prior-petronet-review-2026-11-19.md','role':'dated project decision, Git blob 6745c701c0721344f9c9b1888311f313e0665328'},
                {'path':'prior-decision-register-2026-11-19.json','role':'frozen prior disposition, Git blob 37e5110ac53acf896bea95f03b624826f0c5718d'},
                {'path':'PETRONET-2026-03-03-force-majeure.pdf','pages':[1],'role':'prior primary force-majeure and war-insurance exclusion'},
                {'path':'PETRONET-2026-09-30-results.pdf','pages':[6],'role':'prior primary vessel claim and contract context, visually reviewed'}],
    prior_primary_findings=['March notice names GAIL, IOC and BPCL as affected offtakers and states that acts of war are excluded from business-interruption insurance.',
      'September results page 6 note 4 describes a 7.50 MMTPA Qatar supply agreement, three largely suspended chartered vessels and ₹625.42 crore plus applicable tax of shipowner claims at 30 September. Claims are contested in arbitration and unprovided on the company\'s legal assessment. This was already known in the November review.'],
    next_observables=['2027 revised annual delivery program, cargoes actually delivered and replacement LNG contracted.',
      'Total regasification throughput, replacement cargo economics and cash collections from offtakers.',
      'Vessel arbitration, charter payments and any provision or settlement, considered separately from volume loss.'],
    gate='Reopen when normalized core cash, replacement supply economics and funded project returns can be evaluated together. No automatic buy or sell.',
    unresolved=['Actual full-year 2027 volume and mitigation.', 'Incremental margin, cash and contract-liability impact.', 'No new stock fair value or expected return.']),

  dict(i=196, question='Did recovery of IT systems close the airline\'s operational and cash impact?',
    mechanism='technology_dependency_to_customer_service', direction='adverse_with_partial_recovery', stage='SYSTEMS_RESTORED_OPERATIONS_STABILIZING',
    disposition='MONITOR_OPERATIONAL_RECOVERY_AND_CUSTOMER_COST',
    selection_reason='Generic press statement contains a network service interruption, cancellations and refund obligations.',
    facts=[fact(2,'IndiGo reports restored systems after an outage affecting Microsoft services. Reservations and check-in were disrupted and some flights were cancelled.'),
           fact(2,'Operations are progressively stabilizing. Affected passengers may reschedule without charge or cancel for a full refund. The issuer is investigating with its service provider.')],
    change='Record both the adverse incident and partial recovery. Restored systems do not establish fully recovered operations or zero financial effect.',
    do_not_infer='The issuer\'s vendor attribution is not independent root-cause verification. No flight count or cash loss is disclosed.',
    prior_state='No prior project decision was established in the bounded local search. This review adds an event watch, not a new priced investment thesis.',
    next_observables=['Confirmed cancellations, delay duration and restoration of normal schedules.', 'Refund and service-recovery cash outflow, insurance or vendor recovery if disclosed.', 'Incident findings and tested preventive measures.'],
    gate='Close the operational incident only on actual schedule recovery. Reopen economics if material customer costs or recurring reliability failures emerge.',
    unresolved=['Cancelled-flight count.', 'Net incremental cash cost.', 'Independent vendor root-cause findings.']),

  dict(i=205, question='What can be attributed to the listed company after the Chinakuri mine explosion?',
    mechanism='safety_incident_with_entity_attribution_gap', direction='adverse', stage='RESCUE_IN_PROGRESS_ATTRIBUTION_UNRESOLVED',
    disposition='MONITOR_SAFETY_OUTCOME_AND_OPERATOR_ATTRIBUTION',
    selection_reason='Generic Press Release title contains a serious safety event whose listed-entity attribution is incomplete.',
    facts=[fact(2,'The issuer reports an explosion on 13 December at Chinakuri No. 3, described as an auctioned mine within the ECL area, with rescue and ventilation work continuing.'),
           fact(2,'Approximately 50 workers were believed underground in a preliminary expert assessment. CIL and subsidiary teams were supporting rescue efforts.')],
    change='Open a safety-event record with separate operator and financial-liability attribution. Rescue participation and geographic location do not establish ownership or liability.',
    do_not_infer='The preliminary count is not a confirmed fatality count. Do not assign mine losses or legal liability to CIL without operator evidence.',
    prior_state='No prior project decision was established in the bounded local search.',
    next_observables=['Verified rescue and casualty outcome from the authority or issuer.', 'Mine operator and leaseholder identity, safety findings and any operating prohibition.', 'Attributable compensation, output interruption and financial liabilities if established.'],
    gate='Escalate financial review only after entity exposure is evidenced. Human and safety outcomes remain important independently of the stock case.',
    unresolved=['Confirmed final worker outcome.', 'Mine operator, ownership and financial attribution.', 'Shutdown duration and economic effect.']),

  dict(i=142, question='Has the contractor dispute become an established cash obligation?',
    mechanism='counterparty_claim_to_possible_cash_outflow', direction='adverse_contingent', stage='CLAIM_RECEIVED_AND_DISPUTED',
    disposition='WATCH_QUANTIFIED_LEGAL_CLAIM',
    selection_reason='Quantified legal exposure warrants an original review rather than a generic negative label.',
    facts=[fact(1,'GPPL received an email on 12 December from the Micro and Small Enterprises Facilitation Council concerning an MSME contractor\'s ₹298.25 million claim. The company disputes the amount and intends to respond.')],
    change='Retain the ₹29.825 crore claim as a contingent legal exposure. No adjudicated liability or paid cash is shown.',
    do_not_infer='A claim is not an award, provision or settlement. Investment materiality relative to company scale is not established in this bounded review.',
    prior_state='No prior project decision was established in the bounded local search.',
    next_observables=['Response and legal grounds.', 'Council or court determination, settlement and any appeal.', 'Provision, cash payment and disclosure of recoveries.'],
    gate='Update the cash scenario only when the amount and likelihood are supportable. No automatic valuation subtraction.',
    unresolved=['Underlying contract merits.', 'Adjudicated amount and timing.', 'Materiality denominator.']),

  dict(i=183, question='Does the announced debt repayment establish a fully unlevered company or only a narrower borrowing closure?',
    mechanism='debt_repayment_to_financing_flexibility', direction='positive_scoped', stage='BANK_FI_TERM_LOANS_REPORTED_REPAID',
    disposition='VERIFY_REMAINING_CLAIMS_AND_CASH_AFTER_TERM_LOAN_CLOSURE',
    selection_reason='The debt-free headline needs a precise obligation boundary and a prior cash comparison.',
    facts=[fact(1,'Lancer reports repayment of all outstanding fund-based term loans from banks and financial institutions on a consolidated basis, with no such term loans outstanding on 14 December.')],
    change='Record closure of the stated bank/FI term-loan category. The filing does not remove all financial obligations or establish the source of final repayment.',
    do_not_infer='Do not extend the statement to leases, working-capital facilities, trade dues or every subsidiary obligation.',
    prior_state='No prior project recommendation was established. The 6 November signed consolidated results provide a bounded September baseline.',
    prior_refs=[{'path':'LANCER-2026-11-06-results.pdf','pages':[8,10],'role':'consolidated balance sheet and cash flow, visually reviewed'}],
    prior_primary_findings=['At 30 September, consolidated borrowings total ₹6.8615 crore, lease liabilities ₹0.9426 crore and cash equivalents ₹23.5963 crore. These are September balances, not a December roll-forward.',
      'H1 CFO is ₹21.9183 crore and net cash reductions in current and non-current borrowings sum to ₹21.4317 crore. This supports historical repayment capacity but does not identify the final December payment or establish recurring cash. The comparison column is the March full year, not year-ago H1.'],
    next_observables=['December consolidated borrowing and lease balances by category.', 'Amount and funding source of final term-loan repayments.', 'Cash retained after repayment, working-capital use and future interest savings.'],
    gate='Treat leverage reduction as stronger evidence only when the complete debt and cash bridge reconciles. No investment upgrade from the label alone.',
    unresolved=['Final repayment amount and source.', 'Current residual obligations and cash.', 'Current-security identifier reconciliation for any price join.']),

  dict(i=186, question='How much fresh cash arrived on warrant conversion, and what equity claim was issued for it?',
    mechanism='equity_financing_to_cash_and_dilution', direction='mixed', stage='CASH_RECEIVED_SHARES_ALLOTTED',
    disposition='RECORD_FUNDING_RECEIPT_AND_DILUTION_MONITOR_USE',
    selection_reason='Allotment contains a cash event that must be separated from the original whole-warrant issue amount.',
    facts=[fact(3,'Conversion of 13.2 million warrants allots 13.2 million shares. The table reports ₹28.71 crore received, representing the remaining 75% of issue price.'),
           fact(5,'The full issue value is ₹38.28 crore at ₹29 per warrant. No warrants remain in this block. Total shares rise from 291,859,323 to 305,059,323, including unchanged 39,798,999 partly paid shares.')],
    change='The funding-receipt stage is supported, alongside dilution. Fresh cash is ₹28.71 crore, not the whole ₹38.28 crore issue value.',
    do_not_infer='Cash from financing is not operating cash generation. Paid-up rupee capital cannot be divided by face value to infer total share count when partly paid shares exist.',
    prior_state='The current original refers to warrants allotted on 5 September 2025. That earlier original was not independently acquired in this pass.',
    next_observables=['Use and retained balance of the received cash.', 'Subsequent full and partly paid share reconciliation.', 'Operating returns and cash earned on deployed proceeds.'],
    gate='Evaluate per-share benefits after cash deployment. Allotment completion alone does not prove economic value creation.',
    unresolved=['Deployment and return on new funds.', 'Whether all stated proceeds remain available.', 'No new valuation or return forecast.']),

  dict(i=25, question='Has the QIP moved from approval to cash actually raised?',
    mechanism='equity_financing_process', direction='mixed_unpriced', stage='ISSUE_OPEN_FLOOR_PRICE_SET',
    disposition='WAIT_FOR_FINAL_PRICE_ALLOTMENT_AND_RECEIPT',
    selection_reason='Financing announcement needs a process stage, especially because related rows can duplicate the same event.',
    facts=[fact(1,'CGCL opens its QIP on 14 December and adopts a preliminary placement document. Floor price is ₹225.59 per share with a permitted discount of up to 5%.'),
           fact(1,'Final issue price will be determined with the book-running lead manager. This original does not establish final share count, allottees or received proceeds.')],
    change='Advance the financing process to issue opening, with final economics and cash unresolved.',
    do_not_infer='Opening, a floor price and regulatory permission do not establish completion or proceeds received.',
    prior_state='The filing refers to 14 October board and 15 November shareholder approvals. Those originals were not separately reviewed. Related feed rows 24 and 27 remain independently unreviewed.',
    next_observables=['Final price, discount and allocation.', 'Shares allotted and cash proceeds received net of fees.', 'Capital ratios, deployment and returns relative to dilution.'],
    gate='Reassess only after final funding economics and use are disclosed. No current price comparison while the identifier join remains unresolved.',
    unresolved=['Final issue price and size.', 'Actual receipt and costs.', 'Current-security identifier reconciliation.']),

  dict(i=23, question='Does the buyer independently corroborate the Elgi land sale\'s settlement, and what remains to earn returns?',
    mechanism='cross_issuer_asset_transfer_and_future_capacity', direction='mixed', stage='LAND_PURCHASE_CASH_SETTLED_HOSPITAL_PLANNED',
    disposition='CORROBORATE_ELGI_GROSS_SETTLEMENT_WATCH_BUYER_CAPEX',
    selection_reason='Counterparty original can close a real settlement evidence gap and reveal the buyer\'s remaining capital task.',
    facts=[fact(1,'Apollo executed a 14 December sale deed for approximately 3.25 acres of freehold land on Tiruchy Road, Coimbatore from Elgi Rubber, for ₹172.25 crore excluding duties and incidental charges. It plans a 500-bed hospital.'),
           fact(2,'Annex A states full and final cash settlement was paid and no further consideration remains payable. Seller is not a related party.')],
    change='Corroborate the seller\'s gross transaction settlement with a distinct buyer disclosure. For Apollo, land acquisition is complete while hospital commissioning remains prospective.',
    do_not_infer='Full gross settlement does not quantify Elgi\'s newly received cash net of prior advances, tax or debt repayment. Planned beds are not commissioned capacity.',
    prior_state='Linked to the previous pass\'s Elgi 14 December sale disclosure by date, property, acreage, buyer, seller and consideration. The Elgi agent owns seller net-cash and debt follow-through.',
    linked_event={'symbol':'ELGIRUBCO','feed_row_index':103,'link_status':'PROPERTY_DATE_COUNTERPARTY_CONSIDERATION_MATCH','economic_role':'seller','net_cash_or_debt_use_closed':False},
    next_observables=['Elgi\'s net incremental sale cash, prior advance reconciliation and actual debt settlement.', 'Apollo\'s total hospital capex, funding, approvals and commissioning timeline.', 'Occupancy, unit economics and cash returns after commissioning.'],
    gate='Close the gross consideration-payment question only. Keep seller cash-use and buyer hospital-return gates open.',
    unresolved=['Seller net cash and actual debt use.', 'Hospital completion cost and timing.', 'Feed-to-current-security identity mapping.']),

  dict(i=63, question='Does the last-mile business transfer create external cash or change group ownership?',
    mechanism='intragroup_business_reorganization', direction='unresolved_economics', stage='BOARD_APPROVAL_TO_EXECUTE_TRANSFER',
    disposition='CLASSIFY_INTERNAL_REORGANIZATION_WAIT_FOR_EFFECT',
    selection_reason='Sale/transfer language can be mistaken for external asset monetization without reading the buyer and control.',
    facts=[fact(1,'The board approves execution of a business transfer agreement for the Last Mile Delivery Business to wholly owned Delhivery InCity Services as a going concern on a slump-sale basis.'),
           fact(2,'Consideration is to be based on independent valuation. Group ultimate beneficial ownership and economic control do not change. This original does not state the price or cash settlement.')],
    change='Track board approval and subsequent execution as an internal organizational change.',
    do_not_infer='A transfer to a wholly owned subsidiary is not third-party asset monetization or new consolidated cash.',
    prior_state='No prior project decision was established in the bounded local search. The body describes the agreement as to be executed, so the cover\'s execution wording is not treated as settlement proof.',
    next_observables=['Executed agreement and effective date.', 'Business, employee, customer, debt and cash allocation between entities.', 'Tax, compliance cost and operational efficiency actually achieved.'],
    gate='Upgrade economic significance only when an observable group-level cost, cash or customer outcome emerges.',
    unresolved=['Final consideration and completion.', 'Tax and operating benefit.', 'Consolidated cash-flow effect.']),

  dict(i=275, question='How much of the large order is incremental, and what must convert into owner cash?',
    mechanism='customer_order_to_backlog_to_cash', direction='positive_conditional', stage='DEFINITIVE_ORDER_PARTLY_PREEXISTING',
    disposition='WATCH_INCREMENTAL_ORDER_EXECUTION_AND_CASH',
    selection_reason='Large customer order with an explicit pre-existing component provides a useful new-versus-old backlog test.',
    facts=[fact(2,'Black Box reports an order exceeding US$500 million for a US hyperscaler program. About US$200 million had already been included in backlog under interim authorizations, while over US$300 million is additional business.'),
           fact(2,'Execution is planned over 24 to 36 months. Customer is not named. The filing references H1 FY27 backlog of US$1.04 billion.')],
    change='Record the incremental component separately from conversion of pre-existing interim orders into definitive business.',
    do_not_infer='Do not add the whole US$500 million to prior backlog or book it as immediate revenue. Net current backlog needs intervening burn, cancellations and other orders.',
    prior_state='The current original establishes its own prior-backlog component. A full prior investment thesis or independent customer confirmation was not established in this pass.',
    next_observables=['Milestone acceptance, billing, revenue recognized and cash collected.', 'Margins, project working capital, guarantees and capital spending.', 'Backlog roll-forward and customer concentration.'],
    gate='Promote economic confidence only after profitable cash conversion. No revenue or valuation uplift is assigned from the headline.',
    unresolved=['Customer identity and contract terms.', 'Margins, cash schedule and working-capital funding.', 'Current-security identifier reconciliation.']),

  dict(i=252, question='Does a named-bank agreement establish a measurable customer or earnings outcome?',
    mechanism='software_customer_contract_to_adoption', direction='positive_unquantified', stage='SUPPLIER_REPORTS_AGREEMENT_IMPLEMENTATION_PENDING',
    disposition='WATCH_CUSTOMER_IMPLEMENTATION_AND_ECONOMICS',
    selection_reason='Named customer is useful evidence, but a platform claim without commercial terms needs an outcome gate.',
    facts=[fact(2,'Veefin reports an agreement with Lloyds Bank plc to implement an asset-distribution platform supporting the bank\'s originate-to-distribute strategy. The platform is intended to allocate eligible trade-finance assets across participating institutions.')],
    change='Record a supplier-reported named-customer agreement and define implementation and use as the next evidence.',
    do_not_infer='No disclosed contract value, fees, margin, go-live date or collections supports an earnings uplift. Software provision does not establish that Veefin assumes the bank\'s credit exposure.',
    prior_state='No prior project decision was established. The bounded search returned no retained customer-origin original. Requested customer-domain restrictions were not respected by all returned results, so no comprehensive customer-site coverage is claimed.',
    corroboration_search_path='lloyds-customer-confirmation-search.json',
    next_observables=['Bank confirmation or implementation acceptance.', 'Go-live and measurable active distribution usage.', 'Contract revenue, renewals, collection and delivery cost.'],
    gate='Keep an unquantified customer watch until implementation and commercial outcomes are measurable.',
    unresolved=['Customer-side corroboration.', 'Commercial terms and timing.', 'Measured adoption and economic value.']),

  dict(i=148, question='Did tax proceedings end, and does the disclosure establish cash or profit?',
    mechanism='legal_risk_relief', direction='positive_scoped', stage='ISSUER_REPORTS_DEMAND_DROPPED',
    disposition='RECORD_REPORTED_RELIEF_NO_CASH_UPLIFT',
    selection_reason='Generic General Updates title contains favorable legal relief, balancing the scan\'s negative findings.',
    facts=[fact(1,'Nureca reports receipt of an order concerning the FY2022-23 tax notice. The issuer says its reply was accepted, the entire proposed demand dropped and the section 73 proceedings concluded favorably with no adverse financial implication.')],
    change='Record reported resolution of the specified proceedings. Relief from a proposed demand is not new operating cash.',
    do_not_infer='No demand amount, refund, provision reversal, underlying order or appeal status is established by this one-page issuer letter.',
    prior_state='No prior project decision or original demand was established in the bounded local search.',
    next_observables=['Underlying order and quantified demand if disclosed.', 'Any provision reversal, refund cash or appeal.', 'Subsequent audited treatment of the resolved matter.'],
    gate='Close the issuer-reported proceeding status only, retaining the distinction from independent legal finality or realized cash.',
    unresolved=['Demand amount and underlying order.', 'Appeal status and accounting effect.', 'Current observed trading series is BE, not EQ.']),
]

def write_json(name, value):
    (ROOT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def finalise_review(d):
    row=FEED[d.pop('i')]
    i=next(i for i,r in enumerate(FEED) if r['seq_id']==row['seq_id'])
    source_id=row['symbol']+'-'+row['seq_id']
    receipt=json.loads((ROOT/(source_id+'-receipt.json')).read_text())
    identity=IDENTITY[row['symbol']]['bhavcopy_records']
    assert len(identity)==1
    current=identity[0]
    mismatch=row['sm_isin']!=current['isin']
    identity_status='FEED_CURRENT_ISIN_MISMATCH_UNRESOLVED' if mismatch else ('MATCHED_ISIN_CURRENT_SERIES_BE' if current['series']=='BE' else 'MATCHED_ISIN_CURRENT_SERIES_EQ')
    original=ROOT/receipt['path']
    assert digest(original)==receipt['sha256']
    report_path=source_id+'-review.md'
    rec=dict(review_id='breadth-2026-12-14-'+row['seq_id'],seq_id=row['seq_id'],row_index_zero_based=i,
        symbol=row['symbol'],issuer_name=row['sm_name'],feed_isin=row['sm_isin'],
        observed_current_isin=current['isin'],observed_series=current['series'],identity_linkage_status=identity_status,
        identity_source='selected-identity-cross-check.json',current_price_join_performed=False,
        identity_note='Current identity is an observation from the exact 14 Dec final bhavcopy, not a corporate-action reconciliation or a symbol-only price join. No current valuation is attached.',
        feed_sha256=FEED_SHA,raw_row_sha256=row_hash(row),raw_row_hash_recipe=ROW_HASH_RECIPE,
        publication_time_as_reported=row['an_dt'],publication_timezone='Asia/Kolkata',exchange_dissemination_as_reported=row.get('exchdisstime'),
        original_url=receipt['requested_url'],original_sha256=receipt['sha256'],original_bytes=receipt['bytes'],
        captured_at_utc=receipt['captured_at_utc'],reviewed_at_utc=NOW,original_path=receipt['path'],
        original_receipt_path=source_id+'-receipt.json',report_path=report_path,source_status='ORIGINAL_REVIEWED',
        review_scope='Specified event in issuer original. Does not verify all issuer assertions, entire company, financial legality or trade readiness.',
        voice_summary_used=False,current_price=None,current_valuation=None,expected_return=None,recommendation_promotion=False,
        **d)
    rec['reviewed_pages']=list(range(1,receipt['pdf_pages']+1))
    rec['visual_verification_pages']={'PETRONET':[1],'APOLLOHOSP':[2],'ATL':[3,5]}.get(row['symbol'],[])
    if row['symbol']=='APOLLOHOSP': rec['pdf_printed_isin']='INE437A01024'
    for prior in rec.get('prior_refs',[]):
        p=ROOT/prior['path']
        prior['sha256']=digest(p)
        matching=ROOT/(p.stem+'-receipt.json')
        if matching.exists():
            pr=json.loads(matching.read_text())
            prior['source_url']=pr['requested_url']
            prior['captured_at_utc']=pr['captured_at_utc']
    lines=[f"# {rec['symbol']}: {rec['question']}", '', f"**Event stage:** {rec['stage']}. **Disposition:** {rec['disposition']}.", '',
      '## Evidence and decision', '']
    lines += [f"- Page {f['page']}: {f['text']}" for f in rec['facts']]
    lines += ['', '**What changes:** '+rec['change'], '', '**Interpretation limit:** '+rec['do_not_infer'], '',
      '## Prior state and next outcome', '', rec['prior_state'], '']
    lines += ['- '+x for x in rec.get('prior_primary_findings',[])]
    if rec.get('prior_primary_findings'): lines+=['']
    lines += ['- '+x for x in rec['next_observables']]
    lines += ['', '**Decision gate:** '+rec['gate'], '', '**Still unresolved:** '+' '.join(rec['unresolved']), '',
      '## Identity and source custody', '',
      f"Feed {rec['feed_isin']}. Observed current {rec['observed_current_isin']} / {rec['observed_series']}. Status: {rec['identity_linkage_status']}. No current price or valuation join.", '',
      f"[Original filing]({rec['original_url']}), pages {', '.join(map(str,rec['reviewed_pages']))}. Original `{rec['original_path']}`. SHA256 `{rec['original_sha256']}`.", '',
      f"Exchange publication {rec['publication_time_as_reported']} IST. Captured {rec['captured_at_utc']}. Review finalized {rec['reviewed_at_utc']}.", '',
      f"Retained feed `{rec['feed_sha256']}`, sequence `{rec['seq_id']}`, raw row `{rec['raw_row_sha256']}`. Full canonical row hash recipe is recorded in `reviews.json`. Metadata and voice summary are not evidence for the economic findings."]
    if rec.get('prior_refs'):
        lines+=['','Prior supporting records:']+['- `'+p['path']+'`'+(' pages '+', '.join(map(str,p['pages'])) if 'pages' in p else '')+' ('+p['role']+').' for p in rec['prior_refs']]
    (ROOT/report_path).write_text('\n'.join(lines)+'\n')
    return rec

records=[finalise_review(dict(r)) for r in REVIEWS]
write_json('reviews.json',dict(schema_version=1,finalized_at_utc=NOW,feed_sha256=FEED_SHA,raw_row_hash_recipe=ROW_HASH_RECIPE,
    review_count=len(records),current_price_or_valuation_added=False,automatic_recommendation_promotions=0,records=records))
review_by_seq={r['seq_id']:r for r in records}
prior_directory=REPO/'research/integrated/market-transitions-2026-12-14/broad_market'
prior_rows={}
for sym in ['ULTRACEMCO','ASIANENE','SHAKTIPUMP','GABRIEL','ELGIRUBCO','GESHIP','AURIONPRO']:
    p=prior_directory/(sym+'-receipt.json')
    r=json.loads(p.read_text())
    i=r['row_index_zero_based']
    assert FEED[i]['symbol']==sym
    prior_rows[i]={'receipt_path':str(p.relative_to(REPO)),'original_sha256':r['sha256'],'original_url':r['requested_url'],
        'prior_receipt_source_sha256':r['source_response_sha256']}

coverage=[]
for i,row in enumerate(FEED):
    url=row.get('attchmntFile')
    has_url=isinstance(url,str) and url.startswith(('http://','https://'))
    state='ORIGINAL_REVIEWED_THIS_CONTINUATION' if row['seq_id'] in review_by_seq else ('ORIGINAL_REVIEWED_PRIOR_PASS' if i in prior_rows else ('UNREVIEWED_ORIGINAL_URL_AVAILABLE' if has_url else 'UNREVIEWED_NO_ORIGINAL_URL_IN_RECEIVED_ROW'))
    item=dict(row_index_zero_based=i,seq_id=row['seq_id'],symbol=row['symbol'],feed_isin=row['sm_isin'],
        subject_metadata=row['desc'],publication_time_as_reported=row['an_dt'],original_url=url,usable_original_url=has_url,
        raw_row_sha256=row_hash(row),review_status=state,metadata_is_economic_evidence=False)
    if row['seq_id'] in review_by_seq:
        r=review_by_seq[row['seq_id']]
        item.update(review_id=r['review_id'],report_path=r['report_path'],original_sha256=r['original_sha256'],identity_linkage_status=r['identity_linkage_status'])
    if i in prior_rows:item['prior_review']=prior_rows[i]
    coverage.append(item)

counts=dict(Counter(r['review_status'] for r in coverage))
missing=[r for r in coverage if not r['usable_original_url']]
missing_fin=[r for r in missing if r['subject_metadata']=='Clarification - Financial Results']
assert len(coverage)==276 and len(records)==12 and len(prior_rows)==7 and len(missing)==57 and len(missing_fin)==52
assert counts['UNREVIEWED_ORIGINAL_URL_AVAILABLE']==200
coverage_header=dict(schema_version=1,generated_at_utc=NOW,feed_file=FEED_PATH.name,feed_sha256=FEED_SHA,feed_bytes=FEED_PATH.stat().st_size,
    original_response_captured_at_utc='2026-12-14T13:19:42.080102Z',
    scope='Only the retained 276-row response captured at 18:49:42 IST on 14 December. Not a final complete-day feed or NSE/BSE universe. No row outside this response is classified.',
    rows=276,distinct_symbols=len({r['symbol'] for r in FEED}),counts=counts,
    prior_reviewed=7,new_reviewed=12,total_reviewed=19,remaining_unreviewed=257,
    usable_original_urls=219,missing_original_urls=57,missing_financial_clarification_urls=52,
    document_review_coverage_pct=19/276*100,raw_row_hash_recipe=ROW_HASH_RECIPE,
    status_rule='A related issuer or duplicate-looking title does not inherit another original\'s review. Metadata is a routing cue only. Missing URLs are retrieval gaps, not clean findings.',
    rows_detail=coverage)
write_json('coverage.json',coverage_header)
write_json('missing-original-urls.json',dict(feed_sha256=FEED_SHA,counts={'total':57,'financial_results_clarification':52,'other':5},
    interpretation='Financial-clarification rows do not provide the reason or original request. No accounting issue, misstatement or clean bill of health is inferred.',rows=missing))
groups=defaultdict(list)
for r in coverage:groups[r['subject_metadata']].append(r)
write_json('metadata-groups.json',dict(feed_sha256=FEED_SHA,classification_basis='Exact received desc field only, not an economic classifier. Parent reuses existing company_change_news.route for economic routing.',
    groups=[{'subject_metadata':s,'count':len(v),'status_counts':dict(Counter(r['review_status'] for r in v)),'rows':v} for s,v in sorted(groups.items(),key=lambda x:(-len(x[1]),x[0]))]))

priority=[r for r in records if r['symbol'] in {'PETRONET','APOLLOHOSP','ATL','BBOX','LANCER'}]
summary=['# Broader discovery from the retained 14 December announcement response','',
  'The objective is a repeatable system that distinguishes new economic information, prior knowledge, process progress and unknowns. This pass reviewed 12 additional originals across adverse operations, supply, legal exposure, capital, internal transfers and customer contracts. Selection was a balanced judgmental sample, not random sampling or a market ranking. It does not add a priced buy recommendation.','',
  '## Coverage','',
  '| Received rows | Prior originals reviewed | New originals reviewed | Still unreviewed with URL | Missing original URL |','|---:|---:|---:|---:|---:|',
  '| 276 | 7 | 12 | 200 | 57 |','',
  'This is 19 reviewed rows out of 276, or 6.88%. All 276 metadata records are retained and grouped by their received subject. The remaining 257 are explicitly unreviewed. Of 57 missing URLs, 52 are financial-results clarification requests without the request grounds. The other five are AJAXENGG, FACT, SPORTKING, KRBL and HPL query rows. None is treated as evidence of a clean or defective company.','',
  'The response was captured at 18:49:42 IST and contains publications from 02:56:10 through 18:48:29 IST. Coverage does not extend beyond the received response. Related CGCL rows and other issuer repeats do not inherit original-review status.','',
  '## What changes','',
  '| Company | Economic distinction | Next observable |', '|---|---|---|']
for r in records:
    summary.append('| '+r['symbol']+' | '+r['change'].replace('|','/')+' | '+r['next_observables'][0].replace('|','/')+' |')
summary += ['', '## Prior knowledge and system lessons','',
  '- Petronet\'s dated November case already knew the vessel claims, low lease cash and capital-allocation problem. Only the new 2027 contracted supply cut advances this event watch. Old information is not counted as discovery.',
  '- Apollo and Elgi create a useful cross-company settlement check. Gross consideration payment is supported by both counterparties, while the seller\'s net cash and debt use remain separate questions.',
  '- Financing and contract stages differ. ATL received cash and issued shares. CGCL opened an issue. Black Box partly formalized existing backlog. Veefin reported a contract without disclosed commercial economics.',
  '- Adverse evidence receives explicit attention. An airline recovery claim, preliminary mine-rescue report and disputed contractor claim each retain their unresolved economic and attribution limits.',
  '- Each record names the next observable outcome and the evidence that could change the decision. These are monitoring gates, not predictions or scheduled jobs. No monitoring automation was created.',
  '', '## Identity and verification limits','',
  '| Symbol | Feed ISIN | Observed 14 Dec identity | Linkage status |','|---|---|---|---|']
for r in records:
    if r['identity_linkage_status']!='MATCHED_ISIN_CURRENT_SERIES_EQ':
        summary.append(f"| {r['symbol']} | {r['feed_isin']} | {r['observed_current_isin']} / {r['observed_series']} | {r['identity_linkage_status']} |")
summary += ['',
  'The four ISIN mismatches remain unresolved for automatic security joins. Apollo\'s printed current ISIN agrees with the final bhavcopy, but the original feed value is preserved. Nureca was observed in BE. No price, fair value or forecast is attached to these records. A document review is not a reconciliation of current security identity.',
  '', '## Evidence package','',
  '- `reviews.json` contains 12 full source-bound reviews with exact row hashes, source hashes, capture/review clocks, page support and decision gates.',
  '- Each review has its own Markdown report alongside its unchanged original, extraction and acquisition receipt.',
  '- `coverage.json` and `metadata-groups.json` account for all 276 received rows. `missing-original-urls.json` separately lists the 52 unavailable clarification originals and five other gaps.',
  '- Three historical primary PDFs support bounded Petronet and Lancer comparisons. The exact prior Petronet decision and report are captured from a known Git commit, with receipts.',
  '- `source-manifest.json` records custody hashes. Facts are attributed to the issuer originals. Inference, current unknowns and prior knowledge remain separate.',
  '', 'Source count and review coverage demonstrate process progress only. Investment advantage requires subsequent observable outcomes and honest evaluation of decisions, including misses and false alarms. This pass does not establish predictive performance.']
(ROOT/'README.md').write_text('\n'.join(summary)+'\n')

manifest=[]
for p in sorted(ROOT.iterdir()):
    if not p.is_file() or p.name=='source-manifest.json': continue
    manifest.append(dict(path=p.name,bytes=p.stat().st_size,sha256=digest(p),
        role=('primary_original' if p.suffix=='.pdf' else 'derived_visual_verification' if p.suffix=='.png' else 'retained_feed' if p.name==FEED_PATH.name else 'review_or_receipt_or_reproduction_code')))
manifest_doc = dict(generated_at_utc=NOW,feed_sha256=FEED_SHA,files=manifest)
if (ROOT/'source-manifest.json').exists():
    prior_manifest = json.loads((ROOT/'source-manifest.json').read_text())
    for key in ('updated_at_utc', 'derived_format_update', 'reproduction_helper_update'):
        if key in prior_manifest:
            manifest_doc[key] = prior_manifest[key]
write_json('source-manifest.json',manifest_doc)
print(json.dumps({'new_reviews':len(records),'coverage_counts':counts,'missing_urls':len(missing),'manifest_files':len(manifest)},indent=2))
