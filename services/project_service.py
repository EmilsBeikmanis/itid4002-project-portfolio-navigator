"""Calculations for one project: performance indicators (US 5), cost forecast (US 3)
and the continue or stop recommendation (US 2 and US 4)."""
from model.project import Project

GREEN_LIMIT = 0.95
RED_LIMIT = 0.85
STATUS_ORDER = {"Red": 0, "Yellow": 1, "Green": 2}  # red projects first


# US 5: performance indicators, based on the most recent status report

def actual_cost(project: Project) -> float:
    """AC: what the project has cost so far."""
    return sum(record.cost for record in project.records)


def planned_value(project: Project) -> float:
    """PV: what it was planned to spend so far."""
    return sum(record.budget for record in project.records)


def earned_value(project: Project) -> float:
    """EV: the value of the work that is actually done (latest progress x BAC)."""
    latest = project.records[-1]
    return latest.progress / 100 * project.total_budget


def cost_performance_index(project: Project) -> float:
    """CPI = EV / AC. Above 1 means cheaper than planned."""
    return earned_value(project) / actual_cost(project)


def schedule_performance_index(project: Project) -> float:
    """SPI = EV / PV. Above 1 means ahead of schedule."""
    return earned_value(project) / planned_value(project)


# US 1: traffic light status

def status(project: Project) -> str:
    """Green if CPI and SPI are both at least 0.95, red if one of them is below 0.85,
    otherwise yellow."""
    lowest = min(cost_performance_index(project), schedule_performance_index(project))
    if lowest >= GREEN_LIMIT:
        return "Green"
    if lowest < RED_LIMIT:
        return "Red"
    return "Yellow"



def sort_by_status(projects: list[Project]) -> list[Project]:
    """Red projects first, then yellow, then green."""
    return sorted(projects, key=lambda project: STATUS_ORDER[status(project)])


# US 3: cost forecast

def estimate_at_completion(project: Project) -> float:
    """EAC = BAC / CPI: the expected final cost if the project continues like this."""
    return project.total_budget / cost_performance_index(project)


def estimate_to_complete(project: Project) -> float:
    """ETC = EAC - AC: what it will cost to finish the project."""
    return estimate_at_completion(project) - actual_cost(project)


def expected_overrun(project: Project) -> float:
    """EAC - BAC in NOK. Negative means the project is expected to finish under budget."""
    return estimate_at_completion(project) - project.total_budget


def expected_overrun_percent(project: Project) -> float:
    return expected_overrun(project) / project.total_budget * 100


# US 2 and US 4: continue or stop

def required_return(policy_rate: float, risk_premium: float) -> float:
    """Yearly required return in percent: the key policy rate plus a risk premium."""
    return policy_rate + risk_premium


def present_value_of_benefits(project: Project, yearly_percent: float) -> float:
    """What the remaining benefits are worth today. One benefit per year,
    discounted with the required return."""
    rate = yearly_percent / 100
    return sum(project.yearly_benefit / (1 + rate) ** year
               for year in range(1, project.benefit_years + 1))


def recommendation(project: Project, yearly_percent: float) -> str:
    """Continue if the remaining benefits are worth at least as much as the remaining cost (ETC).
    Money already spent (AC) is not part of the decision."""
    if present_value_of_benefits(project, yearly_percent) >= estimate_to_complete(project):
        return "Continue"
    return "Stop"


if __name__ == "__main__":
    from data.norges_bank_client import get_policy_rate_with_fallback
    from data.project_data_reader import read_portfolio

    date, policy_rate, from_api = get_policy_rate_with_fallback()
    source = "Norges Bank" if from_api else "stored fallback rate"
    risk_premium = 6.0
    today = required_return(policy_rate, risk_premium)
    higher = required_return(policy_rate + 2, risk_premium)
    print(f"Key policy rate {policy_rate} % ({source}, {date}), required return {today} %\n")

    for project in read_portfolio():
        if project.problem:
            print(f"{project.name}: DATA PROBLEM: {project.problem}\n")
            continue
        print(project.name)
        print(f"  CPI {cost_performance_index(project):.3f}   SPI {schedule_performance_index(project):.3f}"
              f"   Status: {status(project)}")
        print(f"  EAC {estimate_at_completion(project):,.0f}   ETC {estimate_to_complete(project):,.0f}"
              f"   Overrun {expected_overrun(project):,.0f} NOK ({expected_overrun_percent(project):+.1f} %)")
        print(f"  PV of benefits {present_value_of_benefits(project, today):,.0f}"
              f"   Recommendation: {recommendation(project, today)}"
              f"   With +2 points: {recommendation(project, higher)}\n")