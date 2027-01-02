import threading
import urllib.request
import urllib.error

URL = "http://127.0.0.1:5000/seats/2/book"
results = []

def book():
    request = urllib.request.Request(
        URL,
        data=b'{"name": "Test User"}',
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(request) as response:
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