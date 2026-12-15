# User guide

This guide explains how to open and run Project Portfolio Navigator, and how to use it. What the tool is and how it calculates is described in the [README](../README.md).

## Contents
1. [Open the app online](#open-the-app-online)
2. [Run it on your own computer](#run-it-on-your-own-computer)
3. [Use the app](#use-the-app)
4. [Add your own project](#add-your-own-project)
5. [If something is wrong](#if-something-is-wrong)

## Open the app online
The easiest way is to open the app in your browser. You do not need to install anything:

https://itid4002-portfolio-navigator.streamlit.app

If the page says the app has gone to sleep, click **Yes, get this app back up!** and wait about 30 seconds.

The online app always runs the newest version of the code on the `main` branch.

## Run it on your own computer
### What you need
- Python 3.10 or newer
- Git, if you want to clone the repository. You can also download it as a ZIP file.

### 1. Get the code
Clone the repository:

```bash
git clone https://github.com/EmilsBeikmanis/itid4002-project-portfolio-navigator.git
cd itid4002-project-portfolio-navigator
```

Or download it: on the GitHub page, click **Code → Download ZIP**, unzip it and open a terminal in the folder.

### 2. Install
Create a virtual environment and install the packages the project needs:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate it with `.venv\Scripts\activate` instead of the `source` line.

You only need to install once. The next time, just activate the virtual environment with the `source` line.

### 3. Start the app
```bash
streamlit run app.py
```

The app opens in your browser at http://localhost:8501. Stop it with `Ctrl + C` in the terminal.

### Run the tests
```bash
pytest
```

All tests should pass. The tests check the calculations against the examples in the user stories, and that invalid files are flagged instead of crashing the program.

### Run each part on its own
Each module can also be run on its own. This is useful to check one part without starting the app:

```bash
python -m data.norges_bank_client       # fetches the policy rate from Norges Bank
python -m data.project_data_reader      # reads the project files
python -m services.project_service      # prints all calculations
```

## Use the app
The app opens with three example projects, so you can try everything before you add your own.

### The sidebar
The sidebar on the left holds the choices you can make. Everything on the page updates as soon as you change something.

| Setting | What it does |
|---|---|
| **Risk premium (%)** | The extra return the company demands because projects are risky. It is added to the policy rate. The default is 6 %. |
| **Change in policy rate** | Lets you test what happens if Norges Bank raises or lowers the rate. 0 means today's rate. |
| **Add your own project** | Upload your own project. See [Add your own project](#add-your-own-project). |

### The numbers at the top
- **Key policy rate today:** fetched from Norges Bank.
- **Required return today:** the policy rate plus the risk premium. Future benefits are discounted with this rate.
- **Required return in scenario:** the same, but with the rate change from the sidebar.

If Norges Bank cannot be reached, a yellow message says that a stored rate is used instead. The app still works.

### Portfolio overview
The table shows every project. Red projects are at the top, because they need attention first.

| Column | What it means |
|---|---|
| **Status** | How the project has done so far. 🟢 Green: on budget and on schedule. 🟡 Yellow: some deviation. 🔴 Red: clearly over budget or behind schedule. |
| **CPI** | Cost performance. Below 1 means the project is over budget. |
| **SPI** | Schedule performance. Below 1 means the project is behind schedule. |
| **EAC** | What the whole project is expected to cost in the end. |
| **ETC** | What it will cost to finish the project from today. |
| **Expected overrun** | How much more than the budget the project is expected to cost. A minus means under budget. |
| **Recommendation today** | Continue or Stop with today's policy rate. |
| **Recommendation in scenario** | Continue or Stop with the rate change you chose in the sidebar. |

If a project changes recommendation in your scenario, a yellow message under the table names it.

### Project details
Choose a project in the list to see more.

- **Status** answers: *How is the project doing right now?*
- **Recommendation** answers: *Is it worth finishing the project?*

These are two different questions. A yellow project can still be worth finishing, and a green project can be stopped if its benefits are too small. The status does not change with the interest rate, but the recommendation can.

The recommendation is shown in three ways:

| Message | Meaning |
|---|---|
| Green **Continue** | The project is on track and worth finishing. |
| Yellow **Continue, but follow up closely** | The project is worth finishing, but it is over budget or behind schedule, so the margin can disappear quickly. |
| Red **Stop** | The remaining benefits are worth less today than what it costs to finish. |

Money that is already spent does not affect the recommendation. It cannot be recovered, so only the remaining cost and the future benefits count.

At the bottom you find a chart of cost, budget and benefit per month for the chosen project, and a chart of the policy rate since 2024.

## Add your own project
You can evaluate any project, not only the examples.

1. Click **Download CSV template** in the sidebar. This gives you a file that shows the format.
2. Open the file in Excel or a text editor and fill in one row per month. See [The file format](#the-file-format) below.
3. Save it as a CSV file. A file saved from Excel works, with comma or semicolon.
4. Drag the file into **Project CSV file**, or click **Upload** and choose it.
5. Fill in the fields under the file:
   - **Project name**
   - **Total budget, BAC (NOK):** the budget for the whole project
   - **Expected yearly benefit (NOK):** the money the project is expected to save or earn each year when it is in use
   - **Benefit years:** how many years the benefit lasts
6. Your project now appears in the overview and in project details, together with the example projects.

The last four values are typed in the app and not in the file, because they describe the whole project and not a single month.

Your file is not stored. It is gone when you close the page.

### The file format
The file must have these five columns, with one row per month:

| Column | Meaning | Example |
|---|---|---|
| `month` | Year and month | `2026-01` |
| `cost` | What the project actually cost this month (NOK) | `80000` |
| `budget` | What the project was planned to cost this month (NOK) | `75000` |
| `benefit` | Money saved or earned this month (NOK). Use 0 if there is none yet | `0` |
| `progress` | How much of the whole project is finished, in percent. This is the total so far, not the progress in that month | `10` |

Example of a valid file:

```
month,cost,budget,benefit,progress
2026-01,80000,75000,0,10
2026-02,85000,75000,0,18
2026-03,78000,75000,5000,27
```

Write numbers without spaces, currency or thousand separators, for example `80000` and not `80 000 kr`.

## If something is wrong
If the file or the values cannot be used, the project is listed as ⚪ **Incomplete**. A message under the table explains why.

| Message | What to do |
|---|---|
| *The file is missing these columns: ...* | Add the columns that are named. Check the spelling of the column names in the first row. |
| *Line 2 has a missing value or text where a number should be* | Open the file and check that line. All cells except `month` must be numbers. |
| *The file is empty* or *The file has no status reports* | Add at least one row with data under the column names. |
| *Total budget, yearly benefit and benefit years must be larger than 0* | Check the fields in the sidebar. |
| *The total cost must be larger than 0* | At least one month must have a cost. |
| *The file could not be read* | Save the file again as CSV in UTF-8. In Excel: **File → Save As → CSV UTF-8**. |

If the fields in the sidebar are empty, a blue message asks you to fill them in before the project is evaluated.

[Back to README](../README.md)
