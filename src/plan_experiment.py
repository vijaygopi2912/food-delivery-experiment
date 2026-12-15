"""Work out the sample size and break-even point BEFORE the experiment, from past orders only."""
import duckdb
import numpy as np
import pandas as pd
from scipy.stats import norm

from simulate_orders import ROOT, load_assumptions

SMALLEST_UPLIFT = 0.20  # smallest rise in orders the test must be able to detect
POWER, ALPHA = 0.80, 0.05

a = load_assumptions()
with duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True) as db:
    # Rehearsal: the same rule and length as the real test, applied to the last 28 days of history.
    rehearsal = db.sql("""
        select customer_id, count(*) filter (where order_date >= date '2025-06-03') as orders
        from fct_orders where is_delivered
        group by customer_id
        having count(*) filter (where order_date between date '2025-04-04' and date '2025-06-02') > 0
    """).df().orders
    available, basket = db.sql("""
        select count(distinct customer_id) filter (where order_date >= date '2025-05-02'), avg(basket_aed)
        from fct_orders where is_delivered
    """).fetchone()

basket = float(basket)
z = norm.ppf(1 - ALPHA / 2) + norm.ppf(POWER)
difference = SMALLEST_UPLIFT * rehearsal.mean()
needed = int(np.ceil(2 * (z * rehearsal.std() / difference) ** 2))
detectable = z * rehearsal.std() * np.sqrt(2 / (available / 2)) / rehearsal.mean()
paid = a.margin_rate * basket + a.delivery_fee - a.courier_cost
free = a.margin_rate * basket - a.courier_cost

plan = pd.DataFrame([
    ("Orders per customer in 28 days, before the test", round(rehearsal.mean(), 3)),
    ("Standard deviation of orders per customer", round(rehearsal.std(), 3)),
    ("Smallest uplift to detect", SMALLEST_UPLIFT),
    ("Customers needed per group", needed),
    ("Customers available per group", available // 2),
    ("Smallest uplift detectable with those available", round(detectable, 3)),
    ("Average basket before the test (AED)", round(basket, 2)),
    ("Expected profit per order with the fee (AED)", round(paid, 2)),
    ("Expected profit per order with free delivery (AED)", round(free, 2)),
    ("Uplift in orders needed to break even", round(paid / free - 1, 3)),
], columns=["measure", "value"])
plan.to_csv(ROOT / "outputs" / "experiment_plan.csv", index=False, lineterminator="\n")
print(plan.to_string(index=False))
