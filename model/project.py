"""A project in the portfolio, with all its monthly records."""
from dataclasses import dataclass

from model.monthly_record import MonthlyRecord


@dataclass
class Project:
    name: str
    total_budget: float
    records: list[MonthlyRecord]