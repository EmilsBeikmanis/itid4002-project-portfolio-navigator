"""Reads the project data from the CSV files in the data folder."""
import csv
import io
from pathlib import Path

from model.monthly_record import MonthlyRecord
from model.project import Project

DATA_FOLDER = Path(__file__).parent
REQUIRED_COLUMNS = {"month", "cost", "budget", "benefit", "progress"}

# An example the user can download to see how an uploaded file must look (US 6)
TEMPLATE_CSV = (
    "month,cost,budget,benefit,progress\n"
    "2026-01,80000,75000,0,10\n"
    "2026-02,85000,75000,0,18\n"
    "2026-03,78000,75000,5000,27\n"
)


def parse_records(reader: csv.DictReader) -> list[MonthlyRecord]:
    """Turn the rows of a CSV file into a list of MonthlyRecord."""
    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"The file is missing these columns: {', '.join(sorted(missing))}")

    records = []
    for line_number, row in enumerate(reader, start=2):  # line 1 is the header
        try:
            records.append(MonthlyRecord(
                month=row["month"],
                cost=float(row["cost"]),
                budget=float(row["budget"]),
                benefit=float(row["benefit"]),
                progress=float(row["progress"]),
            ))
        except (TypeError, ValueError):
            raise ValueError(f"Line {line_number} has a missing value or text where a number should be")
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


def read_uploaded_project(file_bytes: bytes, name: str, total_budget: float,
                          yearly_benefit: float, benefit_years: int) -> Project:
    """Read a project CSV uploaded by the user (US 6).
    A file or value that is not valid is flagged instead of crashing the program."""
    project = Project(name=name or "Uploaded project", total_budget=total_budget,
                      yearly_benefit=yearly_benefit, benefit_years=benefit_years)
    try:
        if total_budget <= 0 or yearly_benefit <= 0 or benefit_years <= 0:
            raise ValueError("Total budget, yearly benefit and benefit years must be larger than 0")

        try:
            text = file_bytes.decode("utf-8-sig")  # utf-8-sig also handles files saved from Excel
        except UnicodeDecodeError:
            raise ValueError("The file could not be read. Save it as a CSV file in UTF-8")
        if not text.strip():
            raise ValueError("The file is empty")
        header = text.splitlines()[0]
        delimiter = ";" if header.count(";") > header.count(",") else ","  # Norwegian Excel uses ;
        project.records = parse_records(csv.DictReader(io.StringIO(text), delimiter=delimiter))

        if sum(record.cost for record in project.records) <= 0:
            raise ValueError("The total cost must be larger than 0")
        if sum(record.budget for record in project.records) <= 0:
            raise ValueError("The total budget in the monthly reports must be larger than 0")
    except (ValueError, KeyError) as error:
        project.problem = str(error)
    return project


if __name__ == "__main__":
    for project in read_portfolio():
        if project.problem:
            print(f"{project.name}: DATA PROBLEM: {project.problem}")
            continue
        last = project.records[-1]
        print(f"{project.name}: {len(project.records)} months, "
              f"last month {last.month}, net {last.net:.0f}, progress {last.progress:.0f} %")