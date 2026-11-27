
import tkinter as tk
from tkinter import ttk, messagebox
from database import connect_db


def open_denominations_window(parent):
    window = tk.Toplevel(parent)
    window.title("Manage Denominations")
    window.geometry("650x550")
    window.configure(bg="#f0f0f0")
    window.resizable(False, False)

    tk.Label(
        window,
        text="MANAGE DENOMINATIONS",
        font=("Arial", 20, "bold"),
        bg="#f0f0f0",
        fg="#263238"
    ).pack(pady=25)

    tk.Label(
        window,
        text="Update the available quantity of coins and banknotes.",
        font=("Arial", 11),
        bg="#f0f0f0"
    ).pack(pady=5)

    table_frame = tk.Frame(window, bg="#f0f0f0")
    table_frame.pack(pady=20, padx=30, fill="x")

    headers = ["Denomination", "Type", "Current Quantity", "New Quantity"]

    for column, heading in enumerate(headers):
        tk.Label(
            table_frame,
            text=heading,
            font=("Arial", 10, "bold"),
            bg="#263238",
            fg="white",
            width=16,
            pady=10
        ).grid(row=0, column=column, padx=2, pady=2)

    quantity_entries = {}

    def load_denominations():
        for widget in table_frame.grid_slaves():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()

        quantity_entries.clear()

        try:
            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    d.id,
                    d.value,
                    d.money_type,
                    ci.quantity
                FROM machine_denomination AS d
                INNER JOIN machine_cashinventory AS ci
                    ON d.id = ci.denomination_id
                ORDER BY d.value ASC
            """)

            records = cursor.fetchall()

            for row, record in enumerate(records, start=1):
                denomination_id = int(record[0])
                value = record[1]
                money_type = str(record[2]).strip()
                current_quantity = int(record[3])

                tk.Label(
                    table_frame,
                    text=f"Rs {value}",
                    bg="#f0f0f0",
                    font=("Arial", 10)
                ).grid(row=row, column=0, pady=8)

                tk.Label(
                    table_frame,
                    text=money_type,
                    bg="#f0f0f0",
                    font=("Arial", 10)
                ).grid(row=row, column=1, pady=8)

                tk.Label(
                    table_frame,
                    text=str(current_quantity),
                    bg="#f0f0f0",
                    font=("Arial", 10)
                ).grid(row=row, column=2, pady=8)

                entry = tk.Entry(
                    table_frame,
                    width=12,
                    justify="center",
                    font=("Arial", 10)
                )
                entry.insert(0, str(current_quantity))
                entry.grid(row=row, column=3, pady=5)

                quantity_entries[denomination_id] = entry

            conn.close()

        except Exception as e:
            messagebox.showerror(
                "Database Error",
                f"Could not load denominations:\n{e}",
                parent=window
            )

    def update_inventory():
        new_quantities = {}

        try:
            for denomination_id, entry in quantity_entries.items():
                value = entry.get().strip()

                if not value.isdigit():
                    raise ValueError(
                        "Quantities must be whole numbers and cannot be negative."
                    )

                new_quantities[denomination_id] = int(value)

            conn = connect_db()
            cursor = conn.cursor()

            for denomination_id, quantity in new_quantities.items():
                cursor.execute("""
                    UPDATE machine_cashinventory
                    SET quantity = ?
                    WHERE denomination_id = ?
                """, (quantity, denomination_id))

                if cursor.rowcount != 1:
                    raise ValueError(
                        f"Could not update denomination ID {denomination_id}."
                    )

            conn.commit()
            conn.close()

            messagebox.showinfo(
                "Success",
                "Cash inventory updated successfully!",
                parent=window
            )

            load_denominations()

        except ValueError as e:
            messagebox.showwarning(
                "Invalid Quantity",
                str(e),
                parent=window
            )

        except Exception as e:
            if 'conn' in locals():
                conn.rollback()
                conn.close()

            messagebox.showerror(
                "Database Error",
                f"Could not update inventory:\n{e}",
                parent=window
            )

    tk.Button(
        window,
        text="UPDATE INVENTORY",
        font=("Arial", 12, "bold"),
        bg="#263238",
        fg="white",
        width=25,
        height=2,
        command=update_inventory
    ).pack(pady=20)

    load_denominations()
