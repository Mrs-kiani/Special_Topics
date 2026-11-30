
import tkinter as tk
import re
from tkinter import ttk, messagebox
from datetime import datetime
from collections import defaultdict

# ==================================================
# اطلاعات اصلی
# ==================================================

logins = []

BG = "#F1F4F9"
WHITE = "#FFFFFF"
DARK = "#26344A"
BLUE = "#3978C5"
GREEN = "#239B77"
RED = "#D9534F"
PURPLE = "#7656B5"
ORANGE = "#D88B32"


# ==================================================
# پنجره اصلی
# ==================================================

root = tk.Tk()
root.title("سیستم تحلیل ورود کاربران")
root.geometry("1150x850")
root.minsize(1000, 750)
root.configure(bg=BG)


# ==================================================
# تبدیل تاریخ و ساعت
# ==================================================

def validate_datetime(value):

    pattern = (
        r"\d{0,4}"
        r"(?:-\d{0,2}"
        r"(?:-\d{0,2}"
        r"(?: \d{0,2}"
        r"(?::\d{0,2}"
        r"(?::\d{0,2})?)?)?)?)?"
    )

    return re.fullmatch(pattern, value) is not None

def parse_login_time(value):

    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M"
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass

    raise ValueError(
        "فرمت تاریخ و ساعت صحیح نیست.\n"
        "مثال: 2026-12-01 14:30:00"
    )


# ==================================================
# ثبت ورود کاربر
# ==================================================

def add_login():

    username = username_entry.get().strip()
    time_text = time_entry.get().strip()

    if not username:
        messagebox.showwarning(
            "توجه",
            "نام کاربری را وارد کنید."
        )
        return

    try:
        login_time = parse_login_time(time_text)

    except ValueError as error:
        messagebox.showerror("خطا", str(error))
        return

    login = {
        "username": username,
        "time": login_time
    }

    logins.append(login)

    refresh_table()

    username_entry.delete(0, "end")
    time_entry.delete(0, "end")
    username_entry.focus()

    messagebox.showinfo(
        "ثبت موفق",
        f"ورود کاربر {username} ثبت شد."
    )


# ==================================================
# مرتب سازی ورودها
# ==================================================

def sorted_logins():

    return sorted(
        logins,
        key=lambda x: x["time"]
    )


# ==================================================
# گروه بندی اطلاعات بر اساس روز و کاربر
# ==================================================

def group_by_day():

    daily_data = defaultdict(
        lambda: defaultdict(list)
    )

    for login in logins:

        day = login["time"].date()
        username = login["username"]

        daily_data[day][username].append(
            login["time"]
        )

    # مرتب سازی زمان ورود هر کاربر
    for day in daily_data:
        for username in daily_data[day]:
            daily_data[day][username].sort()

    return daily_data


# ==================================================
# بروزرسانی جدول اصلی
# ==================================================

def refresh_table():

    for item in login_table.get_children():
        login_table.delete(item)

    data = sorted_logins()

    for index, login in enumerate(data, 1):

        login_table.insert(
            "",
            "end",
            values=(
                login["time"].strftime("%H:%M:%S"),
                login["time"].strftime("%Y-%m-%d"),
                login["username"],
                index
            )
        )

    count_label.config(
        text=f"تعداد کل ورودهای ثبت شده: {len(logins)}"
    )


# ==================================================
# ساخت پنجره گزارش
# ==================================================

def create_report_window(title, columns, headings, data):

    report = tk.Toplevel(root)
    report.title(title)
    report.geometry("950x600")
    report.configure(bg=BG)

    tk.Label(
        report,
        text=title,
        font=("Tahoma", 16, "bold"),
        bg=DARK,
        fg=WHITE,
        pady=18
    ).pack(fill="x")

    frame = tk.Frame(report, bg=WHITE)
    frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=15
    )

    table = ttk.Treeview(
        frame,
        columns=columns,
        show="headings",
        height=15
    )

    # ستون ها از راست به چپ
    for column, heading in zip(columns, headings):

        table.heading(column, text=heading)

        table.column(
            column,
            width=170,
            anchor="center"
        )

    table.pack(
        fill="both",
        expand=True
    )

    for row in data:
        table.insert("", "end", values=row)

    if not data:

        tk.Label(
            report,
            text="اطلاعاتی برای نمایش وجود ندارد.",
            font=("Tahoma", 12),
            bg=BG,
            fg=RED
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
    ).pack(pady=10)


# ==================================================
# گزارش اول: تعداد ورود هر کاربر در هر روز
# ==================================================

def show_daily_counts():

    if not logins:
        messagebox.showwarning(
            "توجه",
            "هنوز اطلاعاتی ثبت نشده است."
        )
        return

    daily_data = group_by_day()

    rows = []

    for day in sorted(daily_data):

        for username in sorted(daily_data[day]):

            times = daily_data[day][username]

            rows.append((
                len(times),
                username,
                day.strftime("%Y-%m-%d")
            ))

    create_report_window(
        "تعداد ورود روزانه کاربران",
        ("count", "username", "date"),
        ("تعداد ورود", "نام کاربری", "تاریخ"),
        rows
    )


# ==================================================
# گزارش دوم: کاربران منحصربه فرد هر روز
# ==================================================

def show_unique_users():

    if not logins:
        messagebox.showwarning(
            "توجه",
            "هنوز اطلاعاتی ثبت نشده است."
        )
        return

    daily_data = group_by_day()

    rows = []

    for day in sorted(daily_data):

        users = sorted(daily_data[day].keys())

        rows.append((
            ", ".join(users),
            len(users),
            day.strftime("%Y-%m-%d")
        ))

    create_report_window(
        "کاربران منحصربه فرد روزانه",
        ("users", "count", "date"),
        ("فهرست کاربران", "تعداد کاربران", "تاریخ"),
        rows
    )


# ==================================================
# گزارش سوم: کاربرانی که فقط یک بار وارد شده اند
# ==================================================

def show_once_users():

    if not logins:
        messagebox.showwarning(
            "توجه",
            "هنوز اطلاعاتی ثبت نشده است."
        )
        return

    daily_data = group_by_day()

    rows = []

    for day in sorted(daily_data):

        for username in sorted(daily_data[day]):

            times = daily_data[day][username]

            if len(times) == 1:

                rows.append((
                    times[0].strftime("%H:%M:%S"),
                    username,
                    day.strftime("%Y-%m-%d")
                ))

    create_report_window(
        "کاربرانی که فقط یک بار در روز وارد شده اند",
        ("time", "username", "date"),
        ("زمان ورود", "نام کاربری", "تاریخ"),
        rows
    )


# ==================================================
# تبدیل فاصله زمانی به متن خوانا
# ==================================================

def format_duration(delta):

    total_seconds = int(delta.total_seconds())

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60

    return (
        f"{hours} ساعت، "
        f"{minutes} دقیقه، "
        f"{seconds} ثانیه"
    )


# ==================================================
# گزارش چهارم: کاربران با بیش از سه ورود
# و فاصله زمانی بین ورودهای آنها
# ==================================================

def show_frequent_users():

    if not logins:
        messagebox.showwarning(
            "توجه",
            "هنوز اطلاعاتی ثبت نشده است."
        )
        return

    daily_data = group_by_day()

    rows = []

    for day in sorted(daily_data):

        for username in sorted(daily_data[day]):

            times = daily_data[day][username]

            # بیشتر از سه ورود یعنی حداقل چهار ورود
            if len(times) > 3:

                for i in range(len(times) - 1):

                    first_time = times[i]
                    second_time = times[i + 1]

                    difference = second_time - first_time

                    rows.append((
                        format_duration(difference),
                        second_time.strftime("%H:%M:%S"),
                        first_time.strftime("%H:%M:%S"),
                        username,
                        day.strftime("%Y-%m-%d")
                    ))

    create_report_window(
        "فاصله زمانی ورود کاربران پرتکرار",
        ("interval", "second", "first", "username", "date"),
        (
            "فاصله زمانی",
            "ورود دوم",
            "ورود اول",
            "نام کاربری",
            "تاریخ"
        ),
        rows
    )


# ==================================================
# حذف ورود انتخاب شده
# ==================================================

def delete_login():

    selected = login_table.selection()

    if not selected:
        messagebox.showwarning(
            "توجه",
            "ابتدا یک ورود را انتخاب کنید."
        )
        return

    values = login_table.item(
        selected[0],
        "values"
    )

    username = values[2]
    date_text = values[1]
    time_text = values[0]

    for login in logins:

        if (
            login["username"] == username
            and login["time"].strftime("%Y-%m-%d") == date_text
            and login["time"].strftime("%H:%M:%S") == time_text
        ):

            logins.remove(login)
            break

    refresh_table()


# ==================================================
# تنظیمات ظاهری جدول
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
# سربرگ
# ==================================================

header = tk.Frame(
    root,
    bg=DARK,
    height=85
)

header.pack(fill="x")

tk.Label(
    header,
    text="سیستم تحلیل ورود کاربران",
    font=("Tahoma", 21, "bold"),
    bg=DARK,
    fg=WHITE
).pack(pady=22)


# ==================================================
# فرم ثبت ورود
# ==================================================

form = tk.LabelFrame(
    root,
    text="ثبت اطلاعات ورود کاربران",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=15,
    pady=15
)

form.pack(
    fill="x",
    padx=25,
    pady=15
)

input_row = tk.Frame(
    form,
    bg=WHITE
)

input_row.pack(
    fill="x",
    pady=8
)

# نام کاربری

tk.Label(
    input_row,
    text="نام کاربری:",
    font=("Tahoma", 11),
    bg=WHITE
).pack(side="right", padx=8)

username_entry = tk.Entry(
    input_row,
    width=25,
    font=("Tahoma", 11),
    justify="right"
)

username_entry.pack(side="right", padx=8)

# زمان ورود

tk.Label(
    input_row,
    text="تاریخ و ساعت ورود:",
    font=("Tahoma", 11),
    bg=WHITE
).pack(side="right", padx=8)

# اعتبارسنجی هنگام تایپ
validate_command = (
    root.register(validate_datetime),
    "%P"
)

time_entry = tk.Entry(
    input_row,
    width=25,
    font=("Tahoma", 11),
    justify="center",
    validate="key",
    validatecommand=validate_command
)

time_entry.pack(side="right", padx=8)

# تاریخ و ساعت پیش فرض فعلی
time_entry.insert(
    0,
    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
)


# راهنمای تاریخ

tk.Label(
    form,
    text="فرمت تاریخ: YYYY-MM-DD HH:MM:SS",
    font=("Tahoma", 9),
    bg=WHITE,
    fg="#777777"
).pack(anchor="e", padx=8)


# دکمه ثبت ورود

tk.Button(
    form,
    text="ثبت ورود کاربر +",
    command=add_login,
    bg=GREEN,
    fg=WHITE,
    font=("Tahoma", 11, "bold"),
    relief="flat",
    padx=25,
    pady=9
).pack(anchor="e", padx=8, pady=10)


# ==================================================
# بخش گزارش گیری
# ==================================================

operation = tk.LabelFrame(
    root,
    text="گزارش گیری و تحلیل اطلاعات",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=12,
    pady=12
)

operation.pack(
    fill="x",
    padx=25,
    pady=8
)

buttons = [
    (
        "تعداد ورود هر کاربر در روز",
        show_daily_counts,
        BLUE
    ),
    (
        "کاربران منحصربه فرد هر روز",
        show_unique_users,
        GREEN
    ),
    (
        "کاربران با یک بار ورود",
        show_once_users,
        PURPLE
    ),
    (
        "کاربران با بیش از ۳ ورود و فاصله ها",
        show_frequent_users,
        ORANGE
    )
]

for i, (title, command, color) in enumerate(buttons):

    tk.Button(
        operation,
        text=title,
        command=command,
        bg=color,
        fg=WHITE,
        font=("Tahoma", 9, "bold"),
        relief="flat",
        padx=12,
        pady=10
    ).grid(
        row=0,
        column=3-i,
        padx=6,
        pady=6,
        sticky="ew"
    )


# ==================================================
# جدول اصلی ورودها
# ==================================================

table_frame = tk.LabelFrame(
    root,
    text="فهرست تمام ورودهای ثبت شده",
    font=("Tahoma", 12, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=12,
    pady=10
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)

login_table = ttk.Treeview(
    table_frame,
    columns=("time", "date", "username", "number"),
    show="headings",
    height=10
)

# ترتیب ستون ها از راست به چپ

login_table.heading("number", text="ردیف")
login_table.heading("username", text="نام کاربری")
login_table.heading("date", text="تاریخ ورود")
login_table.heading("time", text="ساعت ورود")

login_table.column("number", width=80, anchor="center")
login_table.column("username", width=220, anchor="center")
login_table.column("date", width=220, anchor="center")
login_table.column("time", width=220, anchor="center")

login_table.pack(
    fill="both",
    expand=True
)


# ==================================================
# تعداد ورودها و حذف
# ==================================================

bottom_frame = tk.Frame(
    table_frame,
    bg=WHITE
)

bottom_frame.pack(
    fill="x",
    pady=8
)

count_label = tk.Label(
    bottom_frame,
    text="تعداد کل ورودهای ثبت شده: ۰",
    font=("Tahoma", 10, "bold"),
    bg=WHITE,
    fg=DARK
)

count_label.pack(side="right", padx=8)

tk.Button(
    bottom_frame,
    text="حذف ورود انتخاب شده",
    command=delete_login,
    bg=RED,
    fg=WHITE,
    font=("Tahoma", 9, "bold"),
    relief="flat",
    padx=12,
    pady=6
).pack(side="left", padx=8)


# ==================================================
# اجرای برنامه
# ==================================================

root.mainloop()
