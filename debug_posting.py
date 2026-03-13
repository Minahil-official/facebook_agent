import os
import requests
import json
from dotenv import load_dotenv

# Load env directly to be sure
load_dotenv()

PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")

def debug_post():
    print("--- Debugging Facebook Post ---")
    print(f"Page ID: {PAGE_ID}")
    print(f"Token (first 10 chars): {ACCESS_TOKEN[:10]}...")
    
    url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/feed"
    payload = {
        "message": "Debug test post - please ignore",
        "access_token": ACCESS_TOKEN
    }
    
    print(f"Sending request to: {url}")
    try:
        response = requests.post(url, data=payload)
        print(f"Status Code: {response.status_code}")
        print("Response Headers:")
        print(json.dumps(dict(response.headers), indent=2))
        print("Response Body:")
        try:
            print(json.dumps(response.json(), indent=2))
        except:
            print(response.text)
            
        if response.status_code != 200:
            print("❌ Posting Failed!")
        else:
            print("✅ Posting Success!")
            
    except Exception as e:
        print(f"❌ Exception: {e}")

if __name__ == "__main__":
    debug_post()
