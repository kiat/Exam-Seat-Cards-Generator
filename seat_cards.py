#!/usr/bin/env python3
"""
Exam Seat Cards Generator
-------------------------
Reads student names from "students.csv", numbers them in CSV order
(use --random for random order, --no-number to hide the number, --seed N to repeat a shuffle), and creates "seat_cards.pdf" with one
page per student showing the seat/ID number and the name in large,
text. The card's upper half has the seat number (left) and a QR code of the
name (right); the lower half has the name - ready to print and place on the chairs.

Requirements:
    pip install reportlab

Usage:
    python seat_cards.py
    python seat_cards.py --title "Mathematics Final Exam - Room B12"
    python seat_cards.py --input myclass.csv --output cards.pdf --portrait

CSV format (either works):
    - With a header row containing a column called "name" (or "Name",
      "Student Name", ...), e.g.
          Name
          Alice Johnson
          Bob Smith
    - Or no header at all: the first column of each row is the name.
    - Optional "ID" column (7 digits) and "SIS User ID" column (2 letters +
      5 digits, e.g. aj23876). Without a header, the 2nd and 3rd columns
      are the ID and SIS User ID. Example:
          Student,ID,SIS User ID
          Alice Johnson,1234567,aj23876
    - --qr chooses what the QR code encodes (default: all):
          name | id | sis | both ("Name,ID") | all ("Name,ID,SIS User ID")
"""

import argparse
import csv
import os
import random
import re
import sys

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import black, HexColor
from reportlab.lib.pagesizes import A4, landscape, portrait
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

NAME_HEADERS = {"name", "names", "student", "student name", "student_name",
                "full name", "fullname", "full_name"}
ID_HEADERS = {"id", "ids", "id number", "id_number", "student id",
              "student_id", "studentid", "student number"}
SIS_HEADERS = {"sis user id", "sis_user_id", "sisuserid", "sis id",
               "sis_id", "sis"}
ID_PATTERN = re.compile(r"\d{7}")
SIS_PATTERN = re.compile(r"[A-Za-z]{2}\d{5}")

# Unicode fonts tried in order (support accented / non-English letters).
# If none is found, the built-in Helvetica is used (basic Latin only).
FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),       # Linux
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),  # Windows
    ("/Library/Fonts/Arial.ttf", "/Library/Fonts/Arial Bold.ttf"),   # macOS
    ("/System/Library/Fonts/Supplemental/Arial.ttf",
     "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),          # macOS
]


def setup_fonts():
    """Register a Unicode TTF font if available; return (regular, bold)."""
    for regular, bold in FONT_CANDIDATES:
        if os.path.exists(regular) and os.path.exists(bold):
            pdfmetrics.registerFont(TTFont("CardFont", regular))
            pdfmetrics.registerFont(TTFont("CardFont-Bold", bold))
            return "CardFont", "CardFont-Bold"
    return "Helvetica", "Helvetica-Bold"


def read_students(path):
    """Return a list of (name, id, sis_user_id) tuples in file order
    (id and sis_user_id may be "")."""
    if not os.path.exists(path):
        sys.exit(f"Error: '{path}' not found. Put it next to this script.")

    # utf-8-sig strips the invisible BOM that Excel adds to CSV files
    with open(path, newline="", encoding="utf-8-sig") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        rows = [r for r in csv.reader(f, dialect) if any(c.strip() for c in r)]

    if not rows:
        sys.exit(f"Error: '{path}' is empty.")

    # Detect a header row and which column holds the name
    header = [c.strip().lower() for c in rows[0]]
    name_col, id_col, sis_col = 0, 1, 2   # defaults when there is no header
    known = NAME_HEADERS | ID_HEADERS | SIS_HEADERS
    if any(h in known for h in header):
        def find(headers, default=None):
            return next((i for i, h in enumerate(header) if h in headers),
                        default)
        name_col = find(NAME_HEADERS, 0)
        id_col = find(ID_HEADERS)
        sis_col = find(SIS_HEADERS)
        rows = rows[1:]

    def cell(r, col):
        return r[col].strip() if col is not None and col < len(r) else ""

    names = []
    for r in rows:
        if cell(r, name_col):
            names.append((" ".join(r[name_col].split()),   # tidy spaces
                          cell(r, id_col), cell(r, sis_col)))
    if not names:
        sys.exit("Error: no student names found in the file.")
    return names


def fit_font_size(text, font, max_size, max_width):
    """Largest font size (<= max_size) at which text fits in max_width."""
    size = max_size
    while size > 10 and pdfmetrics.stringWidth(text, font, size) > max_width:
        size -= 1
    return size


def draw_qr(c, text, center_x, center_y, size):
    """Draw a QR code encoding `text`, centred on (center_x, center_y)."""
    widget = qr.QrCodeWidget(text)
    x0, y0, x1, y1 = widget.getBounds()
    d = Drawing(size, size,
                transform=[size / (x1 - x0), 0, 0, size / (y1 - y0), 0, 0])
    d.add(widget)
    renderPDF.draw(d, c, center_x - size / 2, center_y - size / 2)


def draw_card(c, page_w, page_h, seat_no, name, title, fonts,
              show_number=True, qr_text=None):
    regular, bold = fonts
    margin = 36                      # 0.5 inch
    usable_w = page_w - 2 * margin - 60
    cx = page_w / 2

    # Decorative border
    c.setStrokeColor(HexColor("#333333"))
    c.setLineWidth(4)
    c.roundRect(margin, margin, page_w - 2 * margin, page_h - 2 * margin, 24)

    # Optional exam title at the top
    if title:
        size = fit_font_size(title, regular, 28, usable_w)
        c.setFont(regular, size)
        c.setFillColor(HexColor("#444444"))
        c.drawCentredString(cx, page_h - margin - 60, title)

    # Card is split into an UPPER half and a LOWER half (50% of the height
    # each). Upper: seat number (left) + QR code (right). Lower: the name.
    mid = page_h / 2
    c.setStrokeColor(HexColor("#BBBBBB"))
    c.setLineWidth(2)
    c.line(margin + 20, mid, page_w - margin - 20, mid)

    # ---- UPPER HALF -------------------------------------------------
    top = page_h - margin - (90 if title else 20)   # leave room for title
    bottom = mid + 20
    region_h = top - bottom
    region_cy = (top + bottom) / 2
    left_cx = page_w * 0.25
    right_cx = page_w * 0.75
    half_w = page_w / 2 - margin - 40

    if show_number:
        # thin vertical line between the number and the QR code
        c.line(cx, bottom, cx, top)

        # LEFT: "SEAT NO." label and big seat / ID number
        label_h = 55
        c.setFillColor(HexColor("#555555"))
        c.setFont(regular, 32)
        c.drawCentredString(left_cx, top - 30, "SEAT NO.")

        num = str(seat_no)
        avail_h = region_h - label_h
        num_size = fit_font_size(num, bold, int(avail_h / 0.75), half_w)
        digit_h = 0.72 * num_size
        baseline = bottom + (avail_h - digit_h) / 2
        c.setFillColor(black)
        c.setFont(bold, num_size)
        c.drawCentredString(left_cx, baseline, num)
        qr_cx = right_cx
    else:
        qr_cx = cx                   # no number: QR code is centred

    # QR code generated from the chosen text (student ID or name)
    draw_qr(c, qr_text or name, qr_cx, region_cy, min(half_w, region_h))

    # ---- LOWER HALF: student name, centred in the bottom 50% --------
    lower_cy = (mid + margin) / 2
    c.setFillColor(black)

    # one line if it fits large, otherwise split onto two lines;
    # shrinks automatically only if still too long
    name_size = fit_font_size(name, bold, 60, usable_w)
    words = name.split()
    if name_size < 44 and len(words) > 1:
        # split at the word boundary that balances the two lines best
        best = min(range(1, len(words)), key=lambda k: abs(
            len(" ".join(words[:k])) - len(" ".join(words[k:]))))
        lines = [" ".join(words[:best]), " ".join(words[best:])]
        name_size = min(fit_font_size(l, bold, 40, usable_w) for l in lines)
        c.setFont(bold, name_size)
        y = lower_cy + name_size * 0.575 - name_size * 0.36
        for l in lines:
            c.drawCentredString(cx, y, l)
            y -= name_size * 1.15
    else:
        c.setFont(bold, name_size)
        c.drawCentredString(cx, lower_cy - name_size * 0.36, name)


def main():
    p = argparse.ArgumentParser(description="Create exam seat cards PDF.")
    p.add_argument("--input", default="students.csv", help="CSV file")
    p.add_argument("--output", default="seat_cards.pdf", help="PDF file")
    p.add_argument("--title", default="", help="Optional exam title")
    p.add_argument("--start", type=int, default=1, help="First seat number")
    p.add_argument("--portrait", action="store_true",
                   help="Portrait pages (default is landscape)")
    p.add_argument("--no-number", action="store_true",
                   help="Do not display the seat number on the cards")
    p.add_argument("--random", action="store_true",
                   help="Number students in random order instead of CSV order")
    p.add_argument("--seed", type=int, default=None,
                   help="Random seed, to reproduce the same seat assignment")
    p.add_argument("--qr", choices=("name", "id", "sis", "both", "all"),
                   default="all",
                   help="What the QR code encodes: name, id, sis (SIS User "
                        "ID), both ('Name,ID') or all ('Name,ID,SIS User "
                        "ID'), comma-separated on one line (default: all)")
    args = p.parse_args()

    names = read_students(args.input)

    # Which fields go into the QR code, in order: (index, label)
    fields = {"name": [0], "id": [1], "sis": [2],
              "both": [0, 1], "all": [0, 1, 2]}[args.qr]
    labels = ["Student", "ID", "SIS User ID"]
    for k in fields:
        missing = [s[0] for s in names if not s[k]]
        if missing:
            sys.exit(f"Error: --qr {args.qr} needs a value in the "
                     f"'{labels[k]}' column for every student; missing for: " + ", ".join(missing))
    # Warn (don't stop) when a value doesn't look like the expected format
    for s in names:
        if 1 in fields and not ID_PATTERN.fullmatch(s[1]):
            print(f"Warning: ID '{s[1]}' of {s[0]} is not 7 digits.")
        if 2 in fields and not SIS_PATTERN.fullmatch(s[2]):
            print(f"Warning: SIS User ID '{s[2]}' of {s[0]} is not 2 "
                  "letters + 5 digits.")

    def qr_text(student):
        return ",".join(student[k] for k in fields)

    if args.random:
        # Random seating: shuffle, then number 1, 2, 3... in shuffled order
        random.Random(args.seed).shuffle(names)
    fonts = setup_fonts()
    pagesize = portrait(A4) if args.portrait else landscape(A4)
    page_w, page_h = pagesize

    c = canvas.Canvas(args.output, pagesize=pagesize)
    c.setTitle("Exam Seat Cards")
    for i, student in enumerate(names):
        draw_card(c, page_w, page_h, args.start + i, student[0], args.title,
                  fonts, show_number=not args.no_number,
                  qr_text=qr_text(student))
        c.showPage()                 # one page per student
    c.save()

    print(f"Created '{args.output}' with {len(names)} page(s):")
    for i, student in enumerate(names):
        print(f"  Seat {args.start + i:>3}: " + " | ".join(
            v for v in student if v))


if __name__ == "__main__":
    main()
