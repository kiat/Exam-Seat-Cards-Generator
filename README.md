# Exam Seat Cards Generator

A small Python tool that turns a list of student names into printable exam seat cards. It works just as well for **class attendance**: the QR code on each card can be scanned to record who is present.

It reads names from a CSV file, numbers the students in the order they appear in the file, and creates a PDF with **one page per student**. Each page shows the seat number on the left, a **QR code** of the student's name, ID and/or SIS User ID on the right, and the name in large text below, ready to print and place on the chairs so students can find their seats quickly on exam day, or to hand out in class so attendance can be taken by scanning each student's QR code.

```
┌──────────────────────────────────────┐
│            Final Exam                │
│   SEAT NO.      │    ▛▀▀▜▞▚▛▀▀▜      │
│      12         │    ▌▀▀▐▚▞▌▀▀▐      │
│─────────────────┴──────────────────│  ← 50% of card height
│                                      │
│          Alice Johnson               │
│                                      │
└──────────────────────────────────────┘
```

---

## Table of Contents

- [Features](#features)
- [Use Cases: Exams and Class Attendance](#use-cases-exams-and-class-attendance)
- [Project Files](#project-files)
- [Requirements](#requirements)
- [Installation](#installation)
- [Preparing the CSV File](#preparing-the-csv-file)
- [Usage](#usage)
- [Command-Line Options](#command-line-options)
- [Examples](#examples)
- [Page Layout](#page-layout)
- [Printing Tips](#printing-tips)
- [Fonts and Special Characters](#fonts-and-special-characters)
- [Troubleshooting](#troubleshooting)
- [Customising the Design](#customising-the-design)

---

## Features

- **Automatic numbering:** students are numbered 1, 2, 3, … in the order they appear in the CSV file (default).
- **Random seating (optional):** use `--random` to assign seat numbers in random order, and `--seed N` to repeat the same shuffle.
- **QR code on every card:** encodes the student's **name**, **ID**, **SIS User ID**, or a combination, comma-separated on one line (your choice with `--qr`, e.g. `Alice Johnson,1234567,aj23876`) and is placed on the right half of the page, next to the seat number on the left.
- **One page per student:** a single PDF containing every seat card, ready to print in one go.
- **Large, centred text:** the seat number fills a big part of the page and is readable from a distance.
- **Long names handled:** names that are too long for one line wrap onto two balanced lines and shrink only if still needed.
- **Flexible CSV input:** works with or without a header row, and with comma, semicolon or tab separators.
- **Excel-friendly:** CSV files saved from Microsoft Excel (including the hidden UTF-8 BOM) are read correctly.
- **International names:** accented and non-English Latin letters (é, ü, ç, ı, ş, ñ …) print correctly when a Unicode font is available.
- **Optional extras:** exam title on every page, custom starting number, and portrait or landscape pages.
- **Seat list in the terminal:** the full seat assignment is printed after the PDF is created, which you can keep as your own seating record.

---

## Use Cases: Exams and Class Attendance

The same cards serve two purposes:

- **Exams:** put a card on each chair (use `--title` for the exam and room, and `--random` for random seating). Students find their seats from the large name and number, and invigilators can scan the QR code to check identity.
- **Class attendance:** give each student their card (or use it as a printed roll sheet) and scan the QR code as they arrive. With the default `--qr all`, each scan returns `Name,ID,SIS User ID` (e.g. `Alice Johnson,1234567,aj23876`) as one comma-separated line, which is easy to paste into a spreadsheet or match with the roster. Use `--no-number` to leave out the seat number if seating does not matter, and `--title "Course name - Week 3"` to label the session.

For example, cards for a weekly class:

```bash
python seat_cards.py --input class_10A.csv --output attendance_cards.pdf --title "Biology 101" --no-number
```

---

## Project Files

| File | Description |
|------|-------------|
| `seat_cards.py` | The main script. |
| `students.csv` | The list of student names and IDs (input). A sample is included. |
| `seat_cards.pdf` | The generated seat cards (output). Created when you run the script. |
| `README.md` | This documentation. |

---

## Requirements

- **Python 3.8 or newer.** Check with `python --version` (or `python3 --version` on macOS/Linux).
- **ReportLab**, the PDF library used by the script.

Works on Windows, macOS and Linux.

---

## Installation

1. Download or copy `seat_cards.py` into a folder of your choice.
2. Open a terminal (Command Prompt or PowerShell on Windows) in that folder.
3. Install ReportLab:

   ```bash
   pip install reportlab
   ```

   On some systems you may need `pip3` instead of `pip`, or `python -m pip install reportlab`.

---

## Preparing the CSV File

Create a file named **`students.csv`** in the same folder as the script. Put **one student per row**, in the seating order you want. The first student gets seat 1, the second gets seat 2, and so on.

### Option A: with a header row (recommended)

```csv
Student,ID,SIS User ID
Alice Johnson,1234567,aj23876
Bob Smith,2345678,bs41230
Carlos Hernández,3456789,ch58914
Fatma Yılmaz,4567890,fy30467
```

- **Student**: the student's name.
- **ID**: a 7-digit student ID number.
- **SIS User ID**: 2 letters (a–z) followed by 5 digits, written together as one value, e.g. `aj23876`.

The header is detected automatically if the name column is called one of the following (upper/lower case does not matter):

`Name`, `Names`, `Student`, `Student Name`, `Student_Name`, `Full Name`, `FullName`, `Full_Name`

The **ID** and **SIS User ID** columns are optional; each is only needed when you ask for it with `--qr`. They are detected when called one of:

- ID: `ID`, `IDs`, `ID Number`, `ID_Number`, `Student ID`, `Student_ID`, `StudentID`, `Student Number`
- SIS User ID: `SIS User ID`, `SIS_User_ID`, `SISUserID`, `SIS ID`, `SIS_ID`, `SIS`

Your file may contain other columns too; only the name, ID and SIS User ID columns are used:

```csv
Class,Student,ID,SIS User ID
10A,Alice Johnson,1234567,aj23876
10A,Bob Smith,2345678,bs41230
```

If an ID or SIS User ID does not match the expected format (7 digits; 2 letters + 5 digits), the script prints a warning but still uses the value.

### Option B: no header row

```csv
Alice Johnson
Bob Smith
Carlos Hernández
```

```csv
Alice Johnson,1234567,aj23876
Bob Smith,2345678,bs41230
```

When no recognised header is found, the **first column** of every row is used as the name, the **second** (if present) as the ID and the **third** (if present) as the SIS User ID.

### Notes

- Empty rows are skipped automatically.
- Extra spaces inside or around names are cleaned up (`"  Bob   Smith "` becomes `"Bob Smith"`).
- Separators can be commas (`,`), semicolons (`;`) or tabs. Semicolons are common in European versions of Excel, and they are detected automatically.
- Save the file as **UTF-8** if your names contain special characters. In Excel, choose *File → Save As → CSV UTF-8 (Comma delimited)*.
- Want to seat students randomly instead of in list order? Just run the script with `--random` (see [Command-Line Options](#command-line-options)); no need to shuffle the CSV yourself.

---

## Usage

From the folder that contains `seat_cards.py` and `students.csv`, run:

```bash
python seat_cards.py
```

This creates **`seat_cards.pdf`** in the same folder and prints the seat list:

```
Created 'seat_cards.pdf' with 4 page(s):
  Seat   1: Alice Johnson
  Seat   2: Bob Smith
  Seat   3: Carlos Hernández
  Seat   4: Fatma Yılmaz
```

Open the PDF, check it, and print it.

---

## Command-Line Options

All options are optional. Without any options the script reads `students.csv` and writes `seat_cards.pdf`.

| Option | Default | Description |
|--------|---------|-------------|
| `--input FILE` | `students.csv` | The CSV file to read names from. |
| `--output FILE` | `seat_cards.pdf` | The name of the PDF file to create. |
| `--title "TEXT"` | *(none)* | A title printed at the top of every page, such as the exam name or room. |
| `--start N` | `1` | The number given to the first student. Useful for numbering across several rooms. |
| `--portrait` | landscape | Use portrait A4 pages instead of landscape. |
| `--no-number` | off (number shown) | Do not display the seat number. The QR code is centred in the upper half instead. |
| `--random` | off (CSV order) | Assign seat numbers in random order instead of CSV order. The PDF pages are in seat-number order. |
| `--seed N` | *(none)* | Random seed. With `--random`, the same seed always gives the same seat assignment, so you can regenerate identical cards. Without it, every run gives a different shuffle. |
| `--qr {name,id,sis,both,all}` | `all` | What the QR code encodes, always as one line of text with values separated by commas: `name` (`Alice Johnson`), `id` (`1234567`), `sis` (`aj23876`), `both` = name and ID (`Alice Johnson,1234567`), `all` = name, ID and SIS User ID (`Alice Johnson,1234567,aj23876`). Every student must have a value for each column used, otherwise the script stops and lists who is missing. |
| `-h`, `--help` | | Show the built-in help message. |

---

## Examples

Add an exam title to every page:

```bash
python seat_cards.py --title "Mathematics Final Exam – Room B12"
```

Use a different input file and output name:

```bash
python seat_cards.py --input class_10A.csv --output 10A_seat_cards.pdf
```

Number two rooms consecutively (Room 1 has 30 students, so Room 2 starts at 31):

```bash
python seat_cards.py --input room1.csv --output room1.pdf --title "Room 1"
python seat_cards.py --input room2.csv --output room2.pdf --title "Room 2" --start 31
```

Seat students in random order:

```bash
python seat_cards.py --random
```

Random order that you can reproduce later (same seed = same seating):

```bash
python seat_cards.py --random --seed 42
```

Encode the student ID in the QR code instead of the name:

```bash
python seat_cards.py --qr id
```

Encode name, ID and SIS User ID together in one QR code (`Alice Johnson,1234567,aj23876`):

```bash
python seat_cards.py --qr all
```

Hide the seat number (QR code and name only):

```bash
python seat_cards.py --no-number
```

Create portrait pages:

```bash
python seat_cards.py --portrait
```

---

## Page Layout

Each page (A4, landscape by default) is split horizontally into two parts, each **50% of the card's height**:

**Upper half**
1. The exam title at the top, if `--title` was given.
2. Split into two sides by a thin vertical line:
   - **Left:** the label **SEAT NO.** and the seat number in large bold type.
   - **Right:** a **QR code** generated from the student's name, ID and/or SIS User ID, depending on `--qr`.
   - With `--no-number`, the number and vertical line are omitted and the QR code is centred.

**Lower half**
3. The student's name in large bold type, centred. Long names wrap onto two lines.

A rounded border surrounds the page, and a horizontal divider marks the split between the two halves.

The QR code uses ReportLab's built-in generator, so no extra package is needed. By default (`--qr all`) scanning it gives `<name>,<id>,<sis user id>` on one line, e.g. `Alice Johnson,1234567,aj23876`; with `--qr both` it gives `<name>,<id>`; with `--qr id` or `--qr sis` it gives that value exactly as written in the CSV; with `--qr name` it gives the student's name exactly as printed on the card.

---

## Printing Tips

- In the print dialog, choose **Actual size** / **100%** (not "Fit to page") so the border is not cut off.
- Make sure the printer orientation matches the PDF (landscape by default, or portrait if you used `--portrait`).
- Thicker paper or light card stock makes the cards easier to handle and less likely to blow away.
- Print single-sided.
- Keep the seat list printed in the terminal (or copy it into a document) as your master seating plan.

---

## Fonts and Special Characters

To show accented and international letters correctly, the script looks for a Unicode font in these places, in order:

| System | Font file looked for |
|--------|----------------------|
| Linux | `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` (and `-Bold`) |
| Windows | `C:/Windows/Fonts/arial.ttf` and `arialbd.ttf` |
| macOS | `/Library/Fonts/Arial.ttf` or `/System/Library/Fonts/Supplemental/Arial.ttf` (and Bold) |

If none is found, the script falls back to the built-in Helvetica font, which supports basic Western European letters only. Other characters may then appear as black boxes.

**Using your own font:** open `seat_cards.py`, find the `FONT_CANDIDATES` list near the top, and add a line with the paths to your regular and bold `.ttf` files at the start of the list:

```python
FONT_CANDIDATES = [
    ("C:/MyFonts/MyFont-Regular.ttf", "C:/MyFonts/MyFont-Bold.ttf"),
    ...
]
```

> **Note:** right-to-left scripts such as Arabic or Hebrew need extra text-shaping libraries and are not supported out of the box.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'reportlab'` | Run `pip install reportlab`. If you have several Python versions, use `python -m pip install reportlab` with the same `python` you run the script with. |
| `Error: 'students.csv' not found` | Make sure the CSV is in the same folder you run the command from, or give its path with `--input`. |
| `Error: 'students.csv' is empty` | The file has no content. Add the student names and save again. |
| `Error: no student names found in the file` | The name column is empty or not where the script expects it. Check the header name (see [Preparing the CSV File](#preparing-the-csv-file)) or move the names to the first column. |
| `Error: --qr … needs a value in the '…' column for every student` | Some rows have no ID or SIS User ID. Add the column (see [Preparing the CSV File](#preparing-the-csv-file)), fill in the listed students, or choose a different `--qr` option (e.g. `--qr name`). Since `all` is the default, a CSV with only names needs `--qr name`. |
| The header (e.g. "Name") appears as a student | Your header is not one of the recognised names. Rename it to `Name`, or delete the header row. |
| Strange characters like `Ã©` instead of `é` | The CSV was not saved as UTF-8. Re-save it as *CSV UTF-8* in Excel. |
| Letters appear as black boxes | No Unicode font was found. See [Fonts and Special Characters](#fonts-and-special-characters). |
| `PermissionError` when saving the PDF | The PDF is still open in a viewer. Close it and run the script again. |
| The border is cut off when printing | Print at **Actual size / 100%** instead of "Fit to page". |

---

## Customising the Design

The look of each page is defined in the `draw_card()` function in `seat_cards.py`. Some easy changes:

- **Label text:** change `"SEAT NO."` to anything you like, for example `"PLATZ NR."` or `"SIRA NO."`.
- **Colours:** change the `HexColor("#333333")` and `HexColor("#555555")` values.
- **QR code size:** change the size passed to `draw_qr(...)` in `draw_card()`.
- **Name size:** change the `60` in `fit_font_size(name, bold, 60, usable_w)` to make names bigger or smaller.
- **Paper size:** replace `A4` with `letter` (imported from `reportlab.lib.pagesizes`) for US Letter paper.
- **Border:** change `c.setLineWidth(4)` for a thicker or thinner border, or remove the `c.roundRect(...)` line to drop it.
