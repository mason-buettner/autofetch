
import requests
import os

def get_latest_download_link():
    """
    Fetches the latest PyCharm Community Edition (PCC) release
    and returns the Linux download link.
    """
    url = "https://data.services.jetbrains.com/products/releases?code=PCC&latest=true&type=release"
    resp = requests.get(url)
    resp.raise_for_status()
    data = resp.json()

    releases = data.get("PCC", [])
    if not releases:
        raise RuntimeError("No releases found for PCC")

    latest = releases[0]
    downloads = latest.get("downloads", {})

    # linux downloads usually appear under "linux", some variance may occur if you need packages for a specific architecture or distro
    platform_keys = ["linux"]

    for key in platform_keys:
        if key in downloads and "link" in downloads[key]:
            return downloads[key]["link"]

    raise RuntimeError("No linux download link found")

owner = " " # Fill in your GitHub username or organization
repo = " " # Fill in your repository name
var_name = "VAR_URL_PYCHARM_LATEST_LINUX_LINK"
var_value = get_latest_download_link()

GITHUB_TOKEN = os.environ.get("VAR_TOKEN") # Make sure to set this environment variable with a token that has repo scope with the ability to write variables.
headers = {"Authorization": f"token {GITHUB_TOKEN}"}

def set_repository_variable(owner, repo, var_name, var_value):
    if not GITHUB_TOKEN:
        raise RuntimeError("Environment variable VAR_TOKEN is required to authenticate with GitHub API")

    base_url = f"https://api.github.com/repos/{owner}/{repo}/actions/variables"
    var_url = f"{base_url}/{var_name}"

    # First check whether the variable exists
    check_resp = requests.get(var_url, headers=headers)
    if check_resp.status_code == 200:
        # Variable exists -> update via PATCH
        payload = {"name": var_name, "value": var_value}
        response = requests.patch(var_url, headers=headers, json=payload)
        if response.status_code in (200, 204):
            print(f"Variable '{var_name}' updated successfully in repository '{owner}/{repo}'.")
        else:
            print(f"Failed to update variable: {response.status_code} - {response.text}")
    elif check_resp.status_code == 404:
        # Variable does not exist -> create it
        payload = {"name": var_name, "value": var_value}
        response = requests.post(base_url, headers=headers, json=payload)
        if response.status_code == 201:
            print(f"Variable '{var_name}' created successfully in repository '{owner}/{repo}'.")
        else:
            print(f"Failed to create variable: {response.status_code} - {response.text}")
    else:
        print(f"Failed to check variable existence: {check_resp.status_code} - {check_resp.text}")

if __name__ == "__main__":
    link = get_latest_download_link()
    set_repository_variable(owner, repo, var_name, link)
