"""Reads the project data from the CSV files in the data folder."""
import csv
from pathlib import Path

from model.monthly_record import MonthlyRecord
from model.project import Project

DATA_FOLDER = Path(__file__).parent
REQUIRED_COLUMNS = {"month", "cost", "budget", "revenue", "progress"}


def parse_records(reader: csv.DictReader) -> list[MonthlyRecord]:
    """Turn the rows of a CSV file into a list of MonthlyRecord."""
    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"The file is missing these columns: {', '.join(sorted(missing))}")

    records = []
    for row in reader:
        records.append(MonthlyRecord(
            month=row["month"],
            cost=float(row["cost"]),
            budget=float(row["budget"]),
            revenue=float(row["revenue"]),
            progress=float(row["progress"]),
        ))
    if not records:
        raise ValueError("The file has no status reports")
    return records


def read_records(file_name: str) -> list[MonthlyRecord]:
    """Read the monthly records for one project file."""
    with open(DATA_FOLDER / file_name, newline="", encoding="utf-8") as file:
        return parse_records(csv.DictReader(file))


def read_portfolio() -> list[Project]:
    """Read projects.csv and load every project in the portfolio.
    A project with missing or broken data is flagged instead of crashing the program."""
    projects = []
    with open(DATA_FOLDER / "projects.csv", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            name = row.get("name") or "Unnamed project"
            try:
                project = Project(
                    name=name,
                    total_budget=float(row["total_budget"]),
                    yearly_benefit=float(row["yearly_benefit"]),
                    benefit_years=int(row["benefit_years"]),
                    records=read_records(row["file"]),
                )
            except (OSError, ValueError, KeyError, TypeError) as error:
                project = Project(name=name, total_budget=0, yearly_benefit=0, benefit_years=0,
                                  problem=str(error))
            projects.append(project)
    return projects


if __name__ == "__main__":
    for project in read_portfolio():
        if project.problem:
            print(f"{project.name}: DATA PROBLEM: {project.problem}")
            continue
        last = project.records[-1]
        print(f"{project.name}: {len(project.records)} months, "
              f"last month {last.month}, net {last.net:.0f}, progress {last.progress:.0f} %")