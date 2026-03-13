import requests
import os
from dotenv import load_dotenv
load_dotenv()

APP_ID = os.getenv("FACEBOOK_APP_ID")
APP_SECRET = os.getenv("FACEBOOK_APP_SECRET")
SHORT_LIVED_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")


def get_long_lived_token(short_token):
    url = (
        f"https://graph.facebook.com/v24.0/oauth/access_token?"
        f"grant_type=fb_exchange_token&"
        f"client_id={APP_ID}&"
        f"client_secret={APP_SECRET}&"
        f"fb_exchange_token={short_token}"
    )
    res = requests.get(url).json()
    if "access_token" in res:
        print("Long-lived token:", res["access_token"])
        return res["access_token"]
    else:
        raise Exception(f"Failed to get long-lived token: {res}")

get_long_lived_token(SHORT_LIVED_TOKEN)
