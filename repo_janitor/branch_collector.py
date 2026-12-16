from datetime import datetime, timezone
from urllib.parse import quote
import requests

from repo_janitor import thresholds

API_VERSION = "7.1"

# Long-lived branches that are never reported as dead, no matter how old they are.
PROTECTED_BRANCHES = {"main", "master", "develop", "staging", "production"}
PROTECTED_PREFIXES = ("release/",)


def is_protected(name):
    """
    Checks whether a branch is a long-lived branch that should never be flagged as dead.

    Parameters:
        name (str): The branch name, without the refs/heads/ prefix.

    Returns:
        bool: True for main, master, develop, staging, production and release/* branches.
    """
    name = name.lower()
    return name in PROTECTED_BRANCHES or name.startswith(PROTECTED_PREFIXES)

def fetch_repo_items(org, project, repo, path, pat, params):
    """
    Fetches items from a repository path using the Azure DevOps API.

    Parameters:
        org (str): The Azure DevOps organization.
        project (str): The Azure DevOps project.
        repo (str): The repository name.
        path (str): The API path to fetch items from.
        pat (str): Personal Access Token for authentication.
        params (dict): Additional query parameters.

    Returns:
        list: A list of items from the repository.
    """
    url = f"https://dev.azure.com/{org}/{project}/_apis/git/repositories/{repo}/{path}"
    response = requests.get(url, auth=('', pat), params={"api-version": API_VERSION, **params}, timeout = 30)
    
    if response.status_code != 200:
        raise ValueError(f"Failed to fetch repo items: {response.status_code} - {response.text}")
    
    return response.json().get('value', [])

def get_branches(org, project, repo, pat):
    """
    Fetches the list of branches for a repository.

    Parameters:
        org (str): The Azure DevOps organization.
        project (str): The Azure DevOps project.
        repo (str): The repository name.
        pat (str): Personal Access Token for authentication.

    Returns:
        list: A list of branches in the repository.
    """
    return fetch_repo_items(org, project, repo, "stats/branches", pat, params={})

def dead_branches(branches, open_pr_names, email, org, project, repo, abandoned_days = 30):
    """
    Identifies dead branches in a repository.

    Parameters:
        branches (list): List of branches in the repository.
        open_pr_names (set): Set of branch names with open pull requests.
        email (str): Email of the branch owner.
        org (str): The Azure DevOps organization.
        project (str): The Azure DevOps project.
        repo (str): The repository name.
        abandoned_days (int): Number of days to consider a branch abandoned.

    Returns:
        list: A list of dead branches with their status and last commit days.
    """

    email = email.lower()
    now = datetime.now(timezone.utc)

    result = []

    for b in branches:
        name = b['name'].removeprefix("ref/heads/")
        author = b['commit']['author']

        if b.get('isBaseVersion') or is_protected(name) or author.get('email','').lower() != email:
            continue

        if name in open_pr_names:
            continue

        last_commit = datetime.strptime(author['date'][:19],"%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        days = (now - last_commit).days

        if days < abandoned_days:
            continue

        url = f"https://dev.azure.com/{org}/{project}/_git/{repo}?version=GB{quote(name, safe='')}"
        result.append({
            "name": name,
            "last_commit_days": days,
            "url": url
        })

    return sorted(result, key=lambda x: x['last_commit_days'], reverse=True)

def add_dead_branches(summary, branch_data, email, org, project, abandoned_days = None):
    """
    Adds dead branch information to the summary for each repository.
    Each repo uses its own abandoned_days from thresholds.py unless one is passed in.

    Parameters:
        summary (list): The summary of pull requests for the user.
        branch_data (dict): A dictionary containing branch information for each repository.
        email (str): Email of the branch owner.
        org (str): The Azure DevOps organization.
        project (str): The Azure DevOps project.
        abandoned_days (int, optional): Use this for every repo instead of the per-repo setting.

    Returns:
        list: The updated summary with dead branch information added.
    """
    for repo, (branches, open_pr_names) in branch_data.items():
        days = abandoned_days if abandoned_days is not None else thresholds.for_repo(repo)["abandoned_days"]
        dead = dead_branches(branches, open_pr_names, email, org, project, repo, days)
        if not dead:
            continue

        section = next((s for s in summary if s['repo'] == repo), None)
        if section is None:
            section = {
                'repo': repo,
                'waiting_on_review_required': [],
                'waiting_on_review_optional': [],
                'waiting_on_others': [],
                'reviewed_not_merged': [],
                'dead_branches': [],
            }
            summary.append(section)
        section['dead_branches'] = dead

    return summary