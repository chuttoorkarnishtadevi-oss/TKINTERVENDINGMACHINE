from admin_products import open_products_window
from tkinter import *
from tkinter import messagebox
from admin_denominations import open_denominations_window
from admin_purchase_logs import open_purchase_logs_window
# ==========================================
# 1. CREATE LOGIN WINDOW
# ==========================================

login_window = Tk()

login_window.title("Admin Login - Vending machine")
login_window.geometry("450x400")
login_window.configure(bg="#F2F2F2")
login_window.resizable(True, True)


# ==========================================
# 2. APPLICATION HEADING
# ==========================================

heading = Label(
    login_window,
    text="Vending Machine",
    font=("Arial", 22, "bold"),
    bg="#263238",
    fg="white",
    pady=15
)

heading.pack(fill=X)


# ==========================================
# 3. LOGIN FORM FRAME
# ==========================================

login_frame = Frame(
    login_window,
    bg="white",
    padx=30,
    pady=25,
    bd=2,
    relief=GROOVE
)

login_frame.pack(
    padx=30,
    pady=30,
    fill=BOTH,
    expand=True
)


# ==========================================
# 4. LOGIN TITLE
# ==========================================

title_label = Label(
    login_frame,
    text="ADMIN LOGIN",
    font=("Arial", 18, "bold"),
    bg="white",
    fg="#263238"
)

title_label.pack(pady=15)


# ==========================================
# 5. USERNAME
# ==========================================

username_label = Label(
    login_frame,
    text="Username:",
    font=("Arial", 12),
    bg="white"
)

username_label.pack(anchor=W, pady=5)


username_entry = Entry(
    login_frame,
    font=("Arial", 12),
    width=30
)

username_entry.pack(fill=X, pady=5)


# ==========================================
# 6. PASSWORD
# ==========================================

password_label = Label(
    login_frame,
    text="Password:",
    font=("Arial", 12),
    bg="white"
)

password_label.pack(anchor=W, pady=5)


password_entry = Entry(
    login_frame,
    font=("Arial", 12),
    width=30,
    show="*"
)

password_entry.pack(fill=X, pady=5)


# ==========================================
# 7. ADMIN DASHBOARD
# ==========================================

def open_admin_dashboard():

    # Hide the login window
    login_window.withdraw()

    # Create dashboard window
    dashboard = Toplevel(login_window)

    dashboard.title("Admin Dashboard - Ebene Campus")
    dashboard.geometry("1000x650")
    dashboard.configure(bg="#F2F2F2")
    dashboard.resizable(True, True)

    # Dashboard heading
    heading = Label(
        dashboard,
        text="ADMIN DASHBOARD",
        font=("Arial", 22, "bold"),
        bg="#263238",
        fg="white",
        pady=20
    )

    heading.pack(fill=X)

    # Welcome message
    welcome_label = Label(
        dashboard,
        text="Welcome, Administrator!",
        font=("Arial", 18, "bold"),
        bg="#F2F2F2",
        fg="#263238"
    )

    welcome_label.pack(pady=25)

    # Main dashboard frame
    menu_frame = Frame(
        dashboard,
        bg="#F2F2F2"
    )

    menu_frame.pack(
        fill=BOTH,
        expand=True,
        padx=40,
        pady=20
    )

    products_button = Button(
        menu_frame,
        text="MANAGE PRODUCTS",
        font=("Arial", 14, "bold"),
        bg="#263238",
        fg="white",
        width=25,
        height=3,
        command=lambda: open_products_window(dashboard)
    )

    products_button.pack(pady=15)

    denomination_button = Button(
        menu_frame,
        text="MANAGE DENOMINATIONS",
        font=("Arial", 14, "bold"),
        bg="#263238",
        fg="white",
        width=25,
        height=3,
        command=lambda: open_denominations_window(dashboard)
        
    )

    denomination_button.pack(pady=15)

    logs_button = Button(
        menu_frame,
        text="VIEW PURCHASE LOGS",
        font=("Arial", 14, "bold"),
        bg="#263238",
        fg="white",
        width=25,
        height=3,
        command=lambda: open_purchase_logs_window(dashboard)
    )

    logs_button.pack(pady=15)

    # Logout function
    def logout():

        dashboard.destroy()
        login_window.deiconify()

        username_entry.delete(0, END)
        password_entry.delete(0, END)
        message_label.config(text="")

    logout_button = Button(
        dashboard,
        text="LOGOUT",
        font=("Arial", 11, "bold"),
        bg="#B71C1C",
        fg="white",
        command=logout
    )

    logout_button.pack(pady=20)

    # Handle dashboard window close button
    dashboard.protocol("WM_DELETE_WINDOW", logout)


# ==========================================
# 7. LOGIN VALIDATION
# ==========================================

def login():

    username = username_entry.get()
    password = password_entry.get()

    if username == "" or password == "":

        message_label.config(
            text="Please enter username and password!",
            fg="red"
        )

    elif username == "admin" and password == "admin123":

        open_admin_dashboard()

    else:

        message_label.config(
            text="Invalid username or password!",
            fg="red"
        )


# ==========================================
# 8. LOGIN BUTTON
# ==========================================

login_button = Button(
    login_frame,
    text="LOGIN",
    font=("Arial", 12, "bold"),
    bg="#263238",
    fg="white",
    padx=20,
    pady=8,
    command=login
)

login_button.pack(pady=15)


# ==========================================
# 9. MESSAGE LABEL
# ==========================================

message_label = Label(
    login_frame,
    text="",
    font=("Arial", 10),
    bg="white"
)

message_label.pack(pady=5)


# ==========================================
# 10. RESET / CLEAR BUTTON
# ==========================================

def clear_fields():

    username_entry.delete(0, END)
    password_entry.delete(0, END)

    message_label.config(text="")


reset_button = Button(
    login_frame,
    text="CLEAR",
    font=("Arial", 10),
    command=clear_fields
)

reset_button.pack()


# ==========================================
# 11. PRESS ENTER TO LOGIN
# ==========================================

password_entry.bind(
    "<Return>",
    lambda event: login()
)


# ==========================================
# 12. RUN APPLICATION
# ==========================================

login_window.mainloop()
