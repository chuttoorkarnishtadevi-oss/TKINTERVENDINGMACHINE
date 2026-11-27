
import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db


def open_purchase_logs_window(parent):

    window = tk.Toplevel(parent)
    window.title("Purchase Logs - Ebene Campus")
    window.geometry("1100x600")
    window.configure(bg="#F2F2F2")
    window.resizable(True, True)

    # Heading
    tk.Label(
        window,
        text="PURCHASE TRANSACTION LOGS",
        font=("Arial", 20, "bold"),
        bg="#263238",
        fg="white",
        pady=20
    ).pack(fill="x")

    tk.Label(
        window,
        text="View all completed vending machine transactions.",
        font=("Arial", 11),
        bg="#F2F2F2"
    ).pack(pady=10)

    # Table frame
    table_frame = tk.Frame(window, bg="#F2F2F2")
    table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    columns = (
        "transaction_id",
        "date_time",
        "product_id",
        "product_name",
        "quantity",
        "amount_paid",
        "change_returned"
    )

    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    # Column headings
    tree.heading("transaction_id", text="Transaction ID")
    tree.heading("date_time", text="Date & Time")
    tree.heading("product_id", text="Product ID")
    tree.heading("product_name", text="Product Name")
    tree.heading("quantity", text="Quantity")
    tree.heading("amount_paid", text="Amount Paid")
    tree.heading("change_returned", text="Change Returned")

    # Column widths
    tree.column("transaction_id", width=100, anchor="center")
    tree.column("date_time", width=180, anchor="center")
    tree.column("product_id", width=90, anchor="center")
    tree.column("product_name", width=180, anchor="center")
    tree.column("quantity", width=80, anchor="center")
    tree.column("amount_paid", width=120, anchor="center")
    tree.column("change_returned", width=130, anchor="center")

    # Scrollbars
    vertical_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=tree.yview
    )

    horizontal_scrollbar = ttk.Scrollbar(
        table_frame,
        orient="horizontal",
        command=tree.xview
    )

    tree.configure(
        yscrollcommand=vertical_scrollbar.set,
        xscrollcommand=horizontal_scrollbar.set
    )

    vertical_scrollbar.pack(side="right", fill="y")
    horizontal_scrollbar.pack(side="bottom", fill="x")
    tree.pack(fill="both", expand=True)

    # Load purchase records
    def load_purchase_logs():

        for item in tree.get_children():
            tree.delete(item)

        conn = None

        try:
            conn = connect_db()
            cursor = conn.cursor()


            cursor.execute("""
                SELECT
                    p.id,
                    CONVERT(VARCHAR(34), p.date_time, 127),
                    p.product_id,
                    m.name,
                    p.quantity,
                    p.amount_paid,
                    p.change_returned
                FROM machine_purchaselog AS p
                LEFT JOIN machine_product AS m
                    ON p.product_id = m.id
                ORDER BY p.id DESC
            """)

            records = cursor.fetchall()

            for record in records:
                tree.insert(
                    "",
                    "end",
                    values=(
                        record[0],
                        record[1],
                        record[2],
                        record[3] if record[3] else "Product unavailable",
                        record[4],
                        f"Rs {record[5]:.2f}",
                        f"Rs {record[6]:.2f}"
                    )
                )

            count_label.config(
                text=f"Total Transactions: {len(records)}"
            )

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Could not load purchase logs:\n{e}",
                parent=window
            )

        finally:
            if conn is not None:
                conn.close()

    # Bottom section
    bottom_frame = tk.Frame(window, bg="#F2F2F2")
    bottom_frame.pack(fill="x", padx=20, pady=15)

    count_label = tk.Label(
        bottom_frame,
        text="Total Transactions: 0",
        font=("Arial", 11, "bold"),
        bg="#F2F2F2",
        fg="#263238"
    )
    count_label.pack(side="left")

    tk.Button(
        bottom_frame,
        text="REFRESH LOGS",
        font=("Arial", 11, "bold"),
        bg="#263238",
        fg="white",
        padx=20,
        pady=8,
        command=load_purchase_logs
    ).pack(side="right")

    # Load records when window opens
    load_purchase_logs()
