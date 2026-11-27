from tkinter import *
from tkinter import ttk, messagebox
from decimal import Decimal
from PIL import Image, ImageTk
import os

from database import connect_db
from purchase_log import process_purchase
from purchase_log import process_purchase

# Product image folder
PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
IMAGES_FOLDER = os.path.join(PROJECT_FOLDER, "images")

# Keep image references alive for Tkinter
product_images = []

# ==========================================
# 1. MAIN WINDOW
# ==========================================

root = Tk()

root.title("Ebene Campus Vending Machine")
root.geometry("1000x750")
root.configure(bg="#F2F2F2")
root.resizable(True, True)


# ==========================================
# 2. FIXED HEADING
# ==========================================

heading = Label(
    root,
    text="VENDING MACHINE",
    font=("Arial", 24, "bold"),
    bg="#263238",
    fg="white",
    pady=20
)

heading.pack(fill=X)


# ==========================================
# 3. SCROLLABLE AREA
# ==========================================

main_frame = Frame(root, bg="#F2F2F2")
main_frame.pack(fill=BOTH, expand=True)

canvas = Canvas(
    main_frame,
    bg="#F2F2F2",
    highlightthickness=0
)

scrollbar = ttk.Scrollbar(
    main_frame,
    orient=VERTICAL,
    command=canvas.yview
)

canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side=RIGHT, fill=Y)
canvas.pack(side=LEFT, fill=BOTH, expand=True)

content_frame = Frame(canvas, bg="#F2F2F2")

canvas_window = canvas.create_window(
    (0, 0),
    window=content_frame,
    anchor="nw"
)


def update_scroll_region(event=None):
    canvas.configure(scrollregion=canvas.bbox("all"))


def resize_content(event):
    canvas.itemconfig(canvas_window, width=event.width)


content_frame.bind("<Configure>", update_scroll_region)
canvas.bind("<Configure>", resize_content)


def mouse_wheel(event):
    canvas.yview_scroll(
        int(-1 * (event.delta / 120)),
        "units"
    )


def enable_mouse_wheel(event):
    canvas.bind_all("<MouseWheel>", mouse_wheel)


def disable_mouse_wheel(event):
    canvas.unbind_all("<MouseWheel>")


canvas.bind("<Enter>", enable_mouse_wheel)
canvas.bind("<Leave>", disable_mouse_wheel)


# ==========================================
# 4. VARIABLES
# ==========================================

selected_product = None

denomination_variables = {}

product_id_var = StringVar()
quantity_var = StringVar(value="1")


# ==========================================
# 5. PRODUCT CATALOGUE
# ==========================================

cakes_frame = Frame(
    content_frame,
    bg="white",
    bd=2,
    relief=GROOVE
)

cakes_frame.pack(
    fill=X,
    padx=20,
    pady=10
)

Label(
    cakes_frame,
    text="CAKES",
    font=("Arial", 18, "bold"),
    bg="white",
    fg="#263238"
).pack(pady=10)

cakes_products_frame = Frame(
    cakes_frame,
    bg="white"
)

cakes_products_frame.pack(fill=X)


drinks_frame = Frame(
    content_frame,
    bg="white",
    bd=2,
    relief=GROOVE
)

drinks_frame.pack(
    fill=X,
    padx=20,
    pady=10
)

Label(
    drinks_frame,
    text="SOFT DRINKS",
    font=("Arial", 18, "bold"),
    bg="white",
    fg="#263238"
).pack(pady=10)

drinks_products_frame = Frame(
    drinks_frame,
    bg="white"
)

drinks_products_frame.pack(fill=X)


# ==========================================
# 6. CREATE PRODUCT CARDS
# ==========================================


def create_product_card(parent, product):

    product_id = product[0]
    name = product[1]
    price = product[3]
    stock = product[4]
    image_name = product[5]

    card = Frame(
        parent,
        bg="#ECEFF1",
        bd=1,
        relief=SOLID,
        padx=15,
        pady=10
    )

    card.pack(
        side=LEFT,
        padx=10,
        pady=10
    )

    # Product ID
    Label(
        card,
        text=f"Product ID: {product_id}",
        bg="#ECEFF1",
        font=("Arial", 10)
    ).pack(pady=4)

    # Product image
    image_path = os.path.join(IMAGES_FOLDER, image_name)

    try:
        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image.thumbnail((140, 110), Image.Resampling.LANCZOS)

            photo = ImageTk.PhotoImage(image)

        image_label = Label(
            card,
            image=photo,
            bg="#ECEFF1"
        )

        image_label.image = photo
        image_label.pack(pady=5)

        # Keep reference alive
        product_images.append(photo)

    except Exception as e:

        Label(
            card,
            text="Image unavailable",
            bg="#ECEFF1",
            fg="red",
            width=18,
            height=6
        ).pack(pady=5)

        print(f"Could not load image for {name}: {e}")

    # Product name
    Label(
        card,
        text=name,
        bg="#ECEFF1",
        font=("Arial", 13, "bold")
    ).pack(pady=4)

    # Product price
    Label(
        card,
        text=f"Rs {Decimal(str(price)):.2f}",
        bg="#ECEFF1",
        fg="#1565C0",
        font=("Arial", 12)
    ).pack(pady=4)

    # Available stock
    Label(
        card,
        text=f"Available: {stock}",
        bg="#ECEFF1",
        font=("Arial", 10)
    ).pack(pady=4)


# ==========================================
# 7. LOAD PRODUCTS FROM DATABASE
# ==========================================

def load_products():

    conn = None

    try:

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, category, price, quantity, image
            FROM machine_product
            ORDER BY id
        """)

        records = cursor.fetchall()
        product_images.clear()

        # Remove old product cards
        for widget in cakes_products_frame.winfo_children():
            widget.destroy()

        for widget in drinks_products_frame.winfo_children():
            widget.destroy()

        cake_count = 0
        drink_count = 0

        # Display products by category
        for product in records:

            category = str(product[2]).strip().lower()

            if category == "cake":

                create_product_card(
                    cakes_products_frame,
                    product
                )

                cake_count += 1

            elif category == "soft drink":

                create_product_card(
                    drinks_products_frame,
                    product
                )

                drink_count += 1

        if cake_count == 0:
            Label(
                cakes_products_frame,
                text="No cakes available",
                bg="white"
            ).pack(pady=10)

        if drink_count == 0:
            Label(
                drinks_products_frame,
                text="No soft drinks available",
                bg="white"
            ).pack(pady=10)

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            f"Could not load products:\n{e}",
            parent=root
        )

    finally:

        if conn is not None:
            conn.close()


# ==========================================
# 8. PRODUCT SELECTION SECTION
# ==========================================

selection_frame = Frame(
    content_frame,
    bg="#CFD8DC",
    bd=2,
    relief=GROOVE
)

selection_frame.pack(
    fill=X,
    padx=20,
    pady=10
)

Label(
    selection_frame,
    text="PRODUCT SELECTION",
    font=("Arial", 16, "bold"),
    bg="#CFD8DC"
).pack(pady=10)


# Product ID input

id_frame = Frame(
    selection_frame,
    bg="#CFD8DC"
)

id_frame.pack(pady=5)

Label(
    id_frame,
    text="Enter Product ID:",
    bg="#CFD8DC"
).pack(side=LEFT, padx=5)

Entry(
    id_frame,
    textvariable=product_id_var,
    width=12
).pack(side=LEFT, padx=5)


# Quantity input

quantity_frame = Frame(
    selection_frame,
    bg="#CFD8DC"
)

quantity_frame.pack(pady=5)

Label(
    quantity_frame,
    text="Quantity:",
    bg="#CFD8DC"
).pack(side=LEFT, padx=5)

Entry(
    quantity_frame,
    textvariable=quantity_var,
    width=8
).pack(side=LEFT, padx=5)


# Product information

product_info_label = Label(
    selection_frame,
    text="Enter a Product ID to begin.",
    font=("Arial", 11),
    bg="#CFD8DC"
)

product_info_label.pack(pady=5)


total_label = Label(
    selection_frame,
    text="Total: Rs 0.00",
    font=("Arial", 14, "bold"),
    fg="#1565C0",
    bg="#CFD8DC"
)

total_label.pack(pady=8)


# ==========================================
# 9. PAYMENT SECTION
# ==========================================

payment_frame = Frame(
    content_frame,
    bg="#ECEFF1",
    bd=2,
    relief=GROOVE
)

payment_frame.pack(
    fill=X,
    padx=20,
    pady=10
)

Label(
    payment_frame,
    text="PAYMENT SECTION",
    font=("Arial", 16, "bold"),
    bg="#ECEFF1"
).pack(pady=10)

Label(
    payment_frame,
    text="Insert coins and banknotes using the buttons:",
    bg="#ECEFF1",
    font=("Arial", 10)
).pack(pady=5)


denominations_frame = Frame(
    payment_frame,
    bg="#ECEFF1"
)

denominations_frame.pack(pady=5)


# ==========================================
# 10. PAYMENT CALCULATION DISPLAY
# ==========================================

inserted_label = Label(
    payment_frame,
    text="Total Inserted: Rs 0.00",
    font=("Arial", 12, "bold"),
    bg="#ECEFF1"
)

inserted_label.pack(pady=5)


balance_label = Label(
    payment_frame,
    text="Remaining Balance: Rs 0.00",
    font=("Arial", 12, "bold"),
    fg="#C62828",
    bg="#ECEFF1"
)

balance_label.pack(pady=5)


payment_status_label = Label(
    payment_frame,
    text="Please check a product first.",
    font=("Arial", 11),
    bg="#ECEFF1"
)

payment_status_label.pack(pady=8)


# ==========================================
# 11. CALCULATE PAYMENT
# ==========================================

def calculate_payment():

    amount_inserted = Decimal("0.00")

    try:

        for denomination in denomination_variables.values():

            count_text = denomination["variable"].get().strip()

            if not count_text:
                count = 0

            elif not count_text.isdigit():
                raise ValueError(
                    "Denomination quantities must be whole numbers."
                )

            else:
                count = int(count_text)

            amount_inserted += (
                Decimal(denomination["value"]) * count
            )

        inserted_label.config(
            text=f"Total Inserted: Rs {amount_inserted:.2f}"
        )

        if selected_product is None:

            balance_label.config(
                text="Remaining Balance: --",
                fg="#C62828"
            )

            payment_status_label.config(
                text="Please check a product first."
            )

            return

        total = (
            selected_product["price"]
            * selected_product["quantity"]
        )

        difference = total - amount_inserted

        if difference > 0:

            balance_label.config(
                text=f"Remaining Balance: Rs {difference:.2f}",
                fg="#C62828"
            )

            payment_status_label.config(
                text="Insufficient payment."
            )

        elif difference == 0:

            balance_label.config(
                text="Remaining Balance: Rs 0.00",
                fg="#2E7D32"
            )

            payment_status_label.config(
                text="Exact payment received."
            )

        else:

            change = abs(difference)

            balance_label.config(
                text=f"Change Due: Rs {change:.2f}",
                fg="#1565C0"
            )

            payment_status_label.config(
                text="Sufficient payment received."
            )

    except ValueError as e:

        inserted_label.config(
            text="Total Inserted: Invalid input"
        )

        balance_label.config(
            text="Remaining Balance: --",
            fg="#C62828"
        )

        payment_status_label.config(
            text=str(e)
        )


# ==========================================
# 12. DENOMINATION BUTTON FUNCTION
# ==========================================

def change_denomination(denomination_id, amount):

    denomination = denomination_variables[denomination_id]

    current_count = int(
        denomination["variable"].get()
    )

    new_count = max(0, current_count + amount)

    denomination["variable"].set(str(new_count))

    calculate_payment()


# ==========================================
# 13. LOAD DENOMINATIONS FROM DATABASE
# ==========================================

def load_denominations():

    conn = None

    try:

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, value, money_type
            FROM machine_denomination
            ORDER BY id
        """)

        records = cursor.fetchall()

        for widget in denominations_frame.winfo_children():
            widget.destroy()

        denomination_variables.clear()

        for denomination in records:

            denomination_id = int(denomination[0])
            value = int(denomination[1])
            money_type = str(denomination[2])

            row = Frame(
                denominations_frame,
                bg="#ECEFF1"
            )

            row.pack(pady=5)

            Label(
                row,
                text=f"{money_type} - Rs {value}",
                width=20,
                anchor="w",
                bg="#ECEFF1",
                font=("Arial", 10)
            ).pack(side=LEFT, padx=5)

            denomination_var = StringVar(value="0")

            denomination_variables[denomination_id] = {
                "value": value,
                "type": money_type,
                "variable": denomination_var
            }

            Button(
                row,
                text="-",
                width=3,
                bg="#CFD8DC",
                command=lambda did=denomination_id:
                    change_denomination(did, -1)
            ).pack(side=LEFT, padx=3)

            Label(
                row,
                textvariable=denomination_var,
                width=5,
                font=("Arial", 11, "bold"),
                bg="white",
                relief=SUNKEN
            ).pack(side=LEFT, padx=3)

            Button(
                row,
                text="+",
                width=3,
                bg="#263238",
                fg="white",
                command=lambda did=denomination_id:
                    change_denomination(did, 1)
            ).pack(side=LEFT, padx=3)

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            f"Could not load denominations:\n{e}",
            parent=root
        )

    finally:

        if conn is not None:
            conn.close()


# ==========================================
# 14. CHECK PRODUCT FUNCTION
# ==========================================

def check_product():

    global selected_product

    # Clear previous selection before checking again
    selected_product = None

    product_id = product_id_var.get().strip()

    if not product_id.isdigit():

        product_info_label.config(
            text="Invalid Product ID."
        )

        total_label.config(
            text="Total: Rs 0.00"
        )

        calculate_payment()

        messagebox.showwarning(
            "Invalid Product ID",
            "Please enter a valid numeric Product ID.",
            parent=root
        )

        return

    try:

        quantity = int(quantity_var.get())

        if quantity < 1:
            raise ValueError

    except ValueError:

        product_info_label.config(
            text="Invalid quantity."
        )

        total_label.config(
            text="Total: Rs 0.00"
        )

        calculate_payment()

        messagebox.showwarning(
            "Invalid Quantity",
            "Quantity must be a whole number greater than zero.",
            parent=root
        )

        return

    conn = None

    try:

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, price, quantity
            FROM machine_product
            WHERE id = ?
        """, (int(product_id),))

        product = cursor.fetchone()

        if product is None:

            product_info_label.config(
                text="Product not found."
            )

            total_label.config(
                text="Total: Rs 0.00"
            )

            calculate_payment()

            messagebox.showwarning(
                "Product Not Found",
                "Please check the Product ID.",
                parent=root
            )

            return

        product_stock = int(product[3])

        if product_stock <= 0:

            product_info_label.config(
                text="This product is out of stock."
            )

            total_label.config(
                text="Total: Rs 0.00"
            )

            calculate_payment()

            messagebox.showwarning(
                "Out of Stock",
                "This product is currently unavailable.",
                parent=root
            )

            return

        if quantity > product_stock:

            product_info_label.config(
                text=f"Only {product_stock} units available."
            )

            total_label.config(
                text="Total: Rs 0.00"
            )

            calculate_payment()

            messagebox.showwarning(
                "Insufficient Stock",
                f"Only {product_stock} units are available.",
                parent=root
            )

            return

        selected_product = {
            "id": int(product[0]),
            "name": product[1],
            "price": Decimal(str(product[2])),
            "stock": product_stock,
            "quantity": quantity
        }

        total = selected_product["price"] * quantity

        product_info_label.config(
            text=(
                f"Product: {product[1]} | "
                f"Unit Price: Rs {selected_product['price']:.2f} | "
                f"Available: {product_stock}"
            )
        )

        total_label.config(
            text=f"Total: Rs {total:.2f}"
        )

        calculate_payment()

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            str(e),
            parent=root
        )

    finally:

        if conn is not None:
            conn.close()


# ==========================================
# 15. RESET PAYMENT FUNCTION
# ==========================================

def reset_payment():

    global selected_product

    selected_product = None

    product_id_var.set("")
    quantity_var.set("1")

    product_info_label.config(
        text="Enter a Product ID to begin."
    )

    total_label.config(
        text="Total: Rs 0.00"
    )

    for denomination in denomination_variables.values():

        denomination["variable"].set("0")

    calculate_payment()


# ==========================================
# 16. CONFIRM PURCHASE FUNCTION
# ==========================================

def confirm_purchase():

    global selected_product

    if selected_product is None:

        messagebox.showwarning(
            "No Product Selected",
            "Please enter a Product ID and click CHECK PRODUCT first.",
            parent=root
        )

        return

    try:

        entered_id = int(product_id_var.get())
        entered_quantity = int(quantity_var.get())

    except ValueError:

        messagebox.showwarning(
            "Invalid Input",
            "Please enter a valid Product ID and quantity.",
            parent=root
        )

        return

    # Check that the customer has not changed the product
    # or quantity without checking it again.

    if (
        entered_id != selected_product["id"]
        or entered_quantity != selected_product["quantity"]
    ):

        messagebox.showwarning(
            "Check Product Again",
            "Your Product ID or quantity has changed. "
            "Please click CHECK PRODUCT again.",
            parent=root
        )

        return

    # Collect denomination quantities

    inserted_counts = {}

    try:

        for denomination_id, data in denomination_variables.items():

            count_text = data["variable"].get().strip()

            if not count_text:
                count = 0

            elif not count_text.isdigit():
                raise ValueError(
                    "Please use the denomination buttons only."
                )

            else:
                count = int(count_text)

            inserted_counts[denomination_id] = count

    except ValueError as e:

        messagebox.showwarning(
            "Invalid Payment",
            str(e),
            parent=root
        )

        return

    # Confirm with customer

    answer = messagebox.askyesno(
        "Confirm Purchase",
        "Are you sure you want to complete this purchase?",
        parent=root
    )

    if not answer:
        return

    # Process purchase in purchase_log.py

    result = process_purchase(
        entered_id,
        entered_quantity,
        inserted_counts
    )

    if result["success"]:

        change_text = "\n".join(
            result["change_coins"]
        )

        messagebox.showinfo(
            "Purchase Successful",

            f"Transaction ID: {result['transaction_id']}\n"
            f"Product: {result['product_name']}\n"
            f"Quantity: {result['quantity']}\n"
            f"Total: Rs {result['total_price']:.2f}\n"
            f"Amount inserted: Rs {result['amount_paid']:.2f}\n"
            f"Change returned: Rs {result['change_returned']:.2f}\n\n"
            f"Change breakdown:\n{change_text}",

            parent=root
        )

        # Clear the previous transaction
        reset_payment()

        # Refresh product catalogue
        load_products()

    else:

        messagebox.showerror(
            "Purchase Failed",
            result["message"],
            parent=root
        )


# ==========================================
# 17. APPLICATION BUTTONS
# ==========================================

Button(
    selection_frame,
    text="CHECK PRODUCT",
    bg="#263238",
    fg="white",
    font=("Arial", 10, "bold"),
    command=check_product
).pack(pady=10)


Button(
    payment_frame,
    text="CONFIRM PURCHASE",
    bg="#2E7D32",
    fg="white",
    font=("Arial", 12, "bold"),
    padx=15,
    pady=8,
    command=confirm_purchase
).pack(pady=10)


Button(
    payment_frame,
    text="RESET",
    bg="#546E7A",
    fg="white",
    command=reset_payment
).pack(pady=5)


# ==========================================
# 18. LOAD DATABASE INFORMATION
# ==========================================

load_products()
load_denominations()


# ==========================================
# 19. RUN APPLICATION
# ==========================================

root.mainloop()
