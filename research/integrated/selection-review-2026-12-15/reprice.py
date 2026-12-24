"""Change only price for Garware and price plus actual start date for R Systems."""
from datetime import date
import json
from pathlib import Path

parent = Path(__file__).resolve().parents[1]
g = json.loads((parent/'option-economics-2026-12-01/garware/results.json').read_text())
r = json.loads((parent/'discovery-continuation-2026-11-20/fresh/rsystems_model_results.json').read_text())

def solve(p, flows):
    assert p>0 and all(v>=0 and t>0 for t,v in flows)
    def value(rate):
        return sum(v/(1+rate)**t for t,v in flows)
    lo,hi = -.8,2.
    assert value(lo)>p>value(hi)
    for _ in range(85):
        mid = (lo+hi)/2
        if value(mid)>p:
            lo = mid
        else:
            hi = mid
    return mid, value(.10)

for label, case in g['paths'].items():
    for n in (5,10):
        x = case['horizons'][str(n)]['published_exit_multiple']
        f = [(i+1,row['dividend_per_share']) for i,row in enumerate(case['annual_rows'][:n])]
        f.append((n,x['exit_price_per_share']))
        assert abs(solve(g['reference_price'],f)[0]-x['annualized_return'])<1e-8
        print('Garware',label,n,'exit',x['exit_nopat_multiple'],'IRR and PV10',solve(7057.50,f))
for label, case in r['scenarios'].items():
    flows = case['cashflows_per_share']
    def dated(start):
        return [((date.fromisoformat(d)-date.fromisoformat(start)).days/365.25,v) for d,v in flows[1:]]
    assert abs(solve(-flows[0][1],dated(flows[0][0]))[0]-case['xirr'])<1e-8
    print('R Systems',label,'XIRR and PV10',solve(280.93,dated('2026-12-14')))
