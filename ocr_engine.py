import easyocr
import requests
import re
import os
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

# Initialize OCR reader
reader = easyocr.Reader(['en'])



load_dotenv()

ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

def extract_payment_info(image_url):

    try:
        # Download image using Twilio authentication
        response = requests.get(image_url, auth=(ACCOUNT_SID, AUTH_TOKEN))

        image = Image.open(BytesIO(response.content))

        # Run OCR
        results = reader.readtext(image)

        extracted_text = " ".join([text[1] for text in results])

        print("OCR Extracted Text:", extracted_text)

        # Detect amount near the word "Amount"
        amount_match = re.search(r'amount\s*[:₹]?\s*([\d,]+)', extracted_text.lower())

        if amount_match:
            amount = amount_match.group(1).replace(",", "")
            print("Detected Amount:", amount)
            return amount

        # fallback if "amount" keyword not detected
        numbers = re.findall(r'[\d,]{3,10}', extracted_text)

        for num in numbers:
            clean_num = num.replace(",", "")
            if 100 <= int(clean_num) <= 100000:
                print("Fallback Amount:", clean_num)
                return clean_num

        return None

    except Exception as e:
        print("OCR error:", e)
        return None