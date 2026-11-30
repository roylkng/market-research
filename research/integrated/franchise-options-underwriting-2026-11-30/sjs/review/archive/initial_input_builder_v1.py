"""Build explicit, inspectable JSON inputs. This is an input writer, not a forecast source."""
import json
from pathlib import Path
from copy import deepcopy
r=Path(__file__).resolve().parent
zeros=[0.0]*10
old_options=1043125-252750-6750
old_proceeds=(1043125*496.10/1e7)-9.138-(6000*263.86+750*327.98)/1e7
old_strike=old_proceeds*1e7/old_options
option_schedule=[300000,300000,183625+6625,9937,9938,0,0,0,0,0]
proceeds=[300000*old_strike/1e7,300000*old_strike/1e7,(183625*old_strike+6625*1279.30)/1e7,9937*1279.30/1e7,9938*1279.30/1e7,0,0,0,0,0]
base={
'id':'measured_adoption',
'description':'Core keeps winning higher content, growth fades from12% to8%. Display scales to230cr byyear5 and500cr byyear10 at modest owner margins. No acquisition assumed.',
'core_growth':[.12]*5+[.08]*5,
'core_ebitda_margin':[.2875,.285,.2825,.28,.28,.2775,.275,.275,.275,.275],
'core_maintenance_pct':.03,
'core_nwc_pct':[.18]*10,
'core_incremental_asset_turns':3.5,
'core_committed_growth_capex':[20,10]+[0]*8,
'display_revenue':[0,35,90,160,230,300,350,400,450,500],
'display_costs':{'purchased_components_pct':.70,'conversion_pct':.08,'royalty_pct':.03,'warranty_pct':.01,'sales_admin_pct':.04,'customer_discount_pct':.02},
'display_fixed_cash_cost':[3,6,7,8,9,9.5,10,10.5,11,11.5],
'display_lease_cash':[.6]+[2.4*1.04**j for j in range(9)],
'display_maintenance_pct':.025,
'display_nwc_pct':.25,
'display_asset_turns':3.5,
'display_committed_capex':[50,15]+[0]*8,
'cash_tax_rate':.2517,
'lease_escalation':.04,
'treasury_yield_pretax':.04,
'dividend_payout':.065,
'one_time_owner_cost':[2]+[0]*9,
'extra_dilution_per_year':0
}
core=deepcopy(base);core.update(id='existing_business_only',description='Counterfactual existing franchise using the same core path. No unbuilt display investment, revenue, lease or startup cost. Useful for isolating option value, not management guidance.',display_revenue=zeros,display_fixed_cash_cost=zeros,display_lease_cash=zeros,display_committed_capex=zeros,one_time_owner_cost=zeros)
strong=deepcopy(base);strong.update(id='capability_compounds',description='Favourable execution:18%core growth for5years then12%, sustained28.75%core EBITDA, display reaches650cr byyear5. Further plant investment and working capital explicitly funded. Optimistic high value-add display mix, not assigned probability.',core_growth=[.18]*5+[.12]*5,core_ebitda_margin=[.2875]*10,display_revenue=[10,100,250,450,650,800,950,1100,1200,1300],display_fixed_cash_cost=[3,7,8,9,10,11,12,13,14,15],display_nwc_pct=.22,display_costs={'purchased_components_pct':.65,'conversion_pct':.09,'royalty_pct':.02,'warranty_pct':.01,'sales_admin_pct':.04,'customer_discount_pct':.02})
down=deepcopy(base);down.update(id='automotive_downturn_display_delay',description='A difficult period: core first-year10%decline, then flat and slow recovery. Core EBITDA compresses22-25%, more cash tied in working capital. Display startslate and earns weak conversion economics.',core_growth=[-.10,0,.04,.06,.06,.07,.07,.07,.07,.07],core_ebitda_margin=[.22,.22,.23,.24,.25,.25,.25,.25,.25,.25],core_nwc_pct=[.25,.25,.24,.23,.22,.22,.22,.22,.22,.22],display_revenue=[0,0,20,50,80,100,120,150,180,200],display_fixed_cash_cost=[4,6,8,9,10,10,10,11,11,12],display_costs={'purchased_components_pct':.74,'conversion_pct':.09,'royalty_pct':.04,'warranty_pct':.02,'sales_admin_pct':.04,'customer_discount_pct':.02},display_nwc_pct=.35,one_time_owner_cost=[10,5]+[0]*8)
fail=deepcopy(down);fail.update(id='funding_break_stress',description='Survival test, not a forecast: core salesfall30%, cash EBITDA12%, customer delaysraise working capitalto35%ofrevenue, committed capex continues and100cr recall/rework/customerclaim paid. No financing rescue invented.',core_growth=[-.30,-.10,0,.03,.05,.05,.05,.05,.05,.05],core_ebitda_margin=[.12,.12,.15,.18,.20,.22,.23,.24,.24,.24],core_nwc_pct=[.35]*10,one_time_owner_cost=[100,20]+[0]*8)
a={
'valuation_date':'2026-11-30',
'financial_snapshot_date':'2026-09-30',
'price':{'close':2169.60,'exchange':'NSE','series':'EQ','isin':'INE284S01014','source':'Official30Nov2026bhavcopy retained by root. Price supplied and verified by parent.'},
'units':'INR crore except exactsharecount andINRper-sharevalues',
'comparison_returns':[.08,.10,.12,.15],
'exit_multiples':[12,18,24,30,36],
'opening_bridge':{
'cash_and_current_investments':34.422+305.860,
'excluded_other_bank_balances':2.421,
'management_net_cash_reconciliation':{'cash':34.422,'investments':305.860,'other_bank':2.421,'borrowings':10.834,'net':331.869},
'holdbacks':{'investment_value_liquidity_haircut_2pct':305.860*.02,'restricted_CSR_proxy':2.420,'borrowings_repaid':10.834,'current_tax_liabilities_settled':14.130,'capital_creditor_proxy_settled':7.029,'legacy_IP_payable_proxy_settled':1.292,'all_current_noncurrent_provisions_reserve':7.867+8.606,'full_contingent_tax_claims_holdback':26.027},
'notes':[
'Signed30Sepbalance, not actual30Novcash. No speculativeOctNovprofit or expenditure bridge. The forward12monthscenarios freeze last disclosedbalance andschedule remaining spending. Information lag is explicit.',
'All other bank balances excluded usingMarchlien disclosures. CSR2.420proxycombinesMarchcashrestricted0.781 plusunspentCSR1.639 subsequently transferred. September precise restricted split is notpubliclyreconciled.',
'Currentfinancialliabilities69.413 are mostly operatingemployee/customerdiscountaccruals. Capitalcreditors7.029 andIPpayable1.292 use last detailedMarchnotes, not a claim of exactSeptsplit.',
'Capitalcreditor7.029 is paidoncehere and removed from remainingplannedcapexallocation. LegacyIPpayable1.292 is reserved separately. No repeatedWPIminoritypurchasecharge.',
'Provisions andfullcontingenttax amounts areconservativecashreserves withnoassumedrelease at exit. They are not alldebts presentlydue or provenlosses. 26.027releaseissensitivity.',
'Currenttax14.130is paidonce here. Futureannualtaxchargesapplyonlytonewprofit. Deferredtaxassetnoimmediatecashcredit.',
'Existingleasebalance12.722 notalso deducted from cash because fullfuturecashleasepaymentsare charged annually. NewdisplayROU16 isnot cashcapex. Annualdisplayleasecostassumption substitutes unknown paymentterms.',
'Propertycashsaleproceedsalreadyinsidecash. One-off27.954pretax/24.17aftertaxgainneverforecast.'
]},
'common':{
'core_revenue_anchor':543.726*2,
'core_anchor_method':'TwiceH1FY27revenue as currentannualearningpower, not fullFY27guidance. LTMrevenue1047.379 is a lower alternative sensitivity, annualizationcouldoverstate/understateseasonality.',
'opening_operating_working_capital':98.893+246.641+13.138+1.946+.781-104.161-(69.413-7.029-1.292)-(18.811-1.639),
'opening_NWC_scope':'Inventory+receivables+currentoperatingassets/loans less tradepayables, operatingfinancialaccruals aftercapital/IP exclusion, othercurrentliabilitiesexCSR. Currenttax andprovisionsreservedseparately. ExactSeptembercapital/IP/CSRsplitunknown.',
'issued_shares':32256279,
'issued_shares_source':'Nov4boardoutcome andNSE18Novcircular effective19Nov. Latestlistingfound through30Nov.',
'options_outstanding_public_rollforward_upper_bound':810125,
'fully_issued_known_option_upper_bound':33066404,
'options_status':'Exactcurrentdilutedsharecountnotdisclosed. Upperboundrollforward assumesnofurtherforfeitures orunannouncedgrants. GAAPweightedH1diluteddenominatorisnotcurrentfullydilutedshares. Usefullknownupperbound.',
'existing_option_issuance':option_schedule,
'existing_option_proceeds':proceeds,
'option_exercise_assumption':'Remainingoldoptionsissuedover3years andMay202626500grantover2029-31. StrikecashestimatedfromMarchweightedstrike496.10, actualH1proceeds9.138, exactNovstrikecash0.1829145, newgrantstrike1279.30. Timingisassumption, historicalweightedstrikeisrounded. Noexerciseproceedsbeyondknownoptions.',
'future_incentive_cash_pct':.01,
'future_incentive_policy':'CoreEBITDAmarginisAFTER1%revenuereplacementcashincentive. HistoricalSBCnotaddedtofuturecashagain. Currentknownoptionclaimdilutesonce. Displayconversion/admincostsincludecashstaffincentives. Additional1%yearlydilutionsensitivityischargedwithoutstrikereceipts.',
'core_lease_cash_anchor':3.875*2,
'lease_cash_on_extra_core_revenue':.003,
'minimum_operating_cash_pct':.05,
'core_capacity_after_committed_spend':1450,
'core_capacity_note':'Analystannualrevenue-equivalentheadroom, notissuerreportedtotalcapacity. Supported directionallybychromeabout500crpotential,20%BangaloreexpansionandWPI consolidation. Coreexpansion30crstillpaid. Beyond1450crsales, everyincrementfundsnewcapitalat3.5xturns.',
'remaining_program_bridge':{'total_plan_midpoint':277.5,'already_spent':131.06,'remaining':146.44,'capital_creditor_settled_in_opening_bridge':7.029,'core_growth_cash_scheduled':30,'display_cash_scheduled':65,'maintenance_allocation_within_remaining_plan':44.411},
'owner_profit_definition':'CashEBITDA afterfuturecompensation less fullcashlease andeconomicreplacementcapex, lesscashprofit tax. Not statutoryPAT. Maintenance approximates long-rundepreciation andreceivestaxshield. Taxdeduction timing anddepreciationclasses notforecast. No acquisition-amortizationmultipleboost withoutfundedreplacementcosts.',
'model_period':'AnnualNov30-to-Nov30paths. SourceoperatingplansareFYbased andare mappedconservatively toannualbuckets. FY31/calendar2031managementambitionisnot anexactmatchtoNov2031modelyear5.',
'funding_policy':'Borrowings10.834paidatstart. Noadditionaldebt, equityrescue, oracquisitionearnings. Ifcashfallsbelow0stopandreturnfundingfailure. Positivecashbelowminimum5%salesisflaggedasbufferbreach. Annualmodelcannotexcludeshortertermcashstress.'
},
'assumption_status':{
'primary_source_facts':['Septsignedcashbalance,P&L,cashflow','Novissuedsharecount','Maygrantcount/strike','WPIbuyoutcost','65crdisplaymachineryplus16crROU','planned270-285crcapex,131.06spent'],
'management_claims':['500-700crdisplayambition2031','4-5xLOCAturns,2-3xglass','OEMprogramwinvisibility,customerawards','nearshoring/localizationadvantage'],
'analyst_scenarios':['allfuturegrowthpaths,margins,pass-throughmix','royalties,warranty,customerdiscountassumptions','25-35%displayNWC','3.5xincrementalassetturns','leasecashschedule','exitmultiplesandreturncomparisonlevels','allcashreserveswhoseSeptdetailisnotpublished'],
'unresolved':['CompleteexecutedBOEcontract,exclusivityterm,minimumvolume,termination','Customerawards/contractedvolumeanddisplayqualificationmilestones','Royaltybase,foreigncurrencyandpricepass-through','PreciseSeptemberrestrictedcash,operatingliabilitysplit,October-Novembercashbridge','Exactcurrentunvestedoptions/forfeituresandexercisepricesbytranche','Punedisplayrent,term,escalation,deposit,possiblestrandedHosurcost','Longrunwarrantyandtoolingownership','CorecapacityrevenueconversionandrenewedWalterPackSpainsupportafter3yearterm']
},
'scenarios':[core,base,strong,down,fail]
}
(r/'assumptions.json').write_text(json.dumps(a,indent=2)+'\n')
print('assumptions.json written, oldoption weightedstrike',old_strike,'proceeds',sum(proceeds),'NWC',a['common']['opening_operating_working_capital'])
