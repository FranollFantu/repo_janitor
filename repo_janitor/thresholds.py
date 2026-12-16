"""
How long PRs and branches can sit before they're flagged, with per-repo overrides.

    overdue_days:   a pending PR with no update for this many days gets the ⚠ badge
    abandoned_days: a branch with no commit for this many days is listed as dead

To give a repo its own numbers, add it to REPO_OVERRIDES with only the values that differ.
"""
import os

REPO_OVERRIDES = {
    "risk-and-noncompliance": {"overdue_days": 2},  # Gs&Cs
}


def defaults():
    """The values every repo uses unless overridden (OVERDUE_DAYS / ABANDONED_DAYS in .env change them)."""
    return {
        "overdue_days": int(os.getenv("OVERDUE_DAYS", 3)),
        "abandoned_days": int(os.getenv("ABANDONED_DAYS", 30)),
    }


def for_repo(repo):
    """
    Returns the thresholds for one repository.

    Parameters:
        repo (str): The repository name, as listed in ADO_REPOS.

    Returns:
        dict: {'overdue_days': int, 'abandoned_days': int} with the repo's overrides applied.
    """
    return {**defaults(), **REPO_OVERRIDES.get(repo, {})}
