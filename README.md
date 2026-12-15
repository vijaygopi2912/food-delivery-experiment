# Food delivery: what brings customers back, and does free delivery pay?

**Finding: no, free delivery did not pay for itself.** Orders per customer rose 26%, but profit fell by AED 4.94 per customer over four weeks. Orders would have had to rise 94% to break even. The decision is to stop.

**What early signs point to a regular?** 49% of customers who order twice in their first two weeks become regulars, against 14% of those who order once. A late first delivery is linked to a repeat rate 5.3 percentage points lower.

![Orders rose but profit fell](docs/images/5_experiment_result.png)

> **All data here is simulated.** Lantern Eats is an invented company. This is a personal project to show the method, not a finding about any real business. The order history and the experiment are simulated by separate scripts and kept in separate tables and charts.

## Start here

| To see | Open |
|---|---|
| The whole project in pictures | [Project manual](docs/project-manual.md) |
| One page for a manager | [Business summary](docs/business-summary.md) |
| The plan fixed before the results | [Experiment plan](docs/experiment-plan.md) |
| The break-even calculator | [Excel workbook](outputs/break_even_what_if.xlsx) |
| How to use the dashboard | [Power BI guide](powerbi/dashboard-guide.md) |

## Dashboard

Three pages in Power BI: [powerbi/food-delivery.pbix](powerbi/food-delivery.pbix). All data is simulated. How to use it: [dashboard guide](powerbi/dashboard-guide.md).

**Coming back.** What do customers who return have in common? Filter by zone, first cuisine and first order offer.

![Coming back page](docs/images/powerbi_page1.png)

**The test.** Did free delivery earn more? Filter by zone and customer type. The verdict follows your choice.

![The test page](docs/images/powerbi_page2.png)

**Calculator.** When would cheaper delivery pay? Pick the courier cost, the food margin and the delivery fee.

![Calculator page](docs/images/powerbi_page3.png)

## Method

1. **Simulate** 19,822 orders from 5,200 new customers over six months, with faults added on purpose.
2. **Clean, model and test** the data with SQL in DuckDB, managed by dbt.
3. **Repeat orders:** compare only customers watched for long enough, then use logistic regression to look at each factor with the others held equal.
4. **Experiment:** fix the metric, sample size and decision rule first. Then simulate the test on 3,014 customers, check the split, and measure the effect with 95% intervals.

| Term | Meaning in this project |
|---|---|
| Repeat rate | Share of new customers with a second delivered order within 30 days |
| Regular | 3 or more delivered orders from day 15 to day 74 after the first order |
| Late | More than 10 minutes after the promised time |
| Profit per order | 25% of the basket + delivery fee paid − AED 9 courier cost |

## Run it

You need Python 3.12 and Git. On Windows PowerShell:

```powershell
git clone https://github.com/vijaygopi2912/food-delivery-experiment.git
cd food-delivery-experiment
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
dbt build
python src/analyse_repeat.py
python src/analyse_experiment.py
```

`dbt build` creates the tables, runs 36 checks and writes the Power BI files. The data is already in the repository. To simulate it again, run `python src/simulate_orders.py` and then `python src/simulate_experiment.py` before `dbt build`. The fixed seeds give the same files.

## Folders

| Folder | Contents |
|---|---|
| `data/` | Simulated files, and every assumption in `assumptions.csv` |
| `models/`, `tests/` | dbt tables and checks |
| `src/` | Simulation, analysis and charts |
| `outputs/` | Results, the Excel workbook and the Power BI files |
| `docs/`, `powerbi/` | Guides, the Power BI dashboard, DAX measures and charts |

## Limits

- Patterns in simulated data are the ones that were put in. The project shows that the method works. It is not evidence about real customers.
- The repeat-order results are links, not causes. Only the experiment supports a cause.
- The analysis missed one real effect. A welcome voucher was set to lower repeat orders, but the result (−2.8 points, 95% interval −6.0 to +0.3) could not rule out chance.
- The costs and margin are assumptions. Change them in the workbook to see how the answer moves.
- The test ran for four weeks, so it cannot show whether free delivery builds a longer habit.

## Data credit

All data was generated for this project, so there is no outside publisher to credit and no real person in it.
