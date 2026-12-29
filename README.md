# Credit Line Increase Analysis

**Should a card issuer offer a higher limit based on one month of repayment history?**

A September screen selected 9,506 accounts for a credit line increase. Looking back five more months revealed a small group with a disproportionate share of defaults. Accounts with an earlier delay made up **16.6% of the shortlist** and accounted for **31.4% of its next-month defaults**.

[Download the project](https://github.com/kamaal099/credit-line-increase-analysis/archive/refs/heads/main.zip) · [Inspect the SQL](sql/portfolio.sql) · [View the results](reports/segments.csv) · [Get the workbook](reports/review.xlsx)

![Dashboard showing next-month default rates by utilization and prior delay history](reports/preview.png)

## The decision

The proposed policy offers a 5% increase to accounts using more than 30% and up to 60% of their limit, and 10% to those using more than 60% and up to 100%. Both groups must have a September repayment status of zero.

**I would send accounts with an earlier delay for individual review.** This keeps 88.8% of the proposed credit in the initial offer pool. If review capacity is limited, start with the 997 high-use accounts. They represent NT$8.47 million of the NT$11.39 million awaiting review.

| Policy comparison | Accounts | Next-month defaults | Default rate | Proposed increase |
|:---|---:|---:|---:|---:|
| September screen | 9,506 | 1,269 | 13.35% | NT$101,853,500 |
| No delays in the prior five months | 7,928 | 871 | 10.99% | NT$90,464,000 |
| Sent for review | 1,578 | 398 | 25.22% | NT$11,389,500 |

The last two rows partition the September shortlist. Of the 1,578 accounts sent for review, 1,180 did not default the following month. A blanket exclusion would also affect those customers.

## Does heavier use explain the difference?

The gap persists when comparing accounts within the same utilization band. It is widest among moderate users, where the observed default rate more than triples.

| September utilization | No earlier delay | Earlier delay |
|---|---:|---:|
| Above 30% through 60% | 190 / 2,505 (7.58%) | 144 / 581 (24.78%) |
| Above 60% through 100% | 681 / 5,423 (12.56%) | 254 / 997 (25.48%) |

Each cell shows next-month defaults divided by accounts. The sample covers Taiwan in 2005. Across all 30,000 accounts, 6,636 defaulted (22.12%).

## What a pilot would need to establish

The 2.36 percentage point drop comes from changing which accounts enter the pool. The dataset records no offers, acceptances or incremental borrowing. It cannot establish how many defaults a policy would prevent or how much money it would save.

Before using this rule, repeat the analysis on recent cohorts and check affordability and fairness. Among eligible customers, randomly assign an offer or a holdout. Track incremental balances, arrears, charge-offs and net interest after funding costs over the same follow-up period.

## Explore the dashboard without Excel

Extract the ZIP and open [reports/index.html](reports/index.html) in a browser. Both sliders work offline. Try raising the high-use offer from 10% to 11%. The amount set aside rises from NT$11,389,500 to NT$12,236,100. Historical default rates stay fixed because changing the offer size leaves the same accounts in each group.

The [workbook](reports/review.xlsx) provides the same comparison in Excel or LibreOffice Calc. Edit the two blue cells to change offer sizes.

## Reproduce the analysis

To regenerate the HTML and CSV from the project directory, use Python 3.9 or newer with SQLite. No pip packages or database server are needed.

```sh
python run.py
python -m unittest -v
```

On Windows, use py in place of python if needed. The workbook is a separate formula-based snapshot of the included dataset. The [eight tests](test_project.py) cover source integrity, numeric parsing, portfolio totals, scenario totals, cutoff values, outcome independence, invalid inputs and workbook results. The pipeline leaves it unchanged.

## How the screen works

[SQL views](sql/portfolio.sql) run in memory. The loader handles scientific notation, validates the header and renames default.payment.next.month to outcome. Duplicate IDs, missing fields, nonpositive limits and invalid targets fail the build.

1. Divide September's BILL_AMT1 by LIMIT_BAL. Compare integer cross-products before rounding. A balance of exactly 60% receives 5%, and exactly 100% receives 10%.
2. Give positive PAY_0 priority over above-limit balances. Route remaining negative statuses or negative bills to a separate group. Only PAY_0 equal to zero and utilization above 30% through 100% enter the original shortlist. Zero is a source code, not proof of full payment.
3. Flag any positive PAY_2 through PAY_6 (August back to April). Negative and zero codes do not trigger this flag. Preserve the source convention that September is PAY_0. Demographic attributes play no role in selection.
4. Apply the offer to the existing line, then join the next-month outcome for evaluation. In segments.csv, earlier_delay is 1 for a flag and 0 otherwise. Limits, original and revised are sums in NT$, with the last two measuring additional commitments.

## Data and attribution

I-Cheng Yeh (2009), [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI Machine Learning Repository. [Dataset and dictionary](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) · [Original ZIP](https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The [included CSV](data/raw/UCI_Credit_Card.csv) is a reformatted copy from the original project. All 30,000 × 25 data values matched UCI's XLS in row order after its descriptive header was skipped. The CSV uses a dotted target name. Derived summaries and policy scenarios are project calculations.
