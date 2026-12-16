# Repo Janitor

Repo Janitor collects Azure DevOps pull-request and branch activity, builds a
personal reminder for each configured developer, and can deliver those
reminders as Microsoft Teams Adaptive Cards through a Power Automate webhook.

## What it reports

For each configured repository and person, the summary includes:

- Active pull requests where the person is a required or optional reviewer and
  has not voted yet.
- The person's pull requests that are still waiting for reviewers.
- Pull requests the person reviewed that have not been merged.
- The person's branches with no commit activity for at least the configured
  abandonment period (30 days), excluding the repository's base branch, protected branches, and
  branches used by an active PR.

The Teams card links to the PRs and branches in Azure DevOps. PR activity at
least three days old is highlighted; each card shows up to five items per
section. A person with no matching items is printed as caught up and does not
receive a DM.

- Draft PRs are excluded from all the above conditions

## Files

- `pr_reminders.py` is the command-line entry point. It fetches data, creates
  summaries, prints them, and optionally sends cards.
- `pr_collector.py` retrieves active PRs and groups them by review status.
- `branch_collector.py` retrieves branch data and finds stale branches.
- `teams_notifier.py` builds Adaptive Cards and sends them to Teams via the
  configured webhook.
- `helper.py` contains an Azure DevOps JSON request helper.
- `assets/` contains the logo embedded in cards.
- `research/` contains an API exploration example; it is not part of the
  reminder command.

## Configuration

Install the package dependencies:

```powershell
python -m pip install -r repo_janitor/requirements.txt
```

The command loads a `.env` file from the current working directory. Configure:

| Variable | Required | Description |
| --- | --- | --- |
| `ADO_ORG` | Yes | Azure DevOps organization |
| `ADO_PROJECT` | Yes | Azure DevOps project |
| `ADO_PAT` | Yes | Azure DevOps personal access token |
| `ADO_REPOS` | Yes | Comma-separated repository names |
| `ADO_EMAILS` | Yes | Comma-separated developer email addresses |
| `TEAMS_WEBHOOK_URL` | When sending | Power Automate webhook that accepts the card payload |
| `TEAMS_TEST_RECIPIENT` | For preview sending | Email address that receives all preview cards |
| `ABANDONED_DAYS` | No | Branch inactivity threshold in days; defaults to `30`. Set it in the process environment to override the default. |

Keep tokens and webhook URLs in environment variables or an untracked `.env`
file; do not commit them.

## Run

Run commands from the repository root:

```powershell
# Print each person's reminder; does not send anything
python -m repo_janitor.pr_reminders

# Send preview cards to TEAMS_TEST_RECIPIENT
python -m repo_janitor.pr_reminders --send

# Send cards to the people listed in ADO_EMAILS
python -m repo_janitor.pr_reminders --send --live
```

Preview sending requires `TEAMS_TEST_RECIPIENT`. The command exits with an
error if it is missing, rather than sending to real recipients by default.
`--live` only has an effect with `--send`.

The GitHub Actions workflow at
[`../.github/workflows/pr-reminders.yml`](../.github/workflows/pr-reminders.yml)
runs on weekdays and can also be started manually. Its scheduled run sends
live reminders; a manual run defaults to preview mode.

## Next steps: transfer ownership before month-end

GitHub Actions runs the scheduled job using repository configuration and
secrets. The job posts to `TEAMS_WEBHOOK_URL`, and the Power Automate flow
behind that URL sends the Teams message. The webhook is currently tied to a student developer. The GitHub repository is also attached to
a departing student developer's account. Both need an ownership handoff to avoid
losing access or interrupting reminders.

Before the end of the month (Dec 2026):

- Transfer ownership of the flow and its Teams connection to an FTE using the
  organization's approved process.
- Transfer the GitHub repository to an organization-approved owner or location
  managed by an FTE, and confirm the FTE can administer the repository and
  GitHub Actions.
- Update the GitHub Actions webhook secret if the URL changes, and verify that
  the required secrets, Azure DevOps credentials, and scheduled workflow are
  available after the handoff.
- Test a manual preview with the FTE-managed flow, then confirm a scheduled run
  still delivers the cards.
