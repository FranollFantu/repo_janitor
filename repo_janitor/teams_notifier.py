import base64
import os
import re
from datetime import date, datetime
from pathlib import Path

import requests

from repo_janitor import thresholds

CARD_TITLE = "CanAI Garage PR Reviews"

# Small (64px, ~1 KB) logo embedded in the card as a data URI, so it doesn't depend on any hosting.
# The full-size original is kept next to it in assets/.
_LOGO_PATH = Path(__file__).parent / "assets" / "ssc-logo-64.png"
LOGO_DATA_URI = (
    "data:image/png;base64," + base64.b64encode(_LOGO_PATH.read_bytes()).decode()
    if _LOGO_PATH.exists() else None
)
MAX_ITEMS = 5      # per section, then "+N more" (keeps the card well under Teams' 28 KB limit)
# How many days before a PR gets the ⚠ badge is set per repo in thresholds.py

SECTIONS = [
    # (summary key, heading)
    ("waiting_on_review_required", "Your review is required"),
    ("waiting_on_review_optional", "Optional reviews"),
    ("waiting_on_others", "Your PRs waiting on others"),
    ("reviewed_not_merged", "Reviewed by you, not merged"),
]

# The three stat tiles at the top. "To review" adds up required + optional reviews.
TILES = [
    (("waiting_on_review_required", "waiting_on_review_optional"), "To review"),
    (("waiting_on_others",), "Waiting on others"),
    (("reviewed_not_merged",), "Reviewed"),
]

BRANCH_SECTION = ("dead_branches", "Dead branches", "Dead branches")


def _count(summary, key):
    return sum(len(s.get(key, [])) for s in summary)


def _name_from_email(email):
    """alex.liang@company.com -> Alex Liang (good enough for a greeting or an author line)."""
    local = email.split("@")[0]
    return " ".join(part.capitalize() for part in re.split(r"[._-]+", local) if part) or email


def _days_since(last_updated):
    """Days since a 'YYYY-MM-DD...' date string (0 if it can't be parsed)."""
    try:
        return max((date.today() - date.fromisoformat(last_updated[:10])).days, 0)
    except (TypeError, ValueError):
        return 0


def _age(days):
    return "today" if days == 0 else f"{days}d"


def _row(title, meta, badge, warn, url, first):
    """
    One clickable list row: title and a subtle detail line on the left, a small age badge on the right.
    Rows after the first get a thin divider, which reads cleaner than boxes around every item.
    """
    return {
        "type": "ColumnSet",
        "spacing": "Small" if first else "Medium",
        "separator": not first,
        "selectAction": {"type": "Action.OpenUrl", "url": url},
        "columns": [
            {
                "type": "Column", "width": "stretch",
                "items": [
                    # Blue title signals the row is clickable
                    {"type": "TextBlock", "text": title, "wrap": True, "weight": "Bolder", "color": "Accent"},
                    {"type": "TextBlock", "text": meta, "wrap": True, "isSubtle": True, "size": "Small",
                     "spacing": "None"},
                ],
            },
            {
                "type": "Column", "width": "auto", "verticalContentAlignment": "Center",
                "items": [
                    {"type": "TextBlock", "text": ("⚠ " if warn else "") + badge, "size": "Small",
                     "weight": "Bolder" if warn else "Default", "color": "Warning" if warn else "Default",
                     "isSubtle": not warn},
                ],
            },
        ],
    }


def _pr_row(pr, detail, overdue_days, first=False):
    days = _days_since(pr["last_updated"])
    return _row(
        title=f"#{pr['id']} · {pr['title']}",
        meta=detail,
        badge=_age(days),
        warn=days >= overdue_days,
        url=pr["url"],
        first=first,
    )


def branch_row(branch, first=False):
    """
    Returns a row for a dead branch in the Teams card.

    Parameters:
        branch (dict): Branch info with 'name', 'last_commit_days' and 'url'.
        first (bool): True for the first row in its section (no divider above it).

    Returns:
        dict: The Adaptive Card element for the row.
    """
    return _row(
        title=branch["name"],
        meta="Unmerged work · no recent commits",
        badge=_age(branch["last_commit_days"]),
        warn=True,
        url=branch["url"],
        first=first,
    )


def _section(heading, rows, color=None):
    """
    A small heading with its count, up to MAX_ITEMS rows, then '+N more'.
    With a color (e.g. "Attention" red) the heading gets a colored dot and text;
    without one it uses the normal text color (white in dark mode, black in light mode).
    """
    if not rows:
        return []
    blocks = [{
        "type": "TextBlock",
        "text": f"{'● ' if color else ''}{heading}  ·  {len(rows)}",
        "weight": "Bolder", "size": "Small", "spacing": "Large",
        "color": color or "Default",
    }]
    blocks += rows[:MAX_ITEMS]
    if len(rows) > MAX_ITEMS:
        blocks.append({"type": "TextBlock", "text": f"+{len(rows) - MAX_ITEMS} more in Azure DevOps",
                       "isSubtle": True, "size": "Small", "spacing": "Small"})
    return blocks


def _rows(items, make_row):
    return [make_row(item, i == 0) for i, item in enumerate(items)]


def _waiting_on(pr):
    """'Waiting on Alex (required) · Sam (optional)' for one of your PRs."""
    parts = []
    if pr.get("waiting_on_required"):
        parts.append(f"{', '.join(pr['waiting_on_required'])} (required)")
    if pr.get("waiting_on_optional"):
        parts.append(f"{', '.join(pr['waiting_on_optional'])} (optional)")
    return "Waiting on " + " · ".join(parts) if parts else "Waiting on reviewers"


def _overdue_note(summary):
    """
    Footer explaining the ⚠ badge, e.g. '⚠ means no activity in 3+ days (2+ in risk-and-noncompliance).'
    Repos on the default threshold are covered by the main number; only the exceptions are listed.
    """
    default = thresholds.defaults()["overdue_days"]
    exceptions = []
    for section in summary:
        days = thresholds.for_repo(section["repo"])["overdue_days"]
        if days != default:
            exceptions.append(f"{days}+ in {section['repo']}")
    note = f"⚠ means no activity in {default}+ days"
    return note + (f" ({', '.join(exceptions)})." if exceptions else ".")


def _counts_row(summary):
    """
    Three stat tiles across the top: to review / waiting on others / reviewed.
    The "To review" number turns red when any of those reviews are required.
    """
    has_required = _count(summary, "waiting_on_review_required") > 0
    columns = []
    for keys, label in TILES:
        count = sum(_count(summary, key) for key in keys)
        color = "Attention" if has_required and "waiting_on_review_required" in keys else "Accent"
        columns.append({
            "type": "Column", "width": "stretch",
            "items": [{
                "type": "Container",
                "style": "emphasis",
                "items": [
                    {"type": "TextBlock", "text": str(count), "size": "ExtraLarge", "weight": "Bolder",
                     "horizontalAlignment": "Center", "color": color if count else "Default",
                     "isSubtle": not count},
                    {"type": "TextBlock", "text": label, "size": "Small", "isSubtle": True,
                     "horizontalAlignment": "Center", "spacing": "None", "wrap": True},
                ],
            }],
        })
    return {"type": "ColumnSet", "columns": columns, "spacing": "Medium"}


def build_card(email, summary, org, project, preview_note=""):
    """
    Builds an Adaptive Card (v1.2) with one person's PR reviews and dead branches.

    Args:
        email (str): The person the reminders are for.
        summary (list): Output of pr_collector.build_summary (plus dead_branches) for that person.
        org (str): The Azure DevOps organization name.
        project (str): The Azure DevOps project name.
        preview_note (str): Optional line shown at the top (used when sending a preview to someone else).

    Returns:
        dict: The Adaptive Card.
    """
    now = datetime.now()
    total = sum(_count(summary, key) for key, _ in SECTIONS)
    dead = _count(summary, BRANCH_SECTION[0])

    body = []
    if preview_note:
        body.append({"type": "TextBlock", "text": preview_note, "isSubtle": True, "size": "Small", "wrap": True})

    # Header: logo, title, and date on the right
    logo_column = [{
        "type": "Column", "width": "auto", "verticalContentAlignment": "Center",
        "items": [{"type": "Image", "url": LOGO_DATA_URI, "width": "36px", "altText": "SSC logo"}],
    }] if LOGO_DATA_URI else []
    body.append({
        "type": "ColumnSet",
        "columns": [
            *logo_column,
            {"type": "Column", "width": "stretch", "verticalContentAlignment": "Center", "items": [
                {"type": "TextBlock", "text": CARD_TITLE, "size": "Large", "weight": "Bolder", "wrap": True},
            ]},
            {"type": "Column", "width": "auto", "verticalContentAlignment": "Center", "items": [
                {"type": "TextBlock", "text": f"{now:%a, %b} {now.day}", "isSubtle": True, "size": "Small"},
            ]},
        ],
    })

    parts = []
    if total:
        parts.append(f"{total} PR{'s' if total != 1 else ''}")
    if dead:
        parts.append(f"{dead} dead branch{'es' if dead != 1 else ''}")
    body.append({
        "type": "TextBlock",
        "text": f"Good morning, {_name_from_email(email).split()[0]}. "
                + (f"{' and '.join(parts)} need{'s' if total + dead == 1 else ''} your attention."
                   if parts else "You're all caught up."),
        "wrap": True, "isSubtle": True, "spacing": "Small",
    })
    body.append(_counts_row(summary))

    # One block per repo
    actions = []
    for section in summary:
        repo = section["repo"]
        overdue = thresholds.for_repo(repo)["overdue_days"]
        body.append({
            "type": "TextBlock", "text": repo.upper(), "size": "Small", "weight": "Bolder", "color": "Accent",
            "separator": True, "spacing": "ExtraLarge",
        })
        body += _section(SECTIONS[0][1], _rows(
            section.get("waiting_on_review_required", []),
            lambda pr, first: _pr_row(pr, f"From {_name_from_email(pr['author'])} · required", overdue, first)),
            color="Attention")
        body += _section(SECTIONS[1][1], _rows(
            section.get("waiting_on_review_optional", []),
            lambda pr, first: _pr_row(pr, f"From {_name_from_email(pr['author'])} · optional", overdue, first)))
        body += _section(SECTIONS[2][1], _rows(
            section["waiting_on_others"],
            lambda pr, first: _pr_row(pr, _waiting_on(pr), overdue, first)))
        body += _section(SECTIONS[3][1], _rows(
            section["reviewed_not_merged"],
            lambda pr, first: _pr_row(
                pr, f"You voted {pr['your_vote']} · from {_name_from_email(pr['author'])}", overdue, first)))
        body += _section(BRANCH_SECTION[1], _rows(section.get(BRANCH_SECTION[0], []), branch_row))

        if len(actions) < 3:  # Teams shows a limited number of buttons
            actions.append({"type": "Action.OpenUrl", "title": f"View PRs · {repo}",
                            "url": f"https://dev.azure.com/{org}/{project}/_git/{repo}/pullrequests"})

    body.append({
        "type": "TextBlock",
        "text": f"Tap any item to open it. {_overdue_note(summary)}",
        "isSubtle": True, "size": "Small", "wrap": True, "spacing": "ExtraLarge",
    })

    return {
        "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
        "type": "AdaptiveCard",
        "version": "1.2",
        "msteams": {"width": "Full"},
        "body": body,
        "actions": actions,
    }


def send_dm(card, recipient):
    """
    Sends an Adaptive Card to a person's Teams DM through the Power Automate webhook in TEAMS_WEBHOOK_URL.

    The flow reads `recipient` and posts attachments[0].content as the Flow bot.

    Args:
        card (dict): The Adaptive Card to send.
        recipient (str): Work email of the person to DM.
    """
    payload = {
        "type": "message",
        "recipient": recipient,
        "attachments": [{"contentType": "application/vnd.microsoft.card.adaptive", "contentUrl": None, "content": card}],
    }
    response = requests.post(os.environ["TEAMS_WEBHOOK_URL"], json=payload, timeout=30)

    # Workflows webhooks answer 202 Accepted; the card shows up a few seconds later.
    if response.status_code not in (200, 202):
        raise ValueError(f"Teams webhook returned {response.status_code} for {recipient}: {response.text}")
