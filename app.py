"""Display layer: shows the project portfolio, the recommendations and the key policy rate."""
import pandas as pd
import requests
import streamlit as st

from data import norges_bank_client as norges_bank
from data.project_data_reader import TEMPLATE_CSV, read_portfolio, read_uploaded_project
from services import project_service as calc

STATUS_ICONS = {"Green": "🟢 Green", "Yellow": "🟡 Yellow", "Red": "🔴 Red"}

st.set_page_config(page_title="Project Portfolio Navigator", page_icon="assets/logo.png", layout="wide")
st.logo("assets/logo.png", size="large")
st.title("ITID4002 – Project Portfolio Navigator")
st.caption("Example portfolio: three IT projects in a fictional Norwegian wholesale company. All data is synthetic.")


@st.cache_data(ttl=3600)  # ask Norges Bank at most once per hour
def load_policy_rate():
    return norges_bank.get_policy_rate_with_fallback()


@st.cache_data(ttl=3600)
def load_policy_rate_history():
    return norges_bank.get_policy_rate_history("2024-01-01")


def nok(amount: float) -> str:
    """Format an amount as Norwegian kroner, e.g. 1 250 000 NOK."""
    return f"{amount:,.0f} NOK".replace(",", " ")


# Sidebar: the user's choices (US 4)
st.sidebar.header("Assumptions")
risk_premium = st.sidebar.number_input(
    "Risk premium (%)", min_value=0.0, max_value=20.0, value=6.0, step=0.5,
    help="Extra return we demand because innovation projects are risky.")
rate_change = st.sidebar.slider(
    "Change in policy rate (percentage points)", min_value=-3.0, max_value=5.0, value=0.0, step=0.25,
    help="Simulate that Norges Bank raises or lowers the rate.")

# Sidebar: upload your own project (US 6)
st.sidebar.header("Add your own project")
st.sidebar.download_button("Download CSV template", TEMPLATE_CSV,
                           file_name="project_template.csv", mime="text/csv")
uploaded_file = st.sidebar.file_uploader("Project CSV file", type="csv",
                                         help="Columns: month, cost, budget, benefit, progress")
uploaded_name = st.sidebar.text_input("Project name", value="My project")
uploaded_budget = st.sidebar.number_input("Total budget, BAC (NOK)", value=None, step=100000.0)
uploaded_benefit = st.sidebar.number_input("Expected yearly benefit (NOK)", value=None, step=50000.0)
uploaded_years = st.sidebar.number_input("Benefit years", value=None, step=1)

# Key policy rate and required return (US 4)
date, policy_rate, from_api = load_policy_rate()
if not from_api:
    st.warning(f"Could not reach Norges Bank. Using the stored fallback rate of {policy_rate} % from {date}.")

today_return = calc.required_return(policy_rate, risk_premium)
scenario_return = calc.required_return(policy_rate + rate_change, risk_premium)

col1, col2, col3 = st.columns(3)
col1.metric("Key policy rate today", f"{policy_rate} %", help=f"Source: Norges Bank, {date}")
col2.metric("Required return today", f"{today_return:.2f} %", help="Policy rate + risk premium")
col3.metric("Required return in scenario", f"{scenario_return:.2f} %",
            delta=f"{rate_change:+.2f} points" if rate_change else None, delta_color="inverse")

# Read the portfolio. Projects with missing data are marked "Incomplete" (US 1 and US 5)
portfolio = read_portfolio()
if uploaded_file is not None:
    if None in (uploaded_budget, uploaded_benefit, uploaded_years):
        st.sidebar.info("Enter the total budget, expected yearly benefit and benefit years "
                        "to evaluate your project.")
    else:
        portfolio.append(read_uploaded_project(uploaded_file.getvalue(), uploaded_name, uploaded_budget,
                                               uploaded_benefit, int(uploaded_years)))
projects = calc.sort_by_status([project for project in portfolio if not project.problem])
incomplete = [project for project in portfolio if project.problem]

# Portfolio overview (US 1, US 2, US 3 and US 5)
st.header("Portfolio overview")
rows = []
for project in projects:
    rows.append({
        "Project": project.name,
        "Status": STATUS_ICONS[calc.status(project)],
        "CPI": round(calc.cost_performance_index(project), 2),
        "SPI": round(calc.schedule_performance_index(project), 2),
        "EAC": nok(calc.estimate_at_completion(project)),
        "ETC": nok(calc.estimate_to_complete(project)),
        "Expected overrun": f"{calc.expected_overrun_percent(project):+.1f} %",
        "Recommendation today": calc.recommendation(project, today_return),
        "Recommendation in scenario": calc.recommendation(project, scenario_return),
    })
for project in incomplete:
    rows.append({"Project": project.name, "Status": "⚪ Incomplete",
                 "Recommendation today": "Incomplete", "Recommendation in scenario": "Incomplete"})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
st.caption("Green: CPI and SPI are both at least 0.95. Yellow: the lowest is between 0.85 and 0.95. "
           "Red: CPI or SPI is below 0.85.")
for project in incomplete:
    st.caption(f"⚪ {project.name} is incomplete: {project.problem}")

# Which projects change because of the interest rate scenario (US 4)
changed = [f"{row['Project']} ({row['Recommendation today']} → {row['Recommendation in scenario']})"
           for row in rows if row["Recommendation today"] != row["Recommendation in scenario"]]
if changed:
    st.warning(f"With a change of {rate_change:+.2f} points, these projects change recommendation: "
               + ", ".join(changed))
elif rate_change:
    st.success("No project changes recommendation in this scenario.")

# Details for one project (US 2 and US 3)
st.header("Project details")
if projects:
    chosen = st.selectbox("Choose a project", projects, format_func=lambda project: project.name)
    benefits = calc.present_value_of_benefits(chosen, scenario_return)
    remaining_cost = calc.estimate_to_complete(chosen)
    decision = calc.recommendation(chosen, scenario_return)

    status_col, decision_col = st.columns(2)
    with status_col:
        st.subheader("Status")
        st.caption("How is the project doing right now?")
        st.markdown(f"### {STATUS_ICONS[calc.status(chosen)]}")
        st.caption(f"CPI {calc.cost_performance_index(chosen):.2f} and "
                   f"SPI {calc.schedule_performance_index(chosen):.2f}")
    with decision_col:
        st.subheader("Recommendation")
        st.caption("Is it worth finishing the project?")
        reason = (f"the remaining benefits are worth {nok(benefits)} today, "
                  f"which is at least as much as the remaining cost of {nok(remaining_cost)}.")
        if decision == "Continue" and calc.status(chosen) == "Green":
            st.success(f"Continue: {reason}")
        elif decision == "Continue":
            st.warning(f"Continue, but follow up closely: {reason} "
                       "The project is over budget or behind schedule, so the margin can disappear quickly.")
        else:
            st.error(f"Stop: the remaining benefits are only worth {nok(benefits)} today, "
                     f"which is less than the remaining cost of {nok(remaining_cost)}.")
    st.caption("The status and the recommendation answer two different questions. "
               "A yellow project can still be worth finishing, and a green project can be stopped "
               "if its benefits are too small.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Budget (BAC)", nok(chosen.total_budget))
    col2.metric("Spent so far (AC)", nok(calc.actual_cost(chosen)))
    col3.metric("Expected final cost (EAC)", nok(calc.estimate_at_completion(chosen)))
    col4.metric("Expected overrun", nok(calc.expected_overrun(chosen)),
                delta=f"{calc.expected_overrun_percent(chosen):+.1f} %", delta_color="inverse")
    st.caption(f"Money already spent ({nok(calc.actual_cost(chosen))}) does not affect the recommendation. "
               "Only the remaining cost and the future benefits count.")

    monthly = pd.DataFrame(
        [{"month": r.month, "cost": r.cost, "budget": r.budget, "benefit": r.benefit}
         for r in chosen.records]).set_index("month")
    st.subheader("Cost, budget and benefit per month")
    st.line_chart(monthly)

# Key policy rate history
st.header("Key policy rate since 2024")
try:
    history = load_policy_rate_history()
    st.line_chart(pd.DataFrame(history, columns=["date", "rate"]).set_index("date"))
except requests.RequestException:
    st.info("The history is not available because Norges Bank could not be reached.")