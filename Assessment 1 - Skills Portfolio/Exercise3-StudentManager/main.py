import os
import tkinter as tk
from tkinter import messagebox

# folder path and data file so it works regardless of run folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "Resources", "studentMarks.txt")

# colour palette for topbar, rows, cards and text
BG = "#fdf6f6"
ROW_ALT = "#f5e6e8"
BURGUNDY = "#5c1018"
BURGUNDY_BTN = "#7a1520"
GOLD = "#fde68a"
ACCENT = "#b45309"
TEXT = "#1f1214"
MUTED = "#6b4c52"
LINE = "#e2c8cc"


# load student records from Resources/studentMarks.txt (skipping first-line count)
def load_students():
    students = []
    if not os.path.exists(DATA_FILE):
        messagebox.showwarning("Missing File", f"Could not find {DATA_FILE}")
        return students
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    for line in lines[1:]:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 6:
            students.append({
                "code": int(parts[0]),
                "name": parts[1],
                "cw": [int(parts[2]), int(parts[3]), int(parts[4])],
                "exam": int(parts[5]),
            })
    return students


# write updated student count and comma-separated records back to file
def save_students(students):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        f.write(f"{len(students)}\n")
        for s in students:
            cw = s["cw"]
            f.write(f"{s['code']},{s['name']},{cw[0]},{cw[1]},{cw[2]},{s['exam']}\n")


# score, percentage and grade helpers 
def total_marks(s):
    return sum(s["cw"]) + s["exam"]


def get_pct(s):
    return (total_marks(s) / 160) * 100


# grade boundaries
def get_grade(pct):
    if pct >= 70:
        return "A"
    if pct >= 60:
        return "B"
    if pct >= 50:
        return "C"
    if pct >= 40:
        return "D"
    return "F"


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Gradebook Studio")
        self.root.geometry("1100x620")
        self.root.configure(bg=BG)
        self.students = load_students()

        # top navigation bar
        top = tk.Frame(root, bg=BURGUNDY, padx=18, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="GRADEBOOK STUDIO", bg=BURGUNDY, fg=GOLD, font=("Arial", 14, "bold")).pack(side="left", padx=(0, 20))

        pages = [
            ("Roster", self.show_roster),
            ("Scorers", self.show_scorers),
            ("Sort", self.show_sort),
            ("+ Add Student", self.show_add),
        ]
        for text, cmd in pages:
            tk.Button(
                top, text=text, command=cmd, bg=BURGUNDY_BTN, fg=GOLD,
                activebackground=ACCENT, activeforeground="white",
                relief="flat", bd=0, padx=12, pady=6, font=("Arial", 9, "bold"), cursor="hand2"
            ).pack(side="left", padx=3)

        # summary bar for student count and class average
        stats = tk.Frame(root, bg="#f8ecee", padx=18, pady=7, highlightbackground=LINE, highlightthickness=1)
        stats.pack(fill="x")
        self.stats_lbl = tk.Label(stats, text="", bg="#f8ecee", fg=TEXT, font=("Arial", 9, "bold"))
        self.stats_lbl.pack(side="left")
        self.update_stats()

        # main view container and bottom status bar
        self.body = tk.Frame(root, bg=BG, padx=22, pady=16)
        self.body.pack(fill="both", expand=True)

        self.status = tk.Label(root, text=f"{len(self.students)} students loaded", bg="#ead2d6", fg=MUTED, anchor="w", padx=14, pady=5, font=("Arial", 9))
        self.status.pack(side="bottom", fill="x")

        self.show_roster()

    # clear current body widgets before rendering a view
    def clear(self):
        for w in self.body.winfo_children():
            w.destroy()

    # refresh total student count and average percentage
    def update_stats(self):
        n = len(self.students)
        avg = sum(get_pct(s) for s in self.students) / n if n else 0
        self.stats_lbl.config(text=f"STUDENTS: {n}     |     AVERAGE: {avg:.1f}%")

    # render full mark breakdown for a single student inside parent frame
    def show_details(self, parent, s, tag=None):
        for w in parent.winfo_children():
            w.destroy()
        if not s:
            tk.Label(parent, text="No student found.", bg=BG, fg=MUTED, font=("Arial", 11)).pack(anchor="nw")
            return

        pct = get_pct(s)
        g = get_grade(pct)
        if tag:
            tk.Label(parent, text=tag.upper(), bg=BG, fg=ACCENT, font=("Arial", 9, "bold")).pack(anchor="w")
        tk.Label(parent, text=s["name"], bg=BG, fg=TEXT, font=("Arial", 20, "bold")).pack(anchor="w")
        tk.Label(parent, text=f"ID: {s['code']}  •  Grade: {g}", bg=BG, fg=BURGUNDY, font=("Arial", 12, "bold")).pack(anchor="w", pady=(2, 10))
        tk.Frame(parent, bg=LINE, height=1).pack(fill="x", pady=(0, 10))

        rows = [
            ("Coursework", f"{s['cw']} ({sum(s['cw'])}/60)"),
            ("Exam", f"{s['exam']}/100"),
            ("Total", f"{total_marks(s)}/160"),
            ("Percentage", f"{pct:.1f}%"),
            ("Grade", g),
        ]
        for k, v in rows:
            r = tk.Frame(parent, bg=BG, pady=4)
            r.pack(fill="x")
            tk.Label(r, text=k + ":", width=14, anchor="w", bg=BG, fg=MUTED, font=("Arial", 10, "bold")).pack(side="left")
            tk.Label(r, text=v, anchor="w", bg=BG, fg=TEXT, font=("Arial", 10, "bold")).pack(side="left")

    # roster view with live search filter and side details panel
    def show_roster(self):
        self.clear()
        head = tk.Frame(self.body, bg=BG)
        head.pack(fill="x", pady=(0, 10))
        tk.Label(head, text="Student Roster", bg=BG, fg=TEXT, font=("Arial", 16, "bold")).pack(side="left")

        q_var = tk.StringVar()
        tk.Entry(head, textvariable=q_var, width=24, bg="white", fg=TEXT, relief="solid", bd=1, font=("Arial", 10)).pack(side="right")
        tk.Label(head, text="Search:", bg=BG, fg=MUTED, font=("Arial", 10, "bold")).pack(side="right", padx=(0, 6))

        split = tk.Frame(self.body, bg=BG)
        split.pack(fill="both", expand=True)

        left = tk.Frame(split, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0, 20))

        right = tk.Frame(split, bg=BG, width=320)
        right.pack(side="left", fill="both")
        right.pack_propagate(False)

        hdr = tk.Frame(left, bg=BURGUNDY, padx=10, pady=6)
        hdr.pack(fill="x")
        for title, w in [("CODE", 8), ("NAME", 22), ("CW", 10), ("EXAM", 9), ("PCT", 10), ("GRADE", 7)]:
            tk.Label(hdr, text=title, width=w, anchor="w", bg=BURGUNDY, fg=GOLD, font=("Arial", 9, "bold")).pack(side="left")

        list_box = tk.Frame(left, bg=BG)
        list_box.pack(fill="both", expand=True)

        # rebuild filtered rows and update details panel on search or click
        def refresh(*_):
            for w in list_box.winfo_children():
                w.destroy()
            q = q_var.get().strip().lower()
            matches = [s for s in self.students if not q or q in s["name"].lower() or q in str(s["code"])]

            for i, s in enumerate(matches):
                bg = BG if i % 2 == 0 else ROW_ALT
                pct = get_pct(s)
                row = tk.Frame(list_box, bg=bg, padx=10, pady=7, cursor="hand2")
                row.pack(fill="x")
                tk.Frame(list_box, bg=LINE, height=1).pack(fill="x")

                vals = [
                    (str(s["code"]), 8, MUTED),
                    (s["name"], 22, TEXT),
                    (f"{sum(s['cw'])}/60", 10, TEXT),
                    (f"{s['exam']}/100", 9, TEXT),
                    (f"{pct:.1f}%", 10, ACCENT),
                    (get_grade(pct), 7, BURGUNDY),
                ]
                for val, w, col in vals:
                    lbl = tk.Label(row, text=val, width=w, anchor="w", bg=bg, fg=col, font=("Arial", 10, "bold"))
                    lbl.pack(side="left")
                    lbl.bind("<Button-1>", lambda _e, rec=s: self.show_details(right, rec))
                row.bind("<Button-1>", lambda _e, rec=s: self.show_details(right, rec))

            self.show_details(right, matches[0] if matches else None)

        q_var.trace_add("write", refresh)
        refresh()

    # side-by-side view for highest and lowest total scorers
    def show_scorers(self):
        self.clear()
        tk.Label(self.body, text="Scorers", bg=BG, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))
        if not self.students:
            return

        split = tk.Frame(self.body, bg=BG)
        split.pack(fill="both", expand=True)

        left = tk.Frame(split, bg=BG)
        left.pack(side="left", fill="both", expand=True, padx=(0, 24))
        right = tk.Frame(split, bg=BG)
        right.pack(side="left", fill="both", expand=True, padx=(24, 0))

        self.show_details(left, max(self.students, key=total_marks), "Top Score")
        self.show_details(right, min(self.students, key=total_marks), "Lowest Score")

    # sortable table view by metric and asc/desc direction
    def show_sort(self):
        self.clear()
        tk.Label(self.body, text="Sort Records", bg=BG, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))

        bar = tk.Frame(self.body, bg=BG)
        bar.pack(fill="x", pady=(0, 10))

        choice = {"key": "Total", "desc": True}
        key_funcs = {
            "Total": total_marks,
            "Name": lambda s: s["name"].lower(),
            "Coursework": lambda s: sum(s["cw"]),
            "Exam": lambda s: s["exam"],
        }
        rows_box = tk.Frame(self.body, bg=BG)
        rows_box.pack(fill="both", expand=True)

        # re-sort records and redraw alternating rows
        def draw_sorted():
            for w in rows_box.winfo_children():
                w.destroy()
            ordered = sorted(self.students, key=key_funcs[choice["key"]], reverse=choice["desc"])
            order_word = "Descending" if choice["desc"] else "Ascending"
            self.status.config(text=f"Sorted by {choice['key']} ({order_word})")

            for i, s in enumerate(ordered, 1):
                bg = BG if i % 2 else ROW_ALT
                pct = get_pct(s)
                r = tk.Frame(rows_box, bg=bg, padx=10, pady=7)
                r.pack(fill="x")
                tk.Frame(rows_box, bg=LINE, height=1).pack(fill="x")

                tk.Label(r, text=f"#{i}", width=5, anchor="w", bg=bg, fg=MUTED, font=("Arial", 10, "bold")).pack(side="left")
                tk.Label(r, text=s["name"], width=25, anchor="w", bg=bg, fg=TEXT, font=("Arial", 10, "bold")).pack(side="left")
                tk.Label(r, text=f"CW: {sum(s['cw'])}/60", width=13, anchor="w", bg=bg, fg=TEXT, font=("Arial", 10)).pack(side="left")
                tk.Label(r, text=f"Exam: {s['exam']}/100", width=14, anchor="w", bg=bg, fg=TEXT, font=("Arial", 10)).pack(side="left")
                tk.Label(r, text=f"{pct:.1f}% ({get_grade(pct)})", anchor="e", bg=bg, fg=BURGUNDY, font=("Arial", 10, "bold")).pack(side="right")

        for k in ("Total", "Name", "Coursework", "Exam"):
            tk.Button(
                bar, text=k, command=lambda col=k: (choice.update(key=col), draw_sorted()),
                bg=BURGUNDY_BTN, fg=GOLD, relief="flat", bd=0, padx=10, pady=5, font=("Arial", 9, "bold"), cursor="hand2"
            ).pack(side="left", padx=(0, 5))

        tk.Button(
            bar, text="Ascending", command=lambda: (choice.update(desc=False), draw_sorted()),
            bg=ACCENT, fg="white", relief="flat", bd=0, padx=10, pady=5, font=("Arial", 9, "bold"), cursor="hand2"
        ).pack(side="left", padx=(10, 5))

        tk.Button(
            bar, text="Descending", command=lambda: (choice.update(desc=True), draw_sorted()),
            bg=ACCENT, fg="white", relief="flat", bd=0, padx=10, pady=5, font=("Arial", 9, "bold"), cursor="hand2"
        ).pack(side="left")

        draw_sorted()

    # form view to validate and append a new student record
    def show_add(self):
        self.clear()
        tk.Label(self.body, text="Add Student", bg=BG, fg=TEXT, font=("Arial", 16, "bold")).pack(anchor="w", pady=(0, 10))
        form = tk.Frame(self.body, bg=BG)
        form.pack(anchor="nw")

        fields = [
            "Code (1000-9999):",
            "Name:",
            "Coursework 1 (0-20):",
            "Coursework 2 (0-20):",
            "Coursework 3 (0-20):",
            "Exam (0-100):",
        ]
        entries = []
        for idx, text in enumerate(fields):
            tk.Label(form, text=text, bg=BG, fg=TEXT, font=("Arial", 10, "bold")).grid(row=idx, column=0, sticky="w", pady=5, padx=(0, 12))
            e = tk.Entry(form, width=26, bg="white", fg=TEXT, relief="solid", bd=1, font=("Arial", 10))
            e.grid(row=idx, column=1, pady=5)
            entries.append(e)

        # validate code, name and mark bounds before saving to disk
        def save_new():
            try:
                code = int(entries[0].get().strip())
                name = entries[1].get().strip()
                cw = [int(entries[2].get().strip()), int(entries[3].get().strip()), int(entries[4].get().strip())]
                exam = int(entries[5].get().strip())
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers.")
                return

            if not name or not (1000 <= code <= 9999):
                messagebox.showerror("Error", "Name is required and code must be 1000-9999.")
                return
            if not all(0 <= m <= 20 for m in cw) or not (0 <= exam <= 100):
                messagebox.showerror("Error", "Coursework must be 0-20 and exam 0-100.")
                return

            self.students.append({"code": code, "name": name, "cw": cw, "exam": exam})
            save_students(self.students)
            self.update_stats()
            self.status.config(text=f"Saved {name}")
            messagebox.showinfo("Saved", f"Added {name}")
            self.show_roster()

        tk.Button(
            form, text="Save Student", command=save_new, bg=BURGUNDY, fg=GOLD,
            activebackground=ACCENT, activeforeground="white", relief="flat", bd=0,
            padx=16, pady=6, font=("Arial", 10, "bold"), cursor="hand2"
        ).grid(row=len(fields), column=1, sticky="e", pady=(12, 0))


# start tkinter loop
if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()