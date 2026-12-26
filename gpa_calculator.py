"""
gpa_calculator.py — Class-wise GPA / Letter Grade calculation
----------------------------------------------------------------------------
Created by : Mahin Rahaman

Two calculation modes:

1. JUNIOR (Class Six / Seven / Eight)
   -----------------------------------
   GPA = (sum of every subject's Grade Point) / (number of subjects)
   Letter Grade = looked up from the grading scale using that GPA.
   By default (max_allowed_fails=0): if ANY single subject's Grade Point
   is 0.00 (an F), the whole result is forced to GPA = 0.00, Letter
   Grade = F.
   If max_allowed_fails is set to 1 or 2, that many failing (0.00)
   subjects are tolerated — the average is still computed normally.
   Only once the number of fails EXCEEDS max_allowed_fails does the
   result get forced to GPA = 0.00, Letter Grade = F.

2. SSC (Class Nine / Ten)
   -----------------------
   Following the standard Bangladesh SSC rules:
   - Two-paper subjects (Bangla, English): the two papers' Obtained Marks
     are averaged, ONE grade is derived from that average, and it is
     written into the 1st Paper's Grade Point / Letter Grade cells only
     (the 2nd Paper's own grade cells are left as originally entered —
     this module only overwrites the 1st Paper row for those subjects).
   - Any subject with Grade Point 0.00 (F) fails the whole result:
     GPA = 0.00, Letter Grade = F.
   - Otherwise: GPA = (sum of the mandatory subjects' Grade Points) / 9
   - The optional/4th subject's bonus, if its Grade Point > 2.00:
       bonus = (optional_GP - 2) / 9
       GPA += bonus
   - Final GPA is capped at 5.00.
"""

GRADE_SCALE = [
    (80, 100, "A+", 5.00),
    (70, 79,  "A",  4.00),
    (60, 69,  "A-", 3.50),
    (50, 59,  "B",  3.00),
    (40, 49,  "C",  2.00),
    (33, 39,  "D",  1.00),
    (0,  32,  "F",  0.00),
]


def marks_to_grade(marks):
    """marks: 0-100 (percentage). Returns (letter_grade, grade_point)."""
    if marks > 100:
        return "F", 0.00
    for lo, _hi, letter, gp in GRADE_SCALE:  # highest band first
        if marks >= lo:  # so 79.5 falls in the 70 band (A), not in a gap
            return letter, gp
    return "F", 0.00


def gp_to_letter(gp):
    """Map an aggregate GPA value to its Letter Grade using proper
    range bands (NOT nearest-value matching, which incorrectly rounded
    e.g. 4.56 up to A+ instead of A)."""
    if gp >= 5.00:
        return "A+"
    if gp >= 4.00:
        return "A"
    if gp >= 3.50:
        return "A-"
    if gp >= 3.00:
        return "B"
    if gp >= 2.00:
        return "C"
    if gp >= 1.00:
        return "D"
    return "F"


def comment_for_letter(letter):
    """Class Teacher's Comment, auto-derived from the final Letter Grade.
      A+  -> "Very Good"
      F   -> "Very Bad"
      any other grade (A, A-, B, C, D) -> "Good"
    """
    if letter == "A+":
        return "Very Good"
    if letter == "F":
        return "Very Bad"
    return "Good"


def compute_junior_gpa(grade_points, max_allowed_fails=0):
    """
    Class Six / Seven / Eight rule.

    grade_points: list[float] — every subject's Grade Point value.
    max_allowed_fails: how many subjects are allowed to be 0.00 (an F)
        and STILL get a normally-computed average GPA instead of being
        forced to 0.00/F outright.
          0 -> strict (default): even a single F forces GPA=0.00, F.
          1 -> up to 1 failing subject still gets sum/10 average.
          2 -> up to 2 failing subjects still get sum/10 average.
        If the number of failing subjects EXCEEDS max_allowed_fails, the
        whole result is forced to GPA = 0.00, Letter Grade = F.

    Returns (gpa: float, letter_grade: str)
    """
    if not grade_points:
        return 0.00, "F"

    fail_count = sum(1 for gp in grade_points if abs(gp) < 0.001)
    if fail_count > max_allowed_fails:
        return 0.00, "F"

    avg = sum(grade_points) / len(grade_points)
    avg = round(avg, 2)
    return avg, gp_to_letter(avg)


def compute_ssc_gpa(mandatory_grade_points, optional_grade_point=None):
    """
    Class Nine / Ten (SSC) rule.

    mandatory_grade_points: list[float] — the 9 mandatory subjects' final
        Grade Points (for Bangla/English, this should already be the
        SINGLE combined grade point derived from the two papers' average
        marks — see combine_two_paper_subject() below).
    optional_grade_point: float or None — the 4th/optional subject's
        Grade Point, if any.

    Returns (gpa: float, letter_grade: str)
    """
    if not mandatory_grade_points:
        return 0.00, "F"

    if any(abs(gp) < 0.001 for gp in mandatory_grade_points):
        return 0.00, "F"

    gpa = sum(mandatory_grade_points) / 9.0

    if optional_grade_point is not None and optional_grade_point > 2.00:
        bonus = (optional_grade_point - 2.00) / 9.0
        gpa += bonus

    gpa = min(gpa, 5.00)
    gpa = round(gpa, 2)
    return gpa, gp_to_letter(gpa)


def combine_two_paper_subject(obtained_1, obtained_2, total_1=100, total_2=100):
    """
    For Bangla / English style two-paper subjects.
    obtained_1, obtained_2: Obtained Marks of paper 1 and paper 2.
    Returns (letter_grade, grade_point) for the COMBINED subject, based
    on the average percentage across both papers.
    """
    pct1 = (obtained_1 / total_1) * 100 if total_1 else 0
    pct2 = (obtained_2 / total_2) * 100 if total_2 else 0
    avg_pct = (pct1 + pct2) / 2
    return marks_to_grade(avg_pct)
