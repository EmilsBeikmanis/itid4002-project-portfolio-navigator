<p align="center"><img src="assets/logo.png" width="160" alt="Project Portfolio Navigator logo"></p>

# ITID4002 – Project Portfolio Navigator

Project Portfolio Navigator helps a company decide which of its projects to continue and which to stop. It combines each project's status reports with the key policy rate from Norges Bank, and gives every project a traffic light status and a recommendation.

Developed as part of the course ITID4002 by Emils, Adrian and Tobias.

**Try the app:** https://itid4002-portfolio-navigator.streamlit.app

**How to run and use it:** see the [user guide](documentation/user_guide.md). It explains how to open the app online, how to install and run it on your own computer, and how to upload your own project.

**User stories, use case and sprints:** see [user stories](documentation/user_stories.md), [use case](documentation/use_case.md) and [sprints](documentation/sprints.md).

## Status
Working prototype, deployed on Streamlit Community Cloud. All data is synthetic.

## Features
- **Portfolio overview:** every project gets a green, yellow or red status based on CPI and SPI. Red projects are shown first.
- **Cost forecast:** expected final cost (EAC), remaining cost (ETC) and expected overrun in NOK and percent.
- **Continue or stop:** compares what the remaining benefits are worth today with the remaining cost. Money already spent is not counted.
- **Interest rate scenario:** starts from today's policy rate and shows which projects change recommendation if the rate goes up or down.
- **Upload your own project:** drag and drop a CSV file. A template can be downloaded in the app.
- **Robust input:** projects with missing or invalid data are marked "Incomplete" instead of crashing the program.

## How the recommendation is calculated
| Measure | Formula | Meaning |
|---|---|---|
| AC (actual cost) | Sum of monthly cost | What the project has cost so far |
| PV (planned value) | Sum of monthly budget | What it was planned to cost so far |
| EV (earned value) | Latest progress × BAC | The value of the work that is done |
| CPI | EV / AC | Below 1 means over budget |
| SPI | EV / PV | Below 1 means behind schedule |
| EAC | BAC / CPI | Expected final cost |
| ETC | EAC − AC | Remaining cost to finish |
| Required return | Policy rate + risk premium | Used to discount future benefits |

**Status:** green if CPI and SPI are both at least 0.95, red if one of them is below 0.85, otherwise yellow.

**Recommendation:** *Continue* if the present value of the remaining benefits is at least equal to ETC, otherwise *Stop*.

## Data
All project data is synthetic. No real company data is used.

### Example portfolio
The app comes with three example projects from a fictional Norwegian wholesale company. They are made so that every status and both recommendations appear at least once.

| Project | File | What the data shows | Status | Recommendation |
|---|---|---|---|---|
| ERP migration to the cloud | `erp_cloud_migration.csv` | Slightly under budget and ahead of schedule. Benefits start in May. | Green | Continue |
| Customer self-service portal | `customer_portal.csv` | Over budget (CPI 0.89) but close to schedule. | Yellow | Continue, but Stop if the policy rate rises by 2 percentage points |
| In-house CRM system | `inhouse_crm.csv` | Costs keep rising and only 45 % of the work is done (CPI 0.41, SPI 0.58). | Red | Stop |

`data/projects.csv` connects each project to its file and holds the numbers for the whole project:

| Column | Meaning |
|---|---|
| `name` | Name of the project |
| `file` | The CSV file with the monthly status reports |
| `total_budget` | Total budget for the project, BAC (NOK) |
| `yearly_benefit` | Money the project is expected to save or earn per year (NOK) |
| `benefit_years` | Number of years the benefit lasts |

### Monthly status reports
Each project file has one row per month:

| Column | Meaning | Example |
|---|---|---|
| `month` | Year and month | `2026-01` |
| `cost` | Actual cost this month (NOK) | `80000` |
| `budget` | Planned cost this month (NOK) | `75000` |
| `benefit` | Money saved or earned this month (NOK) | `0` |
| `progress` | Share of the total work that is finished, in percent. This is the total so far, not the progress in that month | `10` |

### Key policy rate
The key policy rate is fetched from [Norges Bank's open API](https://data.norges-bank.no). No API key is needed. If the API is unavailable, a stored fallback rate is used and the user is told.

## Upload your own project
Any project can be evaluated, not only the examples. The user uploads a CSV file with the monthly status reports in the format above, and types in the total budget, expected yearly benefit and benefit years in the app. These values are not in the file, because they describe the whole project and not a single month.

A file that cannot be used is marked "Incomplete" with an explanation instead of crashing the program. Uploaded files are not stored. Step by step instructions and a list of the error messages are in the [user guide](documentation/user_guide.md#add-your-own-project).

## Testing
The project has automated tests written with pytest. They check the calculations against the examples in the user stories, and that invalid files are flagged instead of crashing the program. How to run them is described in the [user guide](documentation/user_guide.md#run-the-tests).

## Project structure
```
app.py                        Web page in Streamlit, shows everything
assets/
  logo.png                    The logo, used in the app and in this README
documentation/
  sprints.md                  What we did in each sprint
  use_case.md                 How the user stories work together
  user_guide.md               How to run and use the app
  user_stories.md             User stories with acceptance criteria
data/
  norges_bank_client.py       Fetches the policy rate from Norges Bank, with a fallback rate
  project_data_reader.py      Reads and checks the CSV files, also uploaded ones
  projects.csv                The projects in the portfolio
  *.csv                       Monthly status reports for each project
model/
  monthly_record.py           One month of a project
  project.py                  One project with all its months
services/
  project_service.py          CPI, SPI, status, EAC, ETC and the continue or stop recommendation
requirements.txt              Python packages the project needs
tests/                        Automated tests for the calculations and file reading
pytest.ini                    Tells pytest where the tests are
```

The code is split into layers: `data` gets the data, `model` describes it, `services` does the calculations and `app.py` shows the result.