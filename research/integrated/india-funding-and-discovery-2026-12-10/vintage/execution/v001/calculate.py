"""Deterministic dated capital arithmetic and reverse cash, not a forecast."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def calculate(x):
    o = x['ownership']
    h = x['h1_fy27_reported']
    p = x['project_issuer_statements']
    issued = o['issued_shares_november_sast']
    old_outstanding = o['old_warrants_original'] - o['old_warrants_converted']
    new_count = o['new_warrants_actually_allotted']
    fully_converted = issued + old_outstanding + new_count
    old_future = old_outstanding * o['old_warrant_issue_price_inr'] * (1-o['old_warrant_upfront_fraction'])/1e7
    new_future = new_count * o['new_warrant_issue_price_inr'] * (1-o['new_warrant_upfront_fraction'])/1e7
    ownership = {
        'issued_shares': issued,
        'march_plus_july_equals_current': o['march_2026_issued_shares'] + o['july_2026_conversion_shares'] == issued,
        'old_warrants_outstanding': old_outstanding,
        'old_warrant_remaining_exercise_cash_cr': old_future,
        'new_warrant_total_issue_cr': new_count * o['new_warrant_issue_price_inr']/1e7,
        'new_warrant_upfront_received_cr': new_count * o['new_warrant_issue_price_inr']*o['new_warrant_upfront_fraction']/1e7,
        'new_warrant_remaining_exercise_cash_cr': new_future,
        'total_conditional_future_exercise_cash_cr': old_future + new_future,
        'all_existing_warrants_converted_shares': fully_converted,
        'additional_share_count_percent': (fully_converted/issued-1)*100,
        'existing_owner_percent_reduction_if_converted': (1-issued/fully_converted)*100,
        'known_warrants_plus_esos_authorization_ceiling_shares': fully_converted + o['esos_authorized_ceiling_ungranted_as_of_september'],
        'approved_but_not_allotted_new_warrants': o['new_warrants_approved_ceiling']-new_count,
        'issued_market_cap_cr': issued*x['price']['close_inr']/1e7,
        'promoter_pledged_as_percent_promoter_holding': o['promoter_pledged_shares_september']/o['promoter_shares_september']*100,
        'promoter_pledged_as_percent_total_equity': o['promoter_pledged_shares_september']/issued*100
    }
    wc_keys = ['receivables_cash_change','inventory_cash_change','other_noncurrent_assets_cash_change','other_current_assets_cash_change','payables_cash_change','provisions_other_current_liabilities_cash_change']
    wc_net = sum(h[k] for k in wc_keys)
    cf = [
        ('Operating cash after tax',h['cfo']),
        ('PPE CWIP capital advances',-h['ppe_cwip_capital_advances_cash']),
        ('Other income received',h['other_income']),
        ('July equity conversion receipt',h['equity_exercise_cash_received']),
        ('Reported current borrowing cashflow line',h['reported_cashflow_current_borrowings_net']),
        ('Reported noncurrent borrowing cashflow line',h['reported_cashflow_noncurrent_borrowings_net']),
        ('Finance cash paid',-h['finance_cost']),
        ('Dividends paid',-h['dividends_paid'])
    ]
    debt_delta = h['closing_current_borrowings']+h['closing_noncurrent_borrowings']-h['opening_current_borrowings']-h['opening_noncurrent_borrowings']
    financial = {
        'h1_operating_cash_working_capital_recomputed': wc_net,
        'h1_cfo_recomputed': h['operating_profit_before_working_capital']+wc_net-h['income_tax_paid'],
        'h1_cfo_after_total_capital_cash': h['cfo']-h['ppe_cwip_capital_advances_cash'],
        'h1_cfo_after_total_capital_cash_and_finance': h['cfo']-h['ppe_cwip_capital_advances_cash']-h['finance_cost'],
        'h1_payables_and_provisions_cash_support': h['payables_cash_change']+h['provisions_other_current_liabilities_cash_change'],
        'h1_cfo_excluding_that_support_diagnostic_not_normalized': h['cfo']-h['payables_cash_change']-h['provisions_other_current_liabilities_cash_change'],
        'h1_cash_delta_recomputed': sum(v for _,v in cf),
        'h1_closing_cash_recomputed': h['opening_cash']+sum(v for _,v in cf),
        'h1_cash_reconciliation_rounding_cr': h['closing_cash']-(h['opening_cash']+sum(v for _,v in cf)),
        'september_borrowings': h['closing_current_borrowings']+h['closing_noncurrent_borrowings'],
        'september_debt_less_cash': h['closing_current_borrowings']+h['closing_noncurrent_borrowings']-h['closing_cash'],
        'balance_sheet_borrowing_delta': debt_delta,
        'reported_borrowing_cashflow_sum': h['reported_cashflow_current_borrowings_net']+h['reported_cashflow_noncurrent_borrowings_net'],
        'unresolved_borrowing_cashflow_minus_balance_delta': h['reported_cashflow_current_borrowings_net']+h['reported_cashflow_noncurrent_borrowings_net']-debt_delta,
        'noncurrent_loan_asset_reduction': h['opening_noncurrent_loan_assets']-h['closing_noncurrent_loan_assets'],
        'september_inventory_plus_receivables_less_payables_proxy': h['closing_inventories']+h['closing_receivables']-h['closing_trade_payables'],
        'fy26_cfo_after_total_capital_cash_and_finance': x['fy26_reported']['cfo']-x['fy26_reported']['ppe_cwip_capital_advances_cash']-x['fy26_reported']['finance_cash_paid']
    }
    remaining = p['project_cost']-p['project_spent_to_statement']
    budgets=[]
    b=x['construction_budget_illustration']
    for c in b['cases']:
        exercise=(old_future+new_future)*c['future_warrant_exercise_fraction']
        uses=remaining+b['project_working_capital_assumption']+b['minimum_cash_reserve_assumption']
        sources=b['opening_cash_proxy']+b['new_warrant_upfront_receipt_after_start']+c['net_operating_cash']+exercise
        budgets.append({**c,'hypothetical_opening_cash':b['opening_cash_proxy'],'actual_november_upfront_receipt':b['new_warrant_upfront_receipt_after_start'],'future_exercise_cash':exercise,'remaining_project_cash':remaining,'project_working_capital':b['project_working_capital_assumption'],'minimum_cash_reserve':b['minimum_cash_reserve_assumption'],'total_cash_sources_before_new_finance':sources,'total_cash_uses_plus_reserve':uses,'residual_additional_funding_before_its_costs':uses-sources,'actual_finance_commitment':False})
    rv=x['reverse_owner_cash']
    reverse=[]
    ledgers=[]
    for horizon in rv['horizons_years']:
        for hurdle in rv['illustrative_required_returns']:
            for multiple in rv['terminal_owner_cash_multiples']:
                case=f'y{horizon}_r{int(hurdle*100)}_m{int(multiple)}'
                entry=x['price']['close_inr']*(1+rv['entry_cost_fraction'])
                shares_cr=fully_converted/1e7
                coefficient=0.0
                for yr in range(rv['first_distribution_year'],horizon+1):
                    growth=(1+rv['owner_cash_growth_after_year3'])**(yr-rv['first_distribution_year'])
                    receipt=growth/shares_cr
                    if yr==horizon:receipt+=multiple*growth/shares_cr*(1-rv['exit_cost_fraction'])
                    coefficient+=receipt/(1+hurdle)**yr
                required=entry/coefficient
                pv=0.0
                ledgers.append({'case_id':case,'year':0,'group_distributable_owner_cash_cr':0.0,'dividend_per_share_inr':0.0,'gross_sale_per_share_inr':0.0,'net_investor_cashflow_inr':-entry,'discounted_cashflow_inr':-entry})
                for yr in range(1,horizon+1):
                    cash=0.0 if yr<rv['first_distribution_year'] else required*(1+rv['owner_cash_growth_after_year3'])**(yr-rv['first_distribution_year'])
                    dividend=cash/shares_cr
                    sale=multiple*cash/shares_cr if yr==horizon else 0.0
                    net=dividend+sale*(1-rv['exit_cost_fraction'])
                    discounted=net/(1+hurdle)**yr
                    pv+=discounted
                    ledgers.append({'case_id':case,'year':yr,'group_distributable_owner_cash_cr':cash,'dividend_per_share_inr':dividend,'gross_sale_per_share_inr':sale,'net_investor_cashflow_inr':net,'discounted_cashflow_inr':discounted})
                reverse.append({'case_id':case,'horizon_years':horizon,'required_return':hurdle,'terminal_multiple':multiple,'required_group_year3_distributable_cash_cr':required,'required_year3_distributable_cash_per_diluted_share_inr':required/shares_cr,'required_terminal_group_distributable_cash_cr':required*(1+rv['owner_cash_growth_after_year3'])**(horizon-rv['first_distribution_year']),'entry_costed_inr':entry,'npv_check_inr':pv-entry,'probability':None})
    assert ownership['march_plus_july_equals_current']
    assert abs(financial['h1_cfo_recomputed']-h['cfo'])<0.0002
    assert abs(financial['h1_cash_reconciliation_rounding_cr'])<0.0002
    assert all(abs(c['npv_check_inr'])<1e-10 for c in reverse)
    return {'schema':x['schema'],'ownership':ownership,'reported_financial_diagnostics':financial,'remaining_first_project_cash_issuer_inference':remaining,'funding_sensitivities':budgets,'reverse_owner_cash':reverse,'calibrated_expected_return':None,'independent_market_trials':0,'independent_validation_units':0},ledgers,cf


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--inputs',type=Path,default=Path(__file__).with_name('inputs.json'))
    ap.add_argument('--output-dir',type=Path,required=True)
    args=ap.parse_args()
    out=args.output_dir
    out.mkdir(parents=True,exist_ok=True)
    if any((out/n).exists() for n in ['results.json','annual-ledger.csv','historical-cash-bridge.csv']):
        raise SystemExit('Refusing to overwrite a prior numerical execution')
    r,ledger,cf=calculate(json.loads(args.inputs.read_text()))
    (out/'results.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
    with (out/'annual-ledger.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(ledger[0]),lineterminator='\n');w.writeheader();w.writerows(ledger)
    with (out/'historical-cash-bridge.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['h1_fy27_component','cash_cr']);w.writerows(cf)
    print(json.dumps({'result_path':str(out/'results.json'),'reverse_cases':len(r['reverse_owner_cash']),'budget_cases':len(r['funding_sensitivities']),'annual_ledger_rows':len(ledger)},sort_keys=True))

if __name__=='__main__':main()
