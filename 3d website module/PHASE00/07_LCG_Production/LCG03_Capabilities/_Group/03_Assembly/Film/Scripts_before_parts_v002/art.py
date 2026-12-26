"""Printed sheets and lit screens for the film (Pillow). python art.py  ->  ../Art/*.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "Art"
F = lambda s, b=False: ImageFont.truetype(rf"C:\Windows\Fonts\{'seguisb' if b else 'segoeui'}.ttf", s)
INK, GREY, LINE = (28, 32, 40), (110, 116, 126), (196, 200, 206)


def new(w, h, bg):
    im = Image.new("RGB", (w, h), bg)
    return im, ImageDraw.Draw(im)


def save(im, n):
    im.save(OUT / f"{n}.png")


def lines(d, x, y, w, n, step=30, c=LINE, t=7):
    for i in range(n):
        d.rounded_rectangle((x, y + i * step, x + w * (1 if i % 3 != 2 else .62), y + i * step + t), 3, fill=c)


def blueprint():
    im, d = new(1600, 1100, (14, 52, 110))
    for i in range(0, 1600, 40):
        d.line((i, 0, i, 1100), fill=(24, 66, 128), width=1)
        d.line((0, i, 1600, i), fill=(24, 66, 128), width=1)
    c = (205, 226, 250)
    d.rectangle((30, 30, 1570, 1070), outline=c, width=4)
    d.text((70, 60), "PRODUCT WIREFRAME", font=F(44, 1), fill=c)
    d.text((70, 118), "Field service app  /  dashboard  /  revision 3", font=F(28), fill=c)
    d.rounded_rectangle((180, 210, 1130, 830), 16, outline=c, width=5)
    d.line((180, 280, 1130, 280), fill=c, width=3)
    d.rectangle((210, 310, 380, 800), outline=c, width=3)
    for i in range(3):
        d.rectangle((410 + i * 235, 310, 625 + i * 235, 440), outline=c, width=3)
        d.line((410 + i * 235, 310, 625 + i * 235, 440), fill=c, width=1)
    d.rectangle((410, 470, 1095, 800), outline=c, width=3)
    d.line([(430, 760), (540, 690), (650, 710), (780, 600), (900, 620), (1075, 510)], fill=c, width=5)
    d.line((180, 880, 1130, 880), fill=c, width=2)
    d.text((590, 892), "1440 px", font=F(28), fill=c)
    for i, t in enumerate(("1  Discovery", "2  UX and architecture", "3  Development", "4  Testing", "5  Launch")):
        d.ellipse((1200, 236 + i * 110, 1222, 258 + i * 110), outline=c, width=4)
        d.text((1240, 225 + i * 110), t, font=F(32, 1), fill=c)
    save(im, "blueprint")


def ui(d, w, title, bar=(17, 24, 36)):
    d.rectangle((0, 0, w, 84), fill=bar)
    d.ellipse((30, 26, 62, 58), fill=(70, 160, 255))
    d.text((82, 18), title, font=F(36, 1), fill=(235, 242, 250))


def tile(d, x, y, w, h, t, v, c=(70, 160, 255)):
    d.rounded_rectangle((x, y, x + w, y + h), 14, fill=(21, 29, 43))
    d.text((x + 22, y + 14), t, font=F(27), fill=(150, 166, 186))
    d.text((x + 22, y + 48), v, font=F(54, 1), fill=c)


def app():
    im, d = new(1600, 1000, (11, 16, 25))
    ui(d, 1600, "Field Service")
    for i, t in enumerate(("Dashboard", "Work orders", "Schedule", "Teams", "Reports")):
        if not i:
            d.rounded_rectangle((20, 112, 270, 170), 10, fill=(26, 60, 110))
        d.text((44, 118 + i * 74), t, font=F(32, not i), fill=(225, 234, 246))
    for i, (t, v, c) in enumerate((("Open orders", "24", (70, 160, 255)), ("On time", "96%", (70, 220, 150)), ("Due today", "7", (255, 180, 70)))):
        tile(d, 310 + i * 424, 116, 400, 130, t, v, c)
    d.rounded_rectangle((310, 270, 1558, 640), 14, fill=(21, 29, 43))
    d.text((336, 284), "Completed this month", font=F(30, 1), fill=(225, 234, 246))
    p = [(350 + i * 98, 600 - v) for i, v in enumerate((40, 70, 62, 110, 128, 120, 165, 180, 172, 215, 232, 262))]
    d.polygon(p + [(p[-1][0], 612), (p[0][0], 612)], fill=(24, 54, 96))
    d.line(p, fill=(90, 175, 255), width=8, joint="curve")
    for i, (a, b, s, c) in enumerate((("Replace pump, Building 4", "R. Ortiz", "Done", (70, 220, 150)), ("Network cabinet check", "M. Chen", "On site", (90, 175, 255)), ("Badge reader repair", "A. Khan", "Next", (255, 180, 70)))):
        y = 664 + i * 106
        d.rounded_rectangle((310, y, 1558, y + 92), 12, fill=(21, 29, 43))
        d.text((340, y + 24), a, font=F(32, 1), fill=(225, 234, 246))
        d.text((950, y + 24), b, font=F(32), fill=(150, 166, 186))
        d.text((1350, y + 24), s, font=F(32, 1), fill=c)
    save(im, "app")


def card(n, top, title, sub, c, dark=False):
    im, d = new(1000, 620, (238, 238, 234) if not dark else (20, 26, 36))
    d.rectangle((0, 0, 1000, 118), fill=c)
    d.text((52, 24), top, font=F(56, 1), fill=(255, 255, 255))
    y = 172
    for l in title.split("|"):
        d.text((52, y), l, font=F(78, 1), fill=INK if not dark else (235, 240, 248))
        y += 96
    d.text((52, 520), sub, font=F(44), fill=GREY if not dark else (150, 166, 186))
    save(im, n)


def contract():
    im, d = new(1240, 1600, (240, 239, 234))
    d.text((90, 90), "SERVICES CONTRACT", font=F(78, 1), fill=INK)
    d.text((90, 190), "State agency  /  Technology services", font=F(40), fill=GREY)
    d.line((90, 262, 1150, 262), fill=INK, width=5)
    for i, t in enumerate(("Solicitation", "Qualifications", "Compliance", "Delivery")):
        y = 310 + i * 235
        d.text((90, y), f"{i + 1}  {t}", font=F(58, 1), fill=INK)
        lines(d, 150, y + 88, 660, 3, 34)
        d.rounded_rectangle((980, y + 14, 1110, y + 144), 14, outline=INK, width=7)
    d.line((90, 1470, 560, 1470), fill=INK, width=4)
    d.text((90, 1484), "Contracting officer", font=F(34), fill=GREY)
    d.line([(110, 1450), (170, 1380), (190, 1450), (250, 1400), (290, 1446), (360, 1396), (420, 1450), (500, 1410)], fill=(30, 60, 140), width=7, joint="curve")
    save(im, "contract")


OUT.mkdir(exist_ok=True)
blueprint(), app(), contract()
card("req1", "REQUEST", "I can't connect|to the VPN", "Employee, 09:14", (52, 74, 104))
card("ans1", "ANSWERED", "Steps sent.|Access restored.", "Source: IT guide 4.2", (24, 140, 92))
card("req2", "REQUEST", "Where is|order 4471?", "Customer, 09:15", (52, 74, 104))
card("ans2", "ANSWERED", "Arrives Tuesday,|10:00 to 12:00", "Source: order system", (24, 140, 92))
card("req3", "REQUEST", "Refund above|the policy limit", "Customer, 09:16", (52, 74, 104))
card("ans3", "HUMAN REVIEW", "Needs a person|to decide", "Sent to: service manager", (206, 116, 16))


# ------------------------------------------------------------------ staffing, insights and AI services
B, G, A_, W2, T2 = (90, 175, 255), (70, 220, 150), (255, 180, 70), (235, 242, 250), (150, 166, 186)


def screen(n, title, rows, w=1200, h=800, note=None, size=42):
    """Dark panel: rows of (text, value, colour)."""
    im, d = new(w, h, (11, 16, 25))
    ui(d, w, title)
    y, step = 112, (h - 112 - (70 if note else 20)) // len(rows)
    for a, b, c in rows:
        d.rounded_rectangle((28, y, w - 28, y + step - 16), 14, fill=(21, 29, 43))
        d.text((58, y + (step - 16) / 2), a, font=F(size, 1), fill=W2, anchor="lm")
        d.text((w - 58, y + (step - 16) / 2), b, font=F(size - 4), fill=c, anchor="rm")
        y += step
    if note:
        d.text((40, h - 58), note, font=F(32), fill=T2)
    save(im, n)


def sheet(n, title, sub, rows=4, c=(52, 74, 104)):
    im, d = new(850, 1100, (240, 239, 234))
    d.rectangle((0, 0, 850, 150), fill=c)
    d.text((56, 34), title, font=F(74, 1), fill=(255, 255, 255))
    d.text((56, 190), sub, font=F(46, 1), fill=INK)
    for i in range(rows):
        lines(d, 56, 290 + i * 190, 730, 4, 36)
    save(im, n)


ROLE = ("Mission", "Environment", "Responsibilities", "Location", "Timing", "Success measures")
screen("role", "ROLE: CLOUD ENGINEER", [(a, b, B) for a, b in zip(ROLE, ("Move 3 systems", "Hybrid cloud", "Build and run", "Hybrid", "Start in May", "Set for day 30"))])
screen("profile1", "CANDIDATE A", [("Cloud engineer", "Match", G), ("Experience", "Relevant", G), ("Communication", "Clear", G), ("Available", "2 weeks", G)], 900, 760)
screen("profile2", "CANDIDATE B", [("Cloud engineer", "Match", G), ("Experience", "Relevant", G), ("Communication", "Clear", G), ("Available", "4 weeks", A_)], 900, 760)
for i in range(4):
    screen(f"days{i}", "ENGAGEMENT CHECKS", [(f"Day {30 * (k + 1)}", (("Onboarded", "Contributing", "On target")[k] if k < i else "Planned"), G if k < i else T2) for k in range(3)], 1000, 720, "Expectations  /  feedback  /  performance", 54)
for i in range(5):
    screen(f"spec{i}", "ROLE CLARITY", [(t, "Defined" if k < i else "Missing", G if k < i else A_) for k, t in enumerate(("Named owner", "Decision rights", "Visible backlog", "Definition of done"))], 1000, 700, size=52)
for n, on in (("map1", 0), ("map2", 1)):
    im, d = new(1200, 860, (11, 16, 25))
    ui(d, 1200, "RACK, POWER AND NETWORK MAP")
    for i, t in enumerate(("Backup", "Network", "Storage", "Compute")):
        y = 130 + i * 128
        c = (B if not (t == "Storage") else (G if on else A_))
        d.rounded_rectangle((60, y, 470, y + 100), 10, outline=c, width=5)
        d.text((90, y + 50), t, font=F(46, 1), fill=W2, anchor="lm")
        d.line([(470, y + 50), (560 + i * 26, y + 50), (560 + i * 26, 400), (700, 400)], fill=c, width=4)
    for i, t in enumerate(("Core switch", "Power A", "Power B")):
        d.rounded_rectangle((700, 180 + i * 150, 1130, 290 + i * 150), 10, outline=B, width=4)
        d.text((730, 235 + i * 150), t, font=F(44, 1), fill=W2, anchor="lm")
    d.rounded_rectangle((40, 680, 1160, 830), 14, fill=(21, 29, 43))
    d.text((70, 700), "Change 118: replace storage unit", font=F(44, 1), fill=W2)
    d.text((70, 762), "Owner and rollback plan recorded" if on else "In progress. Map not updated yet", font=F(38), fill=G if on else A_)
    save(im, n)
for i, (t, s) in enumerate((("CAPTURE", "Requirements"), ("STAFFING", "Named roles"), ("COMPLIANCE", "Clauses checked"), ("TECHNICAL", "Delivery plan"))):
    sheet(f"plan{i}", t, s, 4, ((52, 74, 104), (28, 104, 120), (92, 70, 130), (40, 96, 70))[i])
sheet("policy", "POLICY", "Leave and benefits", 4)
sheet("ticket", "REQUEST", "Service desk, open", 4, (28, 104, 120))
im, d = new(850, 1100, (240, 239, 234))
d.rectangle((0, 0, 850, 150), fill=(92, 70, 130))
d.text((56, 34), "FORM", font=F(74, 1), fill=(255, 255, 255))
for i, (a, b) in enumerate((("Name", "Dana Lee"), ("Date", "12 March"), ("Amount", "1,240.00"), ("Reference", "FR-2207"), ("Signature", ""))):
    d.text((56, 190 + i * 172), a, font=F(40), fill=GREY)
    d.rectangle((56, 244 + i * 172, 794, 330 + i * 172), outline=INK, width=4)
    d.text((80, 256 + i * 172), b, font=F(50, 1), fill=(30, 60, 140))
save(im, "form")
for i in range(3):
    screen(f"fields{i}", ("SCANNING", "CHECK ONE FIELD", "VALIDATED BY A PERSON")[i], [("Name", "Dana Lee" if i else "...", G if i else T2), ("Date", "12 March" if i else "...", G if i else T2), ("Amount", ("...", "1,240.00  ?", "1,240.00")[i], (T2, A_, G)[i]), ("Reference", "FR-2207" if i else "...", G if i else T2)], 1100, 780, size=54)
for n, q in (("ask", 0), ("answer", 1)):
    im, d = new(1200, 800, (11, 16, 25))
    ui(d, 1200, "EMPLOYEE ASSISTANT")
    d.rounded_rectangle((300, 120, 1160, 270), 22, fill=(26, 60, 110))
    d.text((335, 195), "How do I request parental leave?", font=F(48, 1), fill=W2, anchor="lm")
    if q:
        d.rounded_rectangle((40, 310, 1010, 590), 22, fill=(21, 29, 43))
        d.text((75, 332), "Send the leave form to HR at", font=F(50), fill=W2)
        d.text((75, 398), "least 30 days before the start.", font=F(50), fill=W2)
        d.rounded_rectangle((75, 488, 640, 560), 12, fill=(16, 74, 52))
        d.text((100, 524), "Source: Leave policy, page 4", font=F(38, 1), fill=G, anchor="lm")
        d.rounded_rectangle((40, 640, 560, 730), 18, outline=B, width=4)
        d.text((80, 685), "Ask an HR person", font=F(44, 1), fill=B, anchor="lm")
    else:
        d.text((60, 370), "Searching approved sources...", font=F(46), fill=T2)
    save(im, n)
card("tk1", "TICKET 81", "Laptop will|not start", "Classified: IT", (52, 74, 104))
card("tk2", "TICKET 82", "Invoice total|looks wrong", "Classified: Billing", (52, 74, 104))
card("tk3", "TICKET 83", "Badge does not|open the door", "Classified: Facilities", (52, 74, 104))
for i, (t, s) in enumerate((("Claim form", "Expected: approve"), ("Damaged scan", "Expected: ask again"), ("Long contract", "Expected: 3 clauses"), ("Odd request", "Expected: a person"))):
    card(f"sample{i}", f"SAMPLE {i + 1}", t, s, (28, 104, 120))
screen("result", "AI ASSISTANT", [("Answer ready", "Sources shown", G), ("Outside limits", "Goes to a person", A_), ("Result", "Measured", B)], 1000, 660, size=52)
for n, k in (("dash1", 0), ("dash2", 1)):
    im, d = new(1600, 920, (11, 16, 25))
    ui(d, 1600, "AI SERVICE HEALTH      sample data")
    for i, (t, v, c) in enumerate((("Accuracy", ("91%", "96%")[k], G), ("Adoption", ("48%", "72%")[k], B), ("Exceptions", ("14", "5")[k], A_), ("Controls", "Passed", G))):
        tile(d, 34 + i * 388, 112, 368, 140, t, v, c)
    d.rounded_rectangle((34, 280, 1566, 720), 14, fill=(21, 29, 43))
    d.text((64, 296), "Accuracy, week by week", font=F(34, 1), fill=W2)
    vals = (60, 80, 76, 110, 132, 128, 170, 196, 190, 236, 262, 280)[:7 + 5 * k]
    p = [(90 + i * 128, 690 - v) for i, v in enumerate(vals)]
    d.line(p, fill=G, width=9, joint="curve")
    for q in p:
        d.ellipse((q[0] - 10, q[1] - 10, q[0] + 10, q[1] + 10), fill=G)
    d.rounded_rectangle((34, 746, 1566, 890), 14, fill=(21, 29, 43))
    d.text((64, 818), "User feedback", font=F(42, 1), fill=W2, anchor="lm")
    d.text((1536, 818), ("3 changes requested", "3 changes released")[k], font=F(42), fill=(A_, G)[k], anchor="rm")
    save(im, n)
