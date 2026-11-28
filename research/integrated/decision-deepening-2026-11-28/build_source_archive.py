#!/usr/bin/env python3
"""Package retained public source originals and receipts, never the Git repo.

Requires PyMuPDF for a bounded PDF validity check. Source hashes are recomputed.
Known truncated captures are recorded but excluded from the originals archive.
Identical bytes are stored once, with all observed aliases retained in manifest.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import zipfile
import fitz

HERE = Path(__file__).resolve().parent

def objects(value, inherited=None):
    inherited = dict(inherited or {})
    if isinstance(value,dict):
        for key in ['url','publication_date','observed_at_utc','captured_at_utc']:
            if value.get(key): inherited[key]=value[key]
        yield {**inherited,**value}
        for sub in value.values():
            if isinstance(sub,(dict,list)):yield from objects(sub,inherited)
    elif isinstance(value,list):
        for sub in value:yield from objects(sub,inherited)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--evidence-root',type=Path,default=HERE.parents[3]/'research_evidence')
    parser.add_argument('--output',type=Path,default=HERE.parents[3]/'deliverables'/'investment-primary-sources-2026-11-29.zip')
    args=parser.parse_args()
    evidence=args.evidence_root.resolve()
    by_hash={}
    provenance=[]
    for f in sorted(evidence.rglob('*.json')):
        if ('receipt' in f.name or f.name=='evidence_manifest.json') and not f.name.startswith('prior_'):
            provenance.append(f)
            for obj in objects(json.loads(f.read_text())):
                if obj.get('sha256'):by_hash.setdefault(obj['sha256'],[]).append(obj)
    for f in ['cms.json','cams.json','banks.json','industrial.json','market_prices.json']:
        for obj in objects(json.loads((HERE/f).read_text())):
            if obj.get('sha256'):by_hash.setdefault(obj['sha256'],[]).append(obj)
    invalid_names=set()
    bank_manifest=evidence/'banks'/'evidence_manifest.json'
    if bank_manifest.exists():
        for obj in json.loads(bank_manifest.read_text()).get('files',[]):
            if obj.get('pdf_valid') is False or 'INVALID' in obj.get('evidence_status',''):
                invalid_names.add(('banks',obj['file']))
    originals=[]
    skipped=[]
    seen={}
    allowed={'.pdf','.html','.csv','.zip','.xlsm'}
    for f in sorted(evidence.rglob('*')):
        if not f.is_file() or f.suffix.lower() not in allowed:continue
        rel=f.relative_to(evidence)
        if (rel.parts[0],f.name) in invalid_names:
            skipped.append({'file':str(rel),'reason':'Known truncated or invalid capture. Not used as complete original.'})
            continue
        if str(rel)=='market/rate_ccil_last_trade.html':
            skipped.append({'file':str(rel),'reason':'Empty CCIL live endpoint response. No dated quote established. Exact empty response is retained in the acquisition receipt, and the dated tenor table supplies the rate evidence.'})
            continue
        data=f.read_bytes()
        digest=hashlib.sha256(data).hexdigest()
        pages=None
        if f.suffix.lower()=='.pdf':
            try:
                doc=fitz.open(f)
                pages=len(doc)
                if not pages:raise ValueError('No PDF pages')
                doc.close()
            except Exception as exc:
                skipped.append({'file':str(rel),'reason':'PDF validation failed: '+str(exc)})
                continue
        refs=by_hash.get(digest,[])
        # No old imported hash is sufficient. Every included entry is rehashed.
        urls=sorted({r['url'] for r in refs if r.get('url')})
        clocks=sorted({r.get('observed_at_utc') or r.get('captured_at_utc') for r in refs if r.get('observed_at_utc') or r.get('captured_at_utc')})
        if digest in seen:
            previous=seen[digest]
            previous['local_aliases'].append(str(rel))
            previous['source_urls']=sorted(set(previous['source_urls']+urls))
            previous['observation_clocks_utc']=sorted(set(previous['observation_clocks_utc']+clocks))
            continue
        item={'archive_path':'originals/'+str(rel),'local_aliases':[str(rel)],'bytes':len(data),
            'sha256':digest,'source_urls':urls,'observation_clocks_utc':clocks,
            'status':'REHASHED_RETAINED_ORIGINAL' if urls else 'REHASHED_RETAINED_FILE_WITHOUT_MATCHED_URL',
            'pdf_pages':pages}
        originals.append(item)
        seen[digest]=item
    manifest={'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'research_dates_ist':['2026-11-28','2026-11-29'],
        'unique_retained_source_files':len(originals),
        'matched_url_source_files':sum(bool(x['source_urls']) for x in originals),
        'uncompressed_original_bytes':sum(x['bytes'] for x in originals),
        'hash_rule':'SHA-256 computed from actual retained bytes this session. Identical originals deduplicated.',
        'verification_boundary':'PDF parseability and byte custody do not prove every page was read or every issuer statement independently confirmed. Case files identify critical pages and claim limits.',
        'archive_contents':'Public source documents and acquisition receipts only. Case notes, models and decision history remain in the research repository.',
        'files':originals,'excluded_invalid_captures':skipped,
        'provenance_files':['provenance/'+str(p.relative_to(evidence)) for p in provenance]}
    (HERE/'evidence_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(args.output,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        archive.writestr('evidence_manifest.json',json.dumps(manifest,indent=2)+'\n')
        archive.writestr('README.txt',
            'PRIMARY SOURCE EVIDENCE | 28-29 NOVEMBER 2026\n\n'
            'Public originals captured for five company underwritings and bounded peer comparisons.\n'
            'The manifest records source URLs, original SHA-256 hashes, observation clocks, aliases and failed captures.\n'
            'Receipt metadata records acquisition history. A URL or hash alone is not proof of semantic verification.\n'
            'Issuer statements remain issuer statements. Model assumptions are in the separate research packet.\n'
            'Full cases and reproducible calculations: https://github.com/roylkng/market-research/tree/research/discovery-reset-20261117/research/integrated/decision-deepening-2026-11-28\n'
            'No forecasts, frozen experiment records, schedules or main-branch files are included or changed here.\n')
        for item in originals:
            archive.write(evidence/item['local_aliases'][0],item['archive_path'])
        for f in provenance:archive.write(f,'provenance/'+str(f.relative_to(evidence)))
    archive_hash=hashlib.sha256(args.output.read_bytes()).hexdigest()
    print(json.dumps({'archive':str(args.output.resolve()),'archive_bytes':args.output.stat().st_size,
        'archive_sha256':archive_hash,'unique_originals':len(originals),
        'originals_with_matched_url':manifest['matched_url_source_files'],
        'unmatched_files':[x['local_aliases'] for x in originals if not x['source_urls']],
        'excluded_invalid':skipped},indent=2))

if __name__=='__main__':main()
