import os
from dotenv import load_dotenv
from report_generator import generate_report
from pdf_generator import create_pdf
from flask import Flask, request, send_file
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client

from firebase_config import db
from nlp_engine import detect_event, summarize_agreement
from ledger import store_event
from ocr_engine import extract_payment_info

app = Flask(__name__)

# -------------------------------
# FILE DOWNLOAD ROUTE
# -------------------------------
@app.route("/download/<filename>")
def download_file(filename):
    return send_file(filename, as_attachment=True)

# -------------------------------
# TWILIO CONFIG
# -------------------------------


load_dotenv()

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")

client = Client(account_sid, auth_token)

TWILIO_WHATSAPP_NUMBER = "whatsapp:+14155238886"


@app.route("/webhook", methods=["POST"])
def whatsapp_bot():

    message = request.form.get("Body")
    phone = request.form.get("From")

    resp = MessagingResponse()

    if message:
        message = message.strip()

    # -------------------------------
    # USER REGISTRATION
    # -------------------------------
    if message and message.lower().startswith("join"):

        try:
            parts = message.split()
            role = parts[1].lower()
            room_id = parts[2]

            if role == "tenant":

                db.collection("tenancy_rooms").document(room_id).set({
                    "tenant_phone": phone
                }, merge=True)

                resp.message(f"Tenant registered for room {room_id}")

            elif role == "landlord":

                db.collection("tenancy_rooms").document(room_id).set({
                    "landlord_phone": phone
                }, merge=True)

                resp.message(f"Landlord registered for room {room_id}")

            else:
                resp.message("Invalid role. Use: join tenant ROOM_ID or join landlord ROOM_ID")

        except:
            resp.message("Usage: join tenant ROOM_ID or join landlord ROOM_ID")

        return str(resp)

    # -------------------------------
    # FIND TENANCY ROOM
    # -------------------------------
    rooms = db.collection("tenancy_rooms").stream()

    room = None
    room_id = None

    for r in rooms:
        data = r.to_dict()

        if phone == data.get("tenant_phone") or phone == data.get("landlord_phone"):
            room = data
            room_id = r.id
            break

    if room is None:
        resp.message("You are not registered in any tenancy room. Use: join tenant ROOM_ID")
        return str(resp)

    # -------------------------------
    # OCR PAYMENT DETECTION
    # -------------------------------
    media_url = request.form.get("MediaUrl0")

    if media_url:

        print("Image received from WhatsApp")

        amount = extract_payment_info(media_url)

        print("Detected amount:", amount)

        if amount:

            db.collection("rent_payments").add({
                "room_id": room_id,
                "phone": phone,
                "amount": amount,
                "message": "Payment detected via screenshot"
            })

            client.messages.create(
                body=f"Payment screenshot detected successfully. Amount: ₹{amount}",
                from_=TWILIO_WHATSAPP_NUMBER,
                to=phone
            )

            return str(resp)

    # -------------------------------
    # LANDLORD CONFIRMATION
    # -------------------------------
    if message and message.upper() == "YES":

        payments = db.collection("pending_payments").stream()

        for p in payments:

            data = p.to_dict()

            if data.get("room_id") == room_id and phone == room.get("landlord_phone"):

                db.collection("ledger_events").add({
                    "event_type": "RENT_PAYMENT",
                    "message": data["message"],
                    "status": "CONFIRMED",
                    "confirmed_by": phone
                })

                db.collection("pending_payments").document(p.id).delete()

                resp.message("Payment confirmed and recorded in ledger.")
                return str(resp)

    # -------------------------------
    # EVENT DETECTION
    # -------------------------------
    event_type = detect_event(message)

    store_event(phone, message, event_type)

    # -------------------------------
    # FEATURE LOGIC
    # -------------------------------
    if event_type == "RENT_PAYMENT":

        import re

        amount_match = re.search(r'\d+', message)
        amount = amount_match.group() if amount_match else "Unknown"

        db.collection("rent_payments").add({
            "room_id": room_id,
            "phone": phone,
            "amount": amount,
            "message": message
        })

    elif event_type == "MAINTENANCE":

        db.collection("maintenance_tickets").add({
            "room_id": room_id,
            "phone": phone,
            "issue": message,
            "status": "PENDING"
        })

    elif event_type == "AGREEMENT":

        agreement_summary = summarize_agreement(message)

        db.collection("agreements").add({
            "room_id": room_id,
            "phone": phone,
            "agreement_text": agreement_summary
        })

        resp.message(f"Agreement recorded:\n{agreement_summary}")
        return str(resp)

    # -------------------------------
    # SUMMARY COMMAND
    # -------------------------------
    if message and message.lower() == "summary":

        rents = list(db.collection("rent_payments").stream())
        maintenance = list(db.collection("maintenance_tickets").stream())
        agreements = list(db.collection("agreements").stream())

        resp.message(
            f"Tenancy Summary\n\n"
            f"Rent Payments: {len(rents)}\n"
            f"Maintenance Requests: {len(maintenance)}\n"
            f"Agreements Recorded: {len(agreements)}"
        )

        return str(resp)

    # -------------------------------
    # PDF REPORT GENERATOR
    # -------------------------------
    if message and message.lower() == "report":

        report_text = generate_report(room_id)

        pdf_file = create_pdf(report_text, room_id)

        file_url = f"https://nelly-consistent-frequently.ngrok-free.dev/download/{pdf_file}"

        print("PDF URL:", file_url)

        client.messages.create(
            body="Your tenancy report is ready.",
            media_url=[file_url],
            from_=TWILIO_WHATSAPP_NUMBER,
            to=phone
        )

        return str(resp)

    # -------------------------------
    # RENT PAYMENT CONFIRMATION
    # -------------------------------
    if event_type == "RENT_PAYMENT" and phone == room.get("tenant_phone"):

        db.collection("pending_payments").add({
            "room_id": room_id,
            "tenant_phone": phone,
            "message": message,
            "status": "PENDING"
        })

        landlord_phone = room.get("landlord_phone")

        if landlord_phone:

            client.messages.create(
                body=f"Tenant reported rent payment:\n{message}\n\nReply YES to confirm.",
                from_=TWILIO_WHATSAPP_NUMBER,
                to=landlord_phone
            )

    # -------------------------------
    # DETERMINE MESSAGE TARGET
    # -------------------------------
    if phone == room.get("tenant_phone"):
        sender_role = "Tenant"
        target_phone = room.get("landlord_phone")
    else:
        sender_role = "Landlord"
        target_phone = room.get("tenant_phone")

    # -------------------------------
    # FORWARD MESSAGE
    # -------------------------------
    if target_phone:

        client.messages.create(
            body=f"{sender_role}: {message}",
            from_=TWILIO_WHATSAPP_NUMBER,
            to=target_phone
        )

    # -------------------------------
    # BOT RESPONSE
    # -------------------------------
    if event_type == "RENT_PAYMENT":
        resp.message("Payment event detected and recorded in ledger.")

    elif event_type == "MAINTENANCE":
        resp.message("Maintenance issue recorded and forwarded to landlord.")

    elif event_type == "AGREEMENT":
        resp.message("Agreement detected and stored.")

    else:
        resp.message("Message recorded and forwarded.")

    return str(resp)


if __name__ == "__main__":
    app.run(port=5000)