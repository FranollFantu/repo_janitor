import os
from dotenv import load_dotenv

load_dotenv()

from repo_janitor.pr_collector import get_active_prs

prs = get_active_prs(
    org=os.environ['ADO_ORG'],
    project=os.environ['ADO_PROJECT'],
    repo=os.environ['ADO_REPOS'].split(",")[0].strip(),
    pat=os.environ['ADO_PAT']
)

print(f"{len(prs)} active pull requests")

for pr in prs:  
    print(f"PR ID: {pr['pullRequestId']}, Title: {pr['title']}, Created By: {pr['createdBy']['displayName']}, Status: {pr['status']}")
    print(f"Opened On: {pr['creationDate']}")
    for r in pr.get("reviewers", []):
        print(f"    Reviewer: {r['displayName']}, Vote: {r['vote']}")
    print()
