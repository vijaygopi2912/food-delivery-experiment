# Experiment plan: does free delivery pay for itself?

Written and committed before any experiment result was simulated. The Git history shows the order.
**Everything here is simulated.** Lantern Eats is an invented company.

| Item | Decision |
|---|---|
| Question | If delivery is free for four weeks, does the extra ordering cover the lost fee? |
| Hypothesis | Free delivery raises orders per customer |
| Who is included | Customers with at least one delivered order from 2 May to 30 June 2025 |
| Split | 50/50 at random by customer, so one person never sees both prices |
| Control group | Pays the normal AED 6 fee |
| Free delivery group | Pays no fee |
| Length | 28 days, 1 to 28 July 2025 (four full weeks) |
| Analysis | Everyone assigned is counted, including customers who order nothing |

## What we measure

| Type | Metric | Definition |
|---|---|---|
| **Main metric** | Orders per customer | Delivered orders ÷ customers assigned |
| **Profit guardrail** | Profit per customer | (25% of baskets + fees paid − AED 9 per order) ÷ customers assigned |
| Guardrail | Average basket | Must not fall by more than 5% |
| Guardrail | Late deliveries | Must not rise by more than 3 percentage points |

A basket or late-delivery guardrail is "failed" when the estimate is past its limit. It is "unclear" when only the 95% interval crosses the limit.

## Sample size

From orders before the test (`outputs/experiment_plan.csv`):

- A customer places 1.017 orders in 28 days on average, with a standard deviation of 1.619.
- To detect a 20% rise with 80% power at the 5% level, we need **995 customers per group**.
- We have about 1,507 per group, enough to detect a rise of about 16%.

## Break-even, checked in advance

With the fee, an average order earns AED 14.09. Without it, AED 8.09. Orders would have to rise by about **74%** for profit to stay level. That is a high bar, so the test may well say no. It still tells us how much ordering rises, which is what we need to design a cheaper offer.

## Decision rule

Check the split first. If the group sizes differ more than chance allows (p below 0.001), stop and find the fault.

1. **Launch** if orders rise (95% interval above zero), profit per customer rises (95% interval above zero) and no guardrail fails.
2. **Limit** if orders rise but profit does not, and at least 25% of orders are large enough to pay for free delivery. The next test would set a minimum basket.
3. **Stop** in every other case.

Results by zone or customer age are **exploratory**. They can suggest a new test but cannot change this decision.
