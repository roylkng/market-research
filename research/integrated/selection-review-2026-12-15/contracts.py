"""Economic sensitivities. INR crore. No implied probability, actual mix or trade."""
from math import isclose

headline = 1073.737
pace_equity = 169.77 * (431.70 / 2 / 10)
dssl_equity = 1220.30 * 1.273788
print("Reference equity scales",pace_equity,dssl_equity)
for om in [.15,.20,.25]:
    epc = headline/(1+om)
    service = headline-epc
    year1 = service/sum(1.035**i for i in range(15))
    assert isclose(epc+sum(year1*1.035**i for i in range(15)),headline)
    print("OM/EPC, gross EPC, OM, year1, 10pct, 20pct later",om,epc,service,year1,epc*.1,epc*.2)
    for supply_mix in [.7,.8,.9]:
        supply = epc*supply_mix
        print("Supply ratio, 30pct scheduled later, 10pct advance ceiling, BG face at full advance",
              supply_mix,.3*supply,.1*supply,.11*supply)
for days in [90,180,365]:
    print("Carry if INR100cr net borrowed, days, simple interest",days,100*.115*days/365)
for hurdle in [.08,.12,.16]:
    pv = sum((122.07/20)/(1+hurdle)**(q/4) for q in range(1,21))
    print("Annual rate, gross PV, PV minus 15pct support, upfront ceiling for 1pct of equity",
          hurdle,pv,pv*.85,pv*.85-.01*dssl_equity)
    if hurdle == .12:
        for cost in [55,65,75,85]:
            print("Upfront cost, pre-tax NPV, INR/share, % equity",cost,pv*.85-cost,
                  (pv*.85-cost)/1.273788,(pv*.85-cost)*100/dssl_equity)
for name,equity,amount in [('Pace',pace_equity,headline),('Dynacons',dssl_equity,122.07)]:
    print(name,"1pct equity, required net PV per 100 headline",.01*equity,equity/amount)
