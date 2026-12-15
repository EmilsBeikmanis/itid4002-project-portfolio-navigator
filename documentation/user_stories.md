# User stories

The user stories describe what each type of user needs from Project Portfolio Navigator. Each story has acceptance criteria that describe when it is done. The automated tests in `tests/` check the acceptance criteria that can be calculated.

[Back to README](../README.md) · [Use case](use_case.md)

| # | User story | User |
|---|---|---|
| US 1 | [Portfolio status overview](#us-1--portfolio-status-overview) | Portfolio Manager |
| US 2 | [Continue or stop recommendation](#us-2--continue-or-stop-recommendation) | Steering Committee |
| US 3 | [Cost forecast](#us-3--cost-forecast) | Project Manager |
| US 4 | [Interest rate scenario](#us-4--interest-rate-scenario) | CFO |
| US 5 | [Performance indicators](#us-5--performance-indicators) | Portfolio Manager |
| US 6 | [Upload own project](#us-6--upload-own-project) | Project Manager |

## US 1 – Portfolio status overview
As a **Portfolio Manager**, I want to see all ongoing projects with a traffic light status based on their CPI and SPI, so that I can immediately see which projects need attention.

**Acceptance criteria**
- All projects in the dataset are listed in one table with name, CPI, SPI and status.
- Green if CPI and SPI are both ≥ 0.95, red if either is below 0.85, otherwise yellow.
- Red projects are sorted to the top.
- Projects with missing data are listed as "Incomplete".

## US 2 – Continue or stop recommendation
As a member of a **Steering Committee**, I want to know whether the present value of each project's remaining benefits exceeds its remaining cost (ETC), so that we can decide which projects should be allowed to continue and which should be stopped.

**Acceptance criteria**
- Each project with complete data gets a "Continue" or "Stop" recommendation.
- "Continue" if the present value of the remaining benefits is at least equal to ETC, otherwise "Stop".
- Remaining benefits are discounted using the current policy rate plus a risk premium.
- Money already spent (AC) is not counted as a cost in the comparison. It only affects the ETC forecast.
- The test dataset includes at least one project the system recommends stopping.

## US 3 – Cost forecast
As a **Project Manager**, I want an estimate of the final cost (EAC) and the remaining cost (ETC), based on the project's cost performance so far, so that I can report expected overruns to the steering committee early.

**Acceptance criteria**
- EAC = BAC / CPI and ETC = EAC − AC
  - EAC = Estimate at completion
  - ETC = Estimate to complete
  - BAC = Budget at completion
  - AC = Actual cost
- Expected overrun (EAC − BAC) is shown in NOK and as a percentage of the budget.
- Example: BAC = 1000 and CPI = 0.80 gives EAC = 1250 and an overrun of 25 %.

## US 4 – Interest rate scenario
As a **CFO**, I want to start from the current policy rate from Norges Bank and simulate an increase or decrease, so that I can see which projects change recommendation if interest rates change while everything else stays the same.

**Acceptance criteria**
- The current policy rate is fetched automatically from Norges Bank's API.
- If the API is unavailable, the system uses a stored fallback rate and tells the user.
- The user can enter a rate change, and the system shows which projects change recommendation.
- In the test dataset, at least one project changes from "Continue" to "Stop" at an increase of 2 percentage points.

## US 5 – Performance indicators
As a **Portfolio Manager**, I want the system to calculate the Cost Performance Index (CPI) and the Schedule Performance Index (SPI) for each project from the latest status report, so that I can see whether projects are within budget and on schedule.

**Acceptance criteria**
- CPI = EV / AC and SPI = EV / PV
  - CPI = Cost Performance Index
  - SPI = Schedule Performance Index
  - EV = Earned value
  - AC = Actual cost
  - PV = Planned value
- If a project has several status reports, only the most recent progress is used.
- Projects with missing data are marked "Incomplete" instead of crashing the program.

## US 6 – Upload own project
As a **Project Manager**, I want to upload the status reports for my own project and get the same analysis as the projects in the portfolio, so that I can evaluate a project that is not part of the example data before I present it to the steering committee.

**Acceptance criteria**
- The user can upload a CSV file in the same format as the example data. A template can be downloaded in the app.
- The user must enter BAC, expected yearly benefit and benefit years before the project is evaluated.
- The project gets status, CPI, SPI, EAC, ETC and a Continue or Stop recommendation, calculated in the same way as the other projects.
- Files saved from Excel with semicolon as separator are accepted.
- Invalid files or values, such as missing columns, text in number fields, or a budget, benefit or benefit years of zero or less, are marked "Incomplete" with an explanation instead of crashing the program.

[Back to README](../README.md)
