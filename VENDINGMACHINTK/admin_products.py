
from tkinter import *
from tkinter import ttk, messagebox, filedialog
from database import connect_db
from admin_add_product import open_add_product_window
import os


# ==========================================
# 1. OPEN PRODUCT MANAGEMENT WINDOW
# ==========================================

def open_products_window(parent):

    products_window = Toplevel(parent)

    products_window.title("Manage Products - Ebene Campus")
    products_window.geometry("1100x650")
    products_window.configure(bg="#F2F2F2")
    products_window.resizable(True, True)


    # ======================================
    # 2. HEADING
    # ======================================

    heading = Label(
        products_window,
        text="PRODUCT MANAGEMENT",
        font=("Arial", 22, "bold"),
        bg="#263238",
        fg="white",
        pady=20
    )

    heading.pack(fill=X)


    # ======================================
    # 3. TABLE FRAME
    # ======================================

    table_frame = Frame(
        products_window,
        bg="white",
        padx=15,
        pady=15
    )

    table_frame.pack(
        fill=BOTH,
        expand=True,
        padx=20,
        pady=20
    )


    # ======================================
    # 4. PRODUCT TABLE
    # ======================================

    columns = (
        "id",
        "name",
        "category",
        "price",
        "quantity",
        "image"
    )

    product_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    product_table.heading("id", text="Product ID")
    product_table.heading("name", text="Product Name")
    product_table.heading("category", text="Category")
    product_table.heading("price", text="Price")
    product_table.heading("quantity", text="Quantity")
    product_table.heading("image", text="Image")

    product_table.column("id", width=90, anchor=CENTER)
    product_table.column("name", width=200)
    product_table.column("category", width=130)
    product_table.column("price", width=120, anchor=CENTER)
    product_table.column("quantity", width=120, anchor=CENTER)
    product_table.column("image", width=250)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient=VERTICAL,
        command=product_table.yview
    )

    product_table.configure(
        yscrollcommand=scrollbar.set
    )

    product_table.pack(
        side=LEFT,
        fill=BOTH,
        expand=True
    )

    scrollbar.pack(
        side=RIGHT,
        fill=Y
    )


    # ======================================
    # 5. LOAD PRODUCTS FROM SQL SERVER
    # ======================================

    def load_products():

        for item in product_table.get_children():
            product_table.delete(item)

        conn = None

        try:

            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    id,
                    name,
                    category,
                    price,
                    quantity,
                    image
                FROM machine_product
                ORDER BY id
            """)

            records = cursor.fetchall()

            for row in records:

                product_table.insert(
                    "",
                    END,
                    values=tuple(row)
                )

            print("Products loaded:", len(records))

        except Exception as e:

            messagebox.showerror(
                "Database Error",
                str(e),
                parent=products_window
            )

        finally:

            if conn is not None:
                conn.close()


    # ======================================
    # 6. ADD NEW PRODUCT
    # ======================================

    def add_product():

        open_add_product_window(products_window)

        # Refresh after the add window closes
        products_window.wait_window(
            products_window.winfo_children()[-1]
        )

        load_products()


    # ======================================
    # 7. UPDATE SELECTED PRODUCT
    # ======================================

    def update_product():

        selected = product_table.selection()

        if not selected:

            messagebox.showwarning(
                "No Selection",
                "Please select a product to update.",
                parent=products_window
            )

            return

        # Get selected product details
        values = product_table.item(
            selected[0],
            "values"
        )

        product_id = values[0]
        old_name = values[1]
        old_category = values[2]
        old_price = values[3]
        old_quantity = values[4]
        old_image = values[5]


        # Create update window
        update_window = Toplevel(products_window)

        update_window.title("Update Product")
        update_window.geometry("500x600")
        update_window.configure(bg="#F2F2F2")
        update_window.resizable(True, True)

        update_window.transient(products_window)
        update_window.grab_set()


        # Heading
        Label(
            update_window,
            text=f"UPDATE PRODUCT ID: {product_id}",
            font=("Arial", 18, "bold"),
            bg="#263238",
            fg="white",
            pady=18
        ).pack(fill=X)


        # Form frame
        form_frame = Frame(
            update_window,
            bg="white",
            padx=30,
            pady=20
        )

        form_frame.pack(
            fill=BOTH,
            expand=True,
            padx=25,
            pady=20
        )


        # Product name
        Label(
            form_frame,
            text="Product Name:",
            bg="white",
            font=("Arial", 12)
        ).pack(anchor=W, pady=5)

        name_entry = Entry(
            form_frame,
            font=("Arial", 12)
        )

        name_entry.pack(fill=X, pady=5)
        name_entry.insert(0, old_name)


        # Category
        Label(
            form_frame,
            text="Category:",
            bg="white",
            font=("Arial", 12)
        ).pack(anchor=W, pady=5)

        category_box = ttk.Combobox(
            form_frame,
            values=["Cake", "Soft Drink"],
            state="readonly",
            font=("Arial", 12)
        )

        category_box.pack(fill=X, pady=5)
        category_box.set(old_category)


        # Price
        Label(
            form_frame,
            text="Price (Rs):",
            bg="white",
            font=("Arial", 12)
        ).pack(anchor=W, pady=5)

        price_entry = Entry(
            form_frame,
            font=("Arial", 12)
        )

        price_entry.pack(fill=X, pady=5)
        price_entry.insert(0, old_price)


        # Quantity
        Label(
            form_frame,
            text="Available Quantity:",
            bg="white",
            font=("Arial", 12)
        ).pack(anchor=W, pady=5)

        quantity_entry = Entry(
            form_frame,
            font=("Arial", 12)
        )

        quantity_entry.pack(fill=X, pady=5)
        quantity_entry.insert(0, old_quantity)


        # Image
        Label(
            form_frame,
            text="Product Image:",
            bg="white",
            font=("Arial", 12)
        ).pack(anchor=W, pady=5)

        selected_image = StringVar(
            value=old_image if old_image else ""
        )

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


        def choose_image():

            file_path = filedialog.askopenfilename(
                title="Select Product Image",
                filetypes=[
                    ("Image files", "*.png *.gif *.jpg *.jpeg")
                ],
                parent=update_window
            )

            if file_path:
                selected_image.set(file_path)


        Button(
            image_frame,
            text="BROWSE",
            command=choose_image
        ).pack(side=RIGHT, padx=5)


        # ==================================
        # SAVE UPDATED PRODUCT
        # ==================================

        def save_update():

            name = name_entry.get().strip()
            category = category_box.get()
            price = price_entry.get().strip()
            quantity = quantity_entry.get().strip()
            image_path = selected_image.get().strip()

            if not name or not category or not price or not quantity or not image_path:

                messagebox.showwarning(
                    "Missing Information",
                    "Please complete all fields.",
                    parent=update_window
                )

                return


            # Validate price
            try:

                price = float(price)

                if price <= 0:
                    raise ValueError

            except ValueError:

                messagebox.showerror(
                    "Invalid Price",
                    "Enter a valid price greater than zero.",
                    parent=update_window
                )

                return


            # Validate quantity
            try:

                quantity = int(quantity)

                if quantity < 0:
                    raise ValueError

            except ValueError:

                messagebox.showerror(
                    "Invalid Quantity",
                    "Enter a valid whole number.",
                    parent=update_window
                )

                return


            # Keep existing image filename unless changed
            image_name = os.path.basename(image_path)

            conn = None

            try:

                conn = connect_db()
                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE machine_product
                    SET
                        name = ?,
                        category = ?,
                        price = ?,
                        quantity = ?,
                        image = ?
                    WHERE id = ?
                """, (
                    name,
                    category,
                    price,
                    quantity,
                    image_name,
                    product_id
                ))

                if cursor.rowcount == 0:

                    conn.rollback()

                    messagebox.showwarning(
                        "Not Found",
                        "Product was not found.",
                        parent=update_window
                    )

                    return

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Product updated successfully!",
                    parent=update_window
                )

                update_window.destroy()
                load_products()

            except Exception as e:

                if conn is not None:
                    conn.rollback()

                messagebox.showerror(
                    "Database Error",
                    str(e),
                    parent=update_window
                )

            finally:

                if conn is not None:
                    conn.close()


        Button(
            form_frame,
            text="SAVE CHANGES",
            font=("Arial", 12, "bold"),
            bg="#263238",
            fg="white",
            padx=20,
            pady=10,
            command=save_update
        ).pack(pady=20)


    # ======================================
    # 8. DELETE SELECTED PRODUCT
    # ======================================

    def delete_product():

        selected = product_table.selection()

        if not selected:

            messagebox.showwarning(
                "No Selection",
                "Please select a product to delete.",
                parent=products_window
            )

            return

        values = product_table.item(
            selected[0],
            "values"
        )

        product_id = values[0]
        product_name = values[1]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete:\n\n"
            f"{product_name} (ID: {product_id})?",
            parent=products_window
        )

        if not confirm:
            return

        conn = None

        try:

            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute("""
                DELETE FROM machine_product
                WHERE id = ?
            """, (product_id,))

            if cursor.rowcount == 0:

                conn.rollback()

                messagebox.showwarning(
                    "Not Found",
                    "Product was not found.",
                    parent=products_window
                )

                return

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Product deleted successfully!",
                parent=products_window
            )

            load_products()

        except Exception as e:

            if conn is not None:
                conn.rollback()

            messagebox.showerror(
                "Database Error",
                f"Could not delete product:\n{e}",
                parent=products_window
            )

        finally:

            if conn is not None:
                conn.close()


    # ======================================
    # 9. BUTTON FRAME
    # ======================================

    button_frame = Frame(
        products_window,
        bg="#F2F2F2"
    )

    button_frame.pack(pady=10)


    # Add button
    Button(
        button_frame,
        text="ADD NEW PRODUCT",
        font=("Arial", 11, "bold"),
        bg="#1565C0",
        fg="white",
        padx=15,
        pady=8,
        command=add_product
    ).pack(side=LEFT, padx=5)


    # Update button
    Button(
        button_frame,
        text="UPDATE PRODUCT",
        font=("Arial", 11, "bold"),
        bg="#E6A700",
        fg="black",
        padx=15,
        pady=8,
        command=update_product
    ).pack(side=LEFT, padx=5)


    # Delete button
    Button(
        button_frame,
        text="DELETE PRODUCT",
        font=("Arial", 11, "bold"),
        bg="#B71C1C",
        fg="white",
        padx=15,
        pady=8,
        command=delete_product
    ).pack(side=LEFT, padx=5)


    # Refresh button
    Button(
        button_frame,
        text="REFRESH PRODUCTS",
        font=("Arial", 11, "bold"),
        bg="#263238",
        fg="white",
        padx=15,
        pady=8,
        command=load_products
    ).pack(side=LEFT, padx=5)


    # Load products automatically
    load_products()
