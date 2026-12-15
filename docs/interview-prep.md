# Interview preparation

Read the [project manual](project-manual.md) first. These are short answers to say in your own words.

## The 30-second version

> This is a personal project with simulated data. I asked what turns a new food delivery customer into a regular, and whether free delivery pays for itself. I built the data model in dbt and DuckDB, then planned and analysed an A/B test in Python. Free delivery raised orders by 26%, but profit fell by about 5 dirhams per customer, because break-even needed a 94% rise. So my decision was to stop.

## About the data

**Why simulated data?**
The real order dataset considered for this project is no longer open to download. With simulated data I also know the true answer, so I can check whether my analysis finds it.

**Doesn't that mean you just found what you put in?**
Yes, so I make no claims about real customers. What it tests is the method. It found the late-delivery and zone effects, and correctly showed no clear weekend effect. It also missed the voucher effect I had put in. I left that miss in the report.

**Did you adjust the data to get a good story?**
No. The assumptions and the plan were committed to Git before I simulated the experiment. The result was a "stop".

## Repeat orders

**How did you allow for customers who joined recently?**
Someone who joined last week has had no time to reorder. I count the repeat rate only for customers watched for at least 30 days. For the curve over time I used Kaplan-Meier, which uses each customer for as long as they were watched.

**What goes wrong if you skip that?**
June customers look much worse: 33% had ever reordered, against 58% for January. On the fair measure, the months from January to May range only from 45% to 49%.

**Why does your "regular" start on day 15?**
I use the first two weeks as the early signal. If those orders also counted towards being a regular, the link would be partly true by definition. Separate periods avoid that.

**Does a quick second order cause someone to become a regular?**
I can't say that. People who like the app do both. I would test a second-order offer before claiming a cause.

**Why use logistic regression?**
Outer zone customers get more late deliveries and also reorder less. A simple comparison mixes the two. The regression compares late and on-time customers with zone and the other factors held equal. The late gap goes from 6.5 points to 5.3.

## The experiment

**What was the hypothesis and main metric?**
That free delivery raises orders per customer over 28 days. Profit per customer was the key guardrail, because more orders at a loss is not a win.

**How did you choose the sample size?**
From past orders: 1.017 orders per customer, standard deviation 1.619. To detect a 20% rise with 80% power at the 5% level, I needed 995 customers per group. I had 1,481 and 1,533.

**What is a sample ratio check?**
It asks whether the split is as even as a fair coin would give. The p-value was 0.34, so there is no sign of a fault. A very small value would mean assignment was broken and the results could not be trusted.

**Why split by customer, not by order?**
One person should not see two prices. Orders from the same customer are also alike, so treating them as independent would make the intervals too narrow.

**How did you get the confidence intervals?**
With a bootstrap: resample whole customers 5,000 times, recalculate each time, and take the middle 95%. It also works for ratios such as average basket.

**Half the customers ordered nothing. Why keep them?**
55% placed no order. Dropping them would compare only people who chose to order, and free delivery affects who that is. Counting everyone assigned keeps the groups comparable.

**Why stop, and not limit it to large baskets?**
Free delivery pays only on baskets of about AED 130 or more, and 5% of orders are that large. My rule, set in advance, needed at least 25%.

**You knew break-even was 74% before the test. Why run it?**
Fair challenge. A full launch was unlikely to win. The test still measured how much ordering rises, which tells us the largest discount we could afford: about AED 1.93. In a real company I would raise this first and might test the smaller discount instead.

**Why did break-even move from 74% to 94%?**
Baskets shrank by 5.9% in the free delivery group, so each order earned less than planned.

**The "Older" customers rose 30% and "New" 15%. Would you target older ones?**
No. The intervals overlap widely, and I looked at five segments, so some will look good by chance. In the simulation every segment has the same true effect, so this gap is noise.

**What would you do next?**
Test a smaller fee cut, and follow customers for longer to see whether habits last.

## Tools

**What does dbt do here?**
It runs my SQL files in the right order and checks the results. For example, one check fails if any customer is in both groups.

**Why DuckDB?**
It is a small database in a single file with nothing to install on a server. 20,000 orders does not need a cloud warehouse.

**How do you know the numbers are right?**
There are 36 automatic checks. The Excel workbook and the Python code also reach the same break-even separately. GitHub Actions is set up to rebuild everything and compare the results with the saved files.

**Where is the profit formula kept?**
In one table, `fct_experiment_customers`, with costs read from one assumptions file. Nobody can use a different version by accident.
