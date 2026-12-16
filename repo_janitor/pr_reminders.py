"""
PR reminders: prints each person's pending PRs, or DMs them in Teams.

    python -m repo_janitor.pr_reminders                 # print only, nothing sent
    python -m repo_janitor.pr_reminders --send          # send every card to TEAMS_TEST_RECIPIENT (safe preview)
    python -m repo_janitor.pr_reminders --send --live   # DM each person in ADO_EMAILS
"""
import argparse
import os
from dotenv import load_dotenv

from repo_janitor.pr_collector import get_active_prs,build_summary
from repo_janitor.teams_notifier import build_card, send_dm
from repo_janitor.branch_collector import add_dead_branches, get_branches

# Stale thresholds (per repo) live in repo_janitor/thresholds.py
load_dotenv()

ORG = os.environ['ADO_ORG']
PROJECT = os.environ['ADO_PROJECT']
PAT = os.environ['ADO_PAT']

REPOS = [r.strip() for r in os.getenv('ADO_REPOS').split(',') if r.strip()]

EMAILS = [e.strip() for e in os.getenv('ADO_EMAILS').split(',') if e.strip()]



def print_summary(email, summary):
    "Prints a summary of pull requests for the specified email."

    print(f"Hi {email}, here are your PR reminders:")
    if not summary:
        print("Nothing pending.\n")
        return

    for section in summary:
        print(f"\nEpic: {section['repo']}")
        if section['waiting_on_review_required']:
            print("  Waiting on your review (Required):")
            for pr in section['waiting_on_review_required']:
                print(f"    - #{pr['id']} - {pr['title']} (Author: {pr['author']}) "
                      f" (Last updated: {pr['last_updated']})"
                      f"({pr['url']})")
        if section['waiting_on_review_optional']:
            print("  Waiting on your review (Optional):")
            for pr in section['waiting_on_review_optional']:
                print(f"    - #{pr['id']} - {pr['title']} (Author: {pr['author']}) "
                      f" (Last updated: {pr['last_updated']})"
                      f"({pr['url']})")
        if section['waiting_on_others']:
            print("  Waiting on others:")
            for pr in section['waiting_on_others']:
                waiting_on = []
                if pr['waiting_on_required']:
                    waiting_on.append(f"required: {', '.join(pr['waiting_on_required'])}")
                if pr['waiting_on_optional']:
                    waiting_on.append(f"optional: {', '.join(pr['waiting_on_optional'])}")
                print(f"    - #{pr['id']} - {pr['title']} (Waiting on {'; '.join(waiting_on)}) "
                      f" (Last updated: {pr['last_updated']})"
                      f"({pr['url']}) ")
        if section['reviewed_not_merged']:
            print("  Reviewed by you, not merged:")
            for pr in section['reviewed_not_merged']:
                print(f"    - #{pr['id']} - {pr['title']} (Your vote: {pr['your_vote']}) (Author: {pr['author']}) "
                      f" (Last updated: {pr['last_updated']})"
                      f"({pr['url']})")

        # Dead branches section
        if section.get('dead_branches'):
            print("Your dead branches:")
            for branch in section['dead_branches']:
                print(f"    {branch['name']} last commit {branch['last_commit_days']} days ago.")
        print()

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--send", action="store_true", help="send the reminders as Teams DMs (default: print only)")
    parser.add_argument("--live", action="store_true", help="with --send, DM each person instead of TEAMS_TEST_RECIPIENT")
    args = parser.parse_args()

    test_recipient = os.getenv("TEAMS_TEST_RECIPIENT", "").strip()
    if args.send and not args.live and not test_recipient:
        raise SystemExit("Set TEAMS_TEST_RECIPIENT in .env, or pass --live to DM the real people.")

    prs_by_repo = {repo: get_active_prs(ORG, PROJECT, repo, PAT) for repo in REPOS}

    branch_data = {
        repo: (
            get_branches(ORG, PROJECT, repo, PAT),
            {pr['sourceRefName'].removeprefix("ref/heads/") for pr in prs_by_repo[repo]}
        )
        for repo in REPOS
    }

    for email in EMAILS:
        summary = build_summary(prs_by_repo, email, ORG, PROJECT)
        summary = add_dead_branches(summary, branch_data, email, ORG, PROJECT)
        print_summary(email, summary)

        if not args.send:
            continue
        if not summary:
            print(f"  (no DM for {email}: nothing pending)\n")
            continue

        recipient = email if args.live else test_recipient
        note = "" if args.live else f"Preview of the reminders for {email}"
        send_dm(build_card(email, summary, ORG, PROJECT, preview_note=note), recipient)
        print(f"  Sent Teams DM to {recipient}\n")

if __name__ == "__main__":
    main()