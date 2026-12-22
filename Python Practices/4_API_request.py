# Exercise: write a function repo_info(owner, repo) that calls https://api.github.com/repos/{owner}/{repo}
# returns a small dict with only name, stars (key stargazers_count) and language.
# If the status code isn't 200, return None. Test with ("python", "cpython") and with a repo that doesn't exist.

import requests


def repo_info(owner:str, repo:str):
    r = requests.get(f"https://api.github.com/repos/{owner}/{repo}", timeout=10)
    if r.status_code != 200:
        return None
    data = r.json()
    return {
        "name": data["name"],
        "stars": data["stargazers_count"],
        "language": data["language"]
    }

print(repo_info("python", "cpython"))
print(repo_info("python", "this-repo-does-not-exist"))   # None