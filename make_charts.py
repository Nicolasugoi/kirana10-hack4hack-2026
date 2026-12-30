#!/usr/bin/env python3
"""Charts for the Kirana10 board report. Reads output/results.json."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = json.loads(Path("output/results.json").read_text())
OUT = Path("output/charts"); OUT.mkdir(parents=True, exist_ok=True)
NAVY, TEAL, RED, AMBER, GREY = "#14335c", "#0e7c7b", "#c0392b", "#e67e22", "#7f8c8d"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 200})
MONTHS = ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"]
KEYS = [f"2026-{m:02d}" for m in range(4, 12)]


def save(fig, name):
    fig.tight_layout(); fig.savefig(OUT / name); plt.close(fig); print(name)


# 1 dashboard vs clean GMV + CM/order
dash = [R["B_dashboard"]["monthly_dashboard"][k]["gmv"] / 1e7 for k in KEYS]
clean = [R["B_dashboard"]["monthly_clean"][k]["gmv"] / 1e7 for k in KEYS]
cm = [R["B_dashboard"]["monthly_clean"][k]["cm_per_order"] for k in KEYS]
fig, ax = plt.subplots(figsize=(7.2, 3.4))
x = np.arange(8)
ax.bar(x - 0.2, dash, 0.4, label="Dashboard GMV (all rows)", color=GREY)
ax.bar(x + 0.2, clean, 0.4, label="Clean delivered GMV", color=NAVY)
ax.set_xticks(x, MONTHS); ax.set_ylabel("GMV (₹ crore)"); ax.set_ylim(0, 4.2)
ax.legend(frameon=False, fontsize=8)
for i, (a, b) in enumerate(zip(dash, clean)):
    ax.text(i - 0.2, a + 0.07, f"{a:.2f}", ha="center", fontsize=7.5)
    ax.text(i + 0.2, b + 0.07, f"{b:.2f}", ha="center", fontsize=7.5)
ax.set_title("GMV: dashboard vs clean delivered (₹ crore)", loc="left", fontweight="bold")
save(fig, "gmv_dashboard_clean.png")

fig, ax = plt.subplots(figsize=(7.2, 3.2))
cols = [TEAL if v >= 0 else RED for v in cm]
ax.bar(MONTHS, cm, color=cols); ax.axhline(0, color="black", lw=0.8)
ax.set_ylim(-88, 38)
ax.set_ylabel("CM per delivered order (₹)")
for i, v in enumerate(cm):
    ax.text(i, v + (2 if v >= 0 else -6), f"{v:.0f}", ha="center", fontsize=8)
ax.set_title("Contribution margin per clean delivered order (₹)", loc="left", fontweight="bold")
save(fig, "cm_monthly.png")

# 2 margin bridge waterfall Sep -> Nov
b = R["B_bridge"]; sep, delta = b["sep"]["cm"], b["delta"]
labels = ["Sep CM", "Discount\n(FEST50)", "Basket GMV", "COGS\n(smaller basket)", "Rider\n(slower)", "Delivery\nfee", "Gateway", "Refunds\n(diluted)", "Nov CM"]
vals = [sep, delta["discount"], delta["gmv"], delta["cogs"], delta["rider"],
        delta["delivery_fee"], delta["gateway"], delta["refunds"], b["nov"]["cm"]]
fig, ax = plt.subplots(figsize=(7.4, 3.8))
cum = sep
for i, (lab, v) in enumerate(zip(labels, vals)):
    if i == 0:
        ax.bar(i, v, color=NAVY); ax.text(i, v + 3, f"{v:.2f}", ha="center", fontweight="bold")
    elif i == len(vals) - 1:
        ax.bar(i, v, color=RED); ax.text(i, v - 8, f"{v:.2f}", ha="center", fontweight="bold")
    else:
        ax.bar(i, abs(v), bottom=min(cum, cum + v),
               color=TEAL if v > 0 else RED)
        ax.plot([i - 0.4, i + 0.4], [cum, cum], color=GREY, lw=0.7, ls=":")
        ax.text(i, max(cum, cum + v) + 3, f"{v:+.1f}",
                ha="center", fontsize=8)
        cum += v
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(range(len(labels)), labels, fontsize=7.5)
ax.set_ylabel("₹ per delivered order"); ax.set_ylim(-95, 45)
ax.set_title("Margin bridge: September → November CM per order (₹, bars sum to −88.05)",
             loc="left", fontweight="bold", fontsize=10)
save(fig, "bridge.png")

# 3 FEST50 share + discount/order
share = [0, 0, 0, 0, 0, 0, R["B_fest50"]["2026-10"]["share"] * 100,
         R["B_fest50"]["2026-11"]["share"] * 100]
disc = [R["B_dashboard"]["monthly_clean"][k]["discount"] for k in KEYS]
fig, ax = plt.subplots(figsize=(7.2, 3.3))
ax.bar(MONTHS, disc, color=AMBER, label="Avg discount per delivered order (₹)")
ax.set_ylabel("₹ per order")
for i, v in enumerate(disc):
    ax.text(i, v + 2, f"{v:.0f}", ha="center", fontsize=8)
ax2 = ax.twinx(); ax2.plot(MONTHS, share, color=RED, marker="o", lw=2)
ax2.set_ylabel("FEST50 share of orders (%)"); ax2.set_ylim(0, 75); ax2.grid(False)
ax.set_title("Discount per order jumps ₹15.69 (Sep) → ₹96.91 (Nov); FEST50 = 55.6% of Nov orders",
             loc="left", fontweight="bold", fontsize=9.5)
save(fig, "fest50.png")

# 4 refunds per order + ring
ref = [R["B_refunds_monthly"][k]["refund_per_order"] for k in KEYS]
ring = [R["B_ring_monthly"].get(k, {"refunds": 0})["refunds"] /
        R["B_dashboard"]["monthly_clean"][k]["orders"] for k in KEYS]
fig, ax = plt.subplots(figsize=(7.2, 3.3))
ax.bar(MONTHS, ref, color=GREY, label="All refunds / order")
ax.bar(MONTHS, ring, color=RED, label="Refund ring / order")
ax.set_ylabel("₹ per delivered order"); ax.legend(frameon=False, fontsize=8)
for i, v in enumerate(ref):
    ax.text(i, v + 0.3, f"{v:.1f}", ha="center", fontsize=8)
ax.set_title("Refunds per order: the Hyderabad ring is most of the increase from August",
             loc="left", fontweight="bold", fontsize=9.5)
save(fig, "refunds.png")

# 5 app conversion by city
cities = list(R["A8"]["city_diff_pp"].keys())
diffs = [R["A8"]["city_diff_pp"][c] for c in cities]
fig, ax = plt.subplots(figsize=(7.2, 3.3))
ax.barh(cities, diffs, color=TEAL)
ax.axvline(0, color="black", lw=0.8)
for i, v in enumerate(diffs):
    ax.text(v + 0.02, i, f"+{v:.3f} pp", va="center", fontsize=8.5)
ax.set_xlim(0, 0.95); ax.set_xlabel("Conversion v5.0 − v4.9 within city, Sep–Nov (percentage points)")
ax.set_title("v5.0 beats v4.9 in every city (+0.736 pp weighted) — overall gap is rollout mix",
             loc="left", fontweight="bold", fontsize=9.5)
save(fig, "app.png")

# 6 B03 weekly late
wk = R["A6_weekly"]; labels = list(wk.keys())[::2]
vals = [wk[k][0] for k in list(wk.keys())]
fig, ax = plt.subplots(figsize=(7.2, 3.3))
ax.plot(list(wk.keys()), vals, color=RED, marker="o", ms=3)
ax.axhline(25, color=AMBER, ls="--", label="25% threshold")
ax.axhline(3, color=TEAL, ls=":", label="Typical store ≈3%")
ax.set_ylabel("Late share (%)"); ax.set_ylim(0, 80)
ax.set_xticks(range(0, len(wk), 4), [list(wk.keys())[i][5:] for i in range(0, len(wk), 4)],
              rotation=0, fontsize=8)
ax.legend(frameon=False, fontsize=8)
ax.set_title("Store B03 weekly late share: ~3% until week of 7 Sep, then 53–72%",
             loc="left", fontweight="bold", fontsize=9.5)
save(fig, "b03.png")

# 7 CAC Oct (log-ish: annotate, cap axis with break note)
cac = R["A10"]["cac"]
order = ["referral", "meta_ads", "google_ads", "influencer"]
fig, ax = plt.subplots(figsize=(7.2, 3.3))
vals = [cac[c] for c in order]
ax.bar(order, vals, color=[TEAL, NAVY, NAVY, RED])
ax.set_ylabel("October CAC (₹ per signup)")
for i, v in enumerate(vals):
    ax.text(i, v + 90, f"₹{v:,.2f}", ha="center", fontsize=9, fontweight="bold")
ax.set_ylim(0, 4300)
ax.set_title("October CAC: influencer costs 32× referral per signup", loc="left",
             fontweight="bold")
save(fig, "cac.png")
print("done")
