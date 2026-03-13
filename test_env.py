import sys
print("Python is working")
try:
    import requests
    print("Requests imported")
    resp = requests.get("https://www.google.com", timeout=5)
    print(f"Network check: {resp.status_code}")
except Exception as e:
    print(f"Network check failed: {e}")
