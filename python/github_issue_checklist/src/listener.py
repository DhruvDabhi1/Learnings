import os
from dotenv import load_dotenv
from github import Github, Auth

load_dotenv()

TOKEN = os.getenv("GITHUB_API_KEY")
REPO_NAME = "developer-party/expr-repo-dhruv"

# IMPORTANT: Paste your unique ngrok Forwarding URL here + '/github'
# Example: "https://ngrok-free.app"
PUBLIC_URL = "https://your-current-ngrok-url.ngrok-free.app/github"
g = Github(auth=Auth.Token(TOKEN))
repo = g.get_repo(REPO_NAME)

# 1. Remove any existing webhooks on this repo so you never get a 422 error
for existing_hook in repo.get_hooks():
    print(f"Removing old webhook: {existing_hook.config.get('url')}")
    existing_hook.delete()

# 2. Register the new webhook URL
repo.create_hook(
    name="web",
    config={
        "url": PUBLIC_URL,
        "content_type": "json"
    },
    events=["issues"],
    active=True
)

print(f"Success! Webhook registered to: {PUBLIC_URL}")
