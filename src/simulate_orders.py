"""Simulate six months of orders for Lantern Eats, an invented delivery company.

Everything written by this script is SIMULATED. The inputs are in data/assumptions.csv.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SEED = 2025
START = pd.Timestamp("2025-01-01")
DAYS = 181  # 1 January to 30 June 2025
ZONES = ["Central", "Harbour", "Outer"]
CUISINES = ["Indian", "Arabic", "Burgers", "Pizza", "Asian", "Healthy"]
HOURS = np.arange(10, 24)
HOUR_WEIGHTS = np.array([1, 2, 6, 7, 4, 2, 2, 3, 6, 9, 9, 6, 3, 1]) / 61


def load_assumptions():
    return pd.read_csv(ROOT / "data" / "assumptions.csv").set_index("name")["value"]


def save(df, name):
    df.to_csv(RAW / name, index=False, lineterminator="\n")


def later_order_days(rng, rate, first_gap_from, last_day, quit_share):
    """Order days after first_gap_from, and whether the customer is still active at the end.

    shortcut: at most one order per customer per day, change if same-day repeats matter.
    """
    days, day = [], first_gap_from
    while True:
        day += max(1, round(rng.exponential(1 / rate)))
        if day > last_day:
            return days, True
        days.append(day)
        if rng.random() < quit_share:
            return days, False


def order_details(rng, a, customer_zone, vendors, late):
    """The parts of an order that do not depend on the customer's history."""
    in_zone = vendors.loc[vendors.zone == customer_zone, "vendor_id"].to_numpy()
    pool = in_zone if rng.random() < 0.8 else vendors.vendor_id.to_numpy()
    promised = int(rng.integers(25, 46))
    return {
        "vendor_id": rng.choice(pool),
        "minute_of_day": int(rng.choice(HOURS, p=HOUR_WEIGHTS)) * 60 + int(rng.integers(0, 60)),
        "basket_aed": round(a.basket_median * np.exp(rng.normal(0, a.basket_spread)), 2),
        "promised_minutes": promised,
        "actual_minutes": promised + int(rng.integers(11, 36) if late else rng.integers(-10, 11)),
    }


def finish_orders(rows, start, prefix):
    """Turn simulated rows into an order file sorted by time."""
    orders = pd.DataFrame(rows)
    orders["ordered_at"] = (
        start + pd.to_timedelta(orders.day, "D") + pd.to_timedelta(orders.minute_of_day, "min")
    )
    orders = orders.sort_values(["ordered_at", "customer_id"]).reset_index(drop=True)
    orders["order_id"] = [f"{prefix}{i:05d}" for i in range(1, len(orders) + 1)]
    orders["actual_minutes"] = orders.actual_minutes.where(orders.status == "delivered").astype("Int64")
    return orders[["order_id", "customer_id", "vendor_id", "ordered_at", "basket_aed", "delivery_fee_aed",
                   "voucher_used", "promised_minutes", "actual_minutes", "status"]]


def simulate():
    """Return clean customers, vendors and orders, plus each customer's hidden state."""
    rng = np.random.default_rng(SEED)
    a = load_assumptions()

    n_vendors = int(a.vendors)
    vendors = pd.DataFrame({
        "vendor_id": [f"V{i:03d}" for i in range(1, n_vendors + 1)],
        "vendor_name": [f"Restaurant {i:03d}" for i in range(1, n_vendors + 1)],
        "cuisine": rng.choice(CUISINES, n_vendors),
        "zone": rng.choice(ZONES, n_vendors, p=[0.45, 0.30, 0.25]),
    })

    n = int(a.customers)
    inner = (1 - a.outer_zone_share) / 2
    customers = pd.DataFrame({
        "customer_id": [f"C{i:05d}" for i in range(1, n + 1)],
        "zone": rng.choice(ZONES, n, p=[inner, inner, a.outer_zone_share]),
    })
    first_days = rng.integers(0, DAYS, n)

    rows, hidden = [], []
    for customer_id, zone, first_day in zip(customers.customer_id, customers.zone, first_days):
        outer = zone == "Outer"
        late_share = a.late_share_outer if outer else a.late_share_inner
        late, voucher = rng.random() < late_share, rng.random() < a.voucher_share
        first = order_details(rng, a, zone, vendors, late)
        rows.append({"customer_id": customer_id, "day": first_day, "voucher_used": voucher,
                     "status": "delivered", "delivery_fee_aed": a.delivery_fee, **first})

        weekend = (START + pd.Timedelta(days=int(first_day))).dayofweek >= 5
        log_odds = (a.return_log_odds + a.late_effect * late + a.voucher_effect * voucher
                    + a.outer_effect * outer + a.weekend_effect * weekend
                    + a.basket_effect * first["basket_aed"])
        rate = rng.gamma(a.rate_shape, a.orders_per_day / a.rate_shape)
        days, active = [], rng.random() < 1 / (1 + np.exp(-log_odds))
        if active:
            days, active = later_order_days(rng, rate, int(first_day), DAYS - 1, a.quit_share)
        for day in days:
            rows.append({"customer_id": customer_id, "day": day, "voucher_used": False,
                         "status": "cancelled" if rng.random() < a.cancel_share else "delivered",
                         "delivery_fee_aed": a.delivery_fee,
                         **order_details(rng, a, zone, vendors, rng.random() < late_share)})
        hidden.append({"customer_id": customer_id, "zone": zone, "rate": rate, "active": active})

    return customers, vendors, finish_orders(rows, START, "H"), pd.DataFrame(hidden)


def add_mess(customers, orders):
    """Add the faults a real export often has, so the cleaning step has work to do."""
    rng = np.random.default_rng(SEED + 1)
    customers = customers.copy()
    for style in (str.upper, lambda z: f" {z.lower()} "):
        picked = rng.choice(len(customers), 150, replace=False)
        customers.loc[picked, "zone"] = customers.loc[picked, "zone"].str.strip().str.title().map(style)
    repeated = orders.sample(200, random_state=SEED)
    return customers, pd.concat([orders, repeated]).sort_values("order_id", kind="stable")


if __name__ == "__main__":
    customers, vendors, orders, _ = simulate()
    messy_customers, messy_orders = add_mess(customers, orders)
    save(messy_customers, "customers.csv")
    save(vendors, "vendors.csv")
    save(messy_orders, "orders.csv")
    print(f"Simulated {len(orders):,} orders from {len(customers):,} customers "
          f"(file has {len(messy_orders) - len(orders)} repeated rows added on purpose)")
