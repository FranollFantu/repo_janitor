API_VERSION = "7.1"
import requests
import os

VOTE_LABELS = { # Mapping of vote values to their corresponding labels
    10: "approved",
    5: "approved with suggestions",
    0: "no vote",
    -5: "waiting for author",
    -10: "rejected"
}

def get_active_prs(org, project, repo, pat):
    """
    Fetches active pull requests for the specified repository using Azure DevOps API.

    Args:
        org (str): The Azure DevOps organization name.
        project (str): The Azure DevOps project name.
        repo (str): The repository name.
        pat (str): Personal Access Token for authentication.

    Returns:
        list: A list of active pull requests.
    """
    url =(f"https://dev.azure.com/{org}/{project}"
      f"/_apis/git/repositories/{repo}/pullrequests"
      )

    
    params = {
        "api-version": API_VERSION,
        "searchCriteria.status": "active",
        "$top": 100,
    }
    
    response = requests.get(url, auth = ("", pat), timeout=30, params=params)

    if response.status_code != 200 or "json" not in response.headers.get("Content-Type", ""):
        raise ValueError("Failed to fetch active pull requests or response is not JSON")

    prs = response.json().get("value", [])


    return prs

def pr_web_url(org, project, repo, pr_id):
    """
    Constructs the web URL for a specific pull request in Azure DevOps.

    Args:
        org (str): The Azure DevOps organization name.
        project (str): The Azure DevOps project name.
        repo (str): The repository name.
        pr_id (int): The pull request ID.

    Returns:
        str: The web URL for the pull request.
    """
    return f"https://dev.azure.com/{org}/{project}/_git/{repo}/pullrequest/{pr_id}"

def author_email(pr):
    """
    Retrieves the author's email for a given pull request.

    Args:
        pr (dict): The pull request object.

    Returns:
        str: The email of the pull request author.
    """
    return pr['createdBy'].get('uniqueName', '').lower()

def find_reviewer(pr, email):
    """
    Finds the reviewer object for the specified email in a pull request.

    Args:
        pr (dict): The pull request object.
        email (str): The email of the reviewer to find.

    Returns:
        dict or None: The reviewer object if found, otherwise None.
    """
    email = email.lower()
    for r in pr.get('reviewers', []):
        if r.get('uniqueName', '').lower() == email:
            return r
    return None

def _pending_reviewers(pr, is_required):
    """
    Retrieves pending reviewers with the specified requirement level.

    Args:
        pr (dict): The pull request object.
        is_required (bool): Whether the reviewers are required.

    Returns:
        list: Display names of matching reviewers who have not yet reviewed.
    """
    return [
        r['displayName']
        for r in pr.get('reviewers', [])
        if r.get('vote', 0) == 0 and not r.get('hasDeclined', False)
        and r.get('isRequired', False) == is_required
        and r.get('uniqueName', '').lower() != author_email(pr)
    ]

def pending_required_reviewers(pr):
    """Returns the display names of pending required reviewers."""
    return _pending_reviewers(pr, True)

def pending_optional_reviewers(pr):
    """Returns the display names of pending optional reviewers."""
    return _pending_reviewers(pr, False)

def get_last_updated(org, project, repo, pat, pr_id):
    """
    Retrieves the last updated date of a pull request from its iterations.

    Args:
        org (str): The Azure DevOps organization name.
        project (str): The Azure DevOps project name.
        repo (str): The repository name.
        pat (str): The personal access token for authentication.
        pr_id (int): The pull request ID.

    Returns:
        str or None: The last updated date of the pull request, or None if not available.
    """
    url = f"https://dev.azure.com/{org}/{project}/_apis/git/repositories/{repo}/pullRequests/{pr_id}/iterations"
    iterations = _get_json(url, pat, {}).get('value',[])
    if not iterations:
        return None
    latest = iterations[-1]
    return latest.get('lastUpdatedDate') or latest.get('creationDate')

def _waiting_on_review(prs, email, is_required):
    """
    Filters pull requests where the specified user has not yet reviewed
    at the specified requirement level.

    Args:
        prs (list): A list of pull requests.
        email (str): The email of the reviewer to check.
        is_required (bool): Whether the review request is required.

    Returns:
        list: A list of pull requests waiting on the specified reviewer's review.
    """
    email = email.lower()

    return [
        pr for pr in prs
        if not pr.get('isDraft')
        and any(
            r.get('uniqueName', '').lower() == email and r.get('vote', 0) == 0
            and r.get('isRequired', False) == is_required
            and not r.get('hasDeclined', False)
            for r in pr.get('reviewers', [])
        )
    ]

def waiting_on_required_review(prs, email):
    """Filters pull requests waiting on the user's required review."""
    return _waiting_on_review(prs, email, True)

def waiting_on_optional_review(prs, email):
    """Filters pull requests waiting on the user's optional review."""
    return _waiting_on_review(prs, email, False)

def waiting_on_others(prs,email):
    """
    Filters pull requests that the specified user opened and others haven't reviewed yet.

    Args:
        prs (list): A list of pull requests.
        email (str): The email of the author to check.

    Returns:
        list: A list of pull requests waiting on others' review.
    """

    email = email.lower()
    return [
        pr for pr in prs
        if not pr.get('isDraft')
        and author_email(pr) == email
        and (
            pending_required_reviewers(pr)
            or pending_optional_reviewers(pr)
        )
    ]

def reviewed_not_merged(prs, email):
    """
    Filters pull requests that the specified user has reviewed but are not yet merged.

    Args:
        prs (list): A list of pull requests.
        email (str): The email of the reviewer to check.

    Returns:
        list: A list of pull requests reviewed by the specified user but not merged.
    """

    email = email.lower()
    result = []

    for pr in prs:
        r = find_reviewer(pr, email)
        if not pr.get("isDraft") and not pr.get("isMerged") and r and r.get("vote",0) != 0:
            result.append(pr)

    return result

def build_summary(prs_by_repo, email, org, project):
    """
    Builds a summary of pull requests for the specified email, organized by repository.

    Args:
        prs_by_repo (dict): A dictionary mapping repository names to lists of pull requests.
        email (str): The email of the reviewer to check.
        org (str): The Azure DevOps organization name.
        project (str): The Azure DevOps project name.

    Returns:
        list: A list of summary sections for each repository.
    """
    summary = []
    for repo, prs in prs_by_repo.items():

        def item(pr):

            return{
                "id": pr['pullRequestId'],
                "title": pr['title'],
                "url": pr_web_url(org,project, repo, pr['pullRequestId']),
                "last_updated": (pr.get('lastUpdatedDate') or pr['creationDate'][:10])
            }

        section = {
            "repo": repo,
            "waiting_on_review_required":[ {
                **item(pr), 
                "author": author_email(pr)
                }
                for pr in waiting_on_required_review(prs, email)
            ],
            "waiting_on_review_optional":[ {
                **item(pr),
                "author": author_email(pr)
                }
                for pr in waiting_on_optional_review(prs, email)
            ],
            "waiting_on_others": [
                {**item(pr), 
                 "author": author_email(pr),
                 "waiting_on_required": pending_required_reviewers(pr),
                 "waiting_on_optional": pending_optional_reviewers(pr)}
                for pr in waiting_on_others(prs, email)
            ],
            "reviewed_not_merged": [{
                **item(pr),
                "author": author_email(pr),
                "your_vote": VOTE_LABELS.get(find_reviewer(pr, email).get("vote", 0), "No Vote")
            } for pr in reviewed_not_merged(prs, email)]
        }
        if (section['waiting_on_review_required'] or section['waiting_on_review_optional']
                or section['waiting_on_others'] or section['reviewed_not_merged']):
            summary.append(section)

    return summary