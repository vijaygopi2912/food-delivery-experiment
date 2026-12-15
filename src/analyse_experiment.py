"""Did free delivery pay for itself? Follows docs/experiment-plan.md. The experiment is SIMULATED."""
import duckdb
import numpy as np
import pandas as pd
from scipy.stats import chisquare

from break_even_workbook import write_workbook
from charts import BLUE, GREY, MUTED, ORANGE, finish, plt
from simulate_orders import ROOT, load_assumptions

OUT = ROOT / "outputs"
SOURCE = "Simulated experiment"
DRAWS = 5000
BASKET_LIMIT, LATE_LIMIT, LARGE_ORDER_LIMIT = -0.05, 0.03, 0.25  # fixed in the plan


def save(df, name):
    df.round(4).to_csv(OUT / name, index=False, lineterminator="\n")
    print(f"\n{name}\n{df.round(4).to_string(index=False)}")


def totals(group, rng):
    """Group totals for the real sample (row 0) and for each bootstrap resample of customers."""
    values = group[["orders", "profit_aed", "basket_aed", "late_orders"]].to_numpy(float)
    n = len(values)
    weights = rng.multinomial(n, np.full(n, 1 / n), size=DRAWS)
    sums = np.vstack([values.sum(axis=0), weights @ values])
    orders, profit, basket, late = sums.T
    return {"orders": orders / n, "profit": profit / n, "basket": basket / orders, "late": late / orders}


def compare(data, seed):
    """Free delivery against control, with 95% intervals from resampling whole customers."""
    rng = np.random.default_rng(seed)
    control = totals(data[data.experiment_group == "Control"], rng)
    free = totals(data[data.experiment_group == "Free delivery"], rng)
    specs = [("Orders per customer", "orders", False), ("Orders per customer, % change", "orders", True),
             ("Profit per customer (AED)", "profit", False), ("Average basket, % change", "basket", True),
             ("Late share of orders", "late", False)]
    rows = []
    for label, key, relative in specs:
        change = free[key] / control[key] - 1 if relative else free[key] - control[key]
        low, high = np.percentile(change[1:], [2.5, 97.5])
        rows.append({"metric": label, "control": control[key][0], "free_delivery": free[key][0],
                     "change": change[0], "low": low, "high": high})
    return pd.DataFrame(rows).set_index("metric")


def guardrail(estimate, worst, limit, higher_is_worse):
    if (estimate > limit) if higher_is_worse else (estimate < limit):
        return "failed"
    return "unclear" if ((worst > limit) if higher_is_worse else (worst < limit)) else "passed"


def break_even(r, a, baskets):
    """What would have to be true for free delivery to pay, at the uplift we measured."""
    uplift = r.change["Orders per customer, % change"]
    orders, basket_paid = r.control["Orders per customer"], r.control["Average basket, % change"]
    free_order = a.margin_rate * r.free_delivery["Average basket, % change"] - a.courier_cost
    paid_order = a.margin_rate * basket_paid + a.delivery_fee - a.courier_cost
    basket_needed = (a.delivery_fee / uplift + a.courier_cost) / a.margin_rate
    return {
        "profit_per_order_with_fee_aed": paid_order,
        "profit_per_order_free_aed": free_order,
        "uplift_seen": uplift,
        "uplift_needed": paid_order / free_order - 1,
        "largest_discount_that_breaks_even_aed": free_order + a.delivery_fee - paid_order / (1 + uplift),
        "basket_needed_aed": basket_needed,
        "share_of_orders_at_that_basket": (baskets >= basket_needed).mean(),
        "control_orders_per_customer": orders,
        "profit_change_per_100_customers_aed": 100 * r.change["Profit per customer (AED)"],
    }


def decide(r, basket_check, late_check, large_order_share):
    orders_up = r.low["Orders per customer"] > 0
    profit_up = r.low["Profit per customer (AED)"] > 0
    if orders_up and profit_up and "failed" not in (basket_check, late_check):
        return "LAUNCH"
    if orders_up and not profit_up and large_order_share >= LARGE_ORDER_LIMIT:
        return "LIMIT"
    return "STOP"


def chart_result(r):
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    specs = [("Orders per customer", "Orders per customer", "{:.2f}", "{:+.2f}", ""),
             ("Profit per customer (AED)", "Profit per customer", "AED {:.2f}", "{:+.2f}", "AED ")]
    for ax, (metric, title, value, change, unit) in zip(axes, specs):
        row = r.loc[metric]
        bars = ax.bar(["Control\n(pays AED 6)", "Free delivery"], [row.control, row.free_delivery],
                      width=0.55, color=[BLUE, ORANGE])
        for bar in bars:
            ax.annotate(value.format(bar.get_height()), (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        (0, 6), textcoords="offset points", ha="center", fontweight="bold", fontsize=13)
        ax.set_ylim(0, max(row.control, row.free_delivery) * 1.2)
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.set_title(f"{title} in 28 days")
        ax.set_xlabel(f"Change: {unit}{change.format(row.change)} "
                      f"(95% interval {change.format(row.low)} to {change.format(row.high)})")
    up, down = r.change["Orders per customer, % change"], r.change["Profit per customer (AED)"]
    assert r.low["Orders per customer"] > 0 and r.high["Profit per customer (AED)"] < 0
    finish(fig, "5_experiment_result",
           f"Free delivery raised orders by {up:.0%} but lost AED {-down:.2f} per customer", SOURCE)


def chart_break_even(b):
    fig, ax = plt.subplots(figsize=(9, 5))
    uplift = np.linspace(0, 1.2, 50)
    level = b["control_orders_per_customer"] * b["profit_per_order_with_fee_aed"]
    change = (1 + uplift) * b["control_orders_per_customer"] * b["profit_per_order_free_aed"] - level
    ax.axhline(0, color="#999999", lw=1)
    ax.plot(uplift, change, color=BLUE, lw=2.5)
    seen, needed = b["uplift_seen"], b["uplift_needed"]
    ax.plot(seen, b["profit_change_per_100_customers_aed"] / 100, "o", color=ORANGE, ms=11)
    ax.annotate(f"What we saw: +{seen:.0%} orders\nAED {b['profit_change_per_100_customers_aed'] / 100:.2f} per customer",
                (seen, b["profit_change_per_100_customers_aed"] / 100), (14, -22), textcoords="offset points")
    ax.plot(needed, 0, "o", color=BLUE, ms=11)
    ax.annotate(f"Break-even: +{needed:.0%} orders", (needed, 0), (-10, 12), textcoords="offset points", ha="right")
    ax.set(xlabel="Rise in orders per customer", ylabel="Change in profit per customer (AED)")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    finish(fig, "6_break_even", f"Orders would have to rise {needed:.0%} for free delivery to pay", SOURCE)


def chart_segments(s, overall):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    s = s.iloc[::-1].reset_index(drop=True)
    ax.axvline(0, color="#999999", lw=1)
    ax.axvline(overall * 100, color=BLUE, lw=1.5, ls="--")
    ax.annotate(f"All customers {overall:+.0%}", (overall * 100, len(s) - 0.45), (6, 0), textcoords="offset points", color=MUTED)
    for i, row in s.iterrows():
        ax.plot([row.low * 100, row.high * 100], [i, i], color=GREY, lw=2.5)
        ax.plot(row.change * 100, i, "o", color=ORANGE, ms=10)
        ax.annotate(f"{row.change:+.0%}", (row.change * 100, i), (0, 10), textcoords="offset points", ha="center",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.set_yticks(range(len(s)), [f"{r.segment}  (n={r.customers:,})" for r in s.itertuples()])
    ax.set_ylim(-0.5, len(s) - 0.1)
    ax.set_xlabel("Change in orders per customer, % (95% interval)")
    finish(fig, "7_segments_exploratory", "Exploratory only: no segment clearly differs from the overall result", SOURCE)


def chart_recap(r, b, decision):
    """One-page recap, built from the saved results."""
    weeks = pd.read_csv(OUT / "repeat_first_two_weeks.csv").set_index("orders_in_first_two_weeks").share
    fair = pd.read_csv(OUT / "repeat_summary.csv").share[1]
    links = pd.read_csv(OUT / "repeat_drivers.csv").set_index("factor")["difference"]
    boxes = [
        (f"{fair:.0%}", "of new customers order again\nwithin 30 days", BLUE),
        (f"{links['First order was late'] * 100:+.1f} pts", "repeat rate linked to a\nlate first delivery", BLUE),
        (f"{weeks['1 order']:.0%} → {weeks['2 orders']:.0%}", "become regulars: 1 order vs\n2 orders in two weeks", BLUE),
        (f"{r.change['Orders per customer, % change']:+.0%}", "orders per customer with\nfree delivery", ORANGE),
        (f"AED {r.change['Profit per customer (AED)']:.2f}", "profit per customer with\nfree delivery", ORANGE),
        (decision, f"break-even needs {b['uplift_needed']:+.0%} orders", ORANGE),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    for ax, (number, text, colour) in zip(axes.flat, boxes):
        ax.set_xticks([])
        ax.set_yticks([])
        for side in ax.spines.values():
            side.set_visible(False)
        ax.axhline(1, color=colour, lw=6)
        ax.set_ylim(0, 1)
        ax.text(0.5, 0.62, number, ha="center", va="center", fontsize=25, fontweight="bold", transform=ax.transAxes)
        ax.text(0.5, 0.25, text, ha="center", va="center", fontsize=11.5, color=MUTED, transform=ax.transAxes)
    finish(fig, "8_recap", "The whole project in six numbers (blue: repeat orders, orange: experiment)",
           "Simulated order history and simulated experiment")


if __name__ == "__main__":
    a = load_assumptions()
    with duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True) as db:
        data = db.sql("select * from fct_experiment_customers order by customer_id").df()
        control_baskets = db.sql("""
            select o.basket_aed::double as basket_aed from stg_experiment_orders o
            join stg_experiment_assignments a using (customer_id)
            where a.experiment_group = 'Control' and o.is_delivered
        """).df().basket_aed
    for column in ["orders", "basket_aed", "late_orders", "profit_aed"]:
        data[column] = data[column].astype(float)

    sizes = data.experiment_group.value_counts().sort_index()
    split_p = chisquare(sizes).pvalue
    assert split_p >= 0.001, "Group sizes differ more than chance allows. Find the fault before reading any result."

    result = compare(data, seed=1)
    be = break_even(result, a, control_baskets)
    basket, late = result.loc["Average basket, % change"], result.loc["Late share of orders"]
    basket_check = guardrail(basket.change, basket.low, BASKET_LIMIT, higher_is_worse=False)
    late_check = guardrail(late.change, late.high, LATE_LIMIT, higher_is_worse=True)
    decision = decide(result, basket_check, late_check, be["share_of_orders_at_that_basket"])

    segments = []
    for column in ["zone", "customer_age"]:
        for name, group in data.groupby(column):
            row = compare(group, seed=1).loc["Orders per customer, % change"]
            segments.append({"segment": name, "customers": len(group),
                             "change": row.change, "low": row.low, "high": row.high})
    segments = pd.DataFrame(segments)

    save(result.reset_index(), "experiment_results.csv")
    save(segments, "experiment_segments_exploratory.csv")
    save(pd.DataFrame([
        ("Customers in control", sizes["Control"]), ("Customers in free delivery", sizes["Free delivery"]),
        ("Split check p-value", split_p), ("Basket guardrail", basket_check),
        ("Late delivery guardrail", late_check), ("Decision", decision),
        *be.items(),
    ], columns=["measure", "value"]).assign(value=lambda d: d.value.map(
        lambda v: v if isinstance(v, str) else round(float(v), 4))), "experiment_decision.csv")

    write_workbook(result, a)
    chart_result(result)
    chart_break_even(be)
    chart_segments(segments, be["uplift_seen"])
    chart_recap(result, be, decision)
