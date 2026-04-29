import tkinter as tk
from tkinter import ttk, messagebox, font
from datetime import datetime
import threading
import io
import sys

# ── safe imports ──────────────────────────────────────────────────────────────
try:
    from core.employee import add_employee, update_status, get_all_employees
    from core.attendance import mark_attendance
    from core.payroll import generate_payroll
    from core.reports import monthly_report, salary_slip
    from core.db import get_connection
except ImportError as _e:
    messagebox.showerror("Import Error", f"Missing module: {_e}")
    sys.exit(1)


# ══════════════════════════════════════════════════════════════════════════════
#  THEME  ─ dark industrial palette
# ══════════════════════════════════════════════════════════════════════════════
BG        = "#0f1117"
PANEL     = "#1a1d27"
CARD      = "#22263a"
ACCENT    = "#4f8ef7"
ACCENT2   = "#2dd4a7"
DANGER    = "#f76f6f"
TEXT      = "#e8eaf0"
SUBTEXT   = "#8890a8"
BORDER    = "#2e3247"
INPUT_BG  = "#12151f"

FONT_HEAD = ("Courier New", 18, "bold")
FONT_SUB  = ("Courier New", 10)
FONT_LBL  = ("Courier New", 10, "bold")
FONT_MONO = ("Courier New", 10)
FONT_BTN  = ("Courier New", 10, "bold")


# ══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def run_threaded(func, *args, on_done=None):
    """Run func in a background thread; call on_done(result) on the main thread."""
    def worker():
        try:
            result = func(*args)
            if on_done:
                root.after(0, lambda: on_done(result, None))
        except Exception as exc:
            if on_done:
                root.after(0, lambda: on_done(None, exc))
    threading.Thread(target=worker, daemon=True).start()


def capture_stdout(func, *args):
    """Run func and capture anything printed to stdout; return (output_str, exception)."""
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    exc = None
    try:
        func(*args)
    except Exception as e:
        exc = e
    finally:
        sys.stdout = old
    return buf.getvalue(), exc


def styled_button(parent, text, command, color=ACCENT, **kw):
    btn = tk.Button(
        parent, text=text, command=command,
        bg=color, fg=BG, font=FONT_BTN,
        relief="flat", bd=0, padx=18, pady=8,
        activebackground=color, activeforeground=BG,
        cursor="hand2", **kw
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=_lighten(color)))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


def _lighten(hex_color):
    r, g, b = int(hex_color[1:3],16), int(hex_color[3:5],16), int(hex_color[5:7],16)
    r, g, b = min(255,r+30), min(255,g+30), min(255,b+30)
    return f"#{r:02x}{g:02x}{b:02x}"


def labeled_entry(parent, label, row, col=0, width=24):
    tk.Label(parent, text=label, bg=PANEL, fg=SUBTEXT, font=FONT_LBL).grid(
        row=row, column=col, sticky="w", padx=(10, 4), pady=5)
    ent = tk.Entry(parent, width=width, bg=INPUT_BG, fg=TEXT,
                   insertbackground=ACCENT, relief="flat",
                   font=FONT_MONO, highlightthickness=1,
                   highlightbackground=BORDER, highlightcolor=ACCENT)
    ent.grid(row=row, column=col+1, padx=(0,16), pady=5, sticky="w")
    return ent


def output_box(parent):
    """Scrollable dark text area for displaying reports."""
    frame = tk.Frame(parent, bg=PANEL)
    frame.pack(fill="both", expand=True, padx=10, pady=10)

    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")

    txt = tk.Text(
        frame, bg=INPUT_BG, fg=ACCENT2, font=FONT_MONO,
        insertbackground=ACCENT, relief="flat",
        yscrollcommand=scrollbar.set,
        wrap="word", padx=12, pady=10,
        state="disabled"
    )
    txt.pack(fill="both", expand=True)
    scrollbar.config(command=txt.yview)
    return txt


def write_output(txt_widget, content):
    txt_widget.config(state="normal")
    txt_widget.delete("1.0", "end")
    txt_widget.insert("end", content if content else "(no output)")
    txt_widget.config(state="disabled")


def section_label(parent, text):
    tk.Label(parent, text=text, bg=PANEL, fg=ACCENT, font=FONT_HEAD).pack(
        anchor="w", padx=14, pady=(14, 4))
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", padx=14)


def spinner_label(parent):
    lbl = tk.Label(parent, text="", bg=PANEL, fg=SUBTEXT, font=FONT_SUB)
    lbl.pack(pady=4)
    return lbl


def set_busy(lbl, busy, message="⏳ Working…"):
    lbl.config(text=message if busy else "")


# ══════════════════════════════════════════════════════════════════════════════
#  ROOT WINDOW
# ══════════════════════════════════════════════════════════════════════════════
root = tk.Tk()
root.title("Employee Management System")
root.geometry("960x680")
root.configure(bg=BG)
root.resizable(True, True)

# ── ttk style ─────────────────────────────────────────────────────────────────
style = ttk.Style(root)
style.theme_use("clam")

style.configure("TNotebook", background=BG, borderwidth=0)
style.configure("TNotebook.Tab",
    background=PANEL, foreground=SUBTEXT,
    font=FONT_BTN, padding=[18, 8], borderwidth=0)
style.map("TNotebook.Tab",
    background=[("selected", CARD), ("active", CARD)],
    foreground=[("selected", ACCENT), ("active", TEXT)])

style.configure("TFrame", background=PANEL)
style.configure("Treeview",
    background=CARD, foreground=TEXT,
    fieldbackground=CARD, font=FONT_MONO,
    rowheight=26, borderwidth=0)
style.configure("Treeview.Heading",
    background=PANEL, foreground=ACCENT,
    font=FONT_LBL, relief="flat")
style.map("Treeview",
    background=[("selected", ACCENT)],
    foreground=[("selected", BG)])

# ── header bar ────────────────────────────────────────────────────────────────
header = tk.Frame(root, bg=PANEL, height=54)
header.pack(fill="x")
tk.Label(header, text="◈  EMS", bg=PANEL, fg=ACCENT, font=("Courier New", 16, "bold")).pack(side="left", padx=20, pady=12)
tk.Label(header, text="Employee Management System", bg=PANEL, fg=SUBTEXT, font=FONT_SUB).pack(side="left", pady=14)
clock_lbl = tk.Label(header, text="", bg=PANEL, fg=SUBTEXT, font=FONT_SUB)
clock_lbl.pack(side="right", padx=20)

def update_clock():
    clock_lbl.config(text=datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))
    root.after(1000, update_clock)
update_clock()

# ── notebook ──────────────────────────────────────────────────────────────────
notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=0, pady=0)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 1 — ADD EMPLOYEE
# ══════════════════════════════════════════════════════════════════════════════
tab1 = ttk.Frame(notebook)
notebook.add(tab1, text="  ➕ Add Employee  ")
tab1.configure(style="TFrame")

section_label(tab1, "Add New Employee")

form1 = tk.Frame(tab1, bg=PANEL)
form1.pack(anchor="w", padx=10, pady=10)

e_id     = labeled_entry(form1, "Employee ID",   0)
e_name   = labeled_entry(form1, "Full Name",     1)
e_dept   = labeled_entry(form1, "Department",    2)
e_desig  = labeled_entry(form1, "Designation",   3)
e_date   = labeled_entry(form1, "Join Date (YYYY-MM-DD)", 4)
e_salary = labeled_entry(form1, "Base Salary",   5)
e_status = labeled_entry(form1, "Status",        6)

status1 = spinner_label(tab1)

def add_emp():
    def _do():
        add_employee(
            int(e_id.get()), e_name.get(), e_dept.get(), e_desig.get(),
            datetime.strptime(e_date.get(), "%Y-%m-%d").date(),
            float(e_salary.get()), e_status.get()
        )
    def _done(_, err):
        set_busy(status1, False)
        if err:
            messagebox.showerror("Error", str(err))
        else:
            messagebox.showinfo("Success", "Employee added successfully.")
            for ent in [e_id, e_name, e_dept, e_desig, e_date, e_salary, e_status]:
                ent.delete(0, "end")

    try:
        set_busy(status1, True)
        run_threaded(_do, on_done=_done)
    except ValueError as ve:
        set_busy(status1, False)
        messagebox.showerror("Validation Error", str(ve))

styled_button(tab1, "Add Employee", add_emp).pack(anchor="w", padx=20, pady=6)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 2 — EMPLOYEE LIST
# ══════════════════════════════════════════════════════════════════════════════
tab2 = ttk.Frame(notebook)
notebook.add(tab2, text="  👥 Employees  ")

section_label(tab2, "Employee Directory")

cols = ("ID", "Name", "Department", "Designation", "Join Date", "Salary", "Status")
tree = ttk.Treeview(tab2, columns=cols, show="headings", selectmode="browse")
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=110, anchor="center")

vsb = ttk.Scrollbar(tab2, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=vsb.set)

tree_frame = tk.Frame(tab2, bg=PANEL)
tree_frame.pack(fill="both", expand=True, padx=10, pady=6)
tree.pack(in_=tree_frame, side="left", fill="both", expand=True)
vsb.pack(in_=tree_frame, side="right", fill="y")

status2 = spinner_label(tab2)

def load_employees():
    def _do():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT emp_id, name, dept, desig, join_date, base_salary, status FROM employees")
        rows = cur.fetchall()
        cur.close(); conn.close()
        return rows

    def _done(rows, err):
        set_busy(status2, False)
        if err:
            messagebox.showerror("Error", str(err)); return
        for child in tree.get_children():
            tree.delete(child)
        for r in rows:
            tree.insert("", "end", values=r)

    set_busy(status2, True, "⏳ Loading…")
    run_threaded(_do, on_done=_done)

btn_row2 = tk.Frame(tab2, bg=PANEL)
btn_row2.pack(anchor="w", padx=10, pady=4)
styled_button(btn_row2, "🔄 Refresh", load_employees).pack(side="left", padx=4)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 3 — UPDATE STATUS
# ══════════════════════════════════════════════════════════════════════════════
tab3 = ttk.Frame(notebook)
notebook.add(tab3, text="  ✏️ Update Status  ")

section_label(tab3, "Update Employee Status")

form3 = tk.Frame(tab3, bg=PANEL)
form3.pack(anchor="w", padx=10, pady=10)
u_id     = labeled_entry(form3, "Employee ID", 0)
u_status = labeled_entry(form3, "New Status",  1)

status3 = spinner_label(tab3)

def update_emp():
    def _do():
        update_status(int(u_id.get()), u_status.get())
    def _done(_, err):
        set_busy(status3, False)
        if err:
            messagebox.showerror("Error", str(err))
        else:
            messagebox.showinfo("Updated", "Employee status updated.")

    set_busy(status3, True)
    run_threaded(_do, on_done=_done)

styled_button(tab3, "Update Status", update_emp).pack(anchor="w", padx=20, pady=6)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 4 — ATTENDANCE
# ══════════════════════════════════════════════════════════════════════════════
tab4 = ttk.Frame(notebook)
notebook.add(tab4, text="  📋 Attendance  ")

section_label(tab4, "Attendance Marking")

form4 = tk.Frame(tab4, bg=PANEL)
form4.pack(anchor="w", padx=10, pady=10)
a_id     = labeled_entry(form4, "Employee ID (blank = all)", 0)
a_date   = labeled_entry(form4, "Date (YYYY-MM-DD, blank = today)", 1)
a_status = labeled_entry(form4, "Status (PRESENT/ABSENT/LEAVE)", 2)
a_status.insert(0, "PRESENT")

status4 = spinner_label(tab4)

def mark_single():
    def _do():
        emp_id   = int(a_id.get()) if a_id.get().strip() else None
        date_val = datetime.strptime(a_date.get(), "%Y-%m-%d").date() if a_date.get().strip() else datetime.today().date()
        stat_val = a_status.get().strip().upper() or "PRESENT"

        if emp_id:
            mark_attendance(emp_id, date_val, stat_val)
            return f"Marked {stat_val} for ID {emp_id} on {date_val}"
        else:
            employees = get_all_employees()
            for emp in employees:
                mark_attendance(emp[0], date_val, stat_val)
            return f"Marked {stat_val} for all employees on {date_val}"

    def _done(msg, err):
        set_busy(status4, False)
        if err:
            messagebox.showerror("Error", str(err))
        else:
            messagebox.showinfo("Done", msg)

    set_busy(status4, True)
    run_threaded(_do, on_done=_done)

btn_row4 = tk.Frame(tab4, bg=PANEL)
btn_row4.pack(anchor="w", padx=10, pady=4)
styled_button(btn_row4, "✅ Mark Attendance", mark_single).pack(side="left", padx=4)
styled_button(btn_row4, "📌 All Present Today",
    lambda: (a_id.delete(0,"end"), a_date.delete(0,"end"), a_status.delete(0,"end"),
             a_status.insert(0,"PRESENT"), mark_single()),
    color=ACCENT2).pack(side="left", padx=4)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 5 — PAYROLL
# ══════════════════════════════════════════════════════════════════════════════
tab5 = ttk.Frame(notebook)
notebook.add(tab5, text="  💰 Payroll  ")

section_label(tab5, "Generate Payroll")

form5 = tk.Frame(tab5, bg=PANEL)
form5.pack(anchor="w", padx=10, pady=10)
p_id    = labeled_entry(form5, "Employee ID", 0)
p_month = labeled_entry(form5, "Month (1-12)", 1)
p_year  = labeled_entry(form5, "Year",         2)

status5 = spinner_label(tab5)

def gen_pay():
    def _do():
        out, err = capture_stdout(generate_payroll,
                                  int(p_id.get()), int(p_month.get()), int(p_year.get()))
        return out, err

    def _done(result, thread_err):
        set_busy(status5, False)
        if thread_err:
            messagebox.showerror("Error", str(thread_err)); return
        out, func_err = result
        if func_err:
            messagebox.showerror("Error", str(func_err))
        write_output(pay_output, out or "✔ Payroll generated (no console output).")

    set_busy(status5, True)
    run_threaded(_do, on_done=_done)

styled_button(tab5, "💰 Generate Payroll", gen_pay).pack(anchor="w", padx=20, pady=6)

tk.Label(tab5, text="Output", bg=PANEL, fg=SUBTEXT, font=FONT_LBL).pack(anchor="w", padx=14)
pay_output = output_box(tab5)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 6 — REPORTS
# ══════════════════════════════════════════════════════════════════════════════
tab6 = ttk.Frame(notebook)
notebook.add(tab6, text="  📊 Reports  ")

section_label(tab6, "Monthly Report")

form6 = tk.Frame(tab6, bg=PANEL)
form6.pack(anchor="w", padx=10, pady=10)
r_month = labeled_entry(form6, "Month (1-12)", 0)
r_year  = labeled_entry(form6, "Year",         1)

status6 = spinner_label(tab6)

def show_report():
    def _do():
        return capture_stdout(monthly_report, int(r_month.get()), int(r_year.get()))

    def _done(result, thread_err):
        set_busy(status6, False)
        if thread_err:
            messagebox.showerror("Error", str(thread_err)); return
        out, func_err = result
        if func_err:
            messagebox.showerror("Error", str(func_err))
        write_output(rpt_output, out)

    set_busy(status6, True)
    run_threaded(_do, on_done=_done)

styled_button(tab6, "📊 Generate Report", show_report).pack(anchor="w", padx=20, pady=6)

tk.Label(tab6, text="Report Output", bg=PANEL, fg=SUBTEXT, font=FONT_LBL).pack(anchor="w", padx=14)
rpt_output = output_box(tab6)


# ══════════════════════════════════════════════════════════════════════════════
#  TAB 7 — SALARY SLIP
# ══════════════════════════════════════════════════════════════════════════════
tab7 = ttk.Frame(notebook)
notebook.add(tab7, text="  🧾 Salary Slip  ")

section_label(tab7, "Salary Slip")

form7 = tk.Frame(tab7, bg=PANEL)
form7.pack(anchor="w", padx=10, pady=10)
s_id    = labeled_entry(form7, "Employee ID", 0)
s_month = labeled_entry(form7, "Month (1-12)", 1)
s_year  = labeled_entry(form7, "Year",         2)

status7 = spinner_label(tab7)

def gen_slip():
    def _do():
        return capture_stdout(salary_slip, int(s_id.get()), int(s_month.get()), int(s_year.get()))

    def _done(result, thread_err):
        set_busy(status7, False)
        if thread_err:
            messagebox.showerror("Error", str(thread_err)); return
        out, func_err = result
        if func_err:
            messagebox.showerror("Error", str(func_err))
        write_output(slip_output, out)

    set_busy(status7, True)
    run_threaded(_do, on_done=_done)

styled_button(tab7, "🧾 Generate Slip", gen_slip).pack(anchor="w", padx=20, pady=6)

tk.Label(tab7, text="Slip Output", bg=PANEL, fg=SUBTEXT, font=FONT_LBL).pack(anchor="w", padx=14)
slip_output = output_box(tab7)


# ══════════════════════════════════════════════════════════════════════════════
#  RUN
# ══════════════════════════════════════════════════════════════════════════════
root.mainloop()
