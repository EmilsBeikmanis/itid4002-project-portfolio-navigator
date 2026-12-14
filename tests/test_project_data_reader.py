"""Tests for reading project data in data/project_data_reader.py (US 5 and US 6)."""
from data.project_data_reader import TEMPLATE_CSV, read_portfolio, read_uploaded_project

GOOD_FILE = b"month,cost,budget,benefit,progress\n2026-01,100,100,0,10\n2026-02,100,100,0,20\n"


def upload(file_bytes: bytes, total_budget=1000, yearly_benefit=500, benefit_years=3):
    return read_uploaded_project(file_bytes, "Uploaded", total_budget, yearly_benefit, benefit_years)


def test_example_portfolio_has_three_complete_projects():
    projects = read_portfolio()
    assert len(projects) == 3
    assert all(project.problem == "" for project in projects)


def test_a_valid_upload_is_read():
    project = upload(GOOD_FILE)
    assert project.problem == ""
    assert len(project.records) == 2


def test_the_template_can_be_uploaded():
    assert upload(TEMPLATE_CSV.encode()).problem == ""


def test_a_file_from_norwegian_excel_with_semicolons_is_read():
    excel_file = "\ufeff" + GOOD_FILE.decode().replace(",", ";")
    assert upload(excel_file.encode()).problem == ""


def test_a_missing_column_is_flagged_instead_of_crashing():
    project = upload(b"month,cost,budget,benefit\n2026-01,100,100,0\n")
    assert "progress" in project.problem


def test_text_instead_of_a_number_is_flagged():
    project = upload(b"month,cost,budget,benefit,progress\n2026-01,abc,100,0,10\n")
    assert "Line 2" in project.problem


def test_an_empty_file_is_flagged():
    assert upload(b"").problem == "The file is empty"


def test_a_total_budget_of_zero_is_flagged():
    assert "larger than 0" in upload(GOOD_FILE, total_budget=0).problem