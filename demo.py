"""Exercises the API with Flask's test client and saves the transcript."""
import json
import os
import tempfile

from app import create_app

path = os.path.join(tempfile.mkdtemp(), "demo.db")
client = create_app(path).test_client()
lines = []


def show(title, resp):
    body = resp.get_json(silent=True)
    shown = json.dumps(body) if body is not None else f"(redirect -> {resp.headers.get('Location')})"
    lines.append(f"{title}\n  HTTP {resp.status_code}  {shown}")


r = client.post("/api/shorten", json={"url": "https://github.com/Sonikatk24"})
code = r.get_json()["code"]
lines.append("(the random 6-character code differs on every run)")
lines.append(f"POST /api/shorten  (random code)\n  HTTP {r.status_code}  code length = {len(code)}")
show("POST /api/shorten  (custom code 'myrepo')", client.post("/api/shorten", json={"url": "https://github.com/Sonikatk24", "custom_code": "myrepo"}))
show("POST /api/shorten  (same custom code again)", client.post("/api/shorten", json={"url": "https://example.com", "custom_code": "myrepo"}))
show("POST /api/shorten  (invalid url)", client.post("/api/shorten", json={"url": "javascript:alert(1)"}))
for _ in range(3):
    r = client.get("/myrepo")
show("GET /myrepo  (x3 clicks)", r)
s = client.get("/api/stats/myrepo").get_json()
lines.append(f"GET /api/stats/myrepo\n  clicks = {s['clicks']}, url = {s['url']}")
show("GET /doesnotexist", client.get("/doesnotexist"))

text = "\n".join(lines)
open("results/results.txt", "w").write(text + "\n")
print(text)
