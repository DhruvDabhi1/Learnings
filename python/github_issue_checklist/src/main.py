from github import Github
import os
from dotenv import load_dotenv
import re

# Load variables from .env into the environment
load_dotenv()

# Authentication is defined via github.Auth
from github import Auth

api_key = os.getenv("GITHUB_API_KEY")
# using an access token
auth = Auth.Token(api_key)

# First create a Github instance:

# Public Web Github
g = Github(auth=auth)
repo = g.get_repo("developer-party/expr-repo-dhruv")
repo.create_hook("web", {"url": "https://example.com/webhook", "content_type": "json"}, events=["issues"], active=True)
for issue in g.get_repo("developer-party/expr-repo-dhruv").get_issues(state="closed"):
    print(f" - {issue.title}")
    # uncheck checkbox in issue body
    pattern = r"- \[ \]"
    if re.search(pattern, issue.body):
        print(" - This issue contains a unchecked checkbox.\n\n")
        # in that case we have to reopen the issue and add a good comment to it
        issue.edit(state="open")
        issue.create_comment("This issue has an unchecked checkbox and that is why it has been reopened. Please check the checkbox and close the issue again.")

# Then play with your Github objects:
# for repo in g.get_user().get_repos():
#     print(repo.name)
#     if repo.name == "games":
#         issues = repo.get_issues(state="open")
#         for issue in issues:
#             print(f" - {issue.title}")
# To close connections after use
g.close()