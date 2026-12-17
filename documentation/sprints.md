# Sprints

How we planned and built Project Portfolio Navigator. We worked in three sprints, with a product backlog of user stories as the starting point. The user stories are in [user_stories.md](user_stories.md).

## Sprint 1: Scope and planning

**Goal:** agree on what to build and for whom.

- **Scope and objectives.** We chose to focus on project monitoring with Earned Value Management (EVM).
- **From Stage-Gate to EVM.** Our first idea was based on Stage-Gate. Stage-Gate only gives a decision at fixed points, while EVM uses monthly status reports and can warn earlier. We rewrote several user stories after this change.
- **User stories for managerial roles.** We wrote the stories for a portfolio manager, a steering committee, a CFO and a project manager, so each role gets the answer it needs.
- **Technical decisions based on business needs.** Every function in the app should answer a question one of these roles has.
- **Choice of API.** We chose Norges Bank's key policy rate over the Brønnøysund Register, because the interest rate affects what future benefits are worth today.
- **Challenges.** Long discussions delayed the first prototype. We solved this with timeboxed decisions.
- **Agile and Scrum principles.** Decisions were made together, and the responsibility was shared.
- **Collaboration.** We set up a GitHub repository as a shared workspace, and kept a product backlog.

## Sprint 2: Building the product

**Goal:** a working app that answers the user stories.

- **Technical implementation.** We built the code in layers: `data/` reads the files and the API, `model/` describes a project, `services/` does the calculations and `app.py` shows the result.
- **Calculations.** CPI, SPI, EAC and ETC, the traffic light status (US1, US3, US5) and the continue or stop recommendation (US2).
- **Rate scenario.** The user can change the policy rate and see which projects change recommendation (US4).
- **From revenue to benefits.** Many projects never create revenue directly, so we changed to benefits, which can also be money saved.
- **Status and recommendation shown separately.** A project can be red and still worth finishing, because money already spent cannot be recovered.
- **Synthetic data.** We made three example projects, one green, one yellow and one red, so all parts of the app can be shown. At first the examples were about a fitness app. We later changed them to IT projects, and made clear that the tool works for any kind of project.
- **Maintainability.** Can the code meet the needs of more clients? We added upload of own projects (US6), so any company can use the tool with its own data.
- **User stories linked to functions.** Each user story is covered by a part of the app and by functions in `services/project_service.py`.

## Sprint 3: Testing and delivery

**Goal:** make sure the product works and is ready to deliver.

- **Testing.** 29 automated tests with pytest check the calculations, the file reading and the Norges Bank API. The API is replaced with fake answers in the tests, so they work without internet.
- **Acceptance criteria.** We tested all user stories against their acceptance criteria.
- **Validation.** We checked that each user role gets the answer its story asks for.
- **Deployment.** The app was published on Streamlit Community Cloud, and updates automatically from main.
- **Documentation.** The README describes the project, and the user guide explains how to install and use the app. The user stories and the use case were moved into the repository.
- **GitHub.** Final merges. Every change was made on its own branch and approved by another group member through a pull request.
