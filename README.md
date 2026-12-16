# team-a-b4b-hackathon

Team A Build for Builders Mini Hackathon

## Feature 1: Repo Janitor

Repo Janitor is a scheduled Python job. Every weekday morning it sends each developer who has something waiting on them a personal digest card as a Teams direct message. There's no new app and no dashboard. It runs entirely in Teams.

### Problem

Review requests get forgotten, PRs wait days for a first review, and old branches pile up. The information is already in the repo, but nobody goes looking for it.

### What the card shows

Each person gets their own card, showing only the sections that apply to them:

- **Waiting on your review:** open PRs where you're a requested reviewer. Overdue after 3+ days.
- **Your PRs waiting on others:** your PRs with no review after 3+ days
- **Your stale branches:** branches with no commits in 30+ days, labelled _safe to delete_, _has unmerged work_, or _abandoned_.

A team summary line (open PRs, overdue PRs, branches safe to delete) and link buttons close out the card. People with nothing pending don't get a message.

### How it works

A scheduler (weekdays at 8am, or a manual run) starts the job. The job reads the repo API, works out what is stale and who it's waiting on, builds one Adaptive Card per person, and sends each card to a Power Automate webhook. The flow then DMs the card to that person through the Workflows bot.

### Why DMs instead of a channel post

- A DM notifies the person directly, so no @mentions are needed.
- Each person sees only their own items, not the whole team's list.
- Nobody has to scroll a busy channel to find what applies to them.

## Feature 2: TBD
