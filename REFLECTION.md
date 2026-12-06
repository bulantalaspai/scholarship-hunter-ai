# Reflection

> **Template. Each team member writes their own section,** in their own words, and
> commits it from their own GitHub account. Delete the guiding questions and this
> note when you finish. The whole file should be 1–2 pages.

## Team reflection

*Write this together after the individual sections are done.*

- What did we set out to build in [PROPOSAL.md](PROPOSAL.md), and what did we
  actually deliver?
- Which proposal targets did we meet, which did we miss, and why? See
  [the evaluation report](evaluation/EVALUATION_REPORT.md).
- How did we divide the work, and how did that change from the plan?
- What would we do differently if we started again?

## Bulan Talaspay

### My part of the project
I was responsible for the AI agent, the backend and the scholarship collection and review flow. I planned the phases, wrote the prompts for the coding agents, tested the app by hand, reviewed the pull requests and made the main decisions.

### What I delegated to the agents
I gave almost all code writing to the agents. From 10 to 29 November I used Codex, and from 3 December I used Claude Code. The agents wrote the code, the tests and most of the documentation. I did not give them the decisions: what to build, what to keep, what to remove, and when the result was good enough. I checked their work by reading the reports, running the app and asking questions.

### Where the agents were wrong
- The shortlist ignored the country in the request, so SMACCs appeared for Germany and Japan requests. I found it by testing the app myself on 23 November.
- The agent designed a human review package with 568 tasks. It was too big for our team and time. This was also my mistake, because I accepted it without planning the time.
- The agent made a Precision@3 definition that gave too high scores. We saw it when the baseline got exactly 1.00.
- Once the agent's test command reported success, but in fact all 875 tests had errored because of a temp folder permission. The code was fine; the agent's command hid the real exit code.
- On 6 December (code freeze day) I asked the app "Is MEXT available for me?" and it showed a different programme (IMLEX). More than 800 tests and the benchmark did not catch this, because they only used "Assess …" phrasing. The agent found the cause and we fixed it with tests in PR #16.

The main lesson for me: tests and metrics are not enough. Manual testing with real user questions found problems that automatic checks missed.

### What I would do differently
- Test the app with real questions from the first week, not only at the end.
- Plan time for evaluation early and keep it small.
- Write PLAN.md, CLAUDE.md and the agent logs from the start, not at the end.
- Give my teammates clear tasks and make sure everyone commits from the first week.
- Make smaller pull requests.

### What I think about the tools
Codex was good for building features, but it often hit usage limits (13 and 24 November), and this broke long sessions. Claude Code was stronger for reviewing the whole project, finding bugs and explaining the causes. When I switched, Claude Code had no memory of the Codex work, so I had to start with a full project review. Good documentation in the repository made this possible.

Our product uses a small local model (Qwen, 4B). It is free and private, but it makes mistakes, so the rules engine, not the model, decides eligibility. I think this was the right choice.

Both tools were paid: ChatGPT Plus (the team paid together) and Claude Max (I paid).

## Sayat Nuradil

- What did you work on? Name specific features, files or pull requests.
- How did you use AI coding agents? Where did they speed you up, and where did
  they slow you down or get things wrong?
- Describe one technical decision you made or argued for, and whether it held up.
- What did you learn that you didn't know before the project?
- What would you improve with another week?

## Tursbekov Darkhan

- What did you work on? Name specific features, files or pull requests.
- How did you use AI coding agents? Where did they speed you up, and where did
  they slow you down or get things wrong?
- Describe one technical decision you made or argued for, and whether it held up.
- What did you learn that you didn't know before the project?
- What would you improve with another week?

## Working with AI agents

*Shared section. Each member can add one or two points.*

- What kinds of tasks were safe to hand to an agent, and which needed close
  supervision?
- How did we check the agent's work: tests, reviews, manual runs?
- What would you tell next year's students about working with coding agents?

### Codex compared with Claude Code

*We used Codex from 10 to 29 November and Claude Code from 3 December (see
DECISIONS.md, D7).*

- What made us switch, and was it the right call?
- Where did each tool do better or worse? Consider following instructions,
  asking before acting, honesty about results, test discipline, and code and
  writing quality.
- How did each handle long tasks, interruptions and losing context: usage
  limits, resumed threads, summaries?
- Did instructions work differently? Codex used a global instructions file plus
  long task prompts; Claude Code used a CLAUDE.md in the repository.

### Paid or free tools

- Which tools and plans were paid and which were free, and who paid?
- The app itself uses only free, local AI (Ollama and Qwen). How did that
  choice limit the product, given that a small model is weaker than a paid
  cloud model?
- Was paying for coding agents worth it for a course project? What would we
  choose with no budget?
