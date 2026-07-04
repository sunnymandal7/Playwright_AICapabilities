import os
from dotenv import load_dotenv

load_dotenv()

# read the key into a variable
AI_PROVIDER  = os.getenv("AI_PROVIDER", "gemini")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GOOGLE_API_KEY    = os.getenv("GOOGLE_API_KEY")

# safety check — if key is missing, tell the developer immediately
if AI_PROVIDER == "anthropic" and not ANTHROPIC_API_KEY:
    raise ValueError(
        "[Config] ANTHROPIC_API_KEY is missing.\n"
        "Please add it to your .env file:\n"
    )
elif AI_PROVIDER == "gemini" and not GOOGLE_API_KEY:
    raise ValueError(
        "[Config] GOOGLE_API_KEY is missing.\n"
        "Please add it to your .env file:\n"
    )