"""Tests for the calculations in services/project_service.py.
The expected answers are calculated by hand from the acceptance criteria."""
import pytest

from data.project_data_reader import read_portfolio
from model.monthly_record import MonthlyRecord
from model.project import Project
from services import project_service as calc


def make_project(progress: float, total_budget: float = 1000, yearly_benefit: float = 100,
                 benefit_years: int = 3) -> Project:
    """A project with one status report: cost 100, budget 100 and the given progress.
    With a total budget of 1000, CPI and SPI are both progress / 10."""
    record = MonthlyRecord(month="2026-01", cost=100, budget=100, benefit=0, progress=progress)
    return Project(name="Test project", total_budget=total_budget, yearly_benefit=yearly_benefit,
                   benefit_years=benefit_years, records=[record])


# US 5: performance indicators

def test_cpi_and_spi_are_calculated_from_ev_ac_and_pv():
    project = make_project(progress=8)  # EV = 8 % of 1000 = 80, AC = 100, PV = 100
    assert calc.earned_value(project) == pytest.approx(80)
    assert calc.cost_performance_index(project) == pytest.approx(0.80)
    assert calc.schedule_performance_index(project) == pytest.approx(0.80)


def test_only_the_latest_status_report_is_used_for_progress():
    project = make_project(progress=8)
    project.records.insert(0, MonthlyRecord(month="2025-12", cost=0, budget=0, benefit=0, progress=50))
    assert calc.earned_value(project) == pytest.approx(80)


# US 1: traffic light status

@pytest.mark.parametrize("progress, expected", [
    (9.6, "Green"),   # CPI and SPI 0.96
    (9.5, "Green"),   # exactly 0.95 is still green
    (9.0, "Yellow"),  # 0.90
    (8.5, "Yellow"),  # exactly 0.85 is not below 0.85
    (8.0, "Red"),     # 0.80
])
def test_status_follows_the_limits_in_the_user_story(progress, expected):
    assert calc.status(make_project(progress)) == expected


def test_red_projects_are_sorted_to_the_top():
    green, yellow, red = make_project(9.6), make_project(9.0), make_project(8.0)
    assert calc.sort_by_status([green, yellow, red]) == [red, yellow, green]


# US 3: cost forecast

def test_eac_and_overrun_match_the_example_in_user_story_3():
    project = make_project(progress=8)  # BAC 1000 and CPI 0.80
    assert calc.estimate_at_completion(project) == pytest.approx(1250)
    assert calc.estimate_to_complete(project) == pytest.approx(1150)  # 1250 - 100 already spent
    assert calc.expected_overrun(project) == pytest.approx(250)
    assert calc.expected_overrun_percent(project) == pytest.approx(25)


# US 2: continue or stop

def test_continue_when_benefits_are_exactly_equal_to_the_remaining_cost():
    # ETC is 1150. With 0 % return, two years of 575 are worth exactly 1150.
    project = make_project(progress=8, yearly_benefit=575, benefit_years=2)
    assert calc.recommendation(project, yearly_percent=0) == "Continue"


def test_stop_when_benefits_are_lower_than_the_remaining_cost():
    project = make_project(progress=8, yearly_benefit=500, benefit_years=2)
    assert calc.recommendation(project, yearly_percent=0) == "Stop"


def test_required_return_is_policy_rate_plus_risk_premium():
    assert calc.required_return(policy_rate=4.5, risk_premium=6.0) == pytest.approx(10.5)


# US 2 and US 4 with the example portfolio, using a fixed policy rate of 4.5 %

RISK_PREMIUM = 6.0
POLICY_RATE = 4.5


def example_project(name: str) -> Project:
    return next(project for project in read_portfolio() if project.name == name)


def test_example_portfolio_has_one_project_that_should_be_stopped():
    crm = example_project("In-house CRM system")
    assert calc.recommendation(crm, calc.required_return(POLICY_RATE, RISK_PREMIUM)) == "Stop"


def test_customer_portal_changes_from_continue_to_stop_at_plus_two_points():
    portal = example_project("Customer self-service portal")
    today = calc.required_return(POLICY_RATE, RISK_PREMIUM)
    higher = calc.required_return(POLICY_RATE + 2, RISK_PREMIUM)
    assert calc.recommendation(portal, today) == "Continue"
    assert calc.recommendation(portal, higher) == "Stop"