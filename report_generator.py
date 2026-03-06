from firebase_config import db
from datetime import datetime

def generate_report(room_id):

    rents = db.collection("rent_payments").where("room_id", "==", room_id).stream()
    maintenance = db.collection("maintenance_tickets").where("room_id", "==", room_id).stream()
    agreements = db.collection("agreements").where("room_id", "==", room_id).stream()

    room = db.collection("tenancy_rooms").document(room_id).get().to_dict()

    tenant_phone = room.get("tenant_phone", "Unknown")
    landlord_phone = room.get("landlord_phone", "Unknown")

    report = ""

    report += "TENANCY REPORT\n"
    report += "----------------------------------------\n\n"

    report += f"Room ID: {room_id}\n"
    report += f"Tenant Phone: {tenant_phone}\n"
    report += f"Landlord Phone: {landlord_phone}\n"
    report += f"Generated On: {datetime.now().strftime('%d %b %Y')}\n\n"

    report += "----------------------------------------\n\n"

    # RENT PAYMENTS
    report += "RENT PAYMENTS\n\n"

    count = 1
    rent_count = 0

    for r in rents:
        data = r.to_dict()

        report += f"{count}. Amount: ₹{data.get('amount')}\n"
        report += f"   Message: {data.get('message')}\n\n"

        count += 1
        rent_count += 1

    if rent_count == 0:
        report += "No rent payments recorded\n\n"

    report += "----------------------------------------\n\n"

    # MAINTENANCE
    report += "MAINTENANCE ISSUES\n\n"

    count = 1
    maint_count = 0

    for m in maintenance:
        data = m.to_dict()

        report += f"{count}. {data.get('issue')}\n"

        count += 1
        maint_count += 1

    if maint_count == 0:
        report += "No maintenance issues recorded\n"

    report += "\n----------------------------------------\n\n"

    # AGREEMENTS
    report += "AGREEMENTS\n\n"

    count = 1
    agr_count = 0

    for a in agreements:
        data = a.to_dict()

        report += f"{count}. {data.get('agreement_text')}\n"

        count += 1
        agr_count += 1

    if agr_count == 0:
        report += "No agreements recorded\n"

    report += "\n----------------------------------------\n\n"

    report += f"TOTAL PAYMENTS RECORDED: {rent_count}\n"
    report += f"MAINTENANCE REQUESTS: {maint_count}\n"
    report += f"AGREEMENTS: {agr_count}\n"

    return report