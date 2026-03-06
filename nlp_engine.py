from groq import Groq
import os
from dotenv import load_dotenv


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


# -------------------------------------------------
# AI EVENT DETECTION (English + Tanglish Support)
# -------------------------------------------------
def detect_event(message):

    prompt = f"""
You are an AI assistant for a rental tenancy management system.

The tenant may write messages in:

1. English
2. Tanglish (Tamil written using English letters)

Examples of Tanglish:
- "Rent anupiten"
- "Tap leak aguthu"
- "Na nalaiku rent anupuren"
- "Current illa"
- "Fan work aagala"

Your task is to classify tenant messages into ONE category.

CATEGORIES:

1. RENT_PAYMENT
Messages indicating the tenant has paid money.

Examples:
"I paid the rent"
"Sent the money"
"UPI payment done"
"Transferred 5000"
"Rent anupiten"
"Amount anupiten"
"5000 transfer panniten"

2. MAINTENANCE
Messages reporting repair problems.

Examples:
"Tap leaking"
"Bathroom water problem"
"Light not working"
"Tap leak aguthu"
"Fan work aagala"
"Switch damage aachu"

3. AGREEMENT
Messages where the tenant promises to pay later.

Examples:
"I will pay tomorrow"
"I promise to send the amount next week"
"I'll clear the rent by 10th"
"Na nalaiku rent anupuren"
"Evening send panren"
"10th ku amount kudukuren"

4. GENERAL
Any other message.

Now classify the following tenant message.

Message:
"{message}"

Return ONLY one word from:

RENT_PAYMENT
MAINTENANCE
AGREEMENT
GENERAL
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        result = response.choices[0].message.content.strip().upper()

        if "RENT_PAYMENT" in result:
            return "RENT_PAYMENT"

        if "MAINTENANCE" in result:
            return "MAINTENANCE"

        if "AGREEMENT" in result:
            return "AGREEMENT"

        return "GENERAL"

    except Exception as e:
        print("AI detection error:", e)
        return "GENERAL"


# -------------------------------------------------
# AI AGREEMENT SUMMARIZATION (English + Tanglish)
# -------------------------------------------------
def summarize_agreement(message):

    prompt = f"""
You are an AI assistant for a tenancy management system.

The tenant may write messages in English or Tanglish (Tamil written in English).

Your task is to extract the agreement clearly.

Message:
"{message}"

Return ONE clear English sentence describing the agreement.

Example:
Tenant will pay 3000 tomorrow and remaining next week.
"""

    try:

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        result = response.choices[0].message.content.strip()

        return result

    except Exception as e:
        print("Agreement summarization error:", e)
        return message