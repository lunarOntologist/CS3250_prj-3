# Overview

This project is a collaborative event calendar app. Users can login, create and edit events, as well as RSVP to existing events. Users may also edit their own events, and suggest changes to other user's events. Organizations needing to keep track of multiple events can use this to keep all of the information on those events sorted.
![Use Case Diagram](pics/use-case.png)


# User Stories

Describe the **user stories** for the project, which are short, simple descriptions of a feature told from the perspective of the end user. Each **user story** should include clear **acceptance criteria** and a **point estimate**. The **user stories** must align with the **use case diagram** and should be labeled as US#1, US#2, and so on. 


US1: As a user, I want to login, so that I can have everything I do be tracked via my account. 
Given that I have inputted my login info, when I press login, then I should be on the home page.

US2: As a user, I want to create events, so that other people can view them. 
Given I have filled out all required fields, when I click post, the event should be saved to a database. 

US3: As a user, I want to view all events on the calendar, so I can stay up-to date. 
Given that I have opened the view events page, I should see all events others have created, as well as my own.

US4: As a user, I want to RSVP to events, to let the owner know what to plan for. 
Given I have opened the RSVP page under an event, when I fill it out, that information should be saved to the post for the owner to see. 

US5: As an event owner, I want to edit my own events, so I may correct typos or show changes in plans. 
Given I have opened the editing page, when I fill out the form, the new information should be saved. 

US6: As a user who has RSVPd to an event, I want to suggest changes to the event. Given I open the editing page, when I fill out the form, my suggested changes should be saved for the owner to look at.

US7 (optional): As an event owner, I want to approve or deny suggestions so that the event is automatically updated. 
Given I have approved a change, when I click confirm, the event should be edited to match the change. 

US8: (Optional) As an event owner, I want to view all current RSVPs on my own
- Given I am the event owner, when I view my event, then I can see the current RSVP statuses.
- Given I am not the event owner, when I view the event, then I cannot see the current RSVP list.

US9: (optional) As An event owner, I want to view all past RSVP statuses in a separate menu than the current statuses.
- Given I am the event owner, when I view my event's RSVP history, then I can see the recorded RSVP status changes.
- Given an RSVP status changes, when I view the history, then I can distinguish the previous status from the new status.

# Product Backlog

The backlog should have all user stories, including the ones that are optional. Assign a user value to each story using the following scale:

3 = High value
2 = Medium value
1 = Low value

Describe dependencies between user stories using their IDs (for example, US3 depends on US1). Fill out the table below. 

| ID | Rank | User value | Story Points | Priority Score | Depends on | Type 
| --- | --- | --- | --- | --- | --- | --- |
| US1 | 1 | 3 | 5 | 1 | None | Required |
| US2 | 2 | 3 | 3 | 2 | US1 | Required |
| US3 | 3 | 3 | 3 | 3 | US2 | Required |
| US4 | 4 | 2 | 5 | 4 | US3 | Required |
| US5 | 5 | 2 | 2 | 5 | US2-3 | Required |
| US6 | 6 | 1 | 2 | 6 | US3-5 | Required |
| US7 | 7 | 1 | 5 | 7 | US6 | Optional |
| US8 | 8 | 1 | 3 | 8 | US4 | Optional |
| US9 | 9 | 1 | 2 | 9 | US4 | Optional |

# Sprint Planning 

Sprint 0 is reserved for project planning activities such as defining the product vision, creating user stories, estimating story points, prioritizing the backlog, creating UML diagrams, setting up the repository, and configuring the development environment. No implementation work should be scheduled during Sprint 0.

After the planning phase (Sprint 0), the project proceeds through 2-3 one-week sprints, with each sprint ending in a tagged release (v1, v2, etc.).

Before writing any code, split the backlog across 2-3 sprints and record it below. Follow these rules:

* Capacity: set your team's capacity in story points per sprint and justify it in one or two sentences (team size, hours available, course load). No sprint may exceed it.
* Dependencies: a story can be in the same sprint as a story it depends on only if the plan shows the dependency finishing first; otherwise it goes in a later sprint.
* Required first: all required stories must be planned for the sprints. Optional stories are planned only in space left over.
* Priority: within those limits, higher-ranked stories go earlier.
* Planned burndown: list the story points remaining at the start and after each planned sprint. "Points remaining after sprint" refers to the total number of story points still remaining in the backlog after all stories planned for that sprint have been completed.

```
Team capacity (story points per sprint): ~15

Justification (one or two sentences: team size, hours available, course load): 5 members, average of 3 points taken per member. Some can take more or less based on avalibility. 2 sprints, as no work is expected over the break.
```

| Sprint | User stories (in order) | Story points planned | Points remaining after sprint | Dependencies checked (Y/N) |
| --- | --- | --- | --- | --- |
| Sprint 1 | US1, 2, 3, 4 | 16 | 14 | Y |
| Sprint 2 | US 5, 6, 7, 8 , 9 | 14 | 0 | Y |
| **Total** | All | 30 | 0 | Y |

# Sequence Diagram

At least one implemented user story, unrelated to user registration or authentication, must be documented using a sequence diagram. A **sequence diagram** is a type of UML diagram that shows how objects interact in a particular scenario, emphasizing the order of messages exchanged between components over time. This helps visualize the flow of operations and the responsibilities of different parts of the system.
![US3](pics/sequence-US3.png)

# Model 

![Class Diagram](pics/class.png)


# Development Process

We tracked tasks on a [GitHub Project board](https://github.com/users/UnityeFUCD/projects/2) with To Do, In Progress, In Review and Done columns, one issue per user story. Scrum notes for each sprint (planning, daily scrums, review, retrospective and a board screenshot) are in `scrum/`. The final progress report is in [final_report.md](final_report.md).

| Sprint | Dates | Stories done | Points done | Release |
| --- | --- | --- | --- | --- |
| Sprint 1 | 11/16 - 11/22 | US1, US2, US3 | 11 | v1.0 |
| Sprint 2 | 11/30 - 12/06 | US4 to US9 | 19 | v2.0 |

![Burndown](pics/burndown.png)


# Testing

The project includes 11 automated tests covering US5 (editing events) and US6 (requesting event edits).

**White-box test: `test_edit_counts_rsvp_spots`**

This test checks the internal event capacity calculation and database state. It verifies that existing RSVPs are accounted for when editing an event's capacity and that capacity cannot be reduced below the number of existing RSVP spots.

**Black-box test: `test_guest_does_not_see_suggestions`**

This test verifies that a guest viewing an event's details can see the option to suggest a change but cannot see the event owner's pending suggestions. It checks the application's visible behavior without depending on its internal implementation.

**Test Results**

- Total tests: 11
- Passed: 11
- Failed: 0
- Overall code coverage: 69%
- Models: 100%
- Forms: 97%
- Routes: 54%

The HTML coverage report is generated using pytest-cov and is available in the `htmlcov/` directory.

# Deployment

The application runs with Docker Compose in two containers: the Flask app and a Postgres database.

From the project root, run:

```bash
docker compose up --build
```

Then open http://localhost:5000 in a browser. To stop it, run:

```bash
docker compose down
```
