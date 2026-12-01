"""Fetches the owner's contribution calendar from GitHub (GraphQL) and writes source/data/contributions.json.
Runs inside the GitHub Action with GH_TOKEN set. Needs the `gh` CLI (present on GitHub's runners).
Private contributions are included only if the owner turned on "Private contributions" in the profile's contribution settings."""
import json, os, subprocess, sys

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "maherjrrrr")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions
weeks{contributionDays{date contributionLevel}}}}}}"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

res = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={LOGIN}"], capture_output=True, text=True)
if res.returncode != 0:
    sys.exit("GitHub query failed: " + res.stderr.strip()[:300])
cal = json.loads(res.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
weeks = [{"days": [{"date": d["date"], "level": LEVELS[d["contributionLevel"]]} for d in w["contributionDays"]]} for w in cal["weeks"]]
if not weeks or cal["totalContributions"] <= 0:
    sys.exit("Empty calendar: keeping the old board")
last = max(d["date"] for w in weeks for d in w["days"])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "contributions.json")
json.dump({"total": cal["totalContributions"], "updated": last, "weeks": weeks}, open(out, "w"))
print("calendar saved:", cal["totalContributions"], "contributions,", len(weeks), "weeks")
