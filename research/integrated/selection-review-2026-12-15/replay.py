"""Descriptive check only. Run with Python 3 in this directory."""
import csv
from statistics import mean, median

with open("inputs.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == len({r['symbol'] for r in rows}) == 37
assert round(24389.80*(1-1.139411/100), 2) == 24111.90
for r in rows:
    p = float(r['proxy_price_change_pct'])
    b = p - float(r['proxy_excess_pp'])
    r['ret10'] = p
    r['ret14'] = (100+p)*float(r['ClsPric'])/float(r['endpoint_price'])-100
    r['idx10'] = b
    r['idx14'] = (100+b)*24223.10/24111.90-100
    for t in ('10','14'):
        r['ex'+t] = r['ret'+t]-r['idx'+t]
other = [r for r in rows if r['tier']=='Other']
positive = [r for r in rows if r['tier']!='Other']
assert (len(positive),len(other)) == (9,28)
for r in positive:
    peers = [s for s in other if s['proxy_date']==r['proxy_date']]
    assert all(abs(s['idx14']-r['idx14']) < 0.00001 for s in peers)
    for t in ('10','14'):
        r['alt'+t] = mean(s['ret'+t] for s in peers)
        r['gap'+t] = r['ret'+t]-r['alt'+t]
    r['watch_gap'] = r['ret14']-mean(s['ret14'] for s in peers if s['action_group']=='WATCH_WAIT')
    r['median_gap'] = r['ret14']-median(s['ret14'] for s in peers)
    r['trim_top'] = r['ret14']-mean(sorted(s['ret14'] for s in peers)[:-1])

for t in ('10','14'):
    print('December', t, 'price %, index %, excess pp, other %, gap pp, beats index, beats other mean')
    for name, group in [('Policy',[r for r in positive if r['tier']=='Policy']),
                        ('Research',[r for r in positive if r['tier']=='Research']),
                        ('All',positive), ('Ex R Systems',[r for r in positive if r['symbol']!='RSYSTEMS'])]:
        print(name, *(round(mean(r[k+t] for r in group),4) for k in ('ret','idx','ex','alt','gap')),
              *(sum(r[k+t]>0 for r in group) for k in ('ex','gap')))
        if t=='14':
            print('  vs watch, vs median, removing best other on every date:', *(
                round(mean(r[k] for r in group),4) for k in ('watch_gap','median_gap','trim_top')))
for date in sorted({r['proxy_date'] for r in rows}):
    for tier in ('Policy','Research','Other'):
        cohort = [r for r in rows if r['tier']==tier and r['proxy_date']==date]
        if cohort:
            print(date,tier,len(cohort),round(mean(r['ret14'] for r in cohort),3),
                  ' '.join('%s %+.2f'%(r['symbol'],r['ret14']) for r in cohort))
with open('results.csv','w',newline='',encoding='utf-8') as f:
    cols = 'symbol tier proxy_date ret10 idx10 ex10 alt10 gap10 ret14 idx14 ex14 alt14 gap14 watch_gap median_gap trim_top'.split()
    w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
    w.writeheader()
    for r in rows:
        w.writerow({k:round(r[k],6) if isinstance(r.get(k),float) else r.get(k,'') for k in cols})

policy = [r for r in positive if r['tier']=='Policy']
for group in [positive,policy]:
    dates = sorted({r['proxy_date'] for r in group})
    gaps = [mean(r['gap14'] for r in group if r['proxy_date']==d) for d in dates]
    print('Equal date gap',len(group),gaps,mean(gaps))
print('Ex Garware policy gap',mean(r['gap14'] for r in policy if r['symbol']!='GRWRHITECH'))
