**Final Progress Report**

Team: Artemis Weber, Faye Gordon, Jess Casaus, Nikki Zhilin, Yasir Farah (scrum master)

Our project is an event planner made with Flask. Users can sign up, create events, RSVP, edit their own events and suggest changes to other people's events.

**Sprint 1 (11/16 - 11/22)**

We planned US1 to US4 (16 points) and finished US1 login (Faye), US2 create events and US3 view events (Jess), which is 11 points. We also set up the repo, the models, the UML and an issue for each story. Artemis started RSVP (US4) but it got finished in sprint 2. We released v1.0 on 11/22. We didn't work over Thanksgiving break (11/23 - 11/29).

**Sprint 2 (11/30 - 12/06)**

We planned US4 to US9 (19 points) and finished all of them: US4 RSVP (Artemis), US5 edit events and US6 suggest changes (Yasir), US7 approve or deny suggestions (Nikki), and US8 current RSVPs and US9 RSVP history (Faye). US7 to US9 were optional. We also added Docker with Postgres, tests and a coverage report, all the UML diagrams and the README, and released v2.0.

**Completed and Incomplete Stories**

All 9 stories are done, which is all 30 points, so nothing is incomplete.

**Burndown**

![Burndown](pics/burndown.png)

**Lessons Learned**

RSVP took longer than we planned and US5 to US9 needed it, so most of the work ended up in the last week. Next time we should do the stories other stories depend on first. We should also write the scrum notes and docs as we go instead of at the end. Reviewing PRs caught bugs before they got to main, so that was worth it. Our tests only cover US5 and US6, so we should write tests with each story. Getting Docker working early made it easy for everyone to run the app.
