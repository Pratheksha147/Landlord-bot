from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_pdf(report_text, room_id):

    filename = f"tenancy_report_{room_id}.pdf"

    c = canvas.Canvas(filename, pagesize=letter)

    width, height = letter

    y = height - 50

    for line in report_text.split("\n"):

        c.drawString(50, y, line)

        y -= 20

        if y < 50:
            c.showPage()
            y = height - 50

    c.save()

    return filename