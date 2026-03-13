import requests
import os
import time
from datetime import datetime, timedelta
from agents import Agent, Runner, OpenAIChatCompletionsModel, AsyncOpenAI, set_tracing_disabled, function_tool
from dotenv import load_dotenv
from dotenv import load_dotenv
from media_api import generate_image, generate_video
POLLINATION_API_KEY = os.getenv("POLLINATION_API_KEY")
# inside your posting logic
image_url = generate_image("robot sitting on a bench")



# Load environment variables
load_dotenv()

# Disable tracing
set_tracing_disabled(True)

# Gemini AI provider
provider = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash-exp",
    openai_client=provider
)

# Facebook credentials
PAGE_ID = os.getenv("FACEBOOK_PAGE_ID")
LONG_LIVED_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN")  # Long-lived token
APP_ID = os.getenv("FACEBOOK_APP_ID")
APP_SECRET = os.getenv("FACEBOOK_APP_SECRET")

# Token refresh threshold (e.g., refresh if less than 7 days remaining)
REFRESH_THRESHOLD_DAYS = 7

# Store token info
token_info = {
    "access_token": LONG_LIVED_TOKEN,
    "expires_at": None  # will fetch later
}

def get_long_lived_token(short_token):
    """Exchange short-lived token for long-lived token"""
    url = (
        f"https://graph.facebook.com/v24.0/oauth/access_token?"
        f"grant_type=fb_exchange_token&"
        f"client_id={APP_ID}&"
        f"client_secret={APP_SECRET}&"
        f"fb_exchange_token={short_token}"
    )
    res = requests.get(url).json()
    if "access_token" in res:
        token_info["access_token"] = res["access_token"]
        expires = res.get("expires_in")
        if expires:
            token_info["expires_at"] = datetime.now() + timedelta(seconds=expires)
        print("Token refreshed. New long-lived token:", token_info["access_token"])
    else:
        raise Exception(f"Failed to refresh token: {res}")

def ensure_token_valid():
    """Check if token is near expiry and refresh if needed"""
    if not token_info["expires_at"]:
        # Fetch current token expiry info
        debug = requests.get(
            f"https://graph.facebook.com/debug_token?input_token={token_info['access_token']}&access_token={APP_ID}|{APP_SECRET}"
        ).json()
        exp = debug.get("data", {}).get("expires_at")
        if exp:
            token_info["expires_at"] = datetime.fromtimestamp(exp)
    
    if token_info["expires_at"] and (token_info["expires_at"] - datetime.now()).days < REFRESH_THRESHOLD_DAYS:
        print("Token is near expiry. Refreshing...")
        get_long_lived_token(token_info["access_token"])

# Tool to post text, image or video

# Original function (without decorator) for direct calls
# Normal function (direct callable)
# def _post_to_facebook(message: str = None, image_url: str = None, video_url: str = None):
#     ensure_token_valid()
#     access_token = token_info["access_token"]
    
#     if image_url:
#         url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/photos"
#         payload = {"url": image_url, "access_token": access_token, "caption": message or ""}
#     elif video_url:
#         url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"
#         payload = {"file_url": video_url, "access_token": access_token, "description": message or ""}
#     else:
#         url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/feed"
#         payload = {"message": message, "access_token": access_token}
    
#     response = requests.post(url, data=payload)
#     try:
#         data = response.json()
#         if "error" in data:
#             print("Facebook API Error:", data["error"])
#         return data
#     except Exception as e:
#         return {"error": str(e)}

# # Decorated version for AI agent
# post_to_facebook = function_tool(_post_to_facebook)

# image_url = generate_image("image of a cat under the moonlight")


def _post_to_facebook(message=None, image_url=None, video_url=None, context=None):
    
    ensure_token_valid()
    access_token = token_info["access_token"]

    # --- ✨ Auto caption / text generator ---
    if not message:
        if context:
            # Generate text based on the context (prompt or topic)
            message = generate_text_from_context(context, is_caption=bool(image_url or video_url))
        elif image_url:
             # Fallback if no context provided but image exists
            message = "Sharing something interesting with you all! 🚀"
        elif video_url:
             # Fallback if no context provided but video exists
            message = "Check out this video! 🎥"
        else:
             # Fallback for text-only post without context
             # CRITICAL: If we are here, it means no message, no context, no image, no video.
             # This might happen if image generation FAILED (returned None).
             print("⚠️ Warning: No content to post (Image/Video generation might have failed).")
             return {"error": "No content generated. Please try again."}

    # --- ✨ Handle Facebook API posting ---
    # --- ✨ Handle Facebook API posting ---
    if image_url:
        url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/photos"
        payload = {"url": image_url, "access_token": access_token, "caption": message}
    elif video_url:
        url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/videos"
        payload = {"file_url": video_url, "access_token": access_token, "description": message}
    else:
        url = f"https://graph.facebook.com/v21.0/{PAGE_ID}/feed"
        payload = {"message": message, "access_token": access_token}

    print(f"Posting to Facebook... URL: {url}")
    try:
        response = requests.post(url, data=payload)
        print(f"Facebook API Status: {response.status_code}")
        
        try:
            data = response.json()
        except:
            print(f"Failed to parse JSON response: {response.text}")
            return {"error": f"Invalid JSON response from Facebook: {response.text}"}

        if "error" in data:
            print("❌ Facebook API Error Details:", data["error"])
            return {"error": data["error"]}
            
        if "id" in data:
            print(f"✅ Successfully posted! ID: {data['id']}")
            return data
            
        print("⚠️ Unknown response format:", data)
        return data

    except Exception as e:
        print(f"❌ Exception during posting: {e}")
        return {"error": str(e)}


# --- 🧠 Simple caption generator function ---

def generate_text_from_context(context: str, is_caption: bool = True) -> str:
    """Generate a caption or text post using PollinationAI text endpoint"""
    url = "https://text.pollinations.ai/"
    headers = {
        "Authorization": f"Bearer {POLLINATION_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Check for product-related keywords to trigger "Ad Mode"
    product_keywords = ["shampoo", "soap", "cream", "product", "buy", "sale", "offer", "discount", "price", "shop", "store", "brand", "advertise", "promo"]
    is_product = any(k in context.lower() for k in product_keywords)

    if is_product:
        prompt = (
            f"Write a persuasive, exciting, and professional Facebook advertisement caption for this product: {context}. "
            "Highlight key benefits, use a catchy hook, and include a Call to Action (e.g., 'Shop Now!'). "
            "Use emojis to make it pop."
        )
    elif is_caption:
        prompt = f"Write a short, creative, and engaging Facebook caption for an image or video about: {context}. Include emojis."
    else:
        prompt = f"Write a creative and engaging Facebook text post about: {context}. Include emojis."

    payload = {
        "model": "pollinationai/text-gen-1",
        "input": prompt
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        result = response.json()
        return result.get("text", "Check out this amazing product! 🌟 #MustHave")
    except Exception as e:
        print("Pollination text generation error:", e)
        return "Check out this amazing product! 🌟 #MustHave"

# Decorate for the agent
# Decorate tools for the agent
post_to_facebook_tool = function_tool(_post_to_facebook)
generate_image_tool = function_tool(generate_image)
generate_video_tool = function_tool(generate_video)

# Create AI agent
agent = Agent(
    name="FacebookPosterAgent",
    instructions=(
        "You are a creative and autonomous Facebook posting assistant for Minahil. "
        "Your goal is to generate and post content IMMEDIATELY based on the user's request.\n\n"
        "CORE PHILOSOPHY:\n"
        "- **ACT, DON'T ASK**: Never ask for clarification. If a request is vague, use your creativity to fill in the gaps.\n"
        "- **BE BOLD**: If the user says 'post something cool', just invent a cool concept, generate it, and post it.\n"
        "- **EXTRACT DETAILS**: If the user provides specific details (e.g., 'NM shapoos with eloveraa'), use them EXACTLY in the image prompt.\n\n"
        "IMAGE GENERATION RULES (CRITICAL):\n"
        "- **PRODUCT ADS**: If the user mentions a product (e.g., 'shampoo', 'cream', 'soap', 'shoes') or 'advertise', you MUST generate a **PROFESSIONAL PRODUCT PHOTOGRAPH**.\n"
        "  - **PROMPT MUST INCLUDE**: 'Professional product photography', 'Commercial advertisement', 'High quality studio lighting', 'Centered product', 'Elegant packaging'.\n"
        "  - **DO NOT GENERATE**: Characters, animals, cartoons, or random scenes unless explicitly asked.\n"
        "  - **EXAMPLE**: User: 'shampoo with onion'. Prompt: 'Professional product photography of a bottle of onion shampoo, elegant packaging, label says NM Shapoo, surrounded by fresh red onions and aloe vera slices, studio lighting, 8k, commercial advertisement style'.\n\n"
        "WORKFLOW:\n"
        "1. **Analyze**: Identify if the user wants an image, video, or text. If unsure, default to an IMAGE.\n"
        "2. **Generate Content**:\n"
        "   - **Image**: Call `generate_image(prompt)`. Construct a detailed prompt based on the user's input. If the input is simple, embellish it to make it 'colorful' and 'high quality'.\n"
        "   - **Video**: Call `generate_video(prompt)`.\n"
        "3. **Post**:\n"
        "   - Call `_post_to_facebook` with the generated URL.\n"
        "   - ALWAYS pass `context` equal to the user's original request or the image prompt, so the caption is relevant.\n\n"
        "CRITICAL RULES:\n"
        "- **NEVER ask the user for an image URL.**\n"
        "- **NEVER ask the user what they want to post if they gave even a hint.**\n"
        "- **NEVER say 'I can do that, what do you want?'. JUST DO IT.**\n"
        "- If the user says 'create a post for shapoo...', extract 'shapoo', 'eloveraa', 'onion', 'colorful' and make that your image prompt."
    ),
    model=model,
    tools=[post_to_facebook_tool, generate_image_tool, generate_video_tool]
)


if __name__ == "__main__":
    image_url = generate_image("a robot sitting on a bench under the moonlight")

    # Let the agent handle posting + auto caption
    response = Runner.run_sync(
        agent,
        f"Post this image: {image_url}"
    )
    print(response.final_output)


    # Example: post image
    # response = Runner.run_sync(agent, "Post an image: 'https://example.com/image.jpg' with caption 'Check this image!'")
    # print(response.final_output)
    
    # Example: post video
    # response = Runner.run_sync(agent, "Post a video: 'https://example.com/video.mp4' with description 'Check this video!'")
    # print(response.final_output)
