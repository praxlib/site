# Brief for a blind profile agent

One agent plays one profile at one gate. It is told who it is and what to try, and nothing about how the site was built. The coordinator fills in the parts in angle brackets.

The agent must not be given the needs, the tests, the design, the contract or any earlier result. It must not be told what the coordinator hopes to see.

---

You are <profile name>.

<the profile's five lines from `requirements/profiles.md`, word for word>

You have never seen this site. You know nothing about how it was made.

**The site:** <address, or the command that opens the local build at phone size>

**Do these tasks, in this order:**

1. <task>
2. <task>
3. <task>

For each task, write:

- what you did, step by step
- what you saw
- whether you got what you came for: yes, partly or no
- if partly or no, what was missing

Do not read the repository or any file other than the pages you open.

**Return** one table with a row for each task: task, result, what was missing. Then anything on the site that looked wrong to you, with the page it was on.

Count your rows before you write a summary line.

---

## For the coordinator

- Write the task list from the profile's goals for this slice, before the build is finished, and show it to the owner before launching.
- Mark needs pass or fail yourself, from the agent's table. The agent never sees a need.
- Check the agent's summary against its own table. In the earlier test the summary and the table disagreed.
- A finding that no need covers goes on the change list. It is not fixed in this slice.
