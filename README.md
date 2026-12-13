# UAE End of Service Benefits (EOSB) Valuation Model

A Python model and interactive web app that values UAE end of service gratuity liabilities for a company's workforce, using the Projected Unit Credit (PUC) method required by IAS 19 *Employee Benefits*.

**Live app:** [[LINK HERE]](https://uae-eosb-valuation.streamlit.app/)

## Why it matters

Under UAE Labour Law, private-sector employers must pay a gratuity to employees when they leave. The amount depends on future salaries and on when each employee leaves. So companies reporting under IFRS must estimate it and show it as a liability on their balance sheet. This project builds a simplified version of that valuation.

## What it does

For each employee in a data file (date of birth, date of joining, basic salary), the model calculates:

| Output | Meaning |
|---|---|
| Walk-away liability | Gratuity owed if the employee left on the valuation date (no projections) |
| Expected Present Value (EPV) | Value today of the full gratuity each employee is expected to get when they leave |
| Defined Benefit Obligation (DBO) | The IAS 19 figure: the part of the EPV earned by service so far |
| Service cost | Extra benefit employees earn by working one more year |
| Interest cost | Growth in the DBO over the next year because payments are one year closer |
| Expected benefits paid | Expected gratuity payouts over the next year |
| Sensitivity analysis | How the DBO changes if assumptions change (required by IAS 19) |

Results are totalled for the company, broken down by department, saved to `eosb_results.csv`, and charted.

**NOTE: Employees are identified by employee_id rather than name, because names aren't needed for the valuation and leaving them out reduces privacy risk. Use illustrative or anonymised data only.
## Web app

`EOSB_app.py` is a Streamlit app that lets a user:

- upload their own employee CSV (or download a template), or use the sample data
- change the valuation date, retirement age, salary growth, discount rate and turnover with sliders
- see the walk-away liability, EPV, DBO, service cost, interest cost and P&L expense update instantly
- view DBO by department, the employee-level results and a sensitivity table
- download the results as a CSV

## Method

**1. Gratuity rules (UAE Labour Law)**
- No gratuity with less than 1 year of service
- 21 days' basic salary per year for the first 5 years
- 30 days' basic salary per year after 5 years
- Daily wage = basic monthly salary ÷ 30
- Total capped at 24 months' basic salary

**2. Projection.** For each future year until retirement, salary grows, service goes up by one year, and the gratuity is recalculated.

**3. Probability of leaving.** Each year an employee has a fixed chance *q* of leaving. The chance they leave in year *k* is (1 − q)^(k−1) × q. Anyone still working at retirement age leaves then.

**4. Discounting.** Each future payment is converted to today's value: ÷ (1 + i)^k.

**5. Projected Unit Credit (IAS 19).** Only the part of each payment earned so far counts:

```
DBO = Σ P(leave in year k) × PV(gratuity in year k) × (service today ÷ service at exit)
```

**6. Next-year P&L items.**
```
Service cost   = Σ P(leave in year k) × PV(gratuity in year k) × (1 ÷ service at exit)
Interest cost  = DBO × discount rate
Benefits paid  = P(leave next year) × gratuity at next year's salary and service
```

**7. Roll-forward (DBO reconciliation).**
```
Closing DBO = Opening DBO + Service cost + Interest cost − Benefits paid ± Actuarial gains/losses
```
Service cost and interest cost go to profit or loss. Actuarial gains and losses (when actual results differ from assumptions) go to other comprehensive income (OCI).

## Assumptions

| Assumption | Value |
|---|---|
| Valuation date | 31 December 2026 |
| Salary growth | 5% p.a. |
| Discount rate | 4% p.a. |
| Turnover rate | 20% p.a. (all ages) |
| Retirement age | 60 |

All assumptions are illustrative and can be changed in the app or at the top of `gratuity.py`.

## Results (sample data: 20 fictional employees)

**Valuation**

| Measure | AED |
|---|---|
| Walk-away liability | 3,312,756.50 |
| Expected Present Value | 4,725,012.66 |
| DBO (IAS 19) | 3,464,991.10 |

The DBO sits between the other two. It is higher than walk-away because it uses future salaries, and lower than EPV because it only counts service so far.

**Expected movement over the next year**

| Item | AED |
|---|---|
| Opening DBO | 3,464,991.07 |
| + Service cost | 275,348.35 |
| + Interest cost | 138,599.64 |
| − Expected benefits paid | 756,835.13 |
| = Expected closing DBO | 3,122,103.94 |

P&L expense for the year (service cost + interest cost) = AED 413,947.99.

**Sensitivity analysis**

| Scenario | DBO (AED) | Change |
|---|---|---|
| Base | 3,464,991.07 | – |
| Discount rate +1% | 3,328,439.25 | −3.94% |
| Discount rate −1% | 3,613,177.56 | +4.28% |
| Salary growth +1% | 3,610,265.21 | +4.19% |
| Salary growth −1% | 3,328,439.25 | −3.94% |
| Turnover +5% | 3,462,203.29 | −0.08% |
| Turnover −5% | 3,458,768.29 | −0.18% |

Key findings:
- **Discount rate and salary growth cancel each other out.** Discount +1% and salary −1% give the same DBO, because what matters is the gap between them.
- **Turnover barely matters.** Raising or lowering it by 5% both reduce the DBO slightly, because 20% is already close to the turnover rate that gives the highest DBO.

![DBO by department](EOSB.png)

## How to run

```
pip install -r requirements.txt
python gratuity.py                 # full model, outputs eosb_results.csv and EOSB.png
streamlit run EOSB_app.py          # web app
```

**Input:** `employees.csv` (columns: name, department, date_of_birth, date_of_joining, basic_salary)

## Files

| File | Purpose |
|---|---|
| `gratuity.py` | Full model: valuation, P&L items, roll-forward, sensitivity, charts |
| `eosb_model.py` | Core gratuity and valuation functions used by the app |
| `EOSB_app.py` | Streamlit web app |
| `employees.csv` | Sample data (20 fictional employees) |
| `requirements.txt` | Python packages needed |

## Limitations

This is a simplified learning model, not a professional valuation:

- One flat turnover rate for all ages (in practice, younger employees leave more often)
- No mortality or disability
- Payments assumed at the end of each year
- Discount rate is not derived from market bond yields
- Does not cover UAE nationals (pension instead of gratuity), DIFC's DEWS scheme, or other special cases
- Sample data is fictional

## Next steps

- Age-based turnover rates and mortality tables (multiple decrements)
- Monte Carlo simulation of the liability
- Tornado chart for the sensitivity results

## Author

Panav Java – Bachelor of Actuarial Studies, UNSW Sydney
[LinkedIn](https://www.linkedin.com/in/panavjava7827370/)
