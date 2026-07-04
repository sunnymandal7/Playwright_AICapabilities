import anthropic
import json
import os
from google import genai
from google.genai import errors


from Playwright_Project.Utils.config import ANTHROPIC_API_KEY, AI_PROVIDER, GOOGLE_API_KEY

# ----------------------------------------------------------------
# This is the file where healed locators get saved
# so next run Phase 1 can find them directly
# ----------------------------------------------------------------
HEALED_LOCATORS_FILE = "healed_locators.json"


def load_healed_locators():
    """
    Read the healed locators JSON file if it exists.
    Returns a dictionary of previously healed locators.
    """
    if os.path.exists(HEALED_LOCATORS_FILE):
        with open(HEALED_LOCATORS_FILE, "r") as f:
            return json.load(f)
    return {}


def save_healed_locator(element_name: str, locator: str):
    """
    Save a newly healed locator to the JSON file.
    element_name is a label you give it e.g. "username_field"
    locator is what Claude suggested e.g. "input[type='email']"
    """
    data = load_healed_locators()
    data[element_name] = locator

    with open(HEALED_LOCATORS_FILE, "w") as f:
        json.dump(data, f, indent=2)

    print(f"[AIHealer] Saved healed locator for '{element_name}' to {HEALED_LOCATORS_FILE}")

def get_ai_suggestion(prompt: str) -> str:

    if AI_PROVIDER == "gemini":
        client = genai.Client(api_key=GOOGLE_API_KEY)
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text.strip()
        except errors.APIError as e:
            if e.code == 429:
                print("[AIHealer] Rate limit hit — HTML too large or too many requests.")
            raise e

    elif AI_PROVIDER == "claude":
        import anthropic
        client   = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=200,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()

    else:
        raise ValueError(f"[AIHealer] Unknown AI_PROVIDER '{AI_PROVIDER}' in .env")


def ai_heal(page, element_name: str, failed_locators: list):
    """
    page           - the Playwright page object (so we can read the live HTML)
    element_name   - a label for this element e.g. "username_field"
    failed_locators - the list of locators that already failed

    Steps:
    1. Get the live page HTML
    2. Send it to Claude API with the failed locators
    3. Claude replies with a working locator
    4. We try it on the page
    5. If it works, save it and return the element
    """

    print(f"\n[AIHealer] DOm scan failed. Calling AI for help...")

    # ----------------------------------------------------------------
    # Step 1 — grab the live HTML of the current page
    # ----------------------------------------------------------------
    page_html = page.content()

    # trim it to avoid hitting token limits
    # we take first 8000 characters which covers most pages
    trimmed_html = page_html[:8000]

    # ----------------------------------------------------------------
    # Step 2 — build the prompt for Claude
    # ----------------------------------------------------------------
    prompt = f"""
You are a Playwright test automation expert.

I am trying to find an element called '{element_name}' on a web page.

These locators have already been tried and all failed:
{json.dumps(failed_locators, indent=2)}

Here is the current page HTML:
{trimmed_html}

Your job:
- Study the HTML carefully
- Find the element that best matches '{element_name}'
- Return ONE Playwright locator that will find it

Rules:
- Return ONLY the locator string, nothing else
- No explanation, no code block, no quotes around it
- Use CSS selectors where possible e.g. input[type='email']
- If CSS is not possible, use XPath e.g. //button[text()='Login']
- The locator must be specific enough to find exactly one element

Reply with just the locator. Example: input[placeholder='email@example.com']
"""

    # ----------------------------------------------------------------
    # Step 3 — call the Claude API
    # ----------------------------------------------------------------
    # client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    #
    # print(f"[AIHealer] Sending page HTML to Claude...")
    #
    # response = client.messages.create(
    #     model="claude-sonnet-4-6",
    #     max_tokens=200,
    #     messages=[{"role": "user", "content": prompt}]
    # )
    #
    #
    #
    # # extract the locator from Claude's reply
    # suggested_locator = response.content[0].text.strip()
    #
    # print(f"[AIHealer] Claude suggested: {suggested_locator}")
    print(f"[AIHealer] Sending page HTML to {AI_PROVIDER}...")
    suggested_locator = get_ai_suggestion(prompt)
    print(f"[AIHealer] {AI_PROVIDER} suggested: {suggested_locator}")
    # ----------------------------------------------------------------
    # Step 4 — try the suggested locator on the live page
    # ----------------------------------------------------------------
    try:
        element = page.locator(suggested_locator)
        element.wait_for(state="visible", timeout=5000)

        print(f"[AIHealer] Claude's locator works!")

        # ----------------------------------------------------------------
        # Step 5 — save it so next run doesn't need to heal again
        # ----------------------------------------------------------------
        save_healed_locator(element_name, suggested_locator)

        return element

    except Exception as e:
        raise Exception(
            f"[AIHealer] Claude suggested '{suggested_locator}' but it did not work on the page.\n"
            f"Error: {e}"
        )


def get_healed_locator(element_name: str):
    """
    Check if a healed locator already exists for this element.
    Returns the locator string if found, None if not.
    """
    data = load_healed_locators()
    healed = data.get(element_name)

    if healed:
        print(f"[AIHealer] Found saved healed locator for '{element_name}': {healed}")

    return healed