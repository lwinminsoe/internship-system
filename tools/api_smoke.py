"""Replay the Lab 06 Postman requests against a running server and print a transcript.

Usage (server running on 127.0.0.1:8000, database freshly seeded with seed_demo):
    venv\\Scripts\\python.exe tools\\api_smoke.py > api-transcript.md

Authenticates with HTTP Basic as mali_student using .local/demo-logins.json.
The password is never printed.
"""
import base64
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8000"
USER = "mali_student"
PASSWORD = json.loads((ROOT / ".local/demo-logins.json").read_text())[USER]
AUTH = "Basic " + base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()
PAYLOAD = {"company_name": "Siam Robotics", "position": "Backend intern",
           "start_date": "2027-01-10", "end_date": "2027-04-30"}
failures = []
sys.stdout.reconfigure(encoding="utf-8")


def call(title, method, path, body=None, expect=200, auth=True):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method)
    request.add_header("Accept", "application/json")
    if data:
        request.add_header("Content-Type", "application/json")
    if auth:
        request.add_header("Authorization", AUTH)
    try:
        with urllib.request.urlopen(request) as response:
            code, raw = response.status, response.read()
    except urllib.error.HTTPError as error:
        code, raw = error.code, error.read()
    text = json.dumps(json.loads(raw), indent=2) if raw else "(empty body)"
    ok = code == expect
    if not ok:
        failures.append(title)
    print(f"### {title}\n\n`{method} {path}` → **{code}** (expected {expect}) {'PASS' if ok else 'FAIL'}\n")
    if body is not None:
        print(f"Request body:\n```json\n{json.dumps(body, indent=2)}\n```\n")
    print(f"Response body:\n```json\n{text}\n```\n")
    return json.loads(raw) if raw else None


print("# Lab 06 live API transcript\n\nServer: Django runserver at http://127.0.0.1:8000, "
      f"authenticated with HTTP Basic as `{USER}`.\n\n## Part 5: CRUD (Postman activity)\n")
call("Unauthenticated GET is refused", "GET", "/api/v1/internships/", expect=403, auth=False)
call("GET list (empty database)", "GET", "/api/v1/internships/")
created = call("POST create", "POST", "/api/v1/internships/", PAYLOAD, expect=201)
item = f"/api/v1/internships/{created['id']}/"
call(f"GET item {created['id']}", "GET", item)
call(f"PUT item {created['id']}", "PUT", item,
     {**PAYLOAD, "company_name": "Chiang Mai Cloud", "position": "API intern"})
call(f"DELETE item {created['id']}", "DELETE", item, expect=204)
call(f"GET deleted item {created['id']}", "GET", item, expect=404)

subprocess.run([sys.executable, str(ROOT / "manage.py"), "seed_api_demo"], check=True, cwd=ROOT,
               stdout=subprocess.DEVNULL)
print("## Advanced Challenges\n\n`manage.py seed_api_demo` added four requests (PENDING, APPROVED, REJECTED, APPROVED).\n")
listing = call("Challenge A: nested student object", "GET", "/api/v1/internships/")
call("Challenge B: ?status=APPROVED", "GET", "/api/v1/internships/?status=APPROVED")
call("Challenge B: lower-case ?status=rejected", "GET", "/api/v1/internships/?status=rejected")
call("Challenge B: unknown status", "GET", "/api/v1/internships/?status=LOST", expect=400)
call("Challenge C: end_date before start_date", "POST", "/api/v1/internships/",
     {**PAYLOAD, "start_date": "2027-05-01", "end_date": "2027-04-30"}, expect=400)
call("Challenge C: start_date equal to end_date", "POST", "/api/v1/internships/",
     {**PAYLOAD, "start_date": "2027-04-30", "end_date": "2027-04-30"}, expect=400)
call("Challenge C: PATCH start_date past stored end_date", "PATCH", f"/api/v1/internships/{listing[-1]['id']}/",
     {"start_date": "2027-07-01"}, expect=400)

print(f"## Result\n\n{'All requests returned the expected status.' if not failures else 'FAILED: ' + ', '.join(failures)}")
sys.exit(1 if failures else 0)
