"""
marksheet_filler.py
--------------------
Core logic for filling Union Technical High School mark sheets.

Supports TWO template layouts, auto-detected by column count:

  * SSC layout (Class Nine/Ten): ONE combined table per student
    (student info + subjects together), 19 columns. Roll No lives in
    row 0 of that same table.

  * Junior layout (Class Six/Seven/Eight): student info and subjects
    are in TWO SEPARATE tables (info table 2x4, marks table 12x16).
    Roll No lives in the info table, not the marks table.

In both layouts, the "Letter Grade / GPA / Merit Position / ..." summary
box is NOT part of the main table at all — it lives inside a floating
text box elsewhere in the document. This module finds those separately
(searching the whole document tree, not just python-docx's `doc.tables`,
since `doc.tables` does not see tables nested inside text boxes).
"""

import re
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table

import gpa_calculator as gc

DEFAULT_FONT_NAME = "Times New Roman"
DEFAULT_FONT_SIZE = Pt(14)

# ---------------------------------------------------------------------------
# Layout definitions
# ---------------------------------------------------------------------------
LAYOUT_SSC = {
    "name": "ssc",
    "min_cols": 18,
    "subject_start": 4,
    "subject_col": 1,
    "total_marks_col": 3,
    "roll_in_own_table": True,
    "cols": {
        "pre":  {"mcq": 4,  "cq": 5,  "prac": 6,  "obtained": 8,  "gp": 9,  "lg": 10},
        "test": {"mcq": 13, "cq": 14, "prac": 15, "obtained": 16, "gp": 17, "lg": 18},
    },
}

LAYOUT_JUNIOR = {
    "name": "junior_layout",  # (unrelated to class_level="junior" GPA rule name)
    "min_cols": 14,
    "max_cols": 17,
    "subject_start": 2,
    "subject_col": 1,
    "total_marks_col": 2,
    "roll_in_own_table": False,
    "cols": {
        "pre":  {"mcq": 3,  "cq": 4,  "prac": 5,  "obtained": 6,  "gp": 7,  "lg": 8},
        "test": {"mcq": 10, "cq": 11, "prac": 12, "obtained": 13, "gp": 14, "lg": 15},
    },
}


def _normalize(text):
    text = (text or "").replace("\u2019", "'").replace("\u2018", "'")  # curly -> straight apostrophe
    return re.sub(r"\s+", " ", text).strip().lower()


def _parse_float(text):
    try:
        return float(str(text).strip())
    except (TypeError, ValueError):
        return None


def _two_digits(value):
    """Show a single-digit mark with a leading zero: 5 -> 05."""
    text = str(value or "").strip()
    return "0" + text if re.fullmatch(r"[0-9]", text) else text


def _set_cell_text(cell, value):
    """Write `value` into a table cell, keeping Times New Roman formatting
    and center alignment. If value is empty/None, the cell is left as-is."""
    if value is None or str(value).strip() == "":
        return
    para = cell.paragraphs[0]
    for run in list(para.runs):
        run.text = ""
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run(str(value).strip())
    run.font.name = DEFAULT_FONT_NAME
    run.font.size = DEFAULT_FONT_SIZE
    # Force explicit black — without this, some cells inherit a theme/default
    # color that renders as invisible (white-on-white) in Word/WPS even
    # though the text is technically present.
    run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = rPr.makeelement(qn("w:rFonts"), {})
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), DEFAULT_FONT_NAME)
    rFonts.set(qn("w:hAnsi"), DEFAULT_FONT_NAME)
    rFonts.set(qn("w:cs"), DEFAULT_FONT_NAME)
    # Also strip any theme-color reference so viewers can't resolve it back
    # to a light theme tint instead of using our explicit black.
    color_el = rPr.find(qn("w:color"))
    if color_el is not None:
        for attr in ("themeColor", "themeTint", "themeShade"):
            if color_el.get(qn(f"w:{attr}")) is not None:
                del color_el.attrib[qn(f"w:{attr}")]


class TemplateError(Exception):
    """The template has a duplicate or missing Roll No: generate nothing."""

    def __init__(self, problems):
        super().__init__("\n".join(problems))
        self.problems = problems


def _clear_cell_text(cell):
    for t in cell._tc.iter(qn("w:t")):
        t.text = ""


def _check_template_rolls(blocks):
    problems = []
    seen = {}
    for number, block in enumerate(blocks, start=1):
        roll = block["roll"]
        if not roll:
            problems.append(f"🔴 {number} নম্বর marksheet-এ Roll No লেখা নেই।")
        elif roll in seen:
            problems.append(f"🔴 Roll {roll} দুবার আছে ({seen[roll]} ও {number} নম্বর marksheet-এ)।")
        else:
            seen[roll] = number
    if problems:
        raise TemplateError(problems)


def _extract_roll(table):
    """Find the Roll No. written anywhere in a table's first couple of rows."""
    for r in range(min(2, len(table.rows))):
        for c in range(len(table.columns)):
            text = table.cell(r, c).text
            if "roll" in text.lower():
                m = re.search(r"(\d+)\s*$", text.strip())
                if m:
                    return m.group(1).zfill(2)
    return None


def _is_scale_table(table):
    """The little 'Letter Grade / Class Interval / Grade Point' reference
    table — not something we ever write into."""
    if len(table.columns) != 3:
        return False
    row0 = [c.text.strip() for c in table.rows[0].cells]
    return row0[:1] == ["Letter Grade"] and "Class Interval" in row0


def _is_summary_box(table):
    """The 'Letter Grade / GPA / Merit Position / ...' summary box."""
    if len(table.columns) != 2 or len(table.rows) < 2:
        return False
    labels = [_normalize(r.cells[0].text) for r in table.rows]
    return "letter grade" in labels[:1] and any("gpa" in l for l in labels)


def _detect_layout(table):
    ncols = len(table.columns)
    if ncols >= LAYOUT_SSC["min_cols"]:
        return LAYOUT_SSC
    if LAYOUT_JUNIOR["min_cols"] <= ncols <= LAYOUT_JUNIOR["max_cols"]:
        return LAYOUT_JUNIOR
    return None


def find_student_blocks(doc):
    """
    Walk the ENTIRE document tree (including text boxes) in order and
    group everything into a list of "student blocks":

        {
          "roll": "01",
          "marks_table": <Table>,
          "layout": LAYOUT_SSC or LAYOUT_JUNIOR,
          "summary_left": [<Table>, ...],   # duplicate copies, if any
          "summary_right": [<Table>, ...],
        }
    """
    all_tbl_elements = list(doc.element.body.iter(qn("w:tbl")))

    blocks = []
    pending_summary = []       # 5x2 summary boxes seen since last marks-table
    pending_info_table = None  # last seen small info table (junior layout)

    for tbl_el in all_tbl_elements:
        table = Table(tbl_el, doc)
        ncols = len(table.columns)
        nrows = len(table.rows)

        if _is_scale_table(table):
            continue

        if _is_summary_box(table):
            pending_summary.append(table)
            continue

        layout = _detect_layout(table)

        if layout is not None:
            if layout["roll_in_own_table"]:
                roll = _extract_roll(table)
            else:
                roll = _extract_roll(pending_info_table) if pending_info_table else None

            left = [t for i, t in enumerate(pending_summary) if i % 2 == 1]
            right = [t for i, t in enumerate(pending_summary) if i % 2 == 0]
            blocks.append({
                "roll": roll, "marks_table": table, "layout": layout,
                "summary_left": left, "summary_right": right,
            })
            pending_summary = []
            pending_info_table = None

        elif nrows <= 3 and ncols <= 6:
            # looks like a small student-info table (name/class/roll block)
            pending_info_table = table

    return blocks


def parse_input_text(raw_text):
    """
    Parse pasted subject data of the form:

        [Bangla 1st Paper]
        Roll,MCQ,CQ,Prac,Obtained,GradePoint,LetterGrade
        01,20,30,,50,3.00,B
        02,15,20,,35,1.00,D

    Returns: { subject_name: { roll: {mcq,cq,prac,obtained,gp,lg} } }
    """
    data = {}
    current_subject = None
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        subject_match = re.match(r"^\[(.+)\]$", line)
        if subject_match:
            current_subject = subject_match.group(1).strip()
            data.setdefault(current_subject, {})  # repeated header: keep earlier rolls
            continue
        if current_subject is None:
            continue
        if _normalize(line).startswith("roll,"):
            continue
        parts = [p.strip() for p in line.split(",")]
        while len(parts) < 7:
            parts.append("")
        roll, mcq, cq, prac, obtained, gp, lg = parts[:7]
        if not roll:
            continue
        roll = roll.zfill(2)
        data[current_subject][roll] = {
            "mcq": mcq, "cq": cq, "prac": prac,
            "obtained": obtained, "gp": gp, "lg": lg,
        }
    return data


def _check_obtained_mismatch(subject_name, roll, marks):
    """
    Validate that MCQ + CQ + Prac (whichever of those three were actually
    typed in) adds up to the Obtained Marks typed in for the same row.

    This NEVER changes marks["obtained"] itself — it only returns a
    warning string (prefixed with 🔴 so app.py can render it in red in
    the Log box) when the numbers don't match, so the user can go fix
    the mistake by hand in the marksheet.

    Returns None when there's nothing to check (Obtained blank, or none
    of MCQ/CQ/Prac were given), or the mismatch warning string otherwise.
    """
    obtained = _parse_float(marks.get("obtained"))
    if obtained is None:
        return None  # nothing entered in Obtained to check against

    parts_given = [v for v in (_parse_float(marks.get("mcq")),
                                _parse_float(marks.get("cq")),
                                _parse_float(marks.get("prac"))) if v is not None]
    if not parts_given:
        return None  # no MCQ/CQ/Prac breakdown given, nothing to verify

    expected = sum(parts_given)
    if abs(expected - obtained) > 0.01:
        return (
            f"🔴 গরমিল ধরা পড়েছে — Subject: '{subject_name}', Roll {roll}: "
            f"MCQ+CQ+Prac যোগফল = {expected:g}, কিন্তু Obtained Marks ঘরে লেখা আছে {obtained:g}। "
            f"(Obtained Marks-এ App নিজে থেকে কোনো পরিবর্তন করেনি — marksheet-এ গিয়ে নিজে ঘরটা যাচাই/ঠিক করে নিন।)"
        )
    return None


def _subject_rows(table, layout):
    rows = []
    for r in range(layout["subject_start"], len(table.rows)):
        name = table.cell(r, layout["subject_col"]).text.strip()
        if not name:
            break
        rows.append((r, name))
    return rows


def _is_two_paper(name):
    n = _normalize(name)
    m = re.match(r"^(.*)\s+1st\s+paper$", n)
    if m:
        return m.group(1).strip(), 1
    m = re.match(r"^(.*)\s+2nd\s+paper$", n)
    if m:
        return m.group(1).strip(), 2
    return None, None


def _write_summary_value(summary_tables, label, value):
    """Write `value` into every copy of the summary box (there may be
    more than one duplicate anchored to the same page)."""
    norm_label = _normalize(label)
    wrote = False
    for table in summary_tables:
        for row in table.rows:
            if _normalize(row.cells[0].text) == norm_label:
                _set_cell_text(row.cells[1], value)
                wrote = True
    return wrote


def fill_marksheets(template_path, input_text, slot, class_level=None, max_allowed_fails=0):
    """
    Main entry point.

    template_path : path to the .docx containing blank mark sheets for
                     one or more students (Roll No already filled in)
    input_text    : the pasted subject-data text (see parse_input_text)
    slot          : "pre" or "test" — which column group (left/right) to
                     fill. Header text already printed in the template is
                     NEVER changed — only the marks cells.
    class_level   : None, "junior" (Class Six/Seven/Eight — simple
                     average), or "ssc" (Class Nine/Ten — SSC rules).
                     If given, GPA & Letter Grade are computed and written
                     into the summary box automatically.
    max_allowed_fails : (only used when class_level == "junior") 0 to 4.
                     A student failing 1..max_allowed_fails subjects gets
                     the total Obtained Marks in the GPA box and Letter
                     Grade F. Failing more than that gives GPA=0.00, F.

    Returns: (doc, report)
    """
    assert slot in ("pre", "test")
    assert class_level in (None, "junior", "ssc")
    assert max_allowed_fails in (0, 1, 2, 3, 4)
    doc = Document(template_path)

    blocks = find_student_blocks(doc)
    _check_template_rolls(blocks)
    subject_data = parse_input_text(input_text)

    report = []
    valid_blocks = {b["roll"]: b for b in blocks if b["roll"]}
    if not valid_blocks:
        report.append("⚠️ কোনো student table পাওয়া যায়নি (Roll No লেখা নেই)।")
        return doc, report

    report.append(f"পাওয়া গেছে {len(valid_blocks)} জন student: {', '.join(sorted(valid_blocks))}")

    for subject_name, roll_marks in subject_data.items():
        norm_subject = _normalize(subject_name)
        for roll, marks in roll_marks.items():
            mismatch_msg = _check_obtained_mismatch(subject_name, roll, marks)
            if mismatch_msg:
                report.append(mismatch_msg)

            block = valid_blocks.get(roll)
            if block is None:
                report.append(f"⚠️ Roll {roll} এর কোনো table পাওয়া যায়নি (subject: {subject_name}) — বাদ দেওয়া হলো।")
                continue

            table = block["marks_table"]
            layout = block["layout"]
            cols = layout["cols"][slot]

            matched_row = None
            for r in range(layout["subject_start"], len(table.rows)):
                cell_text = _normalize(table.cell(r, layout["subject_col"]).text)
                if cell_text == norm_subject or norm_subject in cell_text or cell_text in norm_subject:
                    matched_row = r
                    break

            if matched_row is None:
                report.append(f"⚠️ Subject '{subject_name}' Roll {roll} এর table-এ খুঁজে পাওয়া যায়নি — বাদ দেওয়া হলো।")
                continue

            _set_cell_text(table.cell(matched_row, cols["mcq"]), _two_digits(marks.get("mcq")))
            _set_cell_text(table.cell(matched_row, cols["cq"]), _two_digits(marks.get("cq")))
            _set_cell_text(table.cell(matched_row, cols["prac"]), _two_digits(marks.get("prac")))

            _set_cell_text(table.cell(matched_row, cols["obtained"]), _two_digits(marks.get("obtained")))
            row_name = table.cell(matched_row, layout["subject_col"]).text
            if layout["name"] == "ssc" and _is_two_paper(row_name)[1] == 2:
                # Class 9-10: the 2nd paper shows no separate grade
                _clear_cell_text(table.cell(matched_row, cols["gp"]))
                _clear_cell_text(table.cell(matched_row, cols["lg"]))
            else:
                _set_cell_text(table.cell(matched_row, cols["gp"]), marks.get("gp"))
                _set_cell_text(table.cell(matched_row, cols["lg"]), marks.get("lg"))

    report.append("✅ Marksheet fill সম্পন্ন হয়েছে। (Header text touch করা হয়নি — টেমপ্লেটে যা ছিল তেমনই আছে)")

    if class_level:
        report.extend(_compute_and_write_gpa(valid_blocks, slot, class_level, max_allowed_fails))

    # must run after GPA, which needs each paper's own Obtained Marks
    _merge_two_paper_obtained(valid_blocks, slot)

    return doc, report


def _merge_two_paper_obtained(valid_blocks, slot):
    """Class 9-10: show 1st + 2nd paper Obtained Marks as one sum in the
    1st paper's cell, and leave the 2nd paper's cell empty."""
    for block in valid_blocks.values():
        layout = block["layout"]
        if layout["name"] != "ssc":
            continue
        table = block["marks_table"]
        col = layout["cols"][slot]["obtained"]
        papers = {}
        for r, name in _subject_rows(table, layout):
            base, number = _is_two_paper(name)
            if base:
                papers.setdefault(base, {})[number] = r
        for rows in papers.values():
            if 1 not in rows or 2 not in rows:
                continue
            first = _parse_float(table.cell(rows[1], col).text)
            second = _parse_float(table.cell(rows[2], col).text)
            if first is None or second is None:
                continue  # one paper missing: leave the cells as they are
            _set_cell_text(table.cell(rows[1], col), _two_digits(f"{first + second:g}"))
            _clear_cell_text(table.cell(rows[2], col))


def _ordinal(n):
    """1 -> '1st', 2 -> '2nd', 3 -> '3rd', 4 -> '4th', 11/12/13 -> '11th' etc."""
    if 10 <= n % 100 <= 20:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def _total_obtained(table, layout, cols):
    """Sum of every subject row's Obtained Marks for this exam slot,
    used only as a tie-breaker when two or more students share the
    exact same GPA."""
    total = 0.0
    for r, _name in _subject_rows(table, layout):
        val = _parse_float(table.cell(r, cols["obtained"]).text)
        if val is not None:
            total += val
    return total


def _compute_and_write_gpa(valid_blocks, slot, class_level, max_allowed_fails=0):
    report = []
    results = []  # (roll, gpa, letter, total_obtained, summary_tables) — for merit-position ranking

    for roll, block in sorted(valid_blocks.items()):
        ranked_fails = 0  # junior only: fails within the selected limit
        table = block["marks_table"]
        layout = block["layout"]
        cols = layout["cols"][slot]
        rows = _subject_rows(table, layout)
        if not rows:
            continue

        subject_gps = []
        for r, name in rows:
            gp = _parse_float(table.cell(r, cols["gp"]).text)
            subject_gps.append((r, name, gp))

        if class_level == "junior":
            values = [gp for _, _, gp in subject_gps if gp is not None]
            incomplete = len(values) < len(subject_gps)
            if incomplete:
                report.append(f"🔴 Roll {roll}: সব subject-এর Grade Point নেই, তাই result Fail।")
                gpa, letter = 0.00, "F"
            else:
                gpa, letter = gc.compute_junior_gpa(values)  # any fail -> 0.00, F
            gpa_text = f"{gpa:.2f}"
            fail_count = sum(1 for gp in values if abs(gp) < 0.001)
            if not incomplete and 1 <= fail_count <= max_allowed_fails:
                if any(_parse_float(table.cell(r, cols["obtained"]).text) is None for r, _ in rows):
                    gpa_text = ""  # incomplete total would be wrong: leave blank
                    report.append(f"⚠️ Roll {roll}: সব subject-এর Obtained Marks নেই, মোট নম্বর বসানো হয়নি।")
                else:
                    gpa_text = f"{_total_obtained(table, layout, cols):g}"
                    ranked_fails = fail_count

        else:  # ssc
            paper_pairs = {}
            for r, name, gp in subject_gps:
                base, paper_no = _is_two_paper(name)
                if base:
                    paper_pairs.setdefault(base, {})[paper_no] = r

            combined_rows = set()
            ok = True
            for base, papers in paper_pairs.items():
                if 1 in papers and 2 in papers:
                    r1, r2 = papers[1], papers[2]
                    obt1 = _parse_float(table.cell(r1, cols["obtained"]).text)
                    obt2 = _parse_float(table.cell(r2, cols["obtained"]).text)
                    combined_rows.add(r2)
                    if obt1 is None or obt2 is None:
                        ok = False
                        continue
                    letter1, gp1 = gc.combine_two_paper_subject(obt1, obt2)
                    _set_cell_text(table.cell(r1, cols["gp"]), f"{gp1:.2f}")
                    _set_cell_text(table.cell(r1, cols["lg"]), letter1)

            effective = []
            for r, name, gp in subject_gps:
                if r in combined_rows:
                    continue
                gp2 = _parse_float(table.cell(r, cols["gp"]).text)
                effective.append((r, name, gp2))

            # last row is the optional (4th) subject; the rest are mandatory
            mandatory = [gp for _, _, gp in effective[:-1]]
            optional_gp = effective[-1][2]
            if not ok or len(mandatory) != 9 or any(gp is None for gp in mandatory):
                report.append(f"🔴 Roll {roll}: আবশ্যিক ৯টা বিষয়ের সব নম্বর নেই, তাই result Fail।")
                gpa, letter = 0.00, "F"
            else:
                gpa, letter = gc.compute_ssc_gpa(mandatory, optional_gp)
            gpa_text = f"{gpa:.2f}"

            # fails within the selected limit: total marks in the GPA box, grade F.
            # Bangla/English count once each; the 4th subject is not counted.
            complete = ok and len(mandatory) == 9 and all(gp is not None for gp in mandatory)
            fail_count = sum(1 for gp in mandatory if gp is not None and abs(gp) < 0.001)
            if complete and 1 <= fail_count <= max_allowed_fails:
                if any(_parse_float(table.cell(r, cols["obtained"]).text) is None for r, _ in rows[:-1]):
                    gpa_text = ""  # incomplete total would be wrong: leave blank
                    report.append(f"⚠️ Roll {roll}: সব subject-এর Obtained Marks নেই, মোট নম্বর বসানো হয়নি।")
                else:
                    gpa_text = f"{_total_obtained(table, layout, cols):g}"
                    ranked_fails = fail_count

        summary_tables = block["summary_left"] if slot == "pre" else block["summary_right"]
        wrote_gpa = _write_summary_value(summary_tables, "GPA", gpa_text)
        wrote_letter = _write_summary_value(summary_tables, "Letter Grade", letter)
        comment = "Bad" if ranked_fails else gc.comment_for_letter(letter)
        wrote_comment = _write_summary_value(summary_tables, "Class Teacher's Comment", comment)

        if not (wrote_gpa and wrote_letter):
            report.append(f"⚠️ Roll {roll}: GPA/Letter Grade-এর summary ঘর খুঁজে পাওয়া যায়নি।")
        else:
            extra = f", Comment = {comment}" if wrote_comment else ""
            report.append(f"✅ Roll {roll}: GPA = {gpa_text}, Letter Grade = {letter}{extra}")

        total_obtained = _total_obtained(table, layout, cols)
        results.append((roll, gpa, letter, total_obtained, summary_tables, ranked_fails))

    # ---- Merit Position: rank ALL students in this batch together ----
    # Passing students first: GPA, then total Obtained Marks (highest first).
    # Then (Class 6-8 only) students who failed within the selected limit:
    # fewer failed subjects first, then total Obtained Marks. Everyone else
    # who failed gets no Merit Position.
    passing = [r for r in results if r[2] != "F" and abs(r[1]) > 0.001]
    passing.sort(key=lambda r: (-r[1], -r[3]))
    failed_ranked = sorted((r for r in results if r[5]), key=lambda r: (r[5], -r[3]))

    ranked = passing + failed_ranked
    for rank, r in enumerate(ranked, start=1):
        roll, summary_tables = r[0], r[4]
        if _write_summary_value(summary_tables, "Merit Position", _ordinal(rank)):
            report.append(f"✅ Roll {roll}: Merit Position = {_ordinal(rank)}")

    ranked_rolls = {r[0] for r in ranked}
    unranked = [r[0] for r in results if r[0] not in ranked_rolls]
    if unranked:
        report.append(f"ℹ️ Roll ({', '.join(unranked)})-এর Merit Position ফাঁকা রাখা হয়েছে।")

    return report
