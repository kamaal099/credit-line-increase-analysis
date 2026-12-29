# Credit line increases | What does one clean month miss?

A card portfolio team is considering a 5% increase for moderately used accounts and 10% for heavily used accounts. The proposed screen checks September repayment status. How much does it miss by ignoring the previous five months?

**Review the 1,578 accounts with earlier delays separately.** They represent 16.6% of the original shortlist and 31.4% of its observed defaults. The difference persists within both utilization bands.

| September utilization | No earlier delay | Earlier delay |
|---|---:|---:|
| Above 30% through 60% | 190 / 2,505 (7.58%) | 144 / 581 (24.78%) |
| Above 60% through 100% | 681 / 5,423 (12.56%) | 254 / 997 (25.48%) |

Each cell shows next-month defaults divided by accounts. The sample covers Taiwan in 2005. Across all 30,000 accounts, 6,636 defaulted (22.12%).

## The trade-off

| Screen | Accounts | Historical default rate | Proposed extra limits (NT$) |
|---|---:|---:|---:|
| September only | 9,506 | 13.35% | 101,853,500 |
| Also require no earlier delay | 7,928 | 10.99% | 90,464,000 |
| Set aside for review | 1,578 | 25.22% | 11,389,500 |

The additional check retains 88.8% of proposed credit. Of the accounts set aside, 1,180 did not default the following month. A blanket exclusion could turn away valuable customers. If review capacity is limited, start with the 997 high-use accounts. They account for NT$8.47 million of the NT$11.39 million under review.

**The 2.36 percentage point gap reflects a change in membership.** The file has no record of which increases were offered or accepted. It cannot establish avoided defaults, savings, or profit. Before adoption, validate on recent cohorts, assess affordability and fairness, then compare eligible pilot accounts with a randomized holdout. Track incremental balances, arrears, charge-offs and net interest after funding costs.

## Open without Excel

Download and extract the project. Double-click [reports/index.html](reports/index.html) in a browser with JavaScript enabled. Both offer sliders work offline. GitHub's file viewer shows the HTML source. The [workbook](reports/review.xlsx) is optional. Change the two blue cells in LibreOffice Calc or Excel. The [segment table](reports/segments.csv) contains the underlying totals.

To regenerate the HTML and CSV from the project directory, use Python 3.9 or newer with SQLite. No pip packages or database server are needed.

```sh
python run.py
python -m unittest -v
```

On Windows, use py in place of python if needed. The workbook is a separate formula-based snapshot of the included dataset. The tests check its saved results. The pipeline leaves it unchanged.

## Audit the rules

[SQL views](sql/portfolio.sql) run in memory. The loader handles scientific notation, validates the header and renames default.payment.next.month to outcome. Duplicate IDs, missing fields, nonpositive limits and invalid targets fail the build.

1. Divide September's BILL_AMT1 by LIMIT_BAL. Compare integer cross-products before rounding. A balance of exactly 60% receives 5%, and exactly 100% receives 10%.
2. Give positive PAY_0 priority over above-limit balances. Route remaining negative statuses or negative bills to a separate group. Only PAY_0 equal to zero and utilization above 30% through 100% enter the original shortlist. Zero is a source code, not proof of full payment.
3. Flag any positive PAY_2 through PAY_6 (August back to April). Negative and zero codes do not trigger this flag. Preserve the source convention that September is PAY_0. Demographic attributes play no role in selection.
4. Apply the offer to the existing line, then join the next-month outcome for evaluation. In segments.csv, earlier_delay is 1 for a flag and 0 otherwise. Limits, original and revised are sums in NT$, with the last two measuring additional commitments.

## Data and attribution

I-Cheng Yeh (2009), [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI Machine Learning Repository. [Dataset and dictionary](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) · [Original ZIP](https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The [included CSV](data/raw/UCI_Credit_Card.csv) is a reformatted copy from the original project. All 30,000 × 25 data values matched UCI's XLS in row order after its descriptive header was skipped. The CSV uses a dotted target name. Derived summaries and policy scenarios are project calculations.
