import requests

from repo_janitor.pr_collector import API_VERSION

def get_json(url, pat, params):
    """
    Fetch JSON data from the given URL using the provided personal access token (PAT) and query parameters.
    Raises a ValueError if the request fails or the response is not JSON.
    """
    response = requests.get(url, auth =("",pat), params = {"api-version": API_VERSION, **params},timeout =30)

    if response.status_code != 200 or "json" not in response.headers.get("Content-Type", ""):
        raise ValueError(f"Request failed with status code {response.status_code} or invalid content type")
    
    return response.json()

