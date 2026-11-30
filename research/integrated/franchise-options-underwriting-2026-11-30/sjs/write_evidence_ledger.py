import json,hashlib,datetime
from pathlib import Path
r=Path(__file__).resolve().parent
p=r/'source_captures.json';cap=json.loads(p.read_text())
scopes={
'fy26_annual':('2026-03-31','Financial year. Accounts approved 5 May 2026. First online publication not established.','Selected substantive review only: strategy and leadership pp20-25, capacity/capital allocation pp34-35, governance pp88-89, subsidiary accounts p94, employee attrition p52, consolidated auditor pp306-313 and notes pp342-384. Full annual report not line-by-line reviewed.'),
'h1fy27_ixbrl':('2026-09-30','Results approved 4 November 2026.','Income and balance tables inspected. Aggregation and cash-flow labels do not always map directly to signed PDF. Signed visual and November23 resubmission govern all critical figures.'),
'investor_index':(None,'Live issuer index observed on capture date.','Used for primary document discovery. Listing is not evidence every link was substantively reviewed.'),
'h1fy27_signed':('2026-09-30','Signed/reviewed 4 November 2026.','Critical consolidated income, balance, cash flow and notes pages3-7 read. Balance and cash flow pages visually inspected, key notes transcribed. Review assurance is limited review, not full annual audit.'),
'sjs_results':('2026-09-30','Same bytes as h1fy27_signed.','Custody alias of signed results. Not an independent corroborating source.'),
'sjs_call':('2026-11-05','Issuer earnings call date, first publication not inferred from retrieval.','Read opening financial/operating commentary, capex and buyout, growth-guidance change, customer/program discussion, facility utilization, display unit economics and2031 internal ambition. Management statements are not customer contract verification.'),
'sjs_deck':('2026-11-04','Presentation accompanies November4 results, month labelNovember2026.','Read pp6-17 and capacity/product/capital strategy sections, entity mix and historical acquisition discussion. Financial headlines reconciled to signed statements where material.'),
'sjs_tla_deck':('2026-01-28','Issuer document date.','Read display scope p9 and timeline. Later recovered executed December18filing supplies licence term that this presentation omitted.'),
'nse_share_listing_nov18':('2026-11-18','Listing effective19November2026.','SJS entry pp12-13, 6750shares and distinctive number32249530to32256279. Other companies not reviewed.'),
'display_pune_facility':('2026-10-11','Registered sublease and exchange filing date.','Both pages read, location, targetSeptember2027, machinery65crore, buildingROU16crore,60000sqft, financinginternalaccruals/debt. Fullleasecontract not included.'),
'sept_capital_reconciliation':('2026-09-30','Quarter-end report.','Retained but not substantively transcribed. Exactissuedcounts instead verified throughsignedH1notes,NovemberboardoutcomeandNSElisting. No claim this independently verifiesoptioncount.'),
'sept_shareholding':('2026-09-30','Quarter-end ownership report.','Pages1-7 selectively visually inspected. TableIpp4-5 verifiesissued32249529,outstandingESOP791875,promoter6447781(19.99%),pledged290000(4.5%promoter,0.9%company). Individual pledge contracts and all later shareholder detail not reviewed.'),
'esop_sept3':('2026-09-03','Allotment date.','Retained supporting allotment document. Not needed as separate numerical evidence becauseH1aggregateandNovemberissuedcount govern.'),
'board_nov4':('2026-11-04','Board conclusion and disclosure date.','First threepagesread: shareallotment6750, exactstrikeprices, totalissued32256279, displayequitylimit50crore andintercompanyloanlimit50crore. Embeddedfinancialscan duplicates signedresults.'),
'board_may5':('2026-05-05','Board approval date.','Opening announcementread:26500newoptions,1279.30strike,3-5yearvesting,3.50dividend. Entire appendedfinancialpack not independently rereviewed.'),
'credit_july':('2026-02-24','Actual signed letter date. Filename misleadingly suggestsJuly.','Singlepageissuerletterread. AA-minusratingreaffirmed,outlookchangesStabletoPositive. It is not a rating-notch upgrade.'),
'wpi_acquisition_2023':('2023-07-04','Actual press-release date. URL filename ends03.07.23.','Fullclosingrelease read:239.3crore90.1%purchase,229.8croreupfront,three-yearSpaintechnology/supportagreement, retained9.9%founderstake. Marketingclaims separately scoped.'),
'board_resubmission_nov23':('2026-11-23','Resubmission date, underlyingresults stillNovember4.','Cover expressly says no financial changes, only machine readability. Read keyconsolidatedtables and notes to reconcile originalscan and OCR. It is not an accounting restatement.'),
'icra_feb24':('2026-02-24','Rating rationale date.','Read pp1-6: relationships, acquisition history, liquidity, import/FX/cycle risks. Agency uses issuerdata and is not an independent customer contract audit. Approximate acquisition descriptions differ from exact issuer closing release.'),
'boe_mou_20250916':('2025-09-16','MoU announcement date.','Bothpagesread, six-month mutualexclusivity, feasibility/approvalsconditions and possibleTAA/JV. Superseded fordefinitive stage by executedTLA announcement.'),
'boe_executed_tla_20251218':('2025-12-18','Signed exchange-filing date.','Bothpagesread. Five-yearIndia licence, rights to manufacture/market/sell, essentialcomponents suppliedatmutuallydecidedprices, technicalsupport. Document is primaryissuerfiling onpublisherexchangefilingmirror. Fullcontract/effective-date/renewal/royaltydetails unavailable.')}
for x in cap:
 if x['id']in scopes:
  date,basis,scope=scopes[x['id']];x['document_date']=date;x['document_date_basis']=basis;x['publication_date']=x.get('publication_date',None);x['review_scope']=scope;x['review_status']='RETAINED_SCOPED_REVIEW' if 'not substantively transcribed'not in scope else 'RETAINED_NOT_SUBSTANTIVELY_REVIEWED'
  if x['id']in['esop_sept3','sept_capital_reconciliation']:x['review_status']='RETAINED_NOT_SUBSTANTIVELY_REVIEWED'
  if x['id']=='sjs_results':x['canonical_id']='h1fy27_signed';x['review_status']='DUPLICATE_CUSTODY_ALIAS'
  if x.get('prior_record'):
   x['original_observed_at_utc']=x['prior_record']['observed_at'];x['restoration_note']='Originalpriorbytesreused. Currentinspectionisnotanewsourcepublicationorcapture.'
  data=(r/x['local_path']).read_bytes();assertlen=len(data);assert assertlen==x['bytes'];assert hashlib.sha256(data).hexdigest()==x['sha256']
p.write_text(json.dumps(cap,indent=2)+'\n')
def fact(i,claim,value,unit,source,page,kind='PRIMARY_FACT',caveat=''):
 return {'id':i,'claim':claim,'value':value,'unit':unit,'source_id':source,'page_or_scope':page,'classification':kind,'caveat':caveat}
facts=[
fact('F01','H1 operating revenue',543.726,'INRcrore','h1fy27_signed','p3'),
fact('F02','H1 operating EBITDA excluding allotherincome',158.051,'INRcrore','h1fy27_signed','p3','CALCULATED_FROM_PRIMARY','145.849+1.098-11.546+22.650. Headline169.597includesotherincome.'),
fact('F03','H1 group PAT and parent PAT',[132.746,132.205],'INRcrore','h1fy27_signed','p3'),
fact('F04','Property pretaxgain andnetcashsale',[27.954,49.535],'INRcrore','h1fy27_signed','pp5,7','PRIMARY_FACT','After-taxP&Ladjustment24.17isfrompresentation, cashsale57.8less8.265cashpaidsaletaxequals49.535. Cashandbooktaxdiffer.'),
fact('F05','CFO andcapitalcashpayments',[107.281,48.856],'INRcrore','h1fy27_signed','p5','PRIMARY_FACT','PresentationCFO107.05differs0.231, unexplained. Signedgoverns.'),
fact('F06','Lease repayment andseparatelypaidinterest',[3.875,.421],'INRcrore','h1fy27_signed','p5','PRIMARY_FACT','Mixedclassification. Model8.592annualizedaggregateconservativebound, notassertionrepaymentisfullrent.'),
fact('F07','Cash,currentinvestments,otherbank,currentborrowing',[34.422,305.860,2.421,10.834],'INRcrore','h1fy27_signed','p4'),
fact('F08','Longandshortleasebalances',[6.835,5.887],'INRcrore','h1fy27_signed','p4'),
fact('F09','WPI remaining9.9%purchase',19.922,'INRcrore','h1fy27_signed','p7','PRIMARY_FACT','Complete10August2026. SeptemberNCIzero.'),
fact('F10','Currentissuedshares',32256279,'shares','board_nov4','pp2-3'),
fact('F11','SeptemberoutstandingESOP',791875,'options','sept_shareholding','p4visual'),
fact('F12','Latestpublicfullyissuedsharecount',33041404,'shares','sept_shareholding','p4plusNovemberboardoutcome','CALCULATED_FROM_PRIMARY','32249529+791875=33041404. Novemberexercise6750movesoptionsintoissuedshareswithunchangedtotal. Laterundisclosedforfeiturescouldlowercount.'),
fact('F13','Promotershares,pledgedshares',[6447781,290000],'shares','sept_shareholding','pp4-5visual','PRIMARY_FACT','19.99%ownership,4.5%promoterstakepledged,0.9%company. Pledgepurposeandreleaseconditionsnotestablished.'),
fact('F14','Remainingcashcapexplan',[270,285,131.06],'INRcrore','sjs_call','capexcommentary','MANAGEMENT_CLAIM','FY26-FY28totalincludesmaintenance. Remainingrange138.94-153.94. Existingcapitalcreditorsnotaddedtwice.'),
fact('F15','DisplaymachineryandROU',[65,16],'INRcrore','display_pune_facility','p2'),
fact('F16','Displayexpectedcommercialstart','2027-09','date','display_pune_facility','pp1-2','MANAGEMENT_FORWARD_PLAN'),
fact('F17','Displaylicenceterm',5,'years','boe_executed_tla_20251218','p2','PRIMARY_DISCLOSURE','Exacteffectivedateandrenewaltermsnotinpublicannexure. Late2030expiryonlyiftermstartsatsigning.'),
fact('F18','Displaypriceconsideration','Componentsatmutuallydecidedprices','terms','boe_executed_tla_20251218','p2','PRIMARY_DISCLOSURE','Nopublicseparateroyaltyrateorprofitshare.'),
fact('F19','Display2031internalrevenueambition',[500,700],'INRcrore','sjs_call','closingquestion','MANAGEMENT_ASPIRATION','Notawardedrevenue. Modelrenewalcontingentafter2030.'),
fact('F20','Bondingandglassassetturnclaims',{'bonding':[4,5],'glass':[2,3]},'times','sjs_call','displaycapexquestion','MANAGEMENT_CLAIM','25crorebondingand40croreglass. Componentssum180-245croresalesbeforeinternaloverlap.'),
fact('F21','CoreannualizedandLTMrevenue',[1087.452,1047.379],'INRcrore','h1fy27_signed','p3','CALCULATED_FROM_PRIMARY','TwiceH1versus955.068+543.726-451.415. AnnualizationisnotFY27guidance.'),
fact('F22','FY26fullleasecashandleaseinterest',[7.495,1.745],'INRcrore','fy26_annual','notes13and23','PRIMARY_FACT','Classificationsdifferacrossconsolidation. DonotassumeCFrepaymentlinealwaysexcludesallinterest.'),
fact('F23','Taxcontingenciesandcapitalcommitments',[26.027,45.837],'INRcrore','fy26_annual','note37','PRIMARY_FACT','Contingenciesnotprovenlosses. Capitalcommitmentsincludedwithincashcapexprogram, notaddedagain.'),
fact('F24','FY26SDPLturnoverandPAT',[240.306,34.420],'INRcrore','fy26_annual','p94AOC1','PRIMARY_FACT','NotacquisitionIRR. Subsequentcapitalandworkingcapitalfundedgrowth.'),
fact('F25','FY26WPIturnoverandPAT',[166.896,18.940],'INRcrore','fy26_annual','p94AOC1','PRIMARY_FACT','Subsidiarystandalonefiguresnotidenticaltoacquisition-adjustedconsolidationprofit.'),
fact('F26','FY26majortwocustomersrevenue',[154.604,103.198],'INRcrore','fy26_annual','p382','PRIMARY_FACT','16.19%and10.81%ofgrouprevenue. Namesnotgiveninthistable.'),
fact('F27','MDreappointmentshareholderapprovaldelay','Approved16July2025beyondthree-monthdeadline','governance','fy26_annual','pp88-89','ADVERSE_EVIDENCE','Actualsecretarialauditorobservation. Managementresponsedoesnoterasefact.'),
fact('F28','FY26audittrailstatus','Operatedthroughoutyear,relevanttransactions,notamperingencountered','control','fy26_annual','auditorp310,note47','PRIMARY_AUDITOR_OBSERVATION','Prior-yearrecordsonlytopreservedextentenabled. Historicallimitationnotcurrentmissinglogs.'),
fact('F29','November23resubmission','Machinereadabilityonly,nochangedfinancialfigures','scope','board_resubmission_nov23','cover'),
]
for x in facts:
 # Human-readable prose is in README and sources.md. Numeric machine ledger keeps short source-specific fields.
 pass
external=[{'id':'ROOT_BOE_PRESENTATION','url':'https://www.boevx.com/RessReleasesPDF/IR_PPT_eng211026.pdf','local_path':'../counterparty/originals/boe_interim_presentation_2026.pdf','review_scope':'Read retainedtext pp4-5coststructureandp14Indiaprojectwins. Broaderglobalcompany,notdirectSJSunitmargin. Rootretainscapturemetadata.'},{'id':'ROOT_PRICE','local_path':'../market/selected_prices_20261130.json','review_scope':'OfficialNSE30Novemberclose2169.60providedandretainedbyparent,securitySJS/INE284S01014.'}]
for x in external:
 q=r/x['local_path'];data=q.read_bytes();x['bytes']=len(data);x['sha256']=hashlib.sha256(data).hexdigest()
ledger={'valuation_date':'2026-11-30','scope_warning':'Sourcecustodyisnotsubstantiveverification. See per-source review scopes. Facts,managementaspirationsandanalystassumptionsareseparate.','facts':facts,'external_canonical_sources':external,'original_source_manifest':'source_captures.json','model_assumptions':'assumptions.json'}
(r/'evidence_ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
lines=['# SJS source and evidence ledger','','All primary originals are retained with SHA256 and byte counts in `source_captures.json`. The hashes show custody, not accuracy or review of every page. First online publication is left unknown unless independently established. Restored originals retain their earlier observation metadata.','','## Sources and substantive review scope','']
for x in cap:
 lines.extend([f"### {x['id']}", '',f"[Original source]({x['url']})",'',f"Document date: {x.get('document_date') or 'Not established'}. {x.get('document_date_basis','')}",'',f"Status: {x.get('review_status','RETAINED_SCOPED_REVIEW')}. {x.get('review_scope','See evidence ledger.')}",'',f"Retained file: `{x['local_path']}`. Bytes: {x['bytes']:,}. SHA256: `{x['sha256']}`.",''])
lines.extend(['## Source limitations that matter','', '- The complete executed BOE contract was not published in the reviewed material. Its signed announcement supplies a five-year term and component-price mechanism. Renewal, minimum volumes, warranty allocation and exact exclusivity scope remain unknown.', '- The TLA original is a signed issuer exchange filing retrieved from a publisher mirror. NSE confirms an agreement announcement on 18 December 2025. The mirror is not being cited as independent journalistic corroboration.', '- The September shareholding PDF is image based. The key option and pledge tables were visually reviewed. Derived OCR failed on several table pages and was not treated as evidence.', '- The original H1 signed statement and machine-readable resubmission agree on critical cash and balance figures. Several OCR readings were corrected by visual inspection before publication.', '- The first restored signed-results copy and the separately downloaded copy have identical hashes. They are one source, not two confirmations.', '- BOE and price originals are canonical parent captures referenced by path and hash in the evidence ledger, not downloaded again.', '- Old file names can misstate dates. The credit letter is February 2026 despite a July-looking URL. The WPI closing release is dated 4 July 2023 despite a 3 July-looking URL.'])
(r/'sources.md').write_text('\n'.join(lines)+'\n')
print('sources',len(cap),'unique original hashes',len({x['sha256']for x in cap}),'facts',len(facts))
