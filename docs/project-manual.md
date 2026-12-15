# Project manual, in pictures

Each section is one idea: a picture, then a short explanation.

**Everything here is simulated.** Lantern Eats is an invented company. Blue charts are about repeat orders. Charts with orange are mostly about the experiment.

## 1. The whole project

```mermaid
flowchart LR
    A["Assumptions<br/>one CSV file"] --> B["Simulated<br/>order history"]
    A --> C["Simulated<br/>experiment"]
    B --> D["dbt and DuckDB<br/>clean, join, test"]
    C --> D
    D --> E["Python<br/>analysis and charts"]
    D --> F["CSV files<br/>for Power BI"]
    E --> G["Excel<br/>break-even"]
    E --> H["Decision: stop"]
```

Python makes the data. SQL cleans it and checks it. Python then answers the two questions.

## 2. What dbt does

```mermaid
flowchart LR
    R["Raw files"] --> S["Staging<br/>fix spelling,<br/>remove repeats"]
    S --> C["Core<br/>one table per thing,<br/>metrics defined once"]
    C --> M["Marts<br/>ready for Power BI"]
    T["36 checks"] -.-> S
    T -.-> C
    T -.-> M
```

You already know SQL. dbt runs your SQL files in the right order, then runs checks on the results. One command does it all: `dbt build`.

## 3. Cleaning: before and after

![Before and after cleaning](images/0_before_after.png)

The raw order file repeated 200 rows, and zone names were spelled nine ways. Without the fix, some orders would count twice and one zone would look like three.

## 4. The data model

```mermaid
erDiagram
    dim_customers ||--o{ fct_orders : places
    dim_vendors ||--o{ fct_orders : receives
    dim_customers ||--o| fct_experiment_customers : "may be tested"
    dim_customers {
        text customer_id PK
        text zone
        bool first_order_late
        bool repeated_within_30_days
        bool became_regular
    }
    fct_orders {
        text order_id PK
        text customer_id FK
        text vendor_id FK
        decimal basket_aed
        bool is_late
    }
    dim_vendors {
        text vendor_id PK
        text cuisine
    }
    fct_experiment_customers {
        text customer_id PK
        text experiment_group
        int orders
        decimal profit_aed
    }
```

`dim` tables describe things. `fct` tables record what happened. The experiment has its own table, so its results never mix with the order history.

## 5. The journey of a new customer

```mermaid
flowchart TD
    A["3,057 new customers<br/>watched for 74 days<br/>or more"] --> B["First two weeks:<br/>1 order<br/>1,928 customers"]
    A --> C["First two weeks:<br/>2 orders<br/>596 customers"]
    A --> D["First two weeks:<br/>3 or more orders<br/>533 customers"]
    B --> E["14% become regulars"]
    C --> F["49% become regulars"]
    D --> G["62% become regulars"]
```

A regular places 3 or more orders from day 15 to day 74. The first two weeks are kept out of that count, so they can act as an early signal.

## 6. A fair repeat rate

![Fair and unfair repeat rates](images/1_fair_repeat_rate.png)

The grey line falls because newer customers have had less time to reorder. The blue line gives everyone the same 30 days, and the fall disappears. Overall, 48% order again within 30 days.

## 7. What is linked to coming back

![First order links](images/2_first_order_links.png)

Each dot compares two customers who are alike in the other ways listed. A line that crosses zero could be chance. These are links, not causes.

## 8. When customers come back

![Time to second order](images/3_time_to_second_order.png)

Most second orders come in the first month. The gap after a late first delivery is still there at day 90. This picture does not adjust for zone, so its gap is wider than the 5.3 points in picture 7.

## 9. The early sign of a regular

![First two weeks](images/4_first_two_weeks.png)

Two orders in two weeks is a strong early sign. It may simply show who already likes the app, so it needs a test before anyone calls it a cause.

## 10. How the experiment worked

```mermaid
flowchart LR
    A["3,014 recent<br/>customers"] --> B{"Random split"}
    B --> C["Control<br/>1,481 customers<br/>pay AED 6"]
    B --> D["Free delivery<br/>1,533 customers<br/>pay nothing"]
    C --> E["28 days"]
    D --> E
    E --> F["Compare orders<br/>and profit<br/>per customer"]
```

Chance decides who gets free delivery, so the two groups start out alike. That is why an experiment can support a cause. The plan needed 995 customers per group, and both groups have more.

## 11. The result

![Experiment result](images/5_experiment_result.png)

Customers ordered more, but the company earned less. Both changes are too big to be chance: neither 95% interval includes zero.

## 12. Where the money went

```mermaid
flowchart LR
    A["Order with the fee<br/>17.50 margin<br/>+ 6.00 fee<br/>− 9.00 courier<br/>= AED 14.50"] --> B["Free delivery order<br/>16.47 margin<br/>+ 0 fee<br/>− 9.00 courier<br/>= AED 7.47"]
    B --> C["Each order earns<br/>about half as much"]
```

Margin is 25% of the basket. Losing the AED 6 fee does most of the damage. Smaller baskets add about AED 1 more.

## 13. Break-even

![Break-even](images/6_break_even.png)

Follow the line from the orange dot to the blue one. Orders rose 26%, and they would have had to rise 94%. Try other numbers in the [Excel workbook](../outputs/break_even_what_if.xlsx).

## 14. How the decision was reached

```mermaid
flowchart TD
    A{"Is the split fair?"} -->|"Yes, p = 0.34"| B{"Did orders rise?"}
    B -->|"Yes, +26%"| C{"Did profit per<br/>customer rise?"}
    C -->|"No, −AED 4.94"| D{"Are 25% of orders<br/>big enough to pay?"}
    D -->|"No, only 5%"| E["STOP"]
    C -.->|"If yes, and no<br/>guardrail fails"| F["Launch"]
    D -.->|"If yes"| G["Limit to<br/>large baskets"]
```

The rule was written before the results, so nobody could bend it to fit. Solid arrows show the path taken.

The basket guardrail also failed: baskets fell 5.9% and the limit was 5%. Late deliveries passed.

## 15. Be careful with segments

![Exploratory segments](images/7_segments_exploratory.png)

Some groups look better than others, but every interval includes the overall result. The simulation gave every group the same true effect, so these differences are only noise.

## 16. Did the method find the truth?

| What was put into the simulation | What the analysis found | Match? |
|---|---|---|
| A late first delivery lowers repeats | −5.3 points, clear | Yes |
| The Outer zone lowers repeats | −5.0 points, clear | Yes |
| A voucher lowers repeats | −2.8 points, could be chance | **Missed** |
| Weekend makes no difference | +0.5 points, could be chance | Yes |
| First basket size makes no difference | +0.4 points, could be chance | Yes |
| Free delivery raises the order rate 20% | +26%, interval 12% to 41% | Yes, inside the interval |
| Free delivery shrinks baskets 3% | −5.9%, interval −8.8% to −2.8% | Yes, but the estimate is high |

This check is only possible with simulated data. "Could be chance" does not mean "no effect", as the voucher shows.

## 17. One-page recap

![Recap](images/8_recap.png)

More orders is not the same as more profit. Protect the first delivery, watch for a quick second order, and do not give delivery away to everyone.
