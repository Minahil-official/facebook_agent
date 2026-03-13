import requests
import os
from dotenv import load_dotenv

load_dotenv()

POLLINATION_API_KEY = os.getenv("POLLINATION_API_KEY")

def generate_text_from_context(context: str, is_caption: bool = True) -> str:
    """Generate a caption or text post using PollinationAI text endpoint"""
    url = "https://text.pollinations.ai/"
    headers = {
        "Authorization": f"Bearer {POLLINATION_API_KEY}",
        "Content-Type": "application/json"
    }
    
    if is_caption:
        prompt = f"Write a short, creative, and engaging Facebook caption for an image or video about: {context}. Include emojis."
    else:
        prompt = f"Write a creative and engaging Facebook text post about: {context}. Include emojis."

    print(f"Prompt sent to API: {prompt}")

    payload = {
        "model": "pollinationai/text-gen-1",
        "input": prompt
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Raw Result: {result}")
        return result.get("text", "Sharing something wonderful! 🌟")
    except Exception as e:
        print("Pollination text generation error:", e)
        return "Sharing something wonderful! 🌟"

if __name__ == "__main__":
    # Test with a product context
    context = "Professional product photography of a bottle of onion shampoo, elegant packaging, label says NM Shapoo"
    caption = generate_text_from_context(context, is_caption=True)
    print(f"\nGenerated Caption:\n{caption}")
