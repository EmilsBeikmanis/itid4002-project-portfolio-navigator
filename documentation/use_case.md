# Use case: Monthly portfolio review

This use case shows how the user stories work together when the tool is used in practice.

[Back to README](../README.md) · [User stories](user_stories.md)

**User:** Portfolio Manager

**Precondition:** Updated project data is available, and the policy rate has been retrieved from Norges Bank's API.

## Main flow
1. The manager opens Project Portfolio Navigator and sees all ongoing projects with a green, yellow or red status. *(US 1 – Portfolio status overview)*
2. The manager selects a project, for example one with a red status. The system shows its CPI and SPI, indicating whether the project is over budget or behind schedule. *(US 5 – Performance indicators)*
3. The system shows the expected total cost (EAC) and the remaining cost (ETC). *(US 3 – Cost forecast)*
4. The system compares the present value of the remaining benefits, discounted with the policy rate plus a risk premium, with the ETC and recommends continuing or stopping. Money already spent is not counted as a cost. *(US 2 – Continue or stop)*
5. The manager enters a higher or lower policy rate to see which projects change recommendation. *(US 4 – Interest rate scenario)*

## Alternative flow
A Project Manager uploads the status reports for a project outside the portfolio. The system evaluates it through steps 1 to 4 in the same way. *(US 6 – Upload own project)*

## If something goes wrong
- If Norges Bank's API is unavailable, the system uses a stored rate and tells the user.
- Projects with missing or invalid data are listed as "Incomplete" with an explanation.

## Result
The manager has a clear basis for deciding on each project. The system gives a recommendation, but the manager makes the final decision.

[Back to README](../README.md)
