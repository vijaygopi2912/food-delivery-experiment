# Build the Power BI dashboard

The finished dashboard is [food-delivery.pbix](food-delivery.pbix). To refresh it on another computer, choose **Transform data > Edit parameters** and set `DataFolder` to your own copy of `outputs`. The steps below rebuild it by hand. Use the check numbers to confirm yours.

## 1. Load the data

1. Open Power BI Desktop. Choose **Get data > Text/CSV**.
2. Load these three files, one at a time, from `outputs/powerbi/`:
   - `mart_new_customers.csv`
   - `mart_weekly_orders.csv`
   - `mart_experiment_customers.csv`
3. Load `experiment_results.csv` from `outputs/`. It holds the 95% intervals, which Python worked out.
4. In **Model view**, delete any relationships Power BI added. Each visual uses one table, so none are needed. This also keeps the order history and the experiment apart.
5. In **Table view**, check that `repeated_within_30_days` and `became_regular` are whole numbers. Keep their blanks: blank means "not watched for long enough".

## 2. Add the measures

Open [measures.dax](measures.dax). For each block, choose **Home > New measure** and paste it. Format the rates and `%` measures as percentages, and profit and basket as decimals.

| Measure | Should show |
|---|---:|
| New Customers | 5,200 |
| Repeat Rate 30 Days | 47.6% |
| Customers Watched 30 Days | 4,352 |
| Regular Rate | 29.1% |
| Delivered Orders | 19,332 |
| Late Share | 16.2% |
| Customers in Test | 3,014 |
| Orders Change % | 25.6% |
| Profit Change per Customer | −4.94 |
| Orders Rise Needed % | 94.0% |

## 3. Page 1: "What brings customers back?"

```mermaid
flowchart TB
    T["Title:<br/>A quick second order<br/>is the early sign<br/>of a regular"]
    T --> C["Cards:<br/>New Customers<br/>Repeat Rate 30 Days<br/>Regular Rate<br/>Late Share"]
    C --> L["Column chart:<br/>Regular Rate<br/>by first_two_weeks"]
    C --> R["Bar chart:<br/>Repeat Rate 30 Days<br/>by first_delivery"]
    L --> B["Line chart:<br/>Delivered Orders<br/>by week_start"]
    R --> S["Column chart:<br/>Repeat Rate 30 Days<br/>by first_order_month"]
```

- Add slicers for `zone` and `first_cuisine` from `mart_new_customers`. They change the customer visuals, not the weekly orders line or Late Share.
- The first and last weeks on the line chart are part weeks, so filter out `week_start` 30 December 2024 and 30 June 2025.
- June shows no repeat rate. That is correct: those customers have not been watched for 30 days.
- Add a text box: **Simulated order history. Lantern Eats is an invented company.**

## 4. Page 2: "Does free delivery pay?"

```mermaid
flowchart TB
    T["Title:<br/>Orders rose, but profit<br/>per customer fell"]
    T --> C["Cards:<br/>Orders Change %<br/>Profit Change per Customer<br/>Orders Rise Needed %"]
    C --> L["Column chart:<br/>Orders per Customer<br/>by experiment_group"]
    C --> R["Column chart:<br/>Profit per Customer<br/>by experiment_group"]
    L --> B["Table:<br/>experiment_results<br/>with low and high"]
    R --> S["Exploratory:<br/>Orders Change %<br/>by zone"]
```

- Use the same colour for each group in both charts: blue `#2A78D6` for Control, orange `#EB6834` for Free delivery.
- Write "Exploratory" in the title of the zone chart.
- Add a text box: **Simulated experiment. Decision: stop.**

## 5. Finish

Add alt text to each visual (**Format > General > Alt text**), save as `food-delivery.pbix`.
