import os
import requests
from dotenv import load_dotenv
load_dotenv()

# Pollination API key and quota
POLLINATION_API_KEY = os.getenv("POLLINATION_API_KEY")
DAILY_LIMIT = 100  # Free-tier limit
used_today = 0     # Counter to track usage

def check_pollination_quota():
    """
    Check if the user still has free quota left for today.
    """
    global used_today
    if used_today < DAILY_LIMIT:
        return True
    else:
        print("Pollination free-tier limit reached for today!")
        return False

def generate_image(prompt: str) -> str:
    """
    Generate an image using Pollination API and return the direct image URL.
    """
    global used_today
    if not check_pollination_quota():
        return None

    # Generate the image URL
    pollination_url = f"https://image.pollinations.ai/prompt/{prompt.replace(' ', '%20')}"
    
    # Follow the redirect to get the final direct image URL
    try:
        response = requests.get(pollination_url, allow_redirects=True)
        if response.status_code == 200:
            final_url = response.url
            used_today += 1
            print(f"✅ Image generated: {final_url}")
            return final_url
        else:
            print(f"❌ Image generation failed. Status: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error generating image: {e}")
        return None

def generate_video(prompt: str) -> str:
    """
    Generate a video using Pollination API and return the media ID or URL.
    """
    global used_today
    if not check_pollination_quota():
        return None

    url = "https://api.pollination.com/v1/videos"
    headers = {"Authorization": f"Bearer {POLLINATION_API_KEY}"}
    data = {"prompt": prompt, "duration": 10}  # 10-second video example

    try:
        res = requests.post(url, json=data, headers=headers).json()
        if "url" in res:
            used_today += 1
            print(f"✅ Video generated: {res['url']}")
            return res["url"]
        else:
            print(f"❌ Error generating video: {res}")
            return None
    except Exception as e:
        print(f"❌ Error generating video: {e}")
        return None
