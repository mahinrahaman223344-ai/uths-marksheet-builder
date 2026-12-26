"""
U.T.H.S. Marksheet Builder — Marksheet Auto-Fill App
-------------------------------------------------------
Run with:  python app.py   (needs: pip install python-docx)
Created by : Mahin Rahaman

How to use:
 1. Click "Browse" and select the .docx file that has each student's
    BLANK mark sheet (Roll No already filled in).
 2. Choose which exam these marks belong to: Pre-Test, Half Yearly Exam,
    Test, or Annual Exam. This ONLY tells the app which physical
    column-group (left = Pre-Test/Half Yearly, right = Test/Annual) to
    write into — the header text already printed in the marksheet is
    never changed.
 3. Paste the subject marks data into the big text box, in this format:

        [Bangla 1st Paper]
        Roll,MCQ,CQ,Prac,Obtained,GradePoint,LetterGrade
        01,20,30,,50,3.00,B




    Leave a field empty (two commas together) if that value is missing —
    the app will leave that cell blank rather than guessing.
 4. Click "Generate Marksheet" and choose where to save the finished,
    fully-editable .docx file.
"""

import os
import sys
import webbrowser
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinter import font as tkfont

import chooser_screen
import developer_badge
import updater
from marksheet_filler import fill_marksheets, TemplateError


def resource_path(filename):
    """Resolve a bundled resource file's real path.

    - Normal script run: the file next to this .py file.
    - PyInstaller ONEFILE exe: files listed in the spec's `datas` are
      unpacked into a temp folder at sys._MEIPASS at runtime — NOT next
      to the exe. Using sys.argv[0]'s folder (the exe's own location)
      never finds them, which is why the icon silently failed to load.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, filename)

# ---------------------------------------------------------------------------
# Colour palette — green theme (matches the reference design)
# ---------------------------------------------------------------------------
COLOR_BG            = "#F8FAF9"   # main content background
COLOR_SIDEBAR_TOP    = "#0F4C3A"  # dark green, sidebar gradient top
COLOR_SIDEBAR_BOTTOM = "#134E2E"  # dark green, sidebar gradient bottom
COLOR_SIDEBAR_FG     = "#FFFFFF"
COLOR_SIDEBAR_MUTED  = "#B9D9C6"
COLOR_BADGE_BG       = "#22C55E"  # bright green — sidebar number badges
COLOR_PRIMARY        = "#16A34A"  # bright green — Generate button
COLOR_PRIMARY_HOVER  = "#15803D"
COLOR_PRIMARY_FG     = "#FFFFFF"
COLOR_CARD_BG        = "#FFFFFF"
COLOR_TEXT           = "#1E293B"
COLOR_MUTED          = "#64748B"
COLOR_BORDER         = "#E2E8F0"
COLOR_FIELD_BG       = "#F1F5F4"

CLAUDE_PROMPT = """আমি একটা marksheet-এর ছবি দিচ্ছি, যেখানে হাতে লেখা subject-wise marks আছে।
ছবিটা পড়ে নিচের format-এ আমাকে data দাও, আর কিছু লিখো না:

[Subject Name]
Roll,MCQ,CQ,Prac,Obtained,GradePoint,LetterGrade
01,xx,xx,xx,xx,x.xx,X
02,xx,xx,xx,xx,x.xx,X

নিয়ম:
- ছবিতে যা লেখা ঠিক তাই বসাও, নিজে থেকে কিছু ঠিক/change করো না
- কোনো ঘর ফাঁকা থাকলে সেখানে কিছু না লিখে শুধু কমা রাখো (,,)
- Subject-এর নাম ছবিতে যেভাবে লেখা ঠিক সেভাবেই লেখো
- একই Subject-এর যদি একাধিক Roll-এর marks থাকে (একাধিক ছবি/ছাত্র থেকে), তাহলে সেই Subject-এর নামে [Subject Name] header শুধু একবার লিখো — সব Roll-এর লাইন Roll নম্বর অনুসারে (01, 02, 03...) সাজিয়ে সেই একই block-এর নিচে বসাও, একই subject-এর জন্য আলাদা আলাদা block বানিও না
- শুধু উপরের format-এ data দাও, কোনো ব্যাখ্যা বা extra text লিখো না"""

PLACEHOLDER = """[Bangla 1st Paper]
Roll,MCQ,CQ,Prac,Obtained,GradePoint,LetterGrade
01,20,30,,50,3.00,B
02,15,20,,35,1.00,D

[English 1st Paper]
Roll,MCQ,CQ,Prac,Obtained,GradePoint,LetterGrade
01,20,30,,50,3.00,B
"""


# ---------------------------------------------------------------------------
# Design colours and drawn widgets (no extra image files or packages needed)
# ---------------------------------------------------------------------------
COLOR_DARK = "#0F4C3A"      # headings, sidebar
COLOR_GREEN = "#12A05C"     # main buttons, badges
COLOR_GREEN_HOVER = "#0E8A4E"
COLOR_BAND = "#E3F3EA"      # class bar
COLOR_NAVY = "#0F172A"      # card titles


def _round_rect(canvas, x1, y1, x2, y2, r, **kw):
    points = (x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
              x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1)
    return canvas.create_polygon(points, smooth=True, **kw)


def _draw_icon(canvas, kind, x, y, color, back="#FFFFFF"):
    """Draw a small icon inside a 20x20 area whose top-left is (x, y)."""
    def pts(*values):
        return [v + (x if i % 2 == 0 else y) for i, v in enumerate(values)]

    if kind == "folder":
        canvas.create_polygon(pts(1, 3, 8, 3, 10, 6, 19, 6, 19, 17, 1, 17), fill=color, outline="")
    elif kind == "calendar":
        canvas.create_rectangle(pts(2, 3, 18, 18), fill=color, outline="")
        for cx in (5, 9, 13):
            for cy in (9, 13):
                canvas.create_rectangle(pts(cx, cy, cx + 2, cy + 2), fill=back, outline="")
    elif kind == "star":
        canvas.create_polygon(pts(10, 1, 12.5, 7.5, 19, 8, 14, 12.5, 15.5, 19,
                                  10, 15.5, 4.5, 19, 6, 12.5, 1, 8, 7.5, 7.5), fill=color, outline="")
    elif kind == "info":
        canvas.create_oval(pts(1, 1, 19, 19), fill=color, outline="")
        canvas.create_rectangle(pts(9, 8, 11, 15), fill=back, outline="")
        canvas.create_rectangle(pts(9, 4, 11, 6), fill=back, outline="")
    elif kind == "pencil":
        canvas.create_polygon(pts(2, 18, 3, 13, 14, 2, 18, 6, 7, 17), fill=color, outline="")
    elif kind == "doc":
        canvas.create_rectangle(pts(3, 1, 17, 19), fill=color, outline="")
        for cy in (6, 10, 14):
            canvas.create_line(pts(6, cy, 14, cy), fill=back, width=2)
    elif kind == "plus":
        canvas.create_line(pts(2, 10, 18, 10), fill=color, width=3)
        canvas.create_line(pts(10, 2, 10, 18), fill=color, width=3)
    elif kind == "play":
        canvas.create_polygon(pts(5, 2, 18, 10, 5, 18), fill=color, outline="")


class RoundButton(tk.Canvas):
    """A rounded button, filled (green) or outlined (white)."""

    def __init__(self, parent, text, command, icon=None, filled=True, width=None):
        font = ("Segoe UI", 12, "bold")
        metrics = tkfont.Font(font=font)
        content = metrics.measure(text) + (28 if icon else 0)
        self._size = (max(width or 0, content + 40), metrics.metrics("linespace") + 22)
        super().__init__(parent, width=self._size[0], height=self._size[1],
                         bg=parent.cget("bg"), highlightthickness=0, bd=0, cursor="hand2")
        self._text, self._command, self._icon = text, command, icon
        self._filled, self._font, self._content = filled, font, content
        self._enabled = True
        self._paint(False)
        self.bind("<Enter>", lambda e: self._paint(True))
        self.bind("<Leave>", lambda e: self._paint(False))
        self.bind("<ButtonRelease-1>", self._click)

    def _paint(self, hover):
        self.delete("all")
        w, h = self._size
        if self._filled:
            fill = COLOR_GREEN_HOVER if hover else COLOR_GREEN
            if not self._enabled:
                fill = "#9CCFB5"
            outline, fg = fill, "#FFFFFF"
        else:
            fill = "#EFFDF4" if hover else "#FFFFFF"
            outline, fg = COLOR_DARK, COLOR_DARK
        _round_rect(self, 1, 1, w - 2, h - 2, 9, fill=fill, outline=outline)
        x = (w - self._content) / 2
        if self._icon:
            _draw_icon(self, self._icon, x, h / 2 - 10, fg, fill)
            x += 28
        self.create_text(x, h / 2, text=self._text, fill=fg, font=self._font, anchor="w")

    def set_enabled(self, enabled):
        self._enabled = enabled
        self._paint(False)

    def _click(self, event):
        if self._enabled and 0 <= event.x <= self._size[0] and 0 <= event.y <= self._size[1]:
            self._command()


def _card(parent, title, icon):
    """A white rounded box with an icon and a title. Returns its inner frame."""
    canvas = tk.Canvas(parent, bg=COLOR_BG, highlightthickness=0, bd=0, height=60)
    canvas.pack(fill="x", padx=16, pady=(10, 0))
    inner = tk.Frame(canvas, bg="#FFFFFF")
    window = canvas.create_window(14, 10, window=inner, anchor="nw")

    def _paint(width, height):
        canvas.delete("box")
        _round_rect(canvas, 1, 1, width - 2, height - 2, 10,
                    fill="#FFFFFF", outline=COLOR_BORDER, tags="box")
        canvas.tag_lower("box")

    def _on_width(event):
        canvas.itemconfigure(window, width=event.width - 28)
        _paint(event.width, event.height)

    def _on_height(event):
        canvas.configure(height=event.height + 20)

    canvas.bind("<Configure>", _on_width)
    inner.bind("<Configure>", _on_height)

    head = tk.Frame(inner, bg="#FFFFFF")
    head.pack(fill="x", pady=(0, 6))
    mark = tk.Canvas(head, width=22, height=22, bg="#FFFFFF", highlightthickness=0)
    mark.pack(side="left", padx=(0, 8))
    _draw_icon(mark, icon, 1, 1, COLOR_DARK)
    tk.Label(head, text=title, bg="#FFFFFF", fg=COLOR_NAVY, font=("Segoe UI", 12, "bold"),
             anchor="w", justify="left").pack(side="left")
    return inner


def _developer_badge(parent, data):
    """The developer's badge picture."""
    image = tk.PhotoImage(data=data)
    label = tk.Label(parent, image=image, bg=parent.cget("bg"), bd=0)
    label.image = image  # keep a reference, or Tk drops the picture
    return label


def _school_picture(parent):
    """The pale school building at the bottom of the Class 9-10 sidebar."""
    c = tk.Canvas(parent, width=260, height=120, bg=COLOR_DARK, highlightthickness=0)
    pale, dark = "#2F6F58", COLOR_DARK
    c.create_rectangle(45, 60, 215, 112, fill=pale, outline="")
    c.create_rectangle(100, 42, 160, 112, fill=pale, outline="")
    c.create_polygon(94, 44, 130, 20, 166, 44, fill=pale, outline="")
    c.create_line(130, 20, 130, 4, fill=pale, width=2)
    c.create_polygon(131, 4, 146, 8, 131, 13, fill=pale, outline="")
    for x in (55, 75, 172, 192):
        for y in (70, 90):
            c.create_rectangle(x, y, x + 12, y + 12, fill=dark, outline="")
    c.create_rectangle(120, 84, 140, 112, fill=dark, outline="")
    c.create_oval(122, 50, 138, 66, fill=dark, outline="")
    for x in (24, 236):
        c.create_oval(x - 18, 68, x + 18, 104, fill=pale, outline="")
        c.create_rectangle(x - 2, 100, x + 2, 112, fill=pale, outline="")
    c.create_line(5, 112, 255, 112, fill=pale, width=3)
    return c


class MarksheetApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Union Technical High School — Marksheet Builder")
        self.geometry(f"{min(1180, self.winfo_screenwidth() - 40)}x"
                      f"{min(860, self.winfo_screenheight() - 90)}")
        self.minsize(920, 680)
        self.configure(bg=COLOR_BG)
        self.template_path = tk.StringVar()

        self._set_icon()
        self._setup_style()
        self.level = None  # "junior" (6-8) or "ssc" (9-10)
        self._show_chooser()

    # ------------------------------------------------------------------
    def _clear_window(self):
        self.unbind_all("<MouseWheel>")
        for child in self.winfo_children():
            child.destroy()

    def _show_chooser(self):
        """First screen: which class's marksheet?"""
        self._clear_window()
        chooser_screen.show(self, developer_badge.HEADER, self._select_level)

    def _select_level(self, level):
        self.level = level
        self.template_path.set("")  # each class level uses its own template
        self._clear_window()
        self._build_ui()

    def _change_level(self):
        if messagebox.askyesno("ক্লাস পরিবর্তন",
                               "ক্লাস পরিবর্তন করলে paste করা data মুছে যাবে। চালিয়ে যাবেন?"):
            self._show_chooser()

    # ------------------------------------------------------------------
    def _set_icon(self):
        ico_path = resource_path("app_icon.ico")
        try:
            if os.path.isfile(ico_path):
                self.iconbitmap(ico_path)
        except Exception:
            pass  # icon is cosmetic only — never let a missing icon crash the app
        # Also set iconphoto (from the PNG) — on some Windows setups the
        # taskbar picks this up more reliably than iconbitmap alone.
        png_path = resource_path("app_icon_256.png")
        try:
            if os.path.isfile(png_path):
                self._taskbar_icon_img = tk.PhotoImage(file=png_path)
                self.iconphoto(True, self._taskbar_icon_img)
        except Exception:
            pass

    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        # The Combobox dropdown list (the popup that appears when you click
        # the arrow) is an internal Tk Listbox, not a ttk widget — its look
        # is controlled through the option database rather than ttk styles.
        self.option_add("*TCombobox*Listbox.font", ("Segoe UI", 15))
        self.option_add("*TCombobox*Listbox.background", "#FFFFFF")
        self.option_add("*TCombobox*Listbox.foreground", COLOR_TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", COLOR_PRIMARY)
        self.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
        self.option_add("*TCombobox*Listbox.borderWidth", 0)
        self.option_add("*TCombobox*Listbox.highlightThickness", 1)
        self.option_add("*TCombobox*Listbox.highlightColor", COLOR_PRIMARY)
        self.option_add("*TCombobox*Listbox.relief", "flat")
        # extra breathing room around each option's text
        self.option_add("*TCombobox*Listbox.selectBorderWidth", 0)
        self.option_add("*TCombobox*Listbox.activeStyle", "none")

        style.configure("TFrame", background=COLOR_BG)
        style.configure("Card.TFrame", background=COLOR_CARD_BG)

        style.configure("TLabel", background=COLOR_CARD_BG, foreground=COLOR_TEXT, font=("Segoe UI", 11))
        style.configure("Muted.TLabel", background=COLOR_CARD_BG, foreground=COLOR_MUTED, font=("Segoe UI", 10))
        style.configure("SectionTitle.TLabel", background=COLOR_CARD_BG, foreground=COLOR_TEXT,
                         font=("Segoe UI", 12, "bold"))
        style.configure("Brand.TLabel", background=COLOR_CARD_BG, foreground=COLOR_PRIMARY,
                         font=("Segoe UI", 20, "bold"))
        style.configure("BrandSub.TLabel", background=COLOR_CARD_BG, foreground=COLOR_MUTED,
                         font=("Segoe UI", 11))

        style.configure("TEntry", padding=6, fieldbackground=COLOR_FIELD_BG)

        # dropdowns instead of radio buttons
        style.configure("TCombobox", padding=8, fieldbackground=COLOR_FIELD_BG,
                         background=COLOR_FIELD_BG, arrowsize=16, font=("Segoe UI", 13))
        style.map("TCombobox", fieldbackground=[("readonly", COLOR_FIELD_BG)],
                   selectbackground=[("readonly", COLOR_FIELD_BG)],
                   selectforeground=[("readonly", COLOR_TEXT)])

        style.configure("Primary.TButton", background=COLOR_PRIMARY, foreground=COLOR_PRIMARY_FG,
                         font=("Segoe UI", 13, "bold"), padding=(20, 14), borderwidth=0)
        style.map("Primary.TButton", background=[("active", COLOR_PRIMARY_HOVER), ("pressed", "#0F5C2E")])

        style.configure("Outline.TButton", background=COLOR_CARD_BG, foreground=COLOR_PRIMARY,
                         font=("Segoe UI", 10, "bold"), padding=(14, 10), borderwidth=1,
                         relief="solid", bordercolor=COLOR_PRIMARY)
        style.map("Outline.TButton", background=[("active", "#EFFDF4")])

        style.configure("Accent.Horizontal.TProgressbar", troughcolor=COLOR_BORDER,
                         background=COLOR_PRIMARY, thickness=8)

    def _build_ui(self):
        junior = self.level == "junior"

        # ================= TOP BAR (brand) =================
        topbar = tk.Frame(self, bg="#FFFFFF")
        topbar.pack(fill="x")
        inner = tk.Frame(topbar, bg="#FFFFFF")
        inner.pack(fill="x", padx=28, pady=8)

        self._header_icon_img = None
        icon_png = resource_path("app_icon_256.png")
        if os.path.isfile(icon_png):
            try:
                raw = tk.PhotoImage(file=icon_png)
                factor = max(1, raw.width() // 64)
                self._header_icon_img = raw.subsample(factor, factor)
            except Exception:
                self._header_icon_img = None
        if self._header_icon_img is not None:
            tk.Label(inner, image=self._header_icon_img, bg="#FFFFFF").pack(side="left", padx=(0, 18))

        _developer_badge(inner, developer_badge.SMALL).pack(side="right")
        title_col = tk.Frame(inner, bg="#FFFFFF")
        title_col.pack(side="left")
        tk.Label(title_col, text="Union Technical High School", bg="#FFFFFF", fg=COLOR_DARK,
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(title_col, text="Marksheet Builder — marks বসিয়ে সহজে marksheet তৈরি করুন",
                 bg="#FFFFFF", fg="#13794A", font=("Segoe UI", 12, "bold italic")).pack(anchor="w")

        tk.Frame(self, bg="#13794A", height=3).pack(fill="x")

        # ================= CLASS BAR =================
        band = tk.Frame(self, bg=COLOR_BAND)
        band.pack(fill="x")
        tk.Label(band, text="Class 6 – 8" if junior else "Class 9 – 10 (SSC)", bg=COLOR_BAND,
                 fg=COLOR_DARK, font=("Segoe UI", 18, "bold")).pack(side="left", padx=28, pady=10)
        RoundButton(band, "← ক্লাস পরিবর্তন", self._change_level,
                    filled=False).pack(side="right", padx=16)

        # ================= BODY: sidebar + main content =================
        body_split = tk.Frame(self, bg=COLOR_BG)
        body_split.pack(fill="both", expand=True)

        sidebar = tk.Frame(body_split, bg=COLOR_DARK, width=260)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        third = (("Class Level", "Six / Seven / Eight") if junior
                 else ("GPA Option", "Use SSC rules"))
        steps = [
            ("Template File", "Select your .docx marksheet template"),
            ("Exam Type", "Choose the exam type"),
            third,
            ("Paste Marks Data", "Paste subject-wise marks"),
            ("Log", "See processing status here"),
        ]
        for number, (title, desc) in enumerate(steps, start=1):
            row = tk.Frame(sidebar, bg=COLOR_DARK)
            row.pack(fill="x", padx=18, pady=(20, 0))
            badge = tk.Canvas(row, width=42, height=42, bg=COLOR_DARK, highlightthickness=0)
            badge.create_oval(1, 1, 41, 41, fill=COLOR_GREEN, outline="")
            badge.create_text(21, 21, text=str(number), fill="#FFFFFF", font=("Segoe UI", 15, "bold"))
            badge.grid(row=0, column=0, rowspan=2, sticky="n", padx=(0, 14))
            tk.Label(row, text=title, bg=COLOR_DARK, fg="#FFFFFF",
                     font=("Segoe UI", 12, "bold")).grid(row=0, column=1, sticky="w")
            tk.Label(row, text=desc, bg=COLOR_DARK, fg="#D5E8DD", font=("Segoe UI", 10),
                     justify="left", wraplength=170).grid(row=1, column=1, sticky="w")
        if not junior:
            _school_picture(sidebar).pack(side="bottom")

        # --- right side: scrollable cards ---
        content_outer = tk.Frame(body_split, bg=COLOR_BG)
        content_outer.pack(side="left", fill="both", expand=True)
        canvas = tk.Canvas(content_outer, bg=COLOR_BG, highlightthickness=0)
        vscroll = ttk.Scrollbar(content_outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vscroll.set)
        vscroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        body = tk.Frame(canvas, bg=COLOR_BG)
        body_window = canvas.create_window((0, 0), window=body, anchor="nw")
        body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(body_window, width=e.width))
        canvas.bind_all("<MouseWheel>",
                        lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        # --- Template file ---
        card = _card(body, "Select Template File (.docx)", "folder")
        row1 = tk.Frame(card, bg="#FFFFFF")
        row1.pack(fill="x")
        RoundButton(row1, "Browse", self._browse_template, icon="folder",
                    width=160).pack(side="right", padx=(12, 0))
        ttk.Entry(row1, textvariable=self.template_path,
                  font=("Segoe UI", 11)).pack(side="left", fill="x", expand=True, ipady=2)

        # --- Exam type ---
        card = _card(body, "Select Exam Type", "calendar")
        if junior:
            self.EXAM_OPTIONS = {"Half Yearly Exam": "pre", "Annual Exam": "test"}
        else:
            # Half Yearly uses the first (left) box, Annual the second (right)
            self.EXAM_OPTIONS = {"Pre-Test": "pre", "Half Yearly Exam": "pre",
                                 "Test": "test", "Annual Exam": "test"}
        self.exam_type_var = tk.StringVar(value=next(iter(self.EXAM_OPTIONS)))
        ttk.Combobox(card, textvariable=self.exam_type_var, values=list(self.EXAM_OPTIONS),
                     state="readonly", font=("Segoe UI", 11), width=38).pack(anchor="w")

        # --- GPA on/off ---
        card = _card(body, "GPA Option", "star")
        self.GPA_OPTIONS = {"GPA হিসাব করে বসাও": True, "GPA হিসাব করার দরকার নেই": False}
        self.gpa_option_var = tk.StringVar(value=next(iter(self.GPA_OPTIONS)))
        ttk.Combobox(card, textvariable=self.gpa_option_var, values=list(self.GPA_OPTIONS),
                     state="readonly", font=("Segoe UI", 11), width=38).pack(anchor="w")

        # --- fail tolerance (Six/Seven/Eight only) ---
        self.FAIL_TOLERANCE_OPTIONS = {
            "0 Subject Fail (কোনো Fail থাকলে GPA=0.00, F)": 0,
            "1 Subject Fail": 1,
            "2 Subject Fail": 2,
            "3 Subject Fail": 3,
            "4 Subject Fail": 4,
        }
        if not junior:  # Class 9-10 allows at most 2
            self.FAIL_TOLERANCE_OPTIONS = dict(list(self.FAIL_TOLERANCE_OPTIONS.items())[:3])
        self.fail_tolerance_var = tk.StringVar(value="4 Subject Fail" if junior else "2 Subject Fail")
        card = _card(body, "কয়টা বিষয় পর্যন্ত Fail করলে GPA-র ঘরে মোট নম্বর বসবে? (Letter Grade F)",
                     "info")
        ttk.Combobox(card, textvariable=self.fail_tolerance_var,
                     values=list(self.FAIL_TOLERANCE_OPTIONS),
                     state="readonly", font=("Segoe UI", 11), width=38).pack(anchor="w")

        # --- marks paste box ---
        card = _card(body, "Paste Marks Data Here", "pencil")
        self.text_box = scrolledtext.ScrolledText(card, wrap="word", font=("Consolas", 11), height=14,
                                                  borderwidth=0, highlightthickness=1,
                                                  highlightbackground="#94A3B8")
        self.text_box.pack(fill="x")
        self.text_box.insert("1.0", PLACEHOLDER)

        # --- action row ---
        action_row = tk.Frame(body, bg=COLOR_BG)
        action_row.pack(fill="x", padx=16, pady=(12, 0))
        RoundButton(action_row, "Open Claude Prompt", self._open_claude_with_prompt,
                    icon="plus", filled=False, width=280).pack(side="left")
        self.generate_btn = RoundButton(action_row, "Generate Marksheet", self._generate,
                                        icon="play", width=350)
        self.generate_btn.pack(side="right")
        self.progress_bar = ttk.Progressbar(action_row, style="Accent.Horizontal.TProgressbar",
                                            mode="indeterminate", length=120)
        self.progress_label = tk.Label(action_row, text="তৈরি হচ্ছে...", bg=COLOR_BG,
                                       fg=COLOR_MUTED, font=("Segoe UI", 9, "italic"))

        # --- log ---
        card = _card(body, "Log", "doc")
        self.log_box = scrolledtext.ScrolledText(card, height=14, wrap="word",
                                                 font=("Consolas", 10), borderwidth=0,
                                                 highlightthickness=1, highlightbackground="#94A3B8")
        self.log_box.pack(fill="x")
        # Lines starting with 🔴 are shown in red/bold.
        self.log_box.tag_configure("mismatch_warning", foreground="#DC2626",
                                   font=("Consolas", 10, "bold"))
        self._log(["প্রস্তুত – marks data paste করুন।"])

        tk.Frame(body, bg=COLOR_BG, height=20).pack()

    def _open_claude_with_prompt(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(CLAUDE_PROMPT)
            self.update()  # keep clipboard content after the app loses focus
        except Exception:
            pass
        webbrowser.open("https://claude.ai/new")
        messagebox.showinfo(
            "Prompt কপি হয়েছে",
            "Prompt-টা clipboard-এ কপি হয়ে গেছে এবং claude.ai একটা নতুন ট্যাবে খুলেছে।\n\n"
            "এখন করুন:\n"
            "1. Claude-এর chat box-এ ক্লিক করে Ctrl+V চাপুন (prompt paste হবে)\n"
            "2. একই মেসেজে subject-এর হাতের লেখা ছবিটা attach করুন (📎 আইকনে ক্লিক করে)\n"
            "3. Send করুন\n"
            "4. Claude যা উত্তর দেবে, সেটা কপি করে এই app-এর ধাপ ৩-এর বক্সে paste করুন"
        )

    # ------------------------------------------------------------------
    def _browse_template(self):
        path = filedialog.askopenfilename(
            title="Blank marksheet .docx বেছে নিন",
            filetypes=[("Word documents", "*.docx")],
        )
        if path:
            self.template_path.set(path)

    def _log(self, lines):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        for i, line in enumerate(lines):
            text = (("\n" if i > 0 else "") + line)
            tag = ("mismatch_warning",) if line.strip().startswith("🔴") else ()
            self.log_box.insert("end", text, tag)
        self.log_box.configure(state="disabled")

    def _set_busy(self, busy):
        """Toggle the loading indicator + disable the button while a job runs."""
        if busy:
            self.generate_btn.set_enabled(False)
            self.progress_bar.pack(side="left", padx=(14, 8))
            self.progress_bar.start(12)  # ms per step — smooth, gentle spin
            self.progress_label.pack(side="left")
        else:
            self.progress_bar.stop()
            self.progress_bar.pack_forget()
            self.progress_label.pack_forget()
            self.generate_btn.set_enabled(True)

    def _generate(self):
        template_path = self.template_path.get().strip()
        if not template_path or not os.path.isfile(template_path):
            messagebox.showerror("ত্রুটি", "প্রথমে সঠিক blank marksheet .docx ফাইল বেছে নিন।")
            return

        input_text = self.text_box.get("1.0", "end")
        slot = self.EXAM_OPTIONS[self.exam_type_var.get()]
        class_level = self.level if self.GPA_OPTIONS[self.gpa_option_var.get()] else None
        max_allowed_fails = self.FAIL_TOLERANCE_OPTIONS[self.fail_tolerance_var.get()]

        self._set_busy(True)
        self.update_idletasks()  # force the "তৈরি হচ্ছে..." indicator to actually paint before the work starts

        try:
            doc, report = fill_marksheets(template_path, input_text, slot, class_level, max_allowed_fails)
        except TemplateError as e:
            self._set_busy(False)
            self._log(e.problems)
            messagebox.showerror("ত্রুটি", "আপনার marksheet generate fail হয়েছে।\nকী সমস্যা, তা Log box-এ দেখুন।")
            return
        except Exception as e:
            self._set_busy(False)
            messagebox.showerror("ত্রুটি", f"কিছু ভুল হয়েছে:\n{e}")
            return

        self._set_busy(False)
        self._log(report)

        save_path = filedialog.asksaveasfilename(
            title="Completed marksheet কোথায় save করবেন?",
            defaultextension=".docx",
            filetypes=[("Word documents", "*.docx")],
            initialfile="Filled_Marksheet.docx",
        )
        if not save_path:
            return

        try:
            doc.save(save_path)
        except Exception as e:
            messagebox.showerror("ত্রুটি", f"Save করার সময় সমস্যা হয়েছে:\n{e}")
            return

        messagebox.showinfo("সম্পন্ন", f"Marksheet সফলভাবে তৈরি হয়েছে:\n{save_path}")


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            import ctypes
            # Without this, Windows groups this process under the generic
            # python.exe / pythonw.exe taskbar identity and shows ITS
            # icon on the taskbar button, even though the window itself
            # (title bar, Alt+Tab) correctly shows our custom icon.
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "MahinRahaman.UHS.MarksheetBuilder.1"
            )
        except Exception:
            pass  # cosmetic only — never let this crash the app

    updater.check_for_update()

    app = MarksheetApp()
    app.mainloop()
