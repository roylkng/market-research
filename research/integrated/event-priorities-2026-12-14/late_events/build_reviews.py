from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
FEED = ROOT.parent / 'fresh_snapshot/announcements-2026-12-14-late.json'

CASES = {
 '106886669': {
  'question': 'Does the NVIDIA agreement establish funded AI infrastructure, and who supplies the capital?',
  'mechanism': 'AI_demand_to_compute_capacity_to_customer_cash',
  'direction': 'funded_expansion_with_capital_intensity',
  'stage': 'AGREEMENTS_SIGNED_AND_SHARES_ALLOTTED',
  'disposition': 'PRIORITY_CUSTOMER_CONTRACT_AND_CAPITAL_RETURN_DILIGENCE',
  'economic_event_key': 'LT-LTNCOMPUTE-NVIDIA-2026-12-14-SUBSCRIPTIONS',
  'facts': [
   {'page': 1, 'text': 'Vyoma.AI, its subsidiary LTN Compute and NVIDIA executed subscription and shareholder agreements on 14 December. Shares were allotted.'},
   {'page': 2, 'text': 'NVIDIA subscribed cash of INR 218.60 crore for 2,186 shares and holds 14.04% of LTN Compute.'},
   {'page': 3, 'text': 'Vyoma subscribed INR 1,238.50 crore for 12,385 additional shares and holds 85.96%. Vyoma retains majority board appointment rights.'},
   {'page': 4, 'text': 'Management expects the investment to support AI compute infrastructure for hyperscalers, enterprises, neoclouds and frontier laboratories.'}],
  'change': 'A completed equity funding step is stronger than a non-binding technology memorandum. The issuer still supplies most of the newly disclosed capital.',
  'do_not_infer': 'NVIDIA participation does not establish customer bookings, installed capacity, utilization, project profitability or attractive value for listed L&T shareholders. The subsidiary funding amounts are not L&T operating income.',
  'prior_state': 'This bounded pass has not reconciled the complete prior AI project timeline. It records the dated completed subscriptions without claiming the AI strategy itself is new.',
  'next_observables': ['Customer commitments, contracted revenue duration and counterparty credit.', 'Commissioned capacity, power availability and total project funding including debt.', 'GPU replacement economics, operating utilization and cash return on all committed capital.'],
  'gate': 'Build project economics and listed-parent materiality before any price-based investment judgment.',
  'unresolved': ['Capex schedule and debt funding.', 'Customer offtake and pricing.', 'Returns relative to total project capital and current L&T valuation.'],
  'reviewed_pages': [1,2,3,4], 'visual_verification_pages': [2,3]
 },
 '106886676': {
  'question': 'Does a reported change in LPG connection policy create measurable incremental demand for composite cylinders?',
  'mechanism': 'energy_supply_restriction_to_policy_to_cylinder_procurement',
  'direction': 'potential_positive_policy_exposure_uncontracted',
  'stage': 'ISSUER_REPORTS_POLICY_CHANGE_NO_COMPANY_ORDER_DISCLOSED',
  'disposition': 'PRIORITY_VERIFY_POLICY_AND_OMC_PROCUREMENT',
  'economic_event_key': 'TIMETECHNO-COMPOSITE-LPG-POLICY-2026-12-12',
  'facts': [
   {'page': 1, 'text': 'Time Technoplast cites a 12 December ministry communication permitting PSU oil marketers to resume new domestic LPG connections through 10kg composite cylinders under a security-deposit model.'},
   {'page': 1, 'text': 'The issuer describes market-priced unsubsidized LPG, 5% GST on domestic refills and approximately five lakh pending applications, the latter attributed to public information.'},
   {'page': 2, 'text': 'Management positions its existing manufacturing capability and OMC relationships as beneficiaries. The filing states no new company order, price or allocation.'}],
  'change': 'Add an indirect beneficiary of the energy supply disruption to the discovery queue. This is a policy and procurement hypothesis with an explicit original-policy evidence gap.',
  'do_not_infer': 'Pending applications are not company orders or guaranteed market share. The actual ministry communication was not obtained. Issuer descriptions of exclusivity and safety are not independently verified legal or technical conclusions.',
  'prior_state': 'An official PIB release dated 18 August already described composite cylinders in the Free Trade LPG category while domestic connections were restricted. The product itself is not newly invented by this disclosure.',
  'prior_refs': [{'source_url': 'https://www.pib.gov.in/PressReleasePage.aspx?PRID=2300937&lang=2&reg=48', 'role': 'Official pre-event product and restricted-domestic-connection context, web-read in this pass.'}],
  'next_observables': ['Original ministry circular and OMC implementation conditions.', 'OMC tenders, awarded cylinder volumes, competing suppliers and realization per unit.', 'Existing usable capacity, incremental capex, gross margin and working-capital cash.'],
  'gate': 'Verify the primary policy and procurement opportunity before assigning incremental earnings. No demand forecast from application counts.',
  'unresolved': ['Original 12 December ministry document.', 'Allocation and competitive market share.', 'Margin and cash conversion of any future award.'],
  'reviewed_pages': [1,2], 'visual_verification_pages': []
 },
 '106886618': {
  'question': 'How much battery capacity was actually commissioned, and is the full FDRE project commercially operating?',
  'mechanism': 'contracted_storage_project_to_commissioning_to_billing',
  'direction': 'positive_execution_step_remaining_project_risk',
  'stage': 'PARTIAL_BESS_COMMISSIONED_COD_SCHEDULED',
  'disposition': 'WATCH_COD_BILLING_AND_COMPLETE_PROJECT_DELIVERY',
  'economic_event_key': 'ACME-HYBRID-URJA-NHPC-BESS-2026-12-14',
  'facts': [
   {'page': 1, 'text': 'Wholly owned ACME Hybrid Urja commissioned additional discharge capacity of 25.59 MW / 102.36 MWh on 14 December. Installed energy capacity for this increment is 120.36 MWh.'},
   {'page': 1, 'text': 'Cumulative commissioned discharge capacity is 89.37 MW / 357.48 MWh, against a 280 MW / 1,120 MWh BESS component. Cumulative installed energy capacity is 420.36 MWh.'},
   {'page': 1, 'text': 'Only the BESS component has been commissioned. The filing gives 16 December 2026 as COD and identifies an existing NHPC PPA.'}],
  'change': 'Add a physical project-delivery milestone. It advances execution beyond awards and groundbreaking, with commercial start still prospective at this review.',
  'do_not_infer': 'Installed MWh and discharge MWh are different measures. Partial BESS commissioning does not establish full FDRE-project commissioning, realized billing or economic returns.',
  'prior_state': 'The issuer explicitly continues its 26 November disclosure. This pass records only the new increment and does not add the cumulative total again as new capacity.',
  'next_observables': ['COD confirmation after 16 December and actual contracted billing.', 'Remaining BESS and complete FDRE project delivery.', 'Debt service, project receivables and realized cash generation.'],
  'gate': 'Advance from commissioning watch only when commercial delivery and contracted cash can be checked.',
  'unresolved': ['Actual COD and invoicing.', 'Whole-project completion and performance.', 'Current equity valuation and project-level cash return.'],
  'reviewed_pages': [1], 'visual_verification_pages': [1]
 },
 '106886712': {
  'question': 'Is the security release a new debt repayment or a later consequence of an earlier redemption?',
  'mechanism': 'debt_redemption_to_collateral_release',
  'direction': 'balance_sheet_follow_through',
  'stage': 'EXCESS_SECURITY_RELEASED_AFTER_PRIOR_REDEMPTION',
  'disposition': 'CLOSE_COLLATERAL_RELEASE_FACT_RETAIN_DEBT_FUNDING_CONTEXT',
  'economic_event_key': 'MANKIND-SERIES2-REDEMPTION-SECURITY-RELEASE-2026',
  'facts': [
   {'page': 1, 'text': 'The filing refers to the 16 October intimation of Series 2 NCD redemption, ISIN INE634S07025.'},
   {'page': 1, 'text': 'Following redemption and trustee approval, excess security was released. Security cover for outstanding NCDs is 108%, above the stated contractual minimum 100%, after having exceeded 125%.'}],
  'change': 'Record completed collateral release and its relation to the earlier redemption, without counting another debt repayment.',
  'do_not_infer': 'The filing does not quantify newly available unrestricted cash, the released asset value or the funding source of the October redemption. It is not evidence of a second cash inflow or December debt reduction.',
  'prior_state': 'The earlier redemption is identified by the current primary filing. Its original October document was not separately reread in this bounded pass.',
  'next_observables': ['Remaining debt and collateral by instrument in the next financial disclosure.', 'Funding source and net cash consequences if a broader deleveraging thesis is evaluated.'],
  'gate': 'Keep this as event follow-through, with no automatic company-level upgrade.',
  'unresolved': ['Released collateral value.', 'Unrestricted liquidity and net debt effect beyond the already disclosed redemption.'],
  'reviewed_pages': [1], 'visual_verification_pages': [1]
 },
 '106886586': {
  'question': 'Did the previously agreed ITC Infotech purchase close, and is it new capital for Happiest Minds?',
  'mechanism': 'secondary_share_purchase_to_ownership_change',
  'direction': 'transaction_execution',
  'stage': 'FIRST_TRANCHE_SECONDARY_SHARE_TRANSFER_COMPLETED',
  'disposition': 'CONFIRM_FIRST_TRANCHE_KEEP_REMAINING_COMBINATION_OPEN',
  'economic_event_key': 'ITCI-HMTL-FIRST-TRANCHE-2026-12-14',
  'facts': [{'page': 1, 'text': 'ITC reports that its wholly owned subsidiary ITC Infotech acquired 16,750,229 Happiest Minds shares, representing 11%, from Ashok Soota Medical Research LLP under the previously signed agreement.'}],
  'change': 'Buyer-side confirmation of a completed first-tranche ownership transfer, corroborated by the target company filing 106886593.',
  'do_not_infer': 'This promoter secondary sale is not a fresh equity cash injection into Happiest Minds. The completed 11% tranche does not establish completion of the entire strategic combination or synergies.',
  'prior_state': 'Both current filings refer to the 31 August agreement. They confirm execution, not a newly announced 11% transaction.',
  'next_observables': ['Remaining transaction conditions and tranches.', 'Post-transaction governance, integration costs and realized customer or margin benefits.'],
  'gate': 'Count both issuer filings as one economic transaction. Price, remaining terms and integration economics must be assessed before any trade conclusion.',
  'unresolved': ['Total remaining combination economics and conditions.', 'Realized synergies, integration costs and investment valuation.'],
  'reviewed_pages': [1,2], 'visual_verification_pages': []
 },
 '106886593': {
  'question': 'Does the target confirm the same first-tranche ITC Infotech share purchase?',
  'mechanism': 'secondary_share_purchase_to_ownership_change',
  'direction': 'transaction_execution_corroboration',
  'stage': 'FIRST_TRANCHE_SECONDARY_SHARE_TRANSFER_COMPLETED',
  'disposition': 'CORROBORATE_SAME_TRANSACTION_NO_SECOND_EVENT',
  'economic_event_key': 'ITCI-HMTL-FIRST-TRANCHE-2026-12-14',
  'facts': [{'page': 1, 'text': 'Happiest Minds reports that promoter-group member Ashok Soota Medical Research LLP sold 16,750,229 shares, 11% of paid-up capital, to ITC Infotech on 14 December, completing the first tranche under the 31 August agreement.'}],
  'change': 'Target-side corroboration of the same economic event in ITC filing 106886586. Add one reviewed disclosure but zero second purchase.',
  'do_not_infer': 'A second issuer report does not double transaction size. Seller proceeds are not operating revenue or newly raised cash for the listed target.',
  'prior_state': 'The original agreement was disclosed 31 August and this filing also refers to 2 December. Only first-tranche completion is established here.',
  'next_observables': ['Remaining combination approvals and conditions.', 'Realized integration economics and customer retention.'],
  'gate': 'Link to the shared ITCI-HMTL transaction. Keep subsequent milestones separate from this completed transfer.',
  'unresolved': ['Remaining transaction stages.', 'Valuation and synergy realization.'],
  'reviewed_pages': [1], 'visual_verification_pages': []
 }
}

def digest(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
 rows=json.loads(FEED.read_text())
 recorded=datetime.now(timezone.utc).isoformat()
 finalized=ROOT/'finalized-clock.json'
 if finalized.exists():
  recorded=json.loads(finalized.read_text())['recorded_at_utc']
 else:
  finalized.write_text(json.dumps({'recorded_at_utc':recorded},indent=2)+'\n')
 records=[]
 for index,row in enumerate(rows):
  seq=str(row['seq_id'])
  if seq not in CASES:continue
  case=CASES[seq]
  name=seq+'-'+row['symbol']
  source=ROOT/(name+'.pdf')
  acquisition=ROOT/(name+'.pdf.acquisition.json')
  receipt=json.loads(acquisition.read_text())
  report=ROOT/(name+'-review.md')
  text=['# '+row['symbol']+': '+case['question'],'','Review recorded: '+recorded+'.','',
        'Original: ['+name+'.pdf]('+row['attchmntFile']+'). SHA256 '+digest(source)+'.','',
        '## Source facts','']
  for fact in case['facts']:
   fact['claim_status']='issuer_reported_in_retained_primary_original'
   text.append('- Page '+str(fact['page'])+': '+fact['text'])
  for title,key in [('Change in research state','change'),('Inference boundary','do_not_infer'),('Prior context','prior_state'),('Disposition','disposition'),('Gate','gate')]:
   text.extend(['','## '+title,'',case[key]])
  text.extend(['','## Next observations','']+['- '+v for v in case['next_observables']])
  text.extend(['','## Unresolved','']+['- '+v for v in case['unresolved']])
  text.extend(['','Assisted review of the specified event. No current price join, valuation, return forecast or automatic recommendation. The feed identity is retained without claiming a current security reconciliation.',''])
  report.write_text('\n'.join(text))
  records.append({
   'review_id':'late-2026-12-14-'+seq,'seq_id':seq,'row_index_zero_based':index,
   'symbol':row['symbol'],'issuer_name':row.get('sm_name'),'feed_isin':row['sm_isin'],
   'feed_sha256':digest(FEED),'raw_row_sha256':hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),
   'exchange_dissemination_as_reported':row['exchdisstime'],'publication_timezone':'Asia/Kolkata',
   'original_url':row['attchmntFile'],'original_sha256':digest(source),'original_bytes':source.stat().st_size,
   'captured_at_utc':receipt['captured_at_utc'],'reviewed_at_utc':recorded,
   'original_path':source.name,'original_receipt_path':acquisition.name,'report_path':report.name,
   'source_status':'ORIGINAL_REVIEWED','reviewer':'root_late_event_review',
   'identity_note':'Exact retained feed identity only. No current security or price join.',
   'voice_summary_used':False,'current_price_join_performed':False,'current_price':None,
   'current_valuation':None,'expected_return':None,'recommendation_promotion':False,**case})
 output={'schema_version':1,'finalized_at_utc':recorded,'feed_sha256':digest(FEED),
   'review_count':len(records),'current_price_or_valuation_added':False,'automatic_recommendation_promotions':0,
   'records':records}
 (ROOT/'reviews.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
 print('Finalized',len(records),'reviews at',recorded)

if __name__=='__main__':main()
