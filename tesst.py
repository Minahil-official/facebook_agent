import requests

# Your long-lived user token
LONG_LIVED_USER_TOKEN = "EAAUlfx5L2sYBP9GFJGDomVTRr0ZAerJgFA2y8kwdfhiW4crUXAnyv40qlAuVWYabXonZC8eZARrtFJMbSTIEj2QVY9AvuqrNusxmZAcZCEvMvcG6PzMCvY3CwVa0M1r5In0ltJZBdWf226KZCK6ZAHmf3gBZCJHCjfXCrmldpjlivkJ7d2Fb3827DnWGkyf6exuZBB"

# Your user ID
USER_ID = "122175917552514749"

# Fetch pages you manage and their tokens
url = f"https://graph.facebook.com/v24.0/{USER_ID}/accounts?access_token={LONG_LIVED_USER_TOKEN}"
res = requests.get(url).json()

# Print the result
print(res)

# Extract the page token for your page
for page in res.get("data", []):
    print("Page Name:", page["name"])
    print("Page ID:", page["id"])
    print("Page Token:", page["access_token"])
