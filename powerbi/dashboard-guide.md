# Lantern Eats: dashboard guide

Three pages on repeat orders and a free delivery test. The company and all its orders are simulated.

## Use it

1. Download [food-delivery.pbix](food-delivery.pbix) and open it in Power BI Desktop (free, Windows). The data is already inside.
2. Change pages with the menu at the top right. In Power BI Desktop, hold **Ctrl** while you click a menu or clear button. Option boxes need only a plain click.
3. Click several options in a box to combine them. Click one again to remove it. **Clear choices** resets the page.

## Pages

| Page | Question it answers | What you can click |
|---|---|---|
| Coming back | What do customers who return have in common? | Filter by zone, first cuisine and first order offer |
| The test | Did free delivery earn more? | Filter by zone and customer type. The verdict follows your choice |
| Calculator | When would cheaper delivery pay? | Pick the courier cost, the food margin and the delivery fee |

## Check your numbers

With nothing chosen, you should see:

| Number | Should show |
|---|---|
| New customers | 5,200 |
| Back within 30 days | 47.6% |
| Became regulars | 29.1% |
| Customers in the test | 3,014 |
| Change in orders | +25.6% |
| Change in profit per customer, AED | -4.94 |
| Break-even delivery fee at cost 9 and margin 25%, AED | 4.07 |

## Refresh it on another computer

Choose **Transform data > Edit parameters**, set `DataFolder` to your own copy of `outputs`, then press **Refresh**.

## How it is built

- Each chart uses one table, so the tables are not linked. This keeps the order history and the test apart.
- The 95% ranges come from Python (`outputs/experiment_results.csv`), not from Power BI.
- June has no repeat rate, because those customers were not yet watched for 30 days.
- The test decision was made on everyone. Zones and customer types are for exploring only.
- The calculator assumes people order as they did in the test. A higher fee would probably cut some orders.
- All measures are in [measures.dax](measures.dax). The calculator options are small tables stored inside the dashboard file.
