"""A project in the portfolio, with all its monthly records."""
from dataclasses import dataclass, field

from model.monthly_record import MonthlyRecord


@dataclass
class Project:
    name: str
    total_budget: float      # BAC: the budget for the whole project
    yearly_benefit: float    # expected benefit per year when the project is finished
    benefit_years: int       # how many years the benefit is expected to last
    records: list[MonthlyRecord] = field(default_factory=list)
    problem: str = ""        # filled in if the data could not be read