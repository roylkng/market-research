"""Render a compact overview from verified packet values."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

plt.switch_backend("Agg")

ROOT = Path(__file__).resolve().parent
prices = json.loads((ROOT / "performance/seven-name-price-followthrough-2026-12-14.json").read_text())
elgi = json.loads((ROOT / "elgi/opportunity.json").read_text())
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
                    "axes.spines.top": False, "axes.spines.right": False,
                    "axes.spines.left": False, "axes.spines.bottom": False})
fig = plt.figure(figsize=(15, 7.4), facecolor="#f6f5ef")
fig.text(.055, .93, "Investment intelligence | 14 December 2026", fontsize=13, color="#5e6c6c")
fig.text(.055, .865, "One material lead. One concentrated price result.", fontsize=23, weight="bold", color="#173f40")
left = fig.add_axes([.06,.30,.36,.44], facecolor="#f6f5ef")
right = fig.add_axes([.59,.30,.35,.44], facecolor="#f6f5ef")
labels = ["December gross land sale", "September group borrowings", "Dated equity reference"]
m = elgi["materiality"]
values = [m["gross_consideration_crore"],m["september_group_borrowings_crore"],m["equity_reference_crore"]]
left.barh(range(3),values,color=["#126b65","#bdc8c0","#d8dfd8"],height=.35)
left.set_yticks([])
left.invert_yaxis()
left.set_ylim(2.45,-.6)
left.set_xlim(0,320)
left.set_xlabel("INR crore",color="#5e6c6c",labelpad=10)
left.tick_params(axis="both",length=0)
left.set_title("Elgi Rubber: priority diligence",loc="left",fontsize=16,pad=25,weight="bold",color="#173f40")
for i,(label,value) in enumerate(zip(labels,values)):
    left.text(0,i-.25,label,va="bottom",fontsize=11,color="#344d4c")
    left.text(value+4,i,f"{value:.2f}",va="center",fontsize=12)
left.grid(axis="x",alpha=.15)
left.set_axisbelow(True)
names = ["HDFC Bank","ICICI Bank","CMS Info","R Systems","Infosys","TCS","Power Grid","Nifty 500 price"]
values = [r["raw_price_change_pct"] for r in prices["rows"]] + [prices["price_benchmarks"][0]["raw_price_change_pct"]]
right.barh(range(8),values,color=["#126b65" if v>=0 else "#a4493e" for v in values],height=.55)
right.set_yticks(range(8),names,fontsize=11)
right.invert_yaxis()
right.axvline(0,color="#adbdb6",lw=1)
right.set_xlim(-9,23)
right.set_xticks([-5,0,5,10,15,20])
right.tick_params(axis="both",length=0)
right.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f"{x:g}%"))
right.set_title("Original seven: raw price change",loc="left",fontsize=16,pad=25,weight="bold",color="#173f40")
right.grid(axis="x",alpha=.15)
right.set_axisbelow(True)
for i,value in enumerate(values):
    right.text(value+.5 if value>=0 else value-.5,i,f"{value:+.2f}%",va="center",ha="left" if value>=0 else "right",fontsize=11,weight="bold" if i==3 else "normal")
fig.text(.06,.125,"Gross sale = 67.0% of September group debt.\nNet receipts, lender releases and actual repayment remain open.\nEquity reference uses 14 Dec close and 30 Sep verified shares.",fontsize=10,color="#5e6c6c",linespacing=1.6)
fig.text(.54,.125,"30 Nov to 14 Dec closes. Original four-candidate mean +4.13%.\nWithout R Systems: −0.26%, concentration diagnostic only.\n10 sessions. No executed-return or selection-skill claim.",fontsize=10,color="#5e6c6c",linespacing=1.6)
fig.savefig(ROOT/"Investment_Intelligence_2026-12-14_Overview.png",dpi=160,facecolor=fig.get_facecolor())
