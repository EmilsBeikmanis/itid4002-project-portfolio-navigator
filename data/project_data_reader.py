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
    return records


def read_records(file_name: str) -> list[MonthlyRecord]:
    """Read the monthly records for one project file."""
    with open(DATA_FOLDER / file_name, newline="", encoding="utf-8") as file:
        return parse_records(csv.DictReader(file))


def read_portfolio() -> list[Project]:
    """Read projects.csv and load every project in the portfolio."""
    projects = []
    with open(DATA_FOLDER / "projects.csv", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            projects.append(Project(
                name=row["name"],
                total_budget=float(row["total_budget"]),
                records=read_records(row["file"]),
            ))
    return projects


if __name__ == "__main__":
    for project in read_portfolio():
        last = project.records[-1]
        print(f"{project.name}: {len(project.records)} months, "
              f"last month {last.month}, net {last.net:.0f}, progress {last.progress:.0f} %")