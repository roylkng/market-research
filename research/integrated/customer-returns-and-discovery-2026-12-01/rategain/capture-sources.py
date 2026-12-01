"""Capture the specifically reviewed public sources, preserving response bytes.

Run with Python 3. Source bytes live outside the repository. The generated manifest
records an actual capture, not an independently verified customer outcome.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from html.parser import HTMLParser
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
DEST = Path('/workspace/scratch/7b209a17c4b0/work/customer-returns-and-discovery-2026-12-01/rategain')
SOURCES = [
 ('sojern_pricing', 'https://www.sojern.com/pricing', 'provider_product_documentation', None, 'turn247767138view1', 'Public pricing, not the fee of every negotiated customer contract.'),
 ('sojern_commission', 'https://www.sojern.com/solutions/commission', 'provider_product_documentation', None, 'turn996905165search5', 'Campaign funding and completed-stay offer. Product description is an issuer claim.'),
 ('fractional_attribution', 'https://portalsupport.sojern.com/hc/en-us/articles/42535030772500-Fractional-attribution', 'provider_operational_documentation', '2026-04-16', 'turn247767138view2', 'Applies only to contracts with fractional attribution. No universal fractional rate disclosed.'),
 ('economic_impact_report', 'https://portalsupport.sojern.com/hc/en-us/articles/47280892085396-Economic-Impact-Report-EIR', 'provider_operational_documentation', '2026-03-18', 'turn986287767view1', 'Post-impression attribution. Non-deduplication warning specifically applies to Multi-Channel Performance section.'),
 ('sojern_incrementality_guide', 'https://www.sojern.com/blog/a-complete-guide-to-proving-destination-marketing-roi', 'provider_methodology', None, 'turn986287767view2', 'Describes methods. Does not establish actual client controlled booking lift.'),
 ('reconciling_bookings', 'https://portalsupport.sojern.com/hc/en-us/articles/17532339436948-Reconciling-your-Bookings-Report', 'provider_operational_documentation', '2026-02-10', 'turn167073395search0', 'Pay-on-stay reconciliation process, not all contract terms.'),
 ('finalizing_bookings', 'https://portalsupport.sojern.com/hc/en-us/articles/17731370607892-Finalizing-your-Bookings-Report', 'provider_operational_documentation', '2024-11-04', 'turn167073395search2', 'Passive closure on the 8th does not itself prove customer loses contractual dispute rights.'),
 ('pay_on_booking_invoice', 'https://portalsupport.sojern.com/hc/en-us/articles/30630043217044-Pay-On-The-Booking-Invoice-Breakdown', 'provider_operational_documentation', '2026-01-23', 'turn167073395search5', 'Alternative product bills bookings rather than completed stays. Contract mix not disclosed.'),
 ('net_stays_dashboard', 'https://portalsupport.sojern.com/hc/en-us/articles/37873425206804-Commission-Dashboard-Net-Stays', 'provider_operational_documentation', '2026-10-22', 'turn167073395search8', 'Booking and stay timing distinguished. Does not prove causal incrementality.'),
 ('cookieless_solutions', 'https://www.sojern.com/cookieless-faq/sojerns-solutions', 'provider_product_documentation', None, 'turn397758692search2', 'Uses deterministic and DSP-modeled conversions. Does not establish exclusive data rights.'),
 ('liverpool_christmas_contract', 'https://procontract.due-north.com/ContractsRegister/ViewContractDetails?contractId=01e27852-afd6-f111-8142-6045bdf14b1f&p=e0cc5631-4690-e511-80fb-000c29c9ba21', 'customer_public_procurement_record', '2026-11-02', 'turn606312017search0', 'Awarded value GBP30000. Four-month campaign. Contract record, not signed contract or measured return.'),
 ('liverpool_summer_contract', 'https://procontract.due-north.com/ContractsRegister/ViewContractDetails?contractId=248bd75e-df55-f111-813c-005056b64545', 'customer_public_procurement_record', '2026-05-22', 'turn606312017search1', 'Estimated GBP40000. Awarded value not set. Three-month campaign. Same supplier registration 08094119.'),
 ('liverpool_summit', 'https://liverpoolcityregiondp.com/tourism_summit_2026/', 'customer_first_party_statement', None, 'turn606312017search3', 'Customer describes use and trackable conversions. No controlled economic uplift disclosed.'),
 ('virginia_coop', 'https://vatc.org/marketing/advertising/partneradvertising/sojern/', 'customer_first_party_statement', None, 'turn345981911view1', 'Page relates to FY26 waitlist after August11 2025. Capacity full is not evidence of current FY27 incremental demand.'),
 ('grand_county_minutes', 'https://www.utah.gov/pmn/files/1288207.pdf', 'customer_government_minutes', '2025-05-20', 'turn799193276view0', 'Consent item G advertising agreement ratified 7-0. No contract fee or term disclosed in minutes.'),
 ('google_conversion_lift', 'https://support.google.com/google-ads/answer/14102450?hl=en', 'competitor_primary_methodology', None, 'turn403293214search0', 'Explains attributed versus incremental conversions. Not evidence of Sojern client outcomes.'),
 ('google_lift_eligibility', 'https://support.google.com/google-ads/answer/12005564?hl=en', 'competitor_primary_product_documentation', None, 'turn403293214search2', 'Current eligibility thresholds and modeled delayed conversions. Not available to all accounts.'),
 ('sojern_leadership', 'https://www.sojern.com/press-release/sojern-announces-sylvia-weiler-as-president-and-gm-of-global-destinations', 'issuer_announcement', '2026-03-23', 'turn243671281search5', 'Leadership appointment and vertical ownership, not a management-quality score.'),
 ('sar_grant_20261201', 'https://nsearchives.nseindia.com/corporate/RATEGAIN_01122026103012_RG_NRC_SAR011226.pdf', 'issuer_exchange_filing', '2026-12-01', 'turn782969396search5', 'Original NSE bytes verified. Web reference is the discovery listing, not the primary PDF, which web open could not parse. SAR units are not already-issued shares.'),
 ('cloudbeds_marketing_apps', 'https://myfrontdesk.cloudbeds.com/hc/en-us/articles/7294617197851-Marketing-and-Reputation-Apps', 'partner_operational_documentation', None, 'turn588977859search5', 'Live Guest Experience uses PMS data. Pay on the Stay is pixel-based, not PMS API integrated. A listing is not paid uptake.'),
 ('cloudbeds_sojern_pixel', 'https://myfrontdesk.cloudbeds.com/hc/en-us/articles/115007761967-Implement-Sojern-Pixels-for-the-Cloudbeds-Booking-Engine', 'partner_operational_documentation', '2026-03-16', 'turn588977859search6', 'Implementation instructions, not commercial volumes. Existing tag-manager container requires coordination.'),
 ('siteminder_customer_terms', 'https://www.siteminder.com/legal/customer-terms/', 'competitor_customer_terms', None, 'turn588977859search3', 'Demand Plus completed-stay commission and 30-day last-click attribution. Rate is customer-specific. These are not Sojern terms.'),
 ('siteminder_ai_distribution', 'https://www.siteminder.com/news/siteminder-ai-hotel-distribution/', 'competitor_announcement', '2026-04-15', 'turn588977859search0', 'Announcement does not establish all AI pathways are commercially live.'),
 ('siteminder_release_hub', 'https://www.siteminder.com/product-release-hub/', 'competitor_product_documentation', None, 'turn588977859search1', 'Current page calls Demand Plus AI discoverability coming soon.'),
]

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = 0
    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style'):
            self.hidden += 1
        if tag in ('p','div','br','h1','h2','h3','h4','li','tr','td','dt','dd'):
            self.parts.append('\n')
    def handle_endtag(self, tag):
        if tag in ('script', 'style'):
            self.hidden = max(0,self.hidden-1)
    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)
    def text(self):
        return '\n'.join(' '.join(x.split()) for x in ''.join(self.parts).splitlines() if x.strip())+'\n'

def capture(s):
    sid, url, category, published, ref, limitation = s
    ext = '.pdf' if url.endswith('.pdf') else '.html'
    dest = DEST / (sid+ext)
    result = dict(id=sid,url=url,source_class=category,document_date=published,
                  retrieval_date='2026-12-01',web_reference=ref,limitation=limitation)
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as response:
            raw=response.read()
            result.update(http_status=response.status,final_url=response.url,content_type=response.headers.get('Content-Type'))
        if ext=='.pdf' and not raw.startswith(b'%PDF'):
            raise ValueError('Expected PDF, received other bytes')
        dest.write_bytes(raw)
        result.update(status='captured_original_bytes',local_path=str(dest),bytes=len(raw),
                      sha256=hashlib.sha256(raw).hexdigest(),retrieved_at_utc=datetime.now(timezone.utc).isoformat())
        extracted = DEST/(sid+'.txt')
        if ext=='.html':
            p=TextExtractor()
            p.feed(raw.decode('utf-8',errors='replace'))
            extracted.write_text(p.text())
        else:
            subprocess.run(['pdftotext','-layout',str(dest),str(extracted)],check=True)
        result['derived_text_path']=str(extracted)
    except Exception as exc:
        result.update(status='capture_failed',error=str(exc))
    return result

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        records=list(pool.map(capture,SOURCES))
    # Preserve earlier captured/recovered evidence without recasting it as a new fetch.
    manifest=HERE/'source-manifest.json'
    if manifest.exists():
        existing=json.loads(manifest.read_text())
        for r in existing['sources']:
            if r.get('status') in ('recovered_original_hash_verified','shared_original_hash_verified'):
                raw=Path(r['local_path']).read_bytes()
                assert hashlib.sha256(raw).hexdigest()==r['sha256']
                records.append(r)
    out=dict(as_of='2026-12-01',scope='RateGain commercial/customer follow-up. New, recovered and shared originals retain distinct capture clocks.',sources=records)
    (HERE/'source-manifest.json').write_text(json.dumps(out,indent=2)+'\n')
    for r in records:
        print(r['id'],r['status'],r.get('bytes',''),r.get('error',''))

if __name__=='__main__':
    main()
