import requests

url = "http://127.0.0.1:8000"

# reset first
r = requests.post(f"{url}/reset")
print(r.json())

# step example
payload = {"action": {"repo_id": 1}}
r = requests.post(f"{url}/step", json=payload)
print(r.json())
