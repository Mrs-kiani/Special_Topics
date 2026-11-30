
import tkinter as tk
from tkinter import ttk, messagebox

# ==================================================
#  سیستم مدیریت معدل دانشجویان
# ==================================================

students = []

BG = "#F1F4F9"
WHITE = "#FFFFFF"
DARK = "#26344A"
BLUE = "#3978C5"
GREEN = "#239B77"
RED = "#D9534F"
PURPLE = "#7656B5"
ORANGE = "#D88B32"


# ==================================================
#  پنجره اصلی
# ==================================================

root = tk.Tk()
root.title("سیستم مدیریت معدل دانشجویان")
root.geometry("1150x850")
root.minsize(1000, 750)
root.configure(bg=BG)


# ==================================================
#  محاسبه معدل وزنی
# ==================================================

def calculate_average(grades):
    total_score = sum(grade * unit for grade, unit in grades)
    total_units = sum(unit for grade, unit in grades)

    if total_units == 0:
        return 0

    return total_score / total_units


# ==================================================
#  افزودن نمره
# ==================================================

def add_grade():

    try:
        grade = float(grade_entry.get())
        unit = int(unit_entry.get())

        if not 0 <= grade <= 20:
            messagebox.showerror(
                "خطا",
                "نمره باید بین صفر تا ۲۰ باشد."
            )
            return

        if unit <= 0:
            messagebox.showerror(
                "خطا",
                "تعداد واحد باید بیشتر از صفر باشد."
            )
            return

        course_table.insert(
            "",
            "end",
            values=(unit, grade)
        )

        grade_entry.delete(0, "end")
        unit_entry.delete(0, "end")
        grade_entry.focus()

    except ValueError:
        messagebox.showerror(
            "خطا",
            "لطفاً نمره و تعداد واحد را به‌درستی وارد کنید."
        )


# ==================================================
#  حذف نمره انتخاب شده
# ==================================================

def delete_grade():

    selected = course_table.selection()

    if not selected:
        messagebox.showwarning(
            "توجه",
            "ابتدا یک نمره از جدول انتخاب کنید."
        )
        return

    for item in selected:
        course_table.delete(item)


# ==================================================
#  ثبت دانشجو
# ==================================================

def add_student():

    first = first_entry.get().strip()
    last = last_entry.get().strip()

    if not first or not last:
        messagebox.showwarning(
            "توجه",
            "نام و نام خانوادگی دانشجو را وارد کنید."
        )
        return

    grades = []

    for item in course_table.get_children():

        unit, grade = course_table.item(item, "values")

        grades.append(
            (float(grade), int(unit))
        )

    if not grades:
        messagebox.showwarning(
            "توجه",
            "برای دانشجو حداقل یک نمره ثبت کنید."
        )
        return

    average = calculate_average(grades)

    student = {
        "id": len(students) + 1,
        "first": first,
        "last": last,
        "grades": grades,
        "average": average
    }

    students.append(student)

    first_entry.delete(0, "end")
    last_entry.delete(0, "end")

    for item in course_table.get_children():
        course_table.delete(item)

    refresh_table()

    messagebox.showinfo(
        "ثبت موفق",
        f"دانشجو با موفقیت ثبت شد.\n\n"
        f"نام: {first} {last}\n"
        f"معدل: {average:.2f}"
    )


# ==================================================
#  نمایش اطلاعات در جدول اصلی
# ==================================================

def refresh_table(data=None):

    for item in student_table.get_children():
        student_table.delete(item)

    if data is None:
        data = students

    for student in data:

        student_table.insert(
            "",
            "end",
            iid=str(student["id"]),
            values=(
                f"{student['average']:.2f}",
                sum(unit for grade, unit in student["grades"]),
                student["last"],
                student["first"],
                student["id"]
            )
        )

    count_label.config(
        text=f"تعداد دانشجویان: {len(students)}"
    )


# ==================================================
#  مرتب سازی دانشجویان بر اساس معدل
# ==================================================

def sort_by_average():

    if not students:
        messagebox.showwarning(
            "توجه",
            "هنوز دانشجویی ثبت نشده است."
        )
        return

    # مرتب سازی از معدل بیشتر به کمتر
    sorted_students = sorted(
        students,
        key=lambda s: s["average"],
        reverse=True
    )

    refresh_table(sorted_students)

    show_report(
        "فهرست دانشجویان مرتب شده بر اساس معدل",
        sorted_students,
        "مرتب سازی نزولی: از بالاترین معدل به پایین ترین معدل"
    )


# ==================================================
#  نمایش بیشترین و کمترین معدل
# ==================================================

def show_max_min():

    if not students:
        messagebox.showwarning(
            "توجه",
            "هنوز دانشجویی ثبت نشده است."
        )
        return

    max_average = max(
        s["average"] for s in students
    )

    min_average = min(
        s["average"] for s in students
    )

    highest_students = [
        s for s in students
        if s["average"] == max_average
    ]

    lowest_students = [
        s for s in students
        if s["average"] == min_average
    ]

    report = tk.Toplevel(root)
    report.title("بیشترین و کمترین معدل")
    report.geometry("650x520")
    report.configure(bg=BG)

    tk.Label(
        report,
        text="گزارش بیشترین و کمترین معدل",
        font=("Tahoma", 16, "bold"),
        bg=DARK,
        fg=WHITE,
        pady=18
    ).pack(fill="x")

    # بیشترین معدل

    high_frame = tk.LabelFrame(
        report,
        text="بیشترین معدل",
        font=("Tahoma", 11, "bold"),
        bg=WHITE,
        padx=10,
        pady=10
    )

    high_frame.pack(fill="x", padx=20, pady=15)

    tk.Label(
        high_frame,
        text=f"معدل: {max_average:.2f}",
        font=("Tahoma", 13, "bold"),
        fg=GREEN,
        bg=WHITE
    ).pack(anchor="e")

    for s in highest_students:
        tk.Label(
            high_frame,
            text=f"{s['first']} {s['last']}",
            font=("Tahoma", 11),
            bg=WHITE
        ).pack(anchor="e", pady=3)

    # کمترین معدل

    low_frame = tk.LabelFrame(
        report,
        text="کمترین معدل",
        font=("Tahoma", 11, "bold"),
        bg=WHITE,
        padx=10,
        pady=10
    )

    low_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(
        low_frame,
        text=f"معدل: {min_average:.2f}",
        font=("Tahoma", 13, "bold"),
        fg=RED,
        bg=WHITE
    ).pack(anchor="e")

    for s in lowest_students:
        tk.Label(
            low_frame,
            text=f"{s['first']} {s['last']}",
            font=("Tahoma", 11),
            bg=WHITE
        ).pack(anchor="e", pady=3)


# ==================================================
#  نمایش معدل هر دانشجو
# ==================================================

def show_student_average():

    selected = student_table.selection()

    if not selected:
        messagebox.showwarning(
            "توجه",
            "ابتدا دانشجو را از جدول انتخاب کنید."
        )
        return

    student_id = int(selected[0])

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return

    report = tk.Toplevel(root)
    report.title("کارنامه دانشجو")
    report.geometry("500x520")
    report.configure(bg=BG)

    tk.Label(
        report,
        text="کارنامه تحصیلی دانشجو",
        font=("Tahoma", 16, "bold"),
        bg=DARK,
        fg=WHITE,
        pady=18
    ).pack(fill="x")

    tk.Label(
        report,
        text=f"نام: {student['first']}",
        font=("Tahoma", 12),
        bg=BG
    ).pack(anchor="e", padx=25, pady=8)

    tk.Label(
        report,
        text=f"نام خانوادگی: {student['last']}",
        font=("Tahoma", 12),
        bg=BG
    ).pack(anchor="e", padx=25, pady=8)

    # جدول نمرات دانشجو

    frame = tk.Frame(report, bg=WHITE)
    frame.pack(fill="both", expand=True, padx=20, pady=15)

    grade_report = ttk.Treeview(
        frame,
        columns=("unit", "grade"),
        show="headings",
        height=8
    )

    grade_report.heading("unit", text="تعداد واحد")
    grade_report.heading("grade", text="نمره")

    grade_report.column("unit", anchor="center", width=150)
    grade_report.column("grade", anchor="center", width=150)

    grade_report.pack(fill="both", expand=True)

    for grade, unit in student["grades"]:
        grade_report.insert(
            "",
            "end",
            values=(unit, grade)
        )

    total_units = sum(
        unit for grade, unit in student["grades"]
    )

    tk.Label(
        report,
        text=f"مجموع واحدها: {total_units}",
        font=("Tahoma", 11),
        bg=BG
    ).pack(pady=5)

    tk.Label(
        report,
        text=f"معدل کل: {student['average']:.2f}",
        font=("Tahoma", 16, "bold"),
        fg=GREEN,
        bg=BG
    ).pack(pady=12)


# ==================================================
#  نمایش لیست دانشجویان مشروط
# ==================================================

def show_probation():

    if not students:
        messagebox.showwarning(
            "توجه",
            "هنوز دانشجویی ثبت نشده است."
        )
        return

    try:
        limit = float(probation_entry.get())

        if not 0 <= limit <= 20:
            raise ValueError

    except ValueError:
        messagebox.showerror(
            "خطا",
            "حداقل معدل باید عددی بین صفر تا ۲۰ باشد."
        )
        return

    probation_students = [
        s for s in students
        if s["average"] < limit
    ]

    refresh_table(probation_students)

    show_report(
        "فهرست دانشجویان مشروط",
        probation_students,
        f"دانشجویان با معدل کمتر از {limit:.2f} | "
        f"تعداد: {len(probation_students)}"
    )


# ==================================================
#  نمایش همه دانشجویان
# ==================================================

def show_all():

    refresh_table(students)


# ==================================================
#  پنجره گزارش عمومی
# ==================================================

def show_report(title, data, description):

    report = tk.Toplevel(root)
    report.title(title)
    report.geometry("850x550")
    report.configure(bg=BG)

    tk.Label(
        report,
        text=title,
        font=("Tahoma", 16, "bold"),
        bg=DARK,
        fg=WHITE,
        pady=18
    ).pack(fill="x")

    tk.Label(
        report,
        text=description,
        font=("Tahoma", 10),
        bg=BG,
        fg=DARK,
        pady=12
    ).pack(fill="x")

    frame = tk.Frame(report, bg=WHITE)
    frame.pack(fill="both", expand=True, padx=20, pady=10)

    report_table = ttk.Treeview(
        frame,
        columns=("average", "units", "last", "first", "number"),
        show="headings",
        height=12
    )

    report_table.heading("number", text="ردیف")
    report_table.heading("first", text="نام")
    report_table.heading("last", text="نام خانوادگی")
    report_table.heading("units", text="مجموع واحد")
    report_table.heading("average", text="معدل")

    report_table.column("number", width=65, anchor="center")
    report_table.column("first", width=150, anchor="center")
    report_table.column("last", width=170, anchor="center")
    report_table.column("units", width=130, anchor="center")
    report_table.column("average", width=130, anchor="center")

    report_table.pack(fill="both", expand=True)

    for index, student in enumerate(data, 1):

        report_table.insert(
            "",
            "end",
            values=(
                f"{student['average']:.2f}",
                sum(unit for grade, unit in student["grades"]),
                student["last"],
                student["first"],
                index
            )
        )

    if not data:
        tk.Label(
            report,
            text="هیچ دانشجویی برای نمایش وجود ندارد.",
            font=("Tahoma", 12),
            fg=RED,
            bg=BG
        ).pack(pady=10)

    tk.Button(
        report,
        text="بستن پنجره",
        command=report.destroy,
        bg=DARK,
        fg=WHITE,
        font=("Tahoma", 10, "bold"),
        relief="flat",
        padx=20,
        pady=8
    ).pack(pady=12)


# ==================================================
#  تنظیمات ظاهری جدول ها
# ==================================================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    font=("Tahoma", 10),
    rowheight=32,
    background=WHITE,
    foreground=DARK,
    fieldbackground=WHITE
)

style.configure(
    "Treeview.Heading",
    font=("Tahoma", 10, "bold"),
    background="#DCE7F5",
    foreground=DARK,
    padding=8
)

style.map(
    "Treeview",
    background=[("selected", "#BDD5F2")],
    foreground=[("selected", DARK)]
)


# ==================================================
#  سربرگ برنامه
# ==================================================

header = tk.Frame(root, bg=DARK, height=85)
header.pack(fill="x")

tk.Label(
    header,
    text="سیستم مدیریت معدل دانشجویان",
    font=("Tahoma", 21, "bold"),
    bg=DARK,
    fg=WHITE
).pack(pady=22)


# ==================================================
#  فرم اطلاعات دانشجو
# ==================================================

form = tk.LabelFrame(
    root,
    text="اطلاعات دانشجو",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=15,
    pady=12
)

form.pack(fill="x", padx=25, pady=12)

form.grid_columnconfigure(0, weight=1)
form.grid_columnconfigure(2, weight=1)

tk.Label(
    form,
    text="نام:",
    font=("Tahoma", 11),
    bg=WHITE
).grid(row=0, column=3, padx=8, pady=10, sticky="e")

first_entry = tk.Entry(
    form,
    font=("Tahoma", 11),
    justify="right",
    width=25
)
first_entry.grid(row=0, column=2, padx=8, sticky="ew")

tk.Label(
    form,
    text="نام خانوادگی:",
    font=("Tahoma", 11),
    bg=WHITE
).grid(row=0, column=1, padx=8, sticky="e")

last_entry = tk.Entry(
    form,
    font=("Tahoma", 11),
    justify="right",
    width=25
)
last_entry.grid(row=0, column=0, padx=8, sticky="ew")


# ==================================================
#  فرم نمرات و تعداد واحد
# ==================================================

grade_frame = tk.LabelFrame(
    root,
    text="ثبت نمرات و تعداد واحد",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=15,
    pady=12
)

grade_frame.pack(fill="x", padx=25, pady=5)

input_row = tk.Frame(grade_frame, bg=WHITE)
input_row.pack(fill="x", pady=10)

# از راست به چپ: نمره، کادر نمره، تعداد واحد، کادر واحد

tk.Label(
    input_row,
    text="نمره:",
    font=("Tahoma", 10),
    bg=WHITE
).pack(side="right", padx=8)

grade_entry = tk.Entry(
    input_row,
    width=15,
    justify="right",
    font=("Tahoma", 11)
)
grade_entry.pack(side="right", padx=8)

tk.Label(
    input_row,
    text="تعداد واحد:",
    font=("Tahoma", 10),
    bg=WHITE
).pack(side="right", padx=8)

unit_entry = tk.Entry(
    input_row,
    width=15,
    justify="right",
    font=("Tahoma", 11)
)
unit_entry.pack(side="right", padx=8)


# دکمه های نمرات

button_row = tk.Frame(grade_frame, bg=WHITE)
button_row.pack(fill="x", pady=8)

tk.Button(
    button_row,
    text="افزودن نمره +",
    command=add_grade,
    bg=BLUE,
    fg=WHITE,
    font=("Tahoma", 10, "bold"),
    relief="flat",
    padx=15,
    pady=7
).pack(side="right", padx=8)

tk.Button(
    button_row,
    text="حذف نمره انتخاب شده",
    command=delete_grade,
    bg=RED,
    fg=WHITE,
    font=("Tahoma", 9, "bold"),
    relief="flat",
    padx=12,
    pady=7
).pack(side="right", padx=8)


# جدول نمرات

course_table = ttk.Treeview(
    grade_frame,
    columns=("unit", "grade"),
    show="headings",
    height=4
)

course_table.heading("unit", text="تعداد واحد")
course_table.heading("grade", text="نمره")

course_table.column("unit", width=180, anchor="center")
course_table.column("grade", width=180, anchor="center")

course_table.pack(fill="x", pady=5)


# ==================================================
#  ثبت دانشجو
# ==================================================

tk.Button(
    root,
    text="ثبت اطلاعات دانشجو",
    command=add_student,
    bg=GREEN,
    fg=WHITE,
    font=("Tahoma", 12, "bold"),
    relief="flat",
    padx=35,
    pady=10
).pack(pady=12)


# ==================================================
#  جدول اصلی دانشجویان
# ==================================================

table_frame = tk.LabelFrame(
    root,
    text="فهرست دانشجویان و معدل ها",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=12,
    pady=10
)


# ترتیب از راست به چپ:
# ردیف، نام، نام خانوادگی، مجموع واحد، معدل

student_table = ttk.Treeview(
    table_frame,
    columns=("average", "units", "last", "first", "number"),
    show="headings",
    height=7
)

student_table.heading("number", text="ردیف")
student_table.heading("first", text="نام")
student_table.heading("last", text="نام خانوادگی")
student_table.heading("units", text="مجموع واحد")
student_table.heading("average", text="معدل")

student_table.column("number", width=65, anchor="center")
student_table.column("first", width=170, anchor="center")
student_table.column("last", width=190, anchor="center")
student_table.column("units", width=130, anchor="center")
student_table.column("average", width=130, anchor="center")

student_table.pack(fill="both", expand=True)


# تعداد دانشجویان

count_label = tk.Label(
    table_frame,
    text="تعداد دانشجویان: ۰",
    font=("Tahoma", 10, "bold"),
    bg=WHITE,
    fg=DARK
)

count_label.pack(anchor="e", pady=5)


# ==================================================
#  بخش عملیات و گزارش گیری
# ==================================================

operation = tk.LabelFrame(
    root,
    text="عملیات و گزارش گیری",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=12,
    pady=12
)

operation.pack(fill="x", padx=25, pady=8)

buttons = [
    ("مرتب سازی بر اساس معدل", sort_by_average, BLUE),
    ("بیشترین و کمترین معدل", show_max_min, GREEN),
    ("معدل هر دانشجو", show_student_average, PURPLE),
    ("لیست دانشجویان مشروط", show_probation, RED),
    ("نمایش همه دانشجویان", show_all, DARK)
]

# قرارگیری دکمه ها از راست به چپ

for i, (title, command, color) in enumerate(buttons):

    tk.Button(
        operation,
        text=title,
        command=command,
        bg=color,
        fg=WHITE,
        font=("Tahoma", 9, "bold"),
        relief="flat",
        padx=10,
        pady=8
    ).grid(
        row=0,
        column=4-i,
        padx=5,
        pady=5
    )


# ==================================================
#  تنظیم معدل مشروطی
# ==================================================

tk.Label(
    operation,
    text="حداقل معدل برای مشروط نشدن:",
    font=("Tahoma", 10),
    bg=WHITE
).grid(
    row=1,
    column=4,
    padx=8,
    pady=12,
    sticky="e"
)

probation_entry = tk.Entry(
    operation,
    width=10,
    justify="center",
    font=("Tahoma", 11)
)

probation_entry.insert(0, "12")

probation_entry.grid(
    row=1,
    column=3,
    padx=8,
    pady=12
)

# نمایش جدول بعد از بخش عملیات
table_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=8
)
# ==================================================
#  اجرای برنامه
# ==================================================

root.mainloop()
