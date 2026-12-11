"""One month of data for a project."""
from dataclasses import dataclass


@dataclass
class MonthlyRecord:
    month: str
    cost: float
    budget: float
    benefit: float  # money saved or earned this month
    progress: float  # percent of the project that is finished

    @property
    def net(self) -> float:
        """Benefit minus cost for this month."""
        return self.benefit - self.cost