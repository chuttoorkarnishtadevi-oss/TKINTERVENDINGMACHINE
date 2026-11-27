
from tkinter import *
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from database import connect_db

import os
import shutil
import uuid


# ==========================================
# 1. CREATE PRODUCT REGISTRATION WINDOW
# ==========================================

def open_add_product_window(parent):

    add_window = Toplevel(parent)

    add_window.title("Add Product - Ebene Campus")
    add_window.geometry("550x750")
    add_window.configure(bg="#F2F2F2")
    add_window.resizable(True, True)

    # Project images folder
    project_folder = os.path.dirname(os.path.abspath(__file__))
    images_folder = os.path.join(project_folder, "images")

    os.makedirs(images_folder, exist_ok=True)

    selected_image = StringVar()
    preview_image = None


    # ======================================
    # 2. HEADING
    # ======================================

    heading = Label(
        add_window,
        text="ADD NEW PRODUCT",
        font=("Arial", 20, "bold"),
        bg="#263238",
        fg="white",
        pady=18
    )

    heading.pack(fill=X)


    # ======================================
    # 3. FORM FRAME
    # ======================================

    form_frame = Frame(
        add_window,
        bg="white",
        padx=30,
        pady=20,
        bd=2,
        relief=GROOVE
    )

    form_frame.pack(
        fill=BOTH,
        expand=True,
        padx=25,
        pady=20
    )


    # ======================================
    # 4. PRODUCT NAME
    # ======================================

    Label(
        form_frame,
        text="Product Name:",
        font=("Arial", 12),
        bg="white"
    ).pack(anchor=W, pady=5)

    name_entry = Entry(
        form_frame,
        font=("Arial", 12)
    )

    name_entry.pack(fill=X, pady=5)


    # ======================================
    # 5. PRODUCT CATEGORY
    # ======================================

    Label(
        form_frame,
        text="Category:",
        font=("Arial", 12),
        bg="white"
    ).pack(anchor=W, pady=5)

    category_box = ttk.Combobox(
        form_frame,
        values=["Cake", "Soft Drink"],
        font=("Arial", 12),
        state="readonly"
    )

    category_box.pack(fill=X, pady=5)
    category_box.set("Cake")


    # ======================================
    # 6. PRODUCT PRICE
    # ======================================

    Label(
        form_frame,
        text="Price (Rs):",
        font=("Arial", 12),
        bg="white"
    ).pack(anchor=W, pady=5)

    price_entry = Entry(
        form_frame,
        font=("Arial", 12)
    )

    price_entry.pack(fill=X, pady=5)


    # ======================================
    # 7. PRODUCT QUANTITY
    # ======================================

    Label(
        form_frame,
        text="Available Quantity:",
        font=("Arial", 12),
        bg="white"
    ).pack(anchor=W, pady=5)

    quantity_entry = Entry(
        form_frame,
        font=("Arial", 12)
    )

    quantity_entry.pack(fill=X, pady=5)


    # ======================================
    # 8. PRODUCT IMAGE
    # ======================================

    Label(
        form_frame,
        text="Product Image:",
        font=("Arial", 12),
        bg="white"
    ).pack(anchor=W, pady=5)

    image_frame = Frame(
        form_frame,
        bg="white"
    )

    image_frame.pack(fill=X, pady=5)

    image_entry = Entry(
        image_frame,
        textvariable=selected_image,
        font=("Arial", 10),
        state="readonly"
    )

    image_entry.pack(
        side=LEFT,
        fill=X,
        expand=True
    )

    # Image preview area
    preview_label = Label(
        form_frame,
        text="No image selected",
        font=("Arial", 10),
        bg="#ECEFF1",
        fg="#263238",
        width=25,
        height=8
    )

    preview_label.pack(pady=10)


    # ======================================
    # 9. SELECT AND PREVIEW IMAGE
    # ======================================

    def choose_image():

        nonlocal preview_image

        file_path = filedialog.askopenfilename(
            title="Select Product Image",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif"),
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg *.jpeg"),
                ("GIF files", "*.gif")
            ],
            parent=add_window
        )

        if not file_path:
            return

        try:

            # Open image using Pillow
            image = Image.open(file_path)

            # Use first frame for animated GIF previews
            image.seek(0)

            # Convert to RGB/RGBA where appropriate
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA")

            # Resize preview while preserving proportions
            image.thumbnail((180, 140))

            preview_image = ImageTk.PhotoImage(image)

            preview_label.config(
                image=preview_image,
                text=""
            )

            selected_image.set(file_path)

        except Exception as e:

            messagebox.showerror(
                "Image Error",
                f"Could not open selected image:\n{e}",
                parent=add_window
            )

            selected_image.set("")
            preview_image = None

            preview_label.config(
                image="",
                text="No image selected"
            )


    browse_button = Button(
        image_frame,
        text="BROWSE",
        command=choose_image
    )

    browse_button.pack(side=RIGHT, padx=5)


    # ======================================
    # 10. SAVE PRODUCT TO SQL SERVER
    # ======================================

    def save_product():

        name = name_entry.get().strip()
        category = category_box.get()
        price_text = price_entry.get().strip()
        quantity_text = quantity_entry.get().strip()
        image_path = selected_image.get().strip()

        # Check required fields
        if not all([
            name,
            category,
            price_text,
            quantity_text,
            image_path
        ]):

            messagebox.showwarning(
                "Missing Information",
                "Please complete all fields and select a product image.",
                parent=add_window
            )

            return

        # Validate price
        try:

            price = float(price_text)

            if price <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Price",
                "Enter a valid price greater than zero.",
                parent=add_window
            )

            return

        # Validate quantity
        try:

            quantity = int(quantity_text)

            if quantity < 0:
                raise ValueError

        except ValueError:

            messagebox.showerror(
                "Invalid Quantity",
                "Enter a whole number equal to or greater than zero.",
                parent=add_window
            )

            return

        # Confirm image still exists
        if not os.path.isfile(image_path):

            messagebox.showerror(
                "Image Error",
                "The selected image file could not be found.",
                parent=add_window
            )

            return

        conn = None
        destination_path = None

        try:

            # ----------------------------------
            # COPY IMAGE INTO PROJECT FOLDER
            # ----------------------------------

            file_extension = os.path.splitext(image_path)[1].lower()

            image_name = f"{uuid.uuid4().hex}{file_extension}"

            destination_path = os.path.join(
                images_folder,
                image_name
            )

            shutil.copy2(
                image_path,
                destination_path
            )

            # ----------------------------------
            # CONNECT TO DATABASE
            # ----------------------------------

            conn = connect_db()
            cursor = conn.cursor()

            # ----------------------------------
            # INSERT PRODUCT
            # ----------------------------------

            cursor.execute("""
                INSERT INTO machine_product
                (name, category, price, quantity, image)
                VALUES (?, ?, ?, ?, ?)
            """, (
                name,
                category,
                price,
                quantity,
                image_name
            ))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Product added successfully!",
                parent=add_window
            )

            # ----------------------------------
            # CLEAR FORM
            # ----------------------------------

            name_entry.delete(0, END)
            category_box.set("Cake")
            price_entry.delete(0, END)
            quantity_entry.delete(0, END)

            selected_image.set("")

            preview_label.config(
                image="",
                text="No image selected"
            )

            preview_image = None

        except Exception as e:

            if conn is not None:
                conn.rollback()

            # Remove copied image if database insert failed
            if destination_path and os.path.exists(destination_path):
                os.remove(destination_path)

            messagebox.showerror(
                "Database Error",
                f"Could not save product:\n{e}",
                parent=add_window
            )

        finally:

            if conn is not None:
                conn.close()


    # ======================================
    # 11. SAVE BUTTON
    # ======================================

    save_button = Button(
        form_frame,
        text="SAVE PRODUCT",
        font=("Arial", 12, "bold"),
        bg="#263238",
        fg="white",
        padx=20,
        pady=10,
        command=save_product
    )

    save_button.pack(pady=15)
