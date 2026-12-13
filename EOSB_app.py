import streamlit as st
import eosb_model
from eosb_model import level2_gratuity, level3_gratuity, expected_payout_next_year
import pandas as pd
st.title("UAE Gratuity (EOSB) Valuation")
st.write("Built by Panav Java (UNSW Actuarial Student). Upload illustrative employee data, choose assumptions, and get an IAS 19 valuation.")
st.sidebar.header("Assumptions")
valuation_date = pd.to_datetime(st.sidebar.date_input("Valuation date", pd.to_datetime("2026-12-31")))
retirement_age = st.sidebar.slider("Retirement age", 50, 70, 60, step=1)
salary_growth = st.sidebar.slider("Salary growth rate", 0.0, 0.10, 0.05, step=0.005)
discount_rate = st.sidebar.slider("Discount rate", 0.0, 0.10, 0.04, step=0.005)
turnover = st.sidebar.slider("Turnover rate", 0.0, 0.50, 0.20, step=0.01)

eosb_model.retirement_age = retirement_age

# ---------------------------------------------------------------
# 3. DATA: upload a CSV, or use the sample file
# ---------------------------------------------------------------
st.header("1. Employee data")

required_columns = ["employee_id", "department", "date_of_birth", "date_of_joining", "basic_salary"]

# A blank template users can download and fill in
template = pd.DataFrame(columns=required_columns)
st.download_button("Download blank CSV template",
                   template.to_csv(index=False),
                   file_name="eosb_template.csv")

uploaded_file = st.file_uploader("Upload employee CSV (dates as DD/MM/YYYY)", type="csv")
st.caption("Employees are identified by ID only, not name, because the model doesn't need names. "
           "Use illustrative or anonymised data only. Do not upload real names or personal details.")
if uploaded_file is not None:
    data = pd.read_csv(uploaded_file)
    st.success(f"Loaded {len(data)} employees from your file.")
else:
    data = pd.read_csv("employees.csv")
    st.info("No file uploaded, so showing the sample of 20 fictional employees.")

# Check the file has the columns the model needs
missing = [col for col in required_columns if col not in data.columns]
if missing:
    st.error(f"Your file is missing these columns: {missing}")
    st.stop()  # stop the app here so nothing below crashes

# ---------------------------------------------------------------
# 4. CALCULATIONS (same logic as gratuity.py)
# ---------------------------------------------------------------
dob = pd.to_datetime(data["date_of_birth"], dayfirst=True)
doj = pd.to_datetime(data["date_of_joining"], dayfirst=True)

data["Age"] = dob.apply(lambda x: valuation_date.year - x.year
                        - ((valuation_date.month, valuation_date.day) < (x.month, x.day)))
data["Years_of_Service"] = (valuation_date - doj).dt.days / 365.25

# Remove anyone already at or past retirement age (nothing to project)
too_old = data["Age"] >= retirement_age
if too_old.any():
    st.warning(f"{too_old.sum()} employee(s) at or above retirement age were excluded.")
    data = data[~too_old].copy()

data["Walkaway_Gratuity"] = data.apply(
    lambda x: level2_gratuity(x["basic_salary"], x["Years_of_Service"]), axis=1)

data[["EPV", "DBO", "Service_Cost"]] = data.apply(
    lambda x: level3_gratuity(x["basic_salary"], x["Age"], x["Years_of_Service"],
                              salary_growth, discount_rate, turnover,
                              retirement_age - x["Age"]),
    axis=1, result_type="expand")

total_walkaway = data["Walkaway_Gratuity"].sum()
total_epv = data["EPV"].sum()
total_dbo = data["DBO"].sum()
total_service_cost = data["Service_Cost"].sum()
interest_cost = total_dbo * discount_rate

# ---------------------------------------------------------------
# 5. RESULTS
# ---------------------------------------------------------------
st.header("2. Results")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Walk-away liability", f"AED {total_walkaway/1e6:.2f}M")
col2.metric("Expected PV (EPV)", f"AED {total_epv/1e6:.2f}M")
col3.metric("IAS 19 DBO", f"AED {total_dbo/1e6:.2f}M")
col4.metric("Service cost (next year)", f"AED {total_service_cost/1e3:.0f}K")
st.write(f"**Interest cost (next year):** AED {interest_cost:,.0f}   |   "
         f"**Total P&L expense:** AED {total_service_cost + interest_cost:,.0f}")

st.subheader("DBO by department")
dbo_by_dept = data.groupby("department")["DBO"].sum().sort_values(ascending=False)
st.bar_chart(dbo_by_dept)

st.subheader("Employee-level results")
st.dataframe(data[["employee_id", "department", "Age", "Years_of_Service",
                   "basic_salary", "Walkaway_Gratuity", "EPV", "DBO", "Service_Cost"]].round(2))

st.download_button("Download results as CSV",
                   data.to_csv(index=False),
                   file_name="eosb_results.csv")

# ---------------------------------------------------------------
# 6. SENSITIVITY ANALYSIS (Level 7)
# ---------------------------------------------------------------
st.header("3. Sensitivity analysis (IAS 19)")


def total_dbo_for(g, i, q):
    """Total DBO for the company under a given set of assumptions."""
    return data.apply(
        lambda x: level3_gratuity(x["basic_salary"], x["Age"], x["Years_of_Service"],
                                  g, i, q, retirement_age - x["Age"])[1],
        axis=1).sum()


scenarios = [
    ("Base", salary_growth, discount_rate, turnover),
    ("Discount +1%", salary_growth, discount_rate + 0.01, turnover),
    ("Discount -1%", salary_growth, max(discount_rate - 0.01, 0), turnover),
    ("Salary +1%", salary_growth + 0.01, discount_rate, turnover),
    ("Salary -1%", max(salary_growth - 0.01, 0), discount_rate, turnover),
    ("Turnover +5%", salary_growth, discount_rate, min(turnover + 0.05, 1)),
    ("Turnover -5%", salary_growth, discount_rate, max(turnover - 0.05, 0)),
]

rows = []
for eid, g, i, q in scenarios:
    rows.append({"Scenario": eid, "DBO": total_dbo_for(g, i, q)})

sens = pd.DataFrame(rows)
sens["Change"] = sens["DBO"] - total_dbo
sens["Change %"] = (sens["Change"] / total_dbo * 100).round(2)
st.dataframe(sens.round(2))

st.caption("Educational project. Indicative only, not a formal actuarial valuation.")