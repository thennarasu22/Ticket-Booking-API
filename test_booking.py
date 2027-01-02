import json
import threading
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:5000"
results = []

def post(path, body, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(
        BASE + path, data=json.dumps(body).encode(), headers=headers, method="POST"
    )
    return urllib.request.urlopen(request)

login = post("/login", {"username": "arasu", "password": "test1234"})
token = json.load(login)["token"]

def book():
    try:
        with post("/seats/2/book", {"name": "Test User"}, token) as response:
            results.append(response.status)
    except urllib.error.HTTPError as error:
        results.append(error.code)

threads = [threading.Thread(target=book) for _ in range(50)]

for t in threads:
    t.start()
for t in threads:
    t.join()

print("Booked:", results.count(200))
print("Rejected:", results.count(409))
print("Other errors:", len(results) - results.count(200) - results.count(409))