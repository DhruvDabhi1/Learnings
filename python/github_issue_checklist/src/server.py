from flask import Flask, request

app = Flask(__name__)

@app.route("/github", methods=["POST"])
def receive_github_data():
    data = request.get_json(silent=True) or {}
    
    if data.get("action") == "closed":
        issue = data["issue"]
        print(f"Issue Closed! #{issue['number']} - {issue['title']}")
        
    return "OK"

app.run(port=5000)
