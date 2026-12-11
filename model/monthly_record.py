"""One month of data for a project."""
from dataclasses import dataclass


@dataclass
class MonthlyRecord:
    month: str
    cost: float
    budget: float
    revenue: float
    progress: float  # percent of the project that is finished

    @property
    def net(self) -> float:
        """Benefit minus cost for this month."""
        return self.benefit - self.cost