from github import Github
import os
from dotenv import load_dotenv
import re
# Authentication is defined via github.Auth
from github import Auth

# Load variables from .env into the environment
load_dotenv()


api_key = os.getenv("GITHUB_API_KEY")
# using an access token
auth = Auth.Token(api_key)


def get_repo_issues(repo_name, g):
    repo = g.get_repo(repo_name)
    issues = repo.get_issues(state="closed")
    return issues

def check_issues_for_unchecked_checkboxes(issues):
    for issue in issues:
        # Update regex in a manner like there is a line participating should be before the checkbox.
        pattern = r"^\s*-\s*\[ \]\s*.*$"
        if re.search(pattern, issue.body):
            print(f"Issue #{issue.number} titled '{issue.title}' contains an unchecked checkbox.")
            # Reopen the issue and add a comment
            issue.edit(state="open")
            issue.create_comment("This issue is still pending. Please complete it before closing the issue.")
######################## we will do multithreading here to check for unassigned issues and unchecked checkboxes in parallel.
def check_issues_for_unassigned_issues(issue):
        if not issue.assignees:
            print(f"Issue #{issue.number} titled '{issue.title}' is unassigned.")
            # Reopen the issue and add a comment
            issue.edit(state="open")
            issue.create_comment("This issue is unassigned. Please assign it to someone before closing the issue.")

def main():
    # Public Web Github
    g = Github(auth=auth)
    issues = get_repo_issues("developer-party/expr-repo-dhruv", g)
    check_issues_for_unchecked_checkboxes(issues)
    check_issues_for_unassigned_issues(issues)
    g.close()

main()