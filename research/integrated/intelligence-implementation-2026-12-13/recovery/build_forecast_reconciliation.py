"""Reconcile immutable main and PR624 forecast records without changing either.

This is an offline, source-pinned recovery index. It does not acquire financial
facts, score target results, or assert investment skill. Run with --check after
first generation. The original five PR files must already be present.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

MAIN_HEAD = 'abc293cdabb8194a06714328b240051df8c31650'
PR_HEAD = '79c570dd30a30f6e2451ec398fb1761add44d08d'
BASELINE_SHA256 = 'be7769872a5260c3878e6bdabc4225bf59beca7aae61647c8dca4c852c6e600a'
SOURCES = {
 'scale': 'research/integrated/forecast-scale-2026-11-27/forecast_register.json',
 'supplement': 'research/integrated/forecast-supplement-2026-11-28/forecast_register.json',
 'pilot': 'research/integrated/forecast-pilot-2026-11-27/forecast_register.json',
}

def sha256(raw):
 return hashlib.sha256(raw).hexdigest()

def blob_sha1(raw):
 return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()

def put(path, raw, check=False):
 if path.exists():
  if path.read_bytes() != raw:
   raise ValueError(f'Append-only output differs: {path}')
 elif check:
  raise ValueError(f'Missing output: {path}')
 else:
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_bytes(raw)

def identity(row):
 return tuple(row[k] for k in ('isin','scope','target','target_period_end'))

def close(x,y):
 if not math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-7):
  raise ValueError(f'Arithmetic mismatch {x} vs {y}')

def reproduce(d):
 a=d['drivers'];s=d['symbol']
 if s=='MARICO':
  pbt=a['sales']*a['margin']-a['depreciation']-a['finance']+a['other_income']
  close(pbt,a['pbt']);return pbt-a['current_tax']+a['deferred_tax_credit']-a['nci']
 if s=='AIAENG':
  # The stored core margin already includes the stated one-point recovery.
  prior=d['history']['q2_2026']
  prior_margin=(prior['pbt_excluding_after_tax_jv']-prior['other_income'])/prior['revenue']
  close(prior_margin+a['incremental_net_freight_margin'],a['core_pretax_margin_ex_other_and_jv'])
  pbt=a['revenue']*a['core_pretax_margin_ex_other_and_jv']+a['other_income']
  return pbt*(1-a['tax_rate'])+a['jv_after_tax']-a['nci']
 if s=='ITC':
  pbt=sum(a['forecast_segment_profit'])+a['net_unallocated_income']-a['finance']
  close(pbt,a['pbt_excluding_equity_accounted_profit']);return pbt*(1-a['tax_rate'])+a['associate_jv_after_tax']-a['nci']
 if s=='PFIZER':
  pbt=a['sales']*a['core_pbt_margin']+a['other_income']
  close(pbt,a['forecast_pbt']);return pbt*(1-a['tax_rate'])
 if s=='FINEORG':
  pbt=a['revenue']*(1-a['cogs_ratio'])-a['employee_cost']-a['depreciation']-a['finance_cost']-a['other_expenses']+a['other_income']
  close(pbt,a['pre_jv_pbt']);return pbt*(1-a['effective_tax_pre_jv'])+a['jv_after_tax']-a['nci']
 raise ValueError(f'Unsupported recovered forecast {s}')

def build(repo, packet, check=False):
 receipts=json.loads((packet/'receipts/pr624_file_fetches.json').read_text())
 histories=json.loads((packet/'receipts/pr624_file_history.json').read_text())
 history={x['path']:x['history'] for x in histories['files']}
 existing_manifest=packet/'forecast_supplement_manifest.json'
 recovered_at=(json.loads(existing_manifest.read_text())['recovered_at_utc'] if existing_manifest.exists()
               else datetime.now(timezone.utc).isoformat())
 originals={};source_receipts={}
 for name,path in SOURCES.items():
  raw=(repo/path).read_bytes();originals[name]=json.loads(raw)
  if name=='scale' and sha256(raw)!=BASELINE_SHA256:raise ValueError('Frozen original baseline bytes changed')
  copy=f'originals/repository/{name}_forecast_register.json'
  put(packet/copy,raw,check)
  source_receipts[name]={'repository_head':MAIN_HEAD,'source_original_path':path,'local_path':copy,'sha256':sha256(raw),'git_blob_sha1':blob_sha1(raw)}
 scale=originals['scale'];baseline=[]
 for d in originals.values():
  if d.get('actuals') != [] or d.get('outcomes') is not None:
   raise ValueError('Original recovery snapshot contains unexpected outcomes')
 driver_count=sum(isinstance(x['forecasts'].get('accounting_driver'), (int,float)) for x in scale['predictions'])
 if driver_count!=38:raise ValueError('Frozen accounting-driver coverage changed')
 for d in scale['predictions']:
  for method in ('latest_quarter','two_quarter_mean','damped_sequential'):
   if not isinstance(d['forecasts'].get(method),(int,float)) or not math.isfinite(d['forecasts'][method]):
    raise ValueError('Fixed-cohort baseline is missing or nonnumeric')
  baseline.append({**{k:d[k] for k in ('symbol','isin','scope','target')},'target_period_end':scale['target_period_end'],'scale_cr':d['scale_cr']})
 keys={identity(x) for x in baseline}
 if len(baseline)!=100 or len(keys)!=100:raise ValueError('Original cohort is not100unique identities')
 by_symbol={x['symbol']:x for x in baseline}
 fixed_assisted=[]
 for lane,rows in [('MAIN_INITIAL',scale['assisted']),('MAIN_NOV28_SUPPLEMENT',originals['supplement']['cases'])]:
  for d in rows:
   if lane=='MAIN_NOV28_SUPPLEMENT' and (d.get('status')!='FORECAST' or d.get('source_valid') is not True):raise ValueError('Unexpected original supplemental abstention')
   item={**{k:d[k] for k in ('symbol','isin','scope','target')},'target_period_end':d.get('target_period_end',scale['target_period_end']),'origin':lane,'source_record_unchanged':True}
   if identity(item) not in keys:raise ValueError('Main assisted record not in fixed cohort')
   forecast=d['forecasts']['assisted_driver'] if lane=='MAIN_INITIAL' else d['forecast_pat_cr']
   if not isinstance(forecast,(int,float)) or not math.isfinite(forecast):raise ValueError('Main assisted value missing')
   fixed_assisted.append(item)
 if len(fixed_assisted)!=15 or len({identity(x) for x in fixed_assisted})!=15:raise ValueError('Main assisted coverage is not15unique')
 entries=[]
 for rec in receipts:
  raw=(packet/rec['local_path']).read_bytes();d=json.loads(raw)
  if blob_sha1(raw)!=rec['git_blob_sha1']:raise ValueError('Recovered source differs from Git blob')
  if d['frozen_register_blob']!=source_receipts['scale']['git_blob_sha1']:raise ValueError('Supplement references a different original register')
  symbol=d['symbol'];base=by_symbol[symbol]
  if symbol=='FINEORG':
   if d.get('scope')!='consolidated PAT attributable to owners of parent' or d.get('unit')!='INR crore':raise ValueError('Fine Organic free-text schema changed')
   scope,target,unit='CONSOLIDATED','PAT_ATTRIBUTABLE_TO_OWNERS','INR_CRORE'
   normalization={'adapter':'FINEORG_EXPLICIT_OWNER_PAT_SCOPE_V1','raw_scope':d['scope'],'raw_target':d.get('target'),'raw_unit':d['unit'],'mapped_scope':scope,'mapped_target':target,'mapped_unit':unit,'basis':'Explicit original scope states consolidated PAT attributable to parent owners. No source financial values altered.'}
   forecast=d['forecasts']['assisted'];field='forecasts.assisted';cutoff_raw=d['publication_cutoff_ist'];cutoff_date='2026-12-11';cutoff_timestamp=None;precision='DATE_WITH_AFTER_CLOSE_DESCRIPTION'
  else:
   scope,target,unit=d['scope'],d['target'],d['unit'];normalization=None
   forecast=d['forecasts']['assisted_driver'];field='forecasts.assisted_driver'
   cutoff_timestamp=d.get('cutoff_ist');cutoff_date=(cutoff_timestamp[:10] if cutoff_timestamp else d['cutoff_ist_date']);cutoff_raw=cutoff_timestamp or d['cutoff_ist_date'];precision='OFFSET_TIMESTAMP' if cutoff_timestamp else 'DATE_ONLY'
  ident={'symbol':symbol,'isin':d['isin'],'scope':scope,'target':target,'target_period_end':d['target_period_end']}
  if identity(ident)!=identity(base):raise ValueError('Recovered forecast does not match fixed identity and target')
  if unit!='INR_CRORE' or not isinstance(forecast,(int,float)) or not math.isfinite(forecast):raise ValueError('Invalid target units or forecast')
  if d['actual_pat_cr'] is not None or d['errors'] is not None:raise ValueError('Unexpected observed target result in recovery')
  if cutoff_date>='2026-12-31':raise ValueError('Forecast not before target period end')
  if 'scale_cr' in d:close(d['scale_cr'],base['scale_cr'])
  reproduced=reproduce(d);close(reproduced,forecast)
  path_history=history[rec['path']]
  if len(path_history)!=1:raise ValueError('Expected exactly one recorded file commit, review history before import')
  commit=path_history[0]
  if commit['committer_date'][:10]>'2026-12-13':raise ValueError('Future commit metadata')
  entry={**ident,'unit':unit,'record_status':'ISSUED_FORECAST','source_valid':None,'source_status':d['source_status'],'source_financial_inputs_independently_reviewed_in_recovery':False,'path':rec['local_path'],'sha256':sha256(raw),'git_blob_sha1':rec['git_blob_sha1'],'source_repository':'roylkng/market-research','source_original_path':rec['path'],'source_repository_head':PR_HEAD,'source_commit':commit['sha'],'source_commit_committer_at_utc':commit['committer_date'],'source_pr':624,'source_pr_state':'OPEN_UNMERGED_AT_RECOVERY','source_cutoff_raw':cutoff_raw,'source_cutoff_date_ist':cutoff_date,'source_cutoff_timestamp_ist':cutoff_timestamp,'source_cutoff_precision':precision,'source_receipt':'receipts/pr624_file_fetches.json','source_history_receipt':'receipts/pr624_file_history.json','forecast_field':field,'forecast_pat_cr':forecast,'frozen_error_scale_cr':base['scale_cr'],'arithmetic_reproduced_pat_cr':reproduced,'identity_and_target_in_fixed_cohort':True,'normalization':normalization,'actual_pat_cr':None,'outcome_status':'TARGET_PERIOD_NOT_ENDED_AS_OF_RECOVERY','forecast_skill_established':False}
  entries.append(entry);fixed_assisted.append({**ident,'origin':'RECOVERED_OPEN_PR624','source_record_unchanged':True,'source_path':rec['local_path']})
 if len(entries)!=5 or len(fixed_assisted)!=20 or len({identity(x) for x in fixed_assisted})!=20:raise ValueError('Recovered assisted denominator mismatch or duplication')
 pilot=originals['pilot']['specs']
 if len(pilot)!=4 or {r['symbol'] for r in pilot}&set(by_symbol):raise ValueError('Separate pilot overlap or count mismatch')
 manifest={'schema_version':'forecast-supplement-recovery-manifest-v1','recovered_at_utc':recovered_at,'classification':'RECORD_IDENTITY_AND_ARITHMETIC_RECOVERY_NOT_ORIGINAL_FINANCIAL_SOURCE_REVIEW','immutable_original_register_sha256':BASELINE_SHA256,'original_register':source_receipts['scale'],'entries':entries,'coverage':{'fixed_cohort_unique_identities':100,'main_initial_assisted':3,'main_nov28_assisted':12,'main_assisted_unique':15,'recovered_open_pr624_assisted_unique':5,'combined_fixed_cohort_assisted_unique':20,'fixed_cohort_without_assisted':80,'frozen_accounting_driver_count':38,'separate_pilot':4,'duplicates':0,'observed_target_actuals':0},'publication_status':'Append-only recovery companion. Original main registers and PR624 source snapshots preserved. Importing these five records does not merge PR624.','limits':['Counts establish retained forecast records and identity matching, not independent validation of original financial facts.','Late supplements have later information cutoffs. Do not attribute better accuracy solely to reasoning.','All target-quarter results remain unresolved. Forecast coverage is not forecast accuracy or stock-return skill.','Separate four-name pilot remains outside the fixed100 denominator.']}
 index={'schema_version':'fixed-cohort-forecast-index-v1','recovered_at_utc':recovered_at,'source_registers':source_receipts,'supplement_manifest':'forecast_supplement_manifest.json','coverage':manifest['coverage'],'fixed_assisted_members':fixed_assisted,'separate_pilot_symbols':[x['symbol'] for x in pilot],'original_forecasts_modified':False,'outcomes_scored':False,'live_capital_allowed':False}
 for filename,doc in [('forecast_supplement_manifest.json',manifest),('forecast_index.json',index)]:
  put(packet/filename,(json.dumps(doc,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode(),check)
 print(json.dumps(manifest['coverage']))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',type=Path,required=True);parser.add_argument('--packet',type=Path,default=Path(__file__).resolve().parent);parser.add_argument('--check',action='store_true');args=parser.parse_args();build(args.repo,args.packet,args.check)
