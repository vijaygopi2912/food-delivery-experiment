"""Simulate the free delivery experiment, 1 to 28 July 2025.

Everything written by this script is SIMULATED. The true effects are in data/assumptions.csv.
"""
import numpy as np
import pandas as pd

from simulate_orders import DAYS, SEED, START, finish_orders, later_order_days, load_assumptions, order_details, save, simulate

TEST_START = START + pd.Timedelta(days=DAYS)  # 1 July 2025

if __name__ == "__main__":
    rng = np.random.default_rng(SEED + 2)
    a = load_assumptions()
    _, vendors, history, hidden = simulate()

    recent = (history.status == "delivered") & (history.ordered_at >= TEST_START - pd.Timedelta(days=60))
    people = hidden[hidden.customer_id.isin(history[recent].customer_id)].copy()
    people["experiment_group"] = rng.choice(["Control", "Free delivery"], len(people))

    rows = []
    for person in people.itertuples():
        if not person.active:  # this customer has already stopped ordering
            continue
        free = person.experiment_group == "Free delivery"
        rate = person.rate * (1 + a.uplift_effect * free)
        late_share = a.late_share_outer if person.zone == "Outer" else a.late_share_inner
        for day in later_order_days(rng, rate, -1, int(a.experiment_days) - 1, a.quit_share)[0]:
            order = order_details(rng, a, person.zone, vendors, rng.random() < late_share)
            order["basket_aed"] = round(order["basket_aed"] * (1 + a.basket_change * free), 2)
            rows.append({"customer_id": person.customer_id, "day": day, "voucher_used": False,
                         "status": "cancelled" if rng.random() < a.cancel_share else "delivered",
                         "delivery_fee_aed": 0.0 if free else a.delivery_fee, **order})

    orders = finish_orders(rows, TEST_START, "E")
    assignments = people[["customer_id", "experiment_group"]].assign(assigned_on=TEST_START.date())
    save(assignments, "experiment_assignments.csv")
    save(orders, "experiment_orders.csv")
    print(f"Simulated {len(orders):,} orders from {len(assignments):,} customers in the experiment")
