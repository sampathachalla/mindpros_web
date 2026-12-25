"""Builds the LCG05 P04-C02 product explanation and story proposal PDF."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

OUT = Path(__file__).with_name("LCG05_P04-C02_Product_Stories_v001.pdf")
INK = colors.HexColor("#14172B")
MUTED = colors.HexColor("#5A607A")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Title"], fontSize=20, leading=24, textColor=INK, alignment=TA_LEFT, spaceAfter=4)
SUB = ParagraphStyle("Sub", parent=ss["Normal"], fontSize=10, leading=14, textColor=MUTED, spaceAfter=10)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=15, leading=19, textColor=INK, spaceBefore=2, spaceAfter=2)
H3 = ParagraphStyle("H3", parent=ss["Heading3"], fontSize=11, leading=14, textColor=INK, spaceBefore=8, spaceAfter=3)
BODY = ParagraphStyle("Body", parent=ss["Normal"], fontSize=9.5, leading=13.5, textColor=INK, spaceAfter=5)
QUOTE = ParagraphStyle("Quote", parent=BODY, leftIndent=8, textColor=colors.HexColor("#2A2E48"))
CELL = ParagraphStyle("Cell", parent=BODY, fontSize=9, leading=12, spaceAfter=0)
CELLB = ParagraphStyle("CellB", parent=CELL, fontName="Helvetica-Bold")

PRODUCTS = [
    {
        "id": "AN01", "code": "OPS / 01", "name": "Partner Dashboard", "color": "#429BFF", "colorname": "Electric blue",
        "tagline": "Shared operations, visible",
        "summary": "A centralized workspace for service queues, schedules, workloads, and operational decisions across partner teams.",
        "detail": "Centralize partner-facing operational context, coordinate service queues and workloads, and make routine decisions easier to track.",
        "about": [
            "Partner Dashboard is a centralized platform designed to help organizations monitor operations, manage resources, and streamline internal workflows. It provides a unified interface for collecting and analyzing information that supports better operational decisions.",
            "The platform enables teams to track schedules, manage service queues, and coordinate tasks efficiently. By providing real-time visibility into activities and workloads, Partner Dashboard helps organizations optimize productivity and improve operational transparency.",
        ],
        "plain": "One screen where partner teams see every queue, schedule and workload, so work can be shared out evenly and decisions are easy to follow.",
        "method": "Balancing the workload",
        "beats": [
            ("0-2 s", "Four work stations (laptop, service-queue terminal, scheduling tablet, resource dock) each blink on their own. Task tokens pile up at one station while another sits idle."),
            ("2-4 s", "A central dashboard display wakes and draws a line to each station. A small load gauge appears on the dashboard for every station; one shows red."),
            ("4-6.5 s", "Task tokens travel from the overloaded station to the idle ones. The gauges level out."),
            ("6.5-8 s", "All four stations pulse in sync and a ring on the dashboard closes: operations are visible and balanced."),
        ],
        "shows": "Centralized view, service queues, workloads, coordination, real-time visibility.",
    },
    {
        "id": "AN02", "code": "FAC / 02", "name": "visitorPROS", "color": "#A879FF", "colorname": "Violet",
        "tagline": "A better arrival experience",
        "summary": "Visitor registration, secure check-in, host notifications, and facility oversight across desktop and mobile environments.",
        "detail": "Support guest registration, arrival workflows, host notification, and facility visibility, with the specific access model defined during discovery.",
        "about": [
            "VisitorPROS is a modern visitor management solution developed by MindPROS to streamline employee and guest check-in processes across organizations. Designed for both desktop and mobile environments, the system provides automated visitor registration, secure access control, and real-time notifications.",
            "The platform enhances the visitor experience while improving workplace security and operational efficiency. Employees receive instant alerts when visitors arrive, enabling faster response times and more organized front-desk management.",
        ],
        "plain": "A guest registers in advance, checks in securely on arrival, the host is told at once, and the front desk can see who is in the building.",
        "method": "One journey, with the camera following it",
        "beats": [
            ("0-2 s", "A phone receives an invitation pass with a QR-style pattern (registration)."),
            ("2-4 s", "The camera follows the pass to the entrance kiosk. The kiosk scans it, a confirmation ring appears and a badge prints (secure check-in)."),
            ("4-5.5 s", "The camera moves on to the access gate; its barrier lowers. At the same moment the host's desk phone rings (host notification)."),
            ("5.5-8 s", "The camera pulls back to a top-down floor plan of the building. A visitor dot moves to the meeting room while the other rooms show the building is overseen (facility oversight)."),
        ],
        "shows": "Registration, secure check-in, access control, host notification, facility oversight, desktop and mobile.",
    },
    {
        "id": "AN03", "code": "HLT / 03", "name": "eHealthPROS", "color": "#54E2B2", "colorname": "Mint",
        "tagline": "Healthcare workflows connected",
        "summary": "A foundation for patient information, clinical workflows, reporting, and secure access to operational data.",
        "detail": "Bring relevant patient and operational information into a defined workflow, with integration, privacy, and regulatory controls scoped to the environment.",
        "about": [
            "eHealthPROS is an advanced healthcare technology platform designed to support digital transformation within healthcare organizations. The system provides tools for managing patient records, streamlining clinical workflows, and improving the accessibility of medical data.",
            "With a focus on security, compliance, and usability, eHealthPROS helps healthcare providers improve patient care while maintaining strict regulatory standards. The platform integrates modern analytics and reporting capabilities to assist medical teams in making informed decisions.",
        ],
        "plain": "Patient information from different sources comes together in one protected record that the right clinicians can use in their workflow.",
        "method": "Many sources building one protected record",
        "beats": [
            ("0-3 s", "Four medical devices (lab analyser, imaging viewer, prescription terminal, wearable heart monitor) each produce one layer: a test-tube icon, a scan frame, a pill icon and a pulse line."),
            ("3-5 s", "The layers fly to the centre and stack into one patient record folder (integration)."),
            ("5-6.5 s", "A shield seals the record and a lock closes (privacy, security and compliance)."),
            ("6.5-8 s", "The record opens on the doctor's tablet and a care checklist ticks itself off in three steps (clinical workflow)."),
        ],
        "shows": "Patient records, integration, secure access, compliance, clinical workflow.",
    },
    {
        "id": "AN04", "code": "DAT / 04", "name": "eDataPROS", "color": "#FF914D", "colorname": "Orange",
        "tagline": "Operational data made useful",
        "summary": "Bring information from multiple systems into dashboards, reports, and decision-ready views.",
        "detail": "Connect appropriate data sources, define reliable metrics, and present information in reports and dashboards tailored to the users and decisions.",
        "about": [
            "eDataPROS is an enterprise data management and analytics platform designed to transform operational data into actionable insights. It allows organizations to collect, organize, and analyze large volumes of information across multiple systems.",
            "The platform delivers interactive dashboards, reporting tools, and data visualization capabilities that support better decision making. By enabling organizations to leverage data effectively, eDataPROS helps improve operational efficiency and strategic planning.",
        ],
        "plain": "Data from many systems is collected, put in order and analysed, so a dashboard shows the one insight that supports a decision.",
        "method": "Raw data transformed into an insight",
        "beats": [
            ("0-2 s", "Three systems (server, factory sensor, sales terminal) pour out a cloud of scattered particles of different shapes and colours: raw data (collect)."),
            ("2-4 s", "The particles sort themselves into neat columns by shape (organize)."),
            ("4-6 s", "Each column compresses into a solid bar, the bars line up into a chart and a trend line draws over them (analyze)."),
            ("6-8 s", "One point on the trend lights up and an arrow turns upward: the insight that leads to a decision."),
        ],
        "shows": "Multiple systems, collect, organize, analyze, dashboards, decision-ready views.",
    },
    {
        "id": "AN05", "code": "EDU / 05", "name": "eSchoolPROS", "color": "#FFD05B", "colorname": "Gold",
        "tagline": "One operating layer for education",
        "summary": "Support student information, academic processes, administrative workflows, and school communication.",
        "detail": "Connect student, academic, administrative, and communication workflows around the institution\u2019s priorities and existing systems.",
        "about": [
            "eSchoolPROS is a comprehensive digital platform developed to support modern educational institutions. It provides tools for managing student information, academic processes, administrative workflows, and communication between educators and students.",
            "The platform simplifies academic management while improving transparency and collaboration within educational environments. By integrating digital tools into everyday operations, eSchoolPROS helps institutions deliver more efficient and effective learning experiences.",
        ],
        "plain": "One platform carries a school through its day: attendance, coursework, progress reports and messages home.",
        "method": "A school day from morning to evening (a sun crosses the top and the light changes)",
        "beats": [
            ("0-2 s", "Morning, cool light: the students' tablets light up one by one to take attendance (student information)."),
            ("2-4 s", "Midday, bright light: a student's tablet sends an assignment to the teacher's tablet, which returns it with a tick (academic process)."),
            ("4-6 s", "Afternoon, warm light: the ticks gather into a progress report that fills like a bar (administrative workflow)."),
            ("6-8 s", "Evening, dusk light: the report travels to a phone at home, which lights up (school communication)."),
        ],
        "shows": "Student information, academic processes, administration, communication with families.",
    },
]


def beats_table(beats, accent):
    rows = [[Paragraph("Time", CELLB), Paragraph("What happens on screen", CELLB)]]
    rows += [[Paragraph(t, CELL), Paragraph(d, CELL)] for t, d in beats]
    t = Table(rows, colWidths=[22 * mm, 148 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(accent).clone(alpha=0.25)),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9CCDA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def colour_bar(hexcode):
    t = Table([[""]], colWidths=[170 * mm], rowHeights=[3])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(hexcode))]))
    return t


def build():
    doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm,
                            title="LCG05 P04-C02 Product explanations and stories", author="MindPROS")
    s = [
        Paragraph("LCG05 Products: product explanations and animation stories", H1),
        Paragraph("Component P04-C02 Five Product Showcase · story proposal v001 · 2026-12-23 · <b>for owner review, not approved</b>", SUB),
        Paragraph("Each page shows one product: first the product explanation, word for word from the owner-supplied copy in LCG05.md, then a plain-language summary and the proposed 8-second animation story.", BODY),
        Paragraph("<b>Rules for every story:</b> devices and objects only, no people; no text, numbers, logos or invented software screens (screens show only an icon or a glow); built in-house with SVG, GSAP and HyperFrames, without Nano Banana or Google Flow. Each story uses a different way of telling, so the five no longer repeat \"a dot travels from one device to another\".", BODY),
        Spacer(1, 6),
    ]
    summary = [[Paragraph("Product", CELLB), Paragraph("Tagline", CELLB), Paragraph("Story method", CELLB)]]
    summary += [[Paragraph(f"{p['id']} {p['name']}", CELL), Paragraph(p["tagline"], CELL), Paragraph(p["method"], CELL)] for p in PRODUCTS]
    t = Table(summary, colWidths=[42 * mm, 58 * mm, 70 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9CCDA")),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EAF2")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    s.append(t)
    for p in PRODUCTS:
        s.append(PageBreak())
        s += [colour_bar(p["color"]), Spacer(1, 6),
              Paragraph(f"{p['id']} · {p['code']} · {p['name']}", H2),
              Paragraph(f"Colour: {p['colorname']} {p['color']}", SUB),
              Paragraph("Product explanation (owner copy, word for word)", H3),
              Paragraph(f"<b>{p['tagline']}</b>", QUOTE),
              Paragraph(p["summary"], QUOTE),
              Paragraph(p["detail"], QUOTE),
              Paragraph("<i>About this accelerator</i>", QUOTE)]
        s += [Paragraph(a, QUOTE) for a in p["about"]]
        s += [Paragraph("In plain words", H3), Paragraph(p["plain"], BODY),
              KeepTogether([Paragraph(f"Proposed story · method: {p['method']}", H3), beats_table(p["beats"], p["color"])]),
              Spacer(1, 6),
              Paragraph(f"<b>What the story proves from the copy:</b> {p['shows']}", BODY)]
    s += [PageBreak(), Paragraph("Owner decisions needed", H2),
          Paragraph("1. Approve each story as written, or say what to change for that product.", BODY),
          Paragraph("2. After the stories are approved: a unique visual style for each product (proposed next).", BODY),
          Paragraph("3. Still open from LCG05.md: decision 3 (product copy approval before it appears to visitors) and decision 5 (walkthrough destination).", BODY)]
    doc.build(s)


if __name__ == "__main__":
    build()
    print(OUT)
