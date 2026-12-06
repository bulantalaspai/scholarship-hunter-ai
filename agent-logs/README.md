# Agent logs

Excerpts from key sessions with the coding agents that helped build Scholarship
Hunter AI. They show how we instructed the agents, what the agents did and where
they went wrong. Read them alongside [DECISIONS.md](../DECISIONS.md), whose
entries reference these logs. The instructions we gave the agents are summarized
in [CLAUDE.md](../CLAUDE.md).

| # | Session | Tool and model | Date | Related decisions |
| --- | --- | --- | --- | --- |
| 1 | [Phase 5: building the local Qwen agent](01-codex-phase5-local-ai-agent.md) | Codex, `gpt-6.1-sol` | 2026-11-12 | D1, D2, D3 |
| 2 | [Phases 6B–6C: evaluating the agent and fixing what failed](02-codex-phase6b-6c-evaluation-and-reliability.md) | Codex, `gpt-6.1-sol` | 2026-11-12 to 13 | D3, W-P1, W-P2, W-C3 |
| 3 | [Replacing human review with AI-judge evaluation, and the v1.0 audit](03-claude-code-ai-judge-evaluation-and-v1-audit.md) | Claude Code, Claude Opus 5.5 | 2026-12-03 | D6, D7, W-C6, W-C7 |
| 4 | *Reserved for Sayat Nuradil: one session from your own work* | | | |
| 5 | [Reviewing the evaluation and fixing the report](05-darkhan-evaluation-review.md) (Tursbekov Darkhan) | Claude Code, Claude Opus 5.5 | 2026-12-06 | D6 |

The folder holds at most five sessions.

## How these were exported

- **Source.**
  - Sessions 1 and 2 are parts of one long Codex conversation, which ran from 10
    to 29 November.
  - Session 3 is a Claude Code conversation, trimmed to the relevant exchanges.
    Notes in the file mark each cut.
- **Content.**
  - User and agent messages are verbatim. Long pasted task prompts are included
    because they are the instructions the agent followed.
  - Tool calls appear as one-line summaries in sessions 1 and 2, and as counts in
    session 3. Tool output is omitted.
  - The models' hidden reasoning is not part of the exports.
  - Codex sub-agent instructions are stored encrypted, so they appear as
    `<encrypted sub-agent message>`.
- **Redactions.** Email addresses, local file paths (`<repo>`, `<home>`,
  `<scratchpad>`), attachment paths and the GitHub username outside the
  repository URL are replaced with placeholders. Team members' names are kept.
  No keys or tokens appear in these sessions.
- **Times** are in UTC. Local time in Almaty is UTC+5.
- **Numbers** in session 3 come from the 2026-12-03 evaluation run. The current
  results are from the 2026-12-06 run, in
  [the evaluation report](../evaluation/EVALUATION_REPORT.md).

## Adding your session (Sayat, Darkhan)

1. Pick one session where you worked with an agent on your own part of the
   project.
2. Export it to Markdown with the same format: a header table, then messages.
3. Remove email addresses, local paths, usernames and anything personal.
   Check for keys and tokens.
4. Save it as `04-…md` or `05-…md`, fill in its row above, and commit it from
   your own GitHub account.
