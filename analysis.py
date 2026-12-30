#!/usr/bin/env python3
"""
Hack4Hack Analytics Challenge 2026 - Round 1 (Kirana10)
Reproduces Part A answers and Part B metrics from the raw CSV files.

Usage:
    python analysis.py [path_to_dataset_folder]

Default dataset folder: data/Kirana10_Round1_Dataset
Outputs: output/results.json and prints the Part A answer sheet.

Cleaning rules (per problem statement section 04, "Clean data"):
  1. Exact duplicate rows removed (ingestion retries).
  2. QA test accounts (customer_id starting with "QA") and lab store S000 removed.
  3. Every amount in rupees: Pune stores P01/P02/P03 moved to a new POS on
     15 Sep 2026 (IST) that records paise, so gmv/discount/delivery_fee for
     those stores from that date are divided by 100. Evidence: median gmv
     jumps from ~Rs390 to ~Rs34,500 overnight on 15 Sep, discount caps jump
     from Rs150 to 15,000, delivery fees from Rs40 to 4,000; dividing by 100
     restores the same distributions as every other store. Refunds were not
     changed and always record rupees, so refunds are untouched.
All dates/months are IST (UTC+5:30); weeks start Monday.
Unless stated otherwise, clean delivered orders only.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

IST = "Asia/Kolkata"
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/Kirana10_Round1_Dataset")
OUT = Path("output")
OUT.mkdir(exist_ok=True)


def load():
    orders = pd.read_csv(DATA / "orders.csv", low_memory=False)
    customers = pd.read_csv(DATA / "customers.csv", low_memory=False)
    refunds = pd.read_csv(DATA / "refunds.csv", low_memory=False)
    stores = pd.read_csv(DATA / "stores.csv", low_memory=False)
    marketing = pd.read_csv(DATA / "marketing_spend.csv", low_memory=False)
    sessions = pd.read_csv(DATA / "app_sessions_daily.csv", low_memory=False)
    return orders, customers, refunds, stores, marketing, sessions


def clean_orders(raw):
    o = raw.drop_duplicates().copy()                      # exact duplicates
    o["ts"] = pd.to_datetime(o["order_ts_utc"], utc=True).dt.tz_convert(IST)
    o = o[~o["customer_id"].str.startswith("QA")]         # test accounts
    o = o[o["store_id"] != "S000"]                        # lab store
    paise = o["store_id"].isin(["P01", "P02", "P03"]) & (o["ts"] >= "2026-09-15")
    for col in ["gmv", "discount", "delivery_fee"]:
        o[col] = np.where(paise, o[col] / 100.0, o[col])  # paise -> rupees
    o["ym"] = o["ts"].dt.strftime("%Y-%m")
    o["net_revenue"] = o["gmv"] - o["discount"] + o["delivery_fee"]
    o["late"] = o["delivered_minutes"] > o["promised_minutes"] + 5
    return o


def add_margin(delivered, refunds):
    """Contribution margin per finance cost model (section 04)."""
    d = delivered.copy()
    refund_by_order = refunds.groupby("order_id")["amount_inr"].sum()
    d["refunds"] = d["order_id"].map(refund_by_order).fillna(0.0)
    gateway = np.where(d["payment_method"].isin(["UPI", "card"]),
                       0.018 * d["net_revenue"], 0.0)
    d["cm"] = (d["net_revenue"]
               - 0.76 * d["gmv"]                                   # COGS
               - (32 + 1.50 * d["delivered_minutes"])              # rider
               - 6                                                 # packaging
               - gateway                                           # gateway
               - d["refunds"])                                     # refunds
    return d


def repeat_cohort(delivered, customers, first_from, first_to):
    """Customers signed up >= 1 Apr 2026 IST whose first clean delivered
    order falls in [first_from, first_to] IST; 30-day (<=720h) repeat."""
    signup = pd.to_datetime(customers["signup_ts_utc"], utc=True).dt.tz_convert(IST)
    eligible = set(customers.loc[signup >= "2026-04-01", "customer_id"])
    d = delivered[delivered["customer_id"].isin(eligible)].sort_values("ts")
    first = d.groupby("customer_id").head(1)
    first = first[(first["ts"] >= first_from) & (first["ts"] < first_to)]
    sub = d[d["customer_id"].isin(first["customer_id"])].copy()
    sub["rank"] = sub.groupby("customer_id").cumcount()
    second_ts = sub[sub["rank"] == 1].set_index("customer_id")["ts"]
    gap_h = (second_ts - first.set_index("customer_id")["ts"]).dt.total_seconds() / 3600
    repeated = (gap_h <= 720).reindex(first["customer_id"]).fillna(False)
    return first.assign(repeated=repeated.values)


def main():
    raw, customers, refunds, stores, marketing, sessions = load()
    o = clean_orders(raw)
    d = add_margin(o[o["status"] == "delivered"], refunds)
    R = {}

    # ---- A1: clean delivered orders, 1 Apr - 30 Nov 2026 IST
    period = d[(d["ts"] >= "2026-04-01") & (d["ts"] < "2026-12-01")]
    R["A1"] = int(len(period))

    # ---- A2: October 2026 net revenue
    R["A2"] = round(float(d[d["ym"] == "2026-10"]["net_revenue"].sum()))

    # ---- A3: CM per order Sep / Nov
    R["A3"] = {m: round(float(d[d["ym"] == m]["cm"].mean()), 2)
               for m in ["2026-09", "2026-11"]}

    # ---- A4: July first-order cohort repeat
    july = repeat_cohort(d, customers, "2026-07-01", "2026-08-01")
    R["A4"] = {"cohort": int(len(july)),
               "repeat_pct": round(100 * float(july["repeated"].mean()), 2)}

    # ---- A5: Apr-Aug first order, late vs on time
    cohort = repeat_cohort(d, customers, "2026-04-01", "2026-09-01")
    R["A5"] = {("late" if late else "on_time"):
               round(100 * float(g["repeated"].mean()), 2)
               for late, g in cohort.groupby("late")}
    R["A5_counts"] = {("late" if late else "on_time"): int(len(g))
                      for late, g in cohort.groupby("late")}

    # ---- A6: worst late share Nov; first week above 25%
    nov = d[d["ym"] == "2026-11"]
    late_share = nov.groupby("store_id")["late"].mean().sort_values(ascending=False)
    worst = str(late_share.index[0])
    w = d[d["store_id"] == worst].copy()
    w["monday"] = (w["ts"].dt.tz_localize(None).dt.normalize()
                   - pd.to_timedelta(w["ts"].dt.weekday, unit="D"))
    weekly = w.groupby("monday")["late"].agg(["mean", "size"])
    first_above = weekly[weekly["mean"] > 0.25].index.min()
    R["A6"] = {"store_id": worst,
               "nov_late_pct": round(100 * float(late_share.iloc[0]), 2),
               "first_week_above_25": str(first_above.date())}
    R["A6_weekly"] = {str(k.date()): [round(100 * float(v["mean"]), 2), int(v["size"])]
                      for k, v in weekly.iterrows()}

    # ---- A7: refund abuse ring.
    # Signal: 9 device_ids each carry 5-22 accounts (normal max is 4, and the
    # only other 5+ device has zero refunds); those 126 Hyderabad accounts
    # refund on ~74% of orders at ~Rs661 (item_missing, ~88% of GMV) vs 2.9%
    # of orders at ~Rs111 for everyone else. Their orders are routed to four
    # riders far beyond chance (84% vs 15% for other H02/H03 orders).
    device_counts = customers["device_id"].value_counts()
    refund_by_order = refunds.groupby("order_id")["amount_inr"].sum()
    dd = d.copy()
    dd["refund_amt"] = dd["order_id"].map(refund_by_order).fillna(0.0)
    cust = dd.groupby("customer_id").agg(
        orders=("order_id", "size"),
        refunded=("refund_amt", lambda x: int((x > 0).sum())),
        refund_total=("refund_amt", "sum"))
    cust = cust.join(customers.set_index("customer_id")[["device_id", "city"]])
    cust["device_n"] = cust["device_id"].map(device_counts)
    ring = cust[(cust["device_n"] >= 5) & (cust["refund_total"] > 0)]
    ring_orders = dd[dd["customer_id"].isin(ring.index)]
    rider_share = ring_orders["rider_id"].value_counts(normalize=True)
    riders = sorted(rider_share[rider_share > 0.10].index.tolist())
    R["A7"] = {"rider_ids": riders,
               "accounts": int(len(ring)),
               "devices": int(ring["device_id"].nunique()),
               "refunded_inr": round(float(ring["refund_total"].sum()))}

    # ---- A8: app v5.0 conversion, Simpson's paradox check
    s = sessions.copy()
    s["date"] = pd.to_datetime(s["date_ist"])
    s = s[(s["date"] >= "2026-09-01") & (s["date"] <= "2026-11-30")]
    overall = s.groupby("app_version").agg(sess=("sessions", "sum"),
                                           ords=("orders_placed", "sum"))
    overall["conv"] = overall["ords"] / overall["sess"]
    by_city = s.groupby(["city", "app_version"]).agg(
        sess=("sessions", "sum"), ords=("orders_placed", "sum")).reset_index()
    by_city["conv"] = by_city["ords"] / by_city["sess"]
    piv = by_city.pivot(index="city", columns="app_version",
                        values=["conv", "sess"])
    diff_pp = (piv[("conv", 5.0)] - piv[("conv", 4.9)]) * 100
    weighted = float((diff_pp * piv[("sess", 5.0)]).sum() / piv[("sess", 5.0)].sum())
    R["A8"] = {"conv_4.9_pct": round(100 * float(overall.loc[4.9, "conv"]), 3),
               "conv_5.0_pct": round(100 * float(overall.loc[5.0, "conv"]), 3),
               "within_city_diff_pp": round(weighted, 3),
               "verdict": "better" if weighted > 0 else "worse",
               "city_diff_pp": {c: round(float(v), 3) for c, v in diff_pp.items()}}

    # ---- A9: FEST50 existing vs new customers
    fest = d[d["coupon_code"] == "FEST50"]
    existing = set(d[d["ts"] < "2026-10-01"]["customer_id"])
    fest_existing = fest[fest["customer_id"].isin(existing)]
    aug_sep = d[(d["ym"].isin(["2026-08", "2026-09"]))
                & d["customer_id"].isin(fest_existing["customer_id"].unique())]
    oct_nov = d[(d["ym"].isin(["2026-10", "2026-11"]))
                & d["customer_id"].isin(fest_existing["customer_id"].unique())]
    R["A9"] = {"pct_existing": round(100 * len(fest_existing) / len(fest), 2),
               "fest_orders": int(len(fest)),
               "avg_gmv_aug_sep": round(float(aug_sep["gmv"].mean()), 2),
               "avg_gmv_oct_nov": round(float(oct_nov["gmv"].mean()), 2)}

    # ---- A10: October CAC by paid channel
    marketing["date"] = pd.to_datetime(marketing["date_ist"])
    oct_spend = marketing[(marketing["date"].dt.year == 2026)
                          & (marketing["date"].dt.month == 10)
                          ].groupby("channel")["spend_inr"].sum()
    signup = pd.to_datetime(customers["signup_ts_utc"], utc=True).dt.tz_convert(IST)
    oct_signups = customers[(signup.dt.year == 2026) & (signup.dt.month == 10)
                            & ~customers["customer_id"].str.startswith("QA")
                            ]["acquisition_channel"].value_counts()
    cac = {ch: round(float(oct_spend[ch] / oct_signups[ch]), 2)
           for ch in ["google_ads", "meta_ads", "referral", "influencer"]}
    R["A10"] = {"cac": cac,
                "cheapest": min(cac, key=cac.get),
                "most_expensive": max(cac, key=cac.get),
                "oct_spend": {k: round(float(v), 2) for k, v in oct_spend.items()},
                "oct_signups": {k: int(v) for k, v in oct_signups.items()}}

    # ================= Part B metrics =================
    # Dashboard rebuild: dashboard GMV = raw rows, all statuses, duplicates
    # and QA/S000 included, Pune units corrected (Apr 2.04cr, Nov 3.70cr).
    raw2 = raw.copy()
    raw2["ts"] = pd.to_datetime(raw2["order_ts_utc"], utc=True).dt.tz_convert(IST)
    paise_raw = raw2["store_id"].isin(["P01", "P02", "P03"]) & (raw2["ts"] >= "2026-09-15")
    raw2["gmv_r"] = np.where(paise_raw, raw2["gmv"] / 100.0, raw2["gmv"])
    raw2["ym"] = raw2["ts"].dt.strftime("%Y-%m")
    dash = raw2.groupby("ym").agg(orders=("order_id", "size"), gmv=("gmv_r", "sum"))
    clean_m = d.groupby("ym").agg(orders=("order_id", "size"), gmv=("gmv", "sum"),
                                  net_revenue=("net_revenue", "sum"),
                                  cm_total=("cm", "sum"), cm_per_order=("cm", "mean"),
                                  discount=("discount", "mean"),
                                  delivery_fee=("delivery_fee", "mean"),
                                  refunds=("refunds", "mean"),
                                  delivered_min=("delivered_minutes", "mean"),
                                  late_pct=("late", "mean"))
    # Gap decomposition Apr & Nov: cancelled / duplicates / QA+S000
    gap = {}
    for m in ["2026-04", "2026-11"]:
        rm = raw2[raw2["ym"] == m]
        dedup = rm.drop_duplicates()
        no_qa = dedup[~dedup["customer_id"].str.startswith("QA")
                      & (dedup["store_id"] != "S000")]
        delivered_only = no_qa[no_qa["status"] == "delivered"]
        gap[m] = {
            "dashboard_gmv": float(rm["gmv_r"].sum()),
            "dashboard_orders": int(len(rm)),
            "duplicate_gmv": float(rm["gmv_r"].sum() - dedup["gmv_r"].sum()),
            "duplicate_orders": int(len(rm) - len(dedup)),
            "qa_s000_gmv": float(dedup["gmv_r"].sum() - no_qa["gmv_r"].sum()),
            "qa_s000_orders": int(len(dedup) - len(no_qa)),
            "cancelled_gmv": float(no_qa["gmv_r"].sum() - delivered_only["gmv_r"].sum()),
            "cancelled_orders": int(len(no_qa) - len(delivered_only)),
            "clean_gmv": float(delivered_only["gmv_r"].sum()),
            "clean_orders": int(len(delivered_only)),
        }
    R["B_dashboard"] = {"monthly_dashboard": dash.round(2).to_dict("index"),
                        "monthly_clean": clean_m.round(4).to_dict("index"),
                        "gap": gap}

    # Margin bridge Sep -> Nov: exact component decomposition (means).
    def components(df):
        gateway = np.where(df["payment_method"].isin(["UPI", "card"]),
                           0.018 * df["net_revenue"], 0.0)
        return {
            "gmv": float(df["gmv"].mean()),
            "discount": float(-df["discount"].mean()),
            "delivery_fee": float(df["delivery_fee"].mean()),
            "cogs": float(-0.76 * df["gmv"].mean()),
            "rider": float(-(32 + 1.50 * df["delivered_minutes"]).mean()),
            "packaging": -6.0,
            "gateway": float(-gateway.mean()),
            "refunds": float(-df["refunds"].mean()),
            "cm": float(df["cm"].mean()),
            "orders": int(len(df)),
        }
    sep, novm = components(d[d["ym"] == "2026-09"]), components(d[d["ym"] == "2026-11"])
    R["B_bridge"] = {"sep": sep, "nov": novm,
                     "delta": {k: novm[k] - sep[k] for k in sep if k != "orders"}}

    # Discount / coupon mix by month; FEST50 economics
    mix = d.groupby(["ym", "coupon_code"], dropna=False).agg(
        n=("order_id", "size"), disc=("discount", "mean"),
        gmv=("gmv", "mean"), cm=("cm", "mean")).reset_index()
    R["B_coupon_mix"] = mix.round(3).to_dict("records")
    fest_m = d[d["coupon_code"] == "FEST50"].groupby("ym").agg(
        n=("order_id", "size"), share=("order_id", "size"),
        disc=("discount", "mean"), gmv=("gmv", "mean"), cm=("cm", "mean"))
    fest_m["share"] = fest_m["n"] / d.groupby("ym").size()
    R["B_fest50"] = fest_m.round(4).to_dict("index")

    # Refund ring monthly impact
    ring_ids = set(ring.index)
    d["ring"] = d["customer_id"].isin(ring_ids)
    R["B_ring_monthly"] = d[d["ring"]].groupby("ym").agg(
        orders=("order_id", "size"), refunds=("refunds", "sum"),
        cm=("cm", "sum")).round(2).to_dict("index")
    R["B_refunds_monthly"] = d.groupby("ym").agg(
        refund_per_order=("refunds", "mean"), refund_total=("refunds", "sum"),
        refunded_orders=("refunds", lambda x: int((x > 0).sum()))).round(4).to_dict("index")

    # Store ops: late share + delivered minutes by store/month; broken store
    store_m = d.groupby(["store_id", "ym"]).agg(
        n=("order_id", "size"), late=("late", "mean"),
        mins=("delivered_minutes", "mean"), cm=("cm", "mean")).reset_index()
    R["B_store_month"] = store_m.round(4).to_dict("records")
    nov_store = nov.groupby("store_id").agg(
        n=("order_id", "size"), late=("late", "mean"),
        mins=("delivered_minutes", "mean"), cm=("cm", "mean"))
    R["B_nov_stores"] = nov_store.round(4).sort_values("late", ascending=False).to_dict("index")

    # Marketing: CAC + quality (repeat / CM of Oct signups by channel, 60d window to 30 Nov)
    signup_s = pd.Series(signup.values, index=customers["customer_id"])
    chan = customers.set_index("customer_id")["acquisition_channel"]
    oct_cust = customers[(signup.dt.year == 2026) & (signup.dt.month == 10)
                         & ~customers["customer_id"].str.startswith("QA")].copy()
    oct_orders = d[d["customer_id"].isin(oct_cust["customer_id"])]
    quality = oct_orders.groupby(oct_orders["customer_id"].map(chan)).agg(
        orders=("order_id", "size"), customers=("customer_id", "nunique"),
        cm_total=("cm", "sum"), cm_per_order=("cm", "mean"))
    quality["signup_customers"] = oct_signups
    quality["orders_per_signup"] = quality["orders"] / quality["signup_customers"]
    quality["cm_per_signup"] = quality["cm_total"] / quality["signup_customers"]
    R["B_channel_quality_oct"] = quality.round(3).to_dict("index")
    # Influencer cohort overall (Sep-Nov signups)
    inf_cust = customers[(customers["acquisition_channel"] == "influencer")]
    inf_orders = d[d["customer_id"].isin(inf_cust["customer_id"])]
    R["B_influencer"] = {"signups": int(len(inf_cust)),
                         "orders": int(len(inf_orders)),
                         "cm_total": round(float(inf_orders["cm"].sum()), 2),
                         "spend_total": round(float(
                             marketing[marketing["channel"] == "influencer"]
                             ["spend_inr"].sum()), 2)}

    # New-store / growth decomposition: orders by store open cohort
    store_open = stores.set_index("store_id")["open_date"]
    R["B_stores"] = stores.to_dict("records")
    R["B_orders_by_city_month"] = (
        d.merge(stores[["store_id", "city"]], on="store_id")
         .groupby(["city", "ym"]).size().unstack(fill_value=0).to_dict("index"))

    # Cancellation rate by month (clean)
    R["B_cancel_rate"] = (o.groupby("ym")["status"]
                          .apply(lambda x: float((x == "cancelled").mean()))
                          .round(4).to_dict())

    (OUT / "results.json").write_text(json.dumps(R, indent=2, default=str))
    print(json.dumps({k: R[k] for k in
                      ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8", "A9", "A10"]},
                     indent=2))
    print("\nWrote", OUT / "results.json")


if __name__ == "__main__":
    main()
