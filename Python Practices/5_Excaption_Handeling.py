# For each one, call your repo_info inside a try. Build a list of result dicts:

# success: {"repo": "python/cpython", "status": "ok", "info": {...}}
# None came back: "status": "not_found"
# exception raised: "status": "error" plus "error": str(e)


import json  # noqa: I001
import requests


def repo_info(owner: str, repo: str):
    r = requests.get(f"https://api.github.com/repos/{owner}/{repo}", timeout=10)
    if r.status_code != 200:
        return None
    data = r.json()
    return {
        "name": data["name"],
        "stars": data["stargazers_count"],
        "language": data["language"],
    }


repos = [("python", "cpython"), ("fake", "nope"), ("pallets", "flask")]

results = []

for owner, repo in repos:
    try:
        info = repo_info(owner, repo)
    except requests.exceptions.RequestException as e:
        results.append(
            {"repo": f"{owner}/{repo}", "status": "error", "error": str(e)}
        )  # network excaption
        continue
    if info is None:
        results.append({"repo": f"{owner}/{repo}", "status": "not_found"})
    else:
        results.append({"repo": f"{owner}/{repo}", "status": "ok", "info": info})
with open("5_repo_results.json", "w") as f:
    json.dump(results, f, indent=2)
