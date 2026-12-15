# ITID4002 – Project Portfolio Navigator

Project Portfolio Navigator helps a company decide which of its projects to continue and which to stop. It combines each project's status reports with the key policy rate from Norges Bank, and gives every project a traffic light status and a recommendation.

Developed as part of the course ITID4002 by Emils, Adrian and Tobias.

**Try the app:** https://itid4002-portfolio-navigator.streamlit.app

## Status
Working prototype.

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
The example portfolio is a fictional Norwegian wholesale company with three IT projects:

| Project | Status | Recommendation |
|---|---|---|
| ERP migration to the cloud | Green | Continue |
| Customer self-service portal | Yellow | Continue, but Stop if the policy rate rises by 2 percentage points |
| In-house CRM system | Red | Stop |

- `data/projects.csv` lists the projects with total budget (BAC), expected yearly benefit and benefit years.
- One CSV file per project with one row per month: `month, cost, budget, benefit, progress`. Progress is the percentage of the work that is finished.
- The key policy rate is fetched from [Norges Bank's open API](https://data.norges-bank.no). No API key is needed. If the API is unavailable, a stored fallback rate is used and the user is told.

All project data is made up. No real company data is used.

## Setup
Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run
The app is online at https://itid4002-portfolio-navigator.streamlit.app. It updates automatically when changes are merged into `main`. If it has gone to sleep, click "Yes, get this app back up!" and wait about 30 seconds.

To run it on your own computer:

```bash
streamlit run app.py
```

Each module can also be run on its own to test it:

```bash
python -m data.norges_bank_client       # fetches the policy rate
python -m data.project_data_reader      # reads the project files
python -m services.project_service      # prints all calculations
```

## Test
```bash
pytest
```
The tests check the calculations against the examples in the user stories, and that invalid files are flagged instead of crashing the program.

## Project structure
```
app.py                        Web page in Streamlit, shows everything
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
```

The code is split into layers: `data` gets the data, `model` describes it, `services` does the calculations and `app.py` shows the result.