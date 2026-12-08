# UAE End of Service Benefits (EOSB) Valuation Model

A Python model that values UAE end of service gratuity liabilities for a company's workforce, using the **Projected Unit Credit (PUC) method** required by **IAS 19 – Employee Benefits**.

## Why it matters

Every private-sector employer in the UAE must pay departing employees an end of service gratuity under UAE Labour Law. Because the amount depends on future salaries and on when each employee leaves, companies reporting under IFRS must estimate this obligation actuarially and show it as a liability on their balance sheet. This project builds a simplified version of that valuation.

## What it does

For each employee in a data file (date of birth, date of joining, basic salary), the model calculates:

| Output | Meaning |
|---|---|
| **Walk-away liability** | Gratuity owed if the employee left on the valuation date (no projections) |
| **Expected Present Value (EPV)** | Value today of the full expected future gratuity, using salary growth, turnover probabilities and discounting |
| **Defined Benefit Obligation (DBO)** | The IAS 19 figure: the EPV attributed only to service earned so far (PUC method) |

Results are totalled for the company, broken down by department, saved to `eosb_results.csv`, and charted.

## Method

**1. Gratuity rules (UAE Labour Law)**
- No gratuity with less than 1 year of service
- 21 days' basic salary per year for the first 5 years
- 30 days' basic salary per year after 5 years
- Daily wage = basic monthly salary ÷ 30
- Total capped at 24 months' basic salary

**2. Projection.** For each future year *k* until retirement:
- Salary grows at the assumed salary growth rate
- Service increases by one year
- Gratuity is calculated on the projected salary and service

**3. Probability of leaving.** Each year an employee leaves with a fixed turnover probability *q*, so the probability of leaving in year *k* follows a geometric distribution: `(1 − q)^(k−1) × q`. Employees still employed at the retirement age leave with certainty.

**4. Discounting.** Each projected payment is discounted to the valuation date: `÷ (1 + i)^k`.

**5. Projected Unit Credit (IAS 19).** Each year's expected payment is multiplied by the fraction of service already earned:
`service at valuation date ÷ service at exit`

`DBO = Σ  P(leave in year k) × PV(gratuity in year k) × (service today ÷ service at exit)`

## Assumptions

| Assumption | Value |
|---|---|
| Valuation date | 31 December 2026 |
| Salary growth | 5% p.a. |
| Discount rate | 4% p.a. |
| Turnover rate | 20% p.a. (all ages) |
| Retirement age | 60 |

All assumptions are set as variables at the top of `gratuity.py` and are illustrative only.

## Results (sample data: 20 fictional employees)

| Measure | AED |
|---|---|
| Walk-away liability | 3,312,756.50 |
| Expected Present Value | 4,725,012.66 |
| **DBO (IAS 19)** | **3,464,991.10** |

The DBO sits between the walk-away and EPV figures: it is higher than walk-away because it uses projected future salaries, and lower than EPV because it only counts service already earned.

![DBO by department](EOSB.png)

## How to run

```
pip install -r requirements.txt
python gratuity.py
```

Input: `employees.csv` (columns: employee_id, name, department, date_of_birth, date_of_joining, basic_salary)
Output: `eosb_results.csv` and `EOSB.png`

## Limitations

This is a simplified learning model, not a professional valuation:
- One flat turnover rate for all ages (in practice, younger employees leave more often)
- No mortality or disability
- Payments assumed at the end of each year
- Discount rate is not derived from market bond yields
- Does not cover UAE nationals (pension instead of gratuity), DIFC's DEWS scheme, or other special cases
- Sample data is fictional

## Next steps

- Sensitivity analysis (e.g. discount rate ±1%, salary growth ±1%)
- Age-based turnover rates and mortality tables
- Year-on-year reconciliation (service cost, interest cost, benefits paid, actuarial gains/losses)
- Automated summary report

## Author

Panav Java – Bachelor of Actuarial Studies, UNSW Sydney
