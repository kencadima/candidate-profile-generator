import os
import re
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import requests

load_dotenv()

app = Flask(__name__)

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
GITHUB_API = "https://api.github.com"
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28"
}


def extract_username(user_input: str) -> str | None:
    """Extract GitHub username from input (username or URL)."""
    user_input = user_input.strip().rstrip("/")

    # Handle full GitHub URLs
    patterns = [
        r"github\.com/([a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?)",
        r"^([a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?)$"
    ]

    for pattern in patterns:
        match = re.search(pattern, user_input)
        if match:
            return match.group(1)

    return None


def get_user_profile_email(username: str) -> str | None:
    """Fetch public email from user's GitHub profile."""
    response = requests.get(f"{GITHUB_API}/users/{username}", headers=HEADERS)

    if response.status_code == 404:
        return None

    response.raise_for_status()
    data = response.json()
    return data.get("email")


def get_emails_from_events(username: str) -> set[str]:
    """Extract emails from user's public commit events."""
    emails = set()

    response = requests.get(
        f"{GITHUB_API}/users/{username}/events/public",
        headers=HEADERS,
        params={"per_page": 100}
    )

    if response.status_code != 200:
        return emails

    events = response.json()

    for event in events:
        if event.get("type") != "PushEvent":
            continue

        commits = event.get("payload", {}).get("commits", [])
        for commit in commits:
            author = commit.get("author", {})
            email = author.get("email", "")

            # Filter out GitHub's noreply addresses and empty emails
            if email and "noreply" not in email.lower():
                emails.add(email)

    return emails


def get_emails_from_repos(username: str) -> set[str]:
    """Extract emails from commits in user's public repos."""
    emails = set()

    # Get user's repos
    response = requests.get(
        f"{GITHUB_API}/users/{username}/repos",
        headers=HEADERS,
        params={"per_page": 10, "sort": "updated"}
    )

    if response.status_code != 200:
        return emails

    repos = response.json()

    for repo in repos[:5]:  # Check first 5 repos
        repo_name = repo.get("full_name")

        # Get recent commits
        commits_response = requests.get(
            f"{GITHUB_API}/repos/{repo_name}/commits",
            headers=HEADERS,
            params={"author": username, "per_page": 10}
        )

        if commits_response.status_code != 200:
            continue

        commits = commits_response.json()

        for commit in commits:
            commit_data = commit.get("commit", {})
            author = commit_data.get("author", {})
            email = author.get("email", "")

            if email and "noreply" not in email.lower():
                emails.add(email)

    return emails


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/lookup", methods=["POST"])
def lookup():
    if not GITHUB_TOKEN:
        return jsonify({"error": "GitHub token not configured. Add GITHUB_TOKEN to .env file."}), 500

    data = request.get_json()
    user_input = data.get("input", "").strip()

    if not user_input:
        return jsonify({"error": "Please enter a GitHub username or URL."}), 400

    username = extract_username(user_input)
    if not username:
        return jsonify({"error": "Invalid GitHub username or URL format."}), 400

    try:
        # Collect emails from multiple sources
        emails = set()

        # Check profile email
        profile_email = get_user_profile_email(username)
        if profile_email:
            emails.add(profile_email)

        # Check public events for commit emails
        event_emails = get_emails_from_events(username)
        emails.update(event_emails)

        # If still no emails, check repo commits directly
        if not emails:
            repo_emails = get_emails_from_repos(username)
            emails.update(repo_emails)

        if not emails:
            return jsonify({
                "username": username,
                "emails": [],
                "message": "No public email found for this user."
            })

        return jsonify({
            "username": username,
            "emails": sorted(list(emails))
        })

    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            return jsonify({"error": f"GitHub user '{username}' not found."}), 404
        elif e.response.status_code == 403:
            return jsonify({"error": "GitHub API rate limit exceeded. Try again later."}), 429
        else:
            return jsonify({"error": "GitHub API error. Please try again."}), 500

    except requests.exceptions.RequestException:
        return jsonify({"error": "Could not connect to GitHub. Check your internet connection."}), 503


if __name__ == "__main__":
    app.run(debug=True, port=5000)
