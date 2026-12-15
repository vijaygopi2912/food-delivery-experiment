"""Which early behaviour is linked to ordering again? Reads the dbt tables, writes outputs/ and charts."""
import duckdb
import pandas as pd
import statsmodels.api as sm
from statsmodels.duration.survfunc import SurvfuncRight
from statsmodels.stats.proportion import proportion_confint

from charts import BLUE, GREY, INK, MUTED, ORANGE, finish, plt
from simulate_orders import RAW, ROOT

OUT = ROOT / "outputs"


def save(df, name):
    df.round(4).to_csv(OUT / name, index=False, lineterminator="\n")
    print(f"\n{name}\n{df.round(4).to_string(index=False)}")


def share(flag):
    """A share with its 95% interval."""
    flag = flag.dropna().astype(int)
    low, high = proportion_confint(flag.sum(), len(flag), method="wilson")
    return {"customers": len(flag), "share": flag.mean(), "low": low, "high": high}


def summary(c):
    ever = c.days_to_second_order.notna()
    return pd.DataFrame([
        {"measure": "Ever ordered again (unfair: newer customers had less time)", **share(ever)},
        {"measure": "Ordered again within 30 days", **share(c.repeated_within_30_days)},
        {"measure": "Became a regular", **share(c.became_regular)},
    ])


def by_month(c):
    month = c.first_order_date.dt.strftime("%b")
    rows = [{"first_order_month": m, "new_customers": len(g),
             "ever_ordered_again": g.days_to_second_order.notna().mean(),
             "ordered_again_within_30_days": g.repeated_within_30_days.astype(float).mean()}
            for m, g in c.groupby(month, sort=False)]
    return pd.DataFrame(rows)


def drivers(c):
    """Logistic regression, shown as percentage-point differences with the other factors held equal."""
    seen = c[c.repeated_within_30_days.notna()]
    x = pd.DataFrame({
        "First order was late": seen.first_order_late,
        "First order used a voucher": seen.first_order_voucher,
        "Lives in the Outer zone": seen.zone == "Outer",
        "First order was at a weekend": seen.first_order_weekend,
        "First basket AED 10 bigger": seen.first_basket_aed.astype(float) / 10,
    }).astype(float)
    fit = sm.Logit(seen.repeated_within_30_days.astype(int), sm.add_constant(x)).fit(disp=0)
    effect = fit.get_margeff(dummy=True)
    interval = effect.conf_int()
    return pd.DataFrame({"factor": x.columns, "difference": effect.margeff,
                         "low": interval[:, 0], "high": interval[:, 1], "p_value": effect.pvalues})


def repeat_curve(c):
    """Kaplan-Meier: share who have reordered by each day, allowing for customers still being watched."""
    rows = []
    for late, g in c.groupby("first_order_late"):
        ordered = g.days_to_second_order.notna()
        days = g.days_to_second_order.fillna(g.days_observed).astype(float)
        keep = days > 0  # first order on the very last day: nothing to observe yet
        curve = SurvfuncRight(days[keep], ordered[keep].astype(int))
        reordered = pd.Series(1 - curve.surv_prob, index=curve.surv_times.astype(int))
        reordered = reordered.reindex(range(0, 91)).ffill().fillna(0)
        rows.append(pd.DataFrame({"first_delivery": "Late" if late else "On time",
                                  "day": reordered.index, "share_reordered": reordered.values}))
    return pd.concat(rows)


def first_two_weeks(c):
    early = c.orders_days_0_to_14.clip(upper=3).map({1: "1 order", 2: "2 orders", 3: "3+ orders"})
    return pd.DataFrame([{"orders_in_first_two_weeks": label, **share(g)}
                         for label, g in c.became_regular.groupby(early)])


def chart_months(m):
    fig, ax = plt.subplots(figsize=(9, 5))
    for column, colour, label in [("ever_ordered_again", GREY, "Ever ordered again (unfair)"),
                                  ("ordered_again_within_30_days", BLUE, "Ordered again within 30 days (fair)")]:
        ax.plot(m.first_order_month, m[column], color=colour, lw=2.5, marker="o", ms=8, label=label)
        offset = 10 if colour == GREY else -18
        for i, v in m[column].dropna().items():
            # In the last month only the unfair line exists, so its label always has room.
            ax.annotate(f"{v:.0%}", (i, v), (0, offset), textcoords="offset points", ha="center")
    ax.set(ylim=(0, 0.85), xlabel="Month of first order")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.legend(frameon=False, loc="lower left")
    ax.annotate("June customers have not had\n30 days yet, so no fair rate", (5, 0.16), ha="right", color=MUTED, fontsize=10)
    finish(fig, "1_fair_repeat_rate", "Newer customers only look less loyal because they had less time")


def chart_drivers(d):
    d = d.sort_values("difference", ascending=False).reset_index(drop=True)
    clear = (d.low > 0) | (d.high < 0)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.axvline(0, color="#999999", lw=1)
    for i, r in d.iterrows():
        colour = BLUE if clear[i] else GREY
        ax.plot([r.low * 100, r.high * 100], [i, i], color=colour, lw=2.5)
        ax.plot(r.difference * 100, i, "o", color=colour, ms=10)
        ax.annotate(f"{r.difference * 100:+.1f}", (r.difference * 100, i), (0, 10), textcoords="offset points", ha="center")
    ax.set_yticks(range(len(d)), d.factor)
    ax.set_ylim(-0.6, len(d) - 0.3)
    ax.set_xlabel("Difference in 30-day repeat rate, percentage points (95% interval)\n"
                  "Blue: clear difference. Grey: could be chance.")
    found = set(d.factor[clear & (d.difference < 0)])
    assert found == {"First order was late", "Lives in the Outer zone"}, "chart title no longer matches the result"
    finish(fig, "2_first_order_links", "Late first deliveries and the Outer zone are linked to fewer repeats")


def chart_curve(k):
    fig, ax = plt.subplots(figsize=(9, 5))
    for label, colour in [("On time", BLUE), ("Late", ORANGE)]:
        g = k[k.first_delivery == label].set_index("day").share_reordered
        ax.step(g.index, g.values, where="post", color=colour, lw=2.5)
        ax.annotate(f"{label}: {g[90]:.0%}", (90, g[90]), (6, -4), textcoords="offset points")
        ax.plot(30, g[30], "o", color=colour, ms=8)
        ax.annotate(f"{g[30]:.0%}", (30, g[30]), (-6, 9) if label == "On time" else (8, -16),
                    textcoords="offset points", ha="right" if label == "On time" else "left")
    ax.axvline(30, color="#cccccc", lw=1, ls="--", zorder=0)
    ax.set(xlim=(0, 104), ylim=(0, 0.8), xticks=[0, 15, 30, 45, 60, 75, 90], xlabel="Days since first order")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_title("Share of customers who have ordered again, by how the first delivery went", color=MUTED)
    finish(fig, "3_time_to_second_order", "The gap after a late first delivery opens early and does not close")


def chart_two_weeks(w):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(w.orders_in_first_two_weeks, w.share, width=0.55, color=BLUE)
    ax.errorbar(w.orders_in_first_two_weeks, w.share, yerr=[w.share - w.low, w.high - w.share],
                fmt="none", ecolor=INK, lw=1.2, capsize=4)
    for bar, r in zip(bars, w.itertuples()):
        ax.annotate(f"{r.share:.0%}", (bar.get_x() + bar.get_width() / 2, r.high), (0, 6),
                    textcoords="offset points", ha="center", fontweight="bold", fontsize=13)
        ax.annotate(f"{r.customers:,} customers", (bar.get_x() + bar.get_width() / 2, 0.015), ha="center", color="white", fontsize=9.5)
    ax.set(ylim=(0, 1), xlabel="Orders in the first two weeks")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_title("Share who became regulars (3 or more orders in days 15 to 74)", color=MUTED)
    finish(fig, "4_first_two_weeks", "A quick second order is the early sign of a regular")


def chart_before_after(db):
    raw_customers, raw_orders = pd.read_csv(RAW / "customers.csv"), pd.read_csv(RAW / "orders.csv")
    clean = db.sql("select zone, count(*) as n from stg_customers group by zone order by zone").df()
    clean_rows = db.sql("select count(*) from stg_orders").fetchone()[0]
    spelled = raw_customers.zone.value_counts().sort_index()
    table = [["Order rows", f"{len(raw_orders):,}", f"{clean_rows:,}"],
             ["Repeated order rows", f"{raw_orders.duplicated().sum():,}", "0"],
             ["Spellings of zone", f"{len(spelled)}", f"{len(clean)}"],
             ["Zone values", "\n".join(f"'{z}'  {n:,}" for z, n in spelled.items()),
              "\n".join(f"'{r.zone}'  {r.n:,}" for r in clean.itertuples())]]
    save(pd.DataFrame(table, columns=["check", "raw", "clean"]).iloc[:3], "cleaning_summary.csv")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.axis("off")
    t = ax.table(table, colLabels=["", "BEFORE (raw file)", "AFTER (clean table)"], cellLoc="left",
                 colWidths=[0.28, 0.36, 0.36], bbox=[0, 0, 1, 1])
    t.auto_set_font_size(False)
    t.set_fontsize(11)
    for (row, column), cell in t.get_celld().items():
        cell.set_edgecolor("#dddddd")
        cell.set_height(0.52 if row == 4 else 0.12)
        if row == 0:
            cell.set_text_props(fontweight="bold")
            cell.set_facecolor(["white", "#fbe3d9", "#dbe9fa"][column])
    finish(fig, "0_before_after", "Cleaning removed repeated orders and fixed zone spelling",
           "Simulated data, with faults added on purpose")


if __name__ == "__main__":
    with duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True) as db:
        customers = db.sql("select * from dim_customers order by customer_id").df()
        customers["first_order_date"] = pd.to_datetime(customers.first_order_date)
        customers = customers.sort_values("first_order_date", kind="stable")
        chart_before_after(db)

    totals, months, links = summary(customers), by_month(customers), drivers(customers)
    curve, weeks = repeat_curve(customers), first_two_weeks(customers)
    save(totals, "repeat_summary.csv")
    save(months, "repeat_by_month.csv")
    save(links, "repeat_drivers.csv")
    save(weeks, "repeat_first_two_weeks.csv")
    curve.round(4).to_csv(OUT / "repeat_curve.csv", index=False, lineterminator="\n")
    print(curve[curve.day.isin([30, 90])].to_string(index=False))

    chart_months(months)
    chart_drivers(links)
    chart_curve(curve)
    chart_two_weeks(weeks)
