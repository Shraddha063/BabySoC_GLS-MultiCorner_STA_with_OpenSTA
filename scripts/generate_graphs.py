#!/usr/bin/env python3
import csv
from pathlib import Path
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parents[1]
with (root/"results/corner_summary.csv").open(newline="") as f:
    rows = list(csv.DictReader(f))
corners = [r["corner"] for r in rows]
series = [
 ("reference_setup_wns_ns","Reference setup WNS","setup_reference.png"),
 ("custom_setup_wns_ns","Custom setup WNS","setup_custom.png"),
 ("reference_hold_wns_ns","Reference hold WNS","hold_reference.png"),
 ("custom_hold_wns_ns","Custom hold WNS","hold_custom.png"),
]
out = root/"graphs"
out.mkdir(exist_ok=True)
for key,title,name in series:
    vals = [float(r[key]) for r in rows]
    fig,ax = plt.subplots(figsize=(11,5))
    ax.bar(corners,vals)
    ax.axhline(0,linewidth=.8)
    ax.set(title=title, xlabel="PVT corner", ylabel="WNS (ns)")
    ax.tick_params(axis="x",rotation=55)
    fig.tight_layout()
    fig.savefig(out/name,dpi=150)
    plt.close(fig)

for metric,title,name in [
 ("setup","Setup WNS: reference vs custom","setup_comparison.png"),
 ("hold","Hold WNS: reference vs custom","hold_comparison.png")]:
    fig,ax=plt.subplots(figsize=(11,5))
    x=list(range(len(rows))); width=.38
    ref=[float(r[f"reference_{metric}_wns_ns"]) for r in rows]
    cus=[float(r[f"custom_{metric}_wns_ns"]) for r in rows]
    ax.bar([i-width/2 for i in x],ref,width,label="Reference")
    ax.bar([i+width/2 for i in x],cus,width,label="Custom")
    ax.axhline(0,linewidth=.8)
    ax.set_xticks(x,corners,rotation=55,ha="right")
    ax.set(title=title,ylabel="WNS (ns)")
    ax.legend(); fig.tight_layout()
    fig.savefig(out/name,dpi=150); plt.close(fig)
print("Generated six graphs in", out)
