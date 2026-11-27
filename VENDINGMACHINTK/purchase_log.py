
from decimal import Decimal
from functools import lru_cache

from database import connect_db



def find_coin_change(change_amount, coin_stock):
    """
    Find an exact combination of available Rs 20, Rs 10
    and Rs 5 coins.
    """

    if change_amount == 0:
        return {20: 0, 10: 0, 5: 0}

    if change_amount % 5 != 0:
        return None

    coins = [20, 10, 5]

    available = [
        coin_stock.get(20, 0),
        coin_stock.get(10, 0),
        coin_stock.get(5, 0)
    ]

    target = change_amount // 5
    coin_units = [coin // 5 for coin in coins]

    @lru_cache(maxsize=None)
    def solve(index, remaining):

        if remaining == 0:
            return (0,) * (len(coins) - index)

        if index == len(coins):
            return None

        max_count = min(
            available[index],
            remaining // coin_units[index]
        )

        for count in range(max_count, -1, -1):

            result = solve(
                index + 1,
                remaining - count * coin_units[index]
            )

            if result is not None:
                return (count,) + result

        return None

    result = solve(0, target)

    if result is None:
        return None

    return {
        20: result[0],
        10: result[1],
        5: result[2]
    }



def process_purchase(product_id, quantity, inserted_counts):
    """
    Process one vending machine purchase.

    inserted_counts example:
    {
        1: 1,  # one Rs 5 coin
        2: 0,  # no Rs 10 coins
        3: 0,  # no Rs 20 coins
        4: 0,  # no Rs 25 notes
        5: 0,  # no Rs 50 notes
        6: 1,  # one Rs 100 note
        7: 0   # no Rs 200 notes
    }
    """

    conn = None

    try:

        # Validate inputs
        product_id = int(product_id)
        quantity = int(quantity)

        if product_id <= 0 or quantity <= 0:
            return {
                "success": False,
                "message": "Invalid product ID or quantity."
            }

        # Connect to database
        conn = connect_db()
        cursor = conn.cursor()

        # ----------------------------------
        # 1. CHECK PRODUCT AND LOCK ITS ROW
        # ----------------------------------

        cursor.execute("""
            SELECT id, name, price, quantity
            FROM machine_product WITH (UPDLOCK, HOLDLOCK)
            WHERE id = ?
        """, (product_id,))

        product = cursor.fetchone()

        if product is None:
            raise ValueError("Product does not exist.")

        product_name = product[1]
        product_price = Decimal(str(product[2]))
        available_stock = int(product[3])

        if available_stock < quantity:
            raise ValueError(
                f"Insufficient stock. Only {available_stock} "
                "units are available."
            )

        total_price = product_price * quantity

        # ----------------------------------
        # 2. LOAD AND LOCK CASH INVENTORY
        # ----------------------------------

        cursor.execute("""
            SELECT
                d.id,
                d.value,
                d.money_type,
                ci.quantity
            FROM machine_denomination AS d
            INNER JOIN machine_cashinventory AS ci
                WITH (UPDLOCK, HOLDLOCK)
                ON ci.denomination_id = d.id
            ORDER BY d.value DESC
        """)

        cash_records = cursor.fetchall()

        if len(cash_records) != 7:
            raise ValueError(
                "Cash inventory is incomplete. "
                "Check machine_cashinventory."
            )

        denominations = {}
        updated_inventory = {}
        coin_stock = {}

        # ----------------------------------
        # 3. CALCULATE MONEY INSERTED
        # ----------------------------------

        amount_inserted = Decimal("0.00")

        for record in cash_records:

            denomination_id = int(record[0])
            value = int(record[1])
            money_type = str(record[2]).strip()
            current_stock = int(record[3])

            inserted = int(
                inserted_counts.get(denomination_id, 0)
            )

            if inserted < 0:
                raise ValueError(
                    "Inserted denomination quantities "
                    "cannot be negative."
                )

            denominations[denomination_id] = {
                "value": value,
                "type": money_type
            }

            # Add inserted cash to inventory
            updated_inventory[denomination_id] = (
                current_stock + inserted
            )

            amount_inserted += Decimal(value) * inserted

            if money_type.lower() == "coin":
                coin_stock[value] = current_stock + inserted

        # Reject unknown denomination IDs
        for denomination_id in inserted_counts:

            if int(denomination_id) not in denominations:
                raise ValueError(
                    f"Unknown denomination ID: {denomination_id}"
                )

        # ----------------------------------
        # 4. CHECK PAYMENT
        # ----------------------------------

        if amount_inserted < total_price:
            remaining = total_price - amount_inserted

            raise ValueError(
                f"Insufficient payment. "
                f"Remaining balance: Rs {remaining:.2f}"
            )

        change_amount = amount_inserted - total_price

        # Coin denominations are whole rupees.
        # Therefore exact change must be a whole multiple of Rs 5.
        if change_amount != change_amount.to_integral_value():
            raise ValueError(
                "Exact change cannot be returned using "
                "the available coin denominations."
            )

        change_amount = int(change_amount)

        # ----------------------------------
        # 5. CALCULATE COIN CHANGE
        # ----------------------------------

        change_coins = find_coin_change(
            change_amount,
            coin_stock
        )

        if change_coins is None:
            raise ValueError(
                "The machine does not have enough coins "
                "to return the required change."
            )

        # Deduct returned coins from inventory
        for denomination_id, denomination in denominations.items():

            if denomination["type"].lower() != "coin":
                continue

            value = denomination["value"]
            returned_count = change_coins.get(value, 0)

            updated_inventory[denomination_id] -= returned_count

            if updated_inventory[denomination_id] < 0:
                raise ValueError(
                    "Insufficient coin stock for change."
                )

        # ----------------------------------
        # 6. UPDATE PRODUCT STOCK
        # ----------------------------------

        cursor.execute("""
            UPDATE machine_product
            SET quantity = quantity - ?
            WHERE id = ?
              AND quantity >= ?
        """, (quantity, product_id, quantity))

        if cursor.rowcount != 1:
            raise ValueError(
                "Product stock could not be updated."
            )

        # ----------------------------------
        # 7. UPDATE CASH INVENTORY
        # ----------------------------------

        for denomination_id, new_quantity in updated_inventory.items():

            cursor.execute("""
                UPDATE machine_cashinventory
                SET quantity = ?
                WHERE denomination_id = ?
            """, (new_quantity, denomination_id))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Cash inventory could not be updated."
                )

        # ----------------------------------
        # 8. SAVE PURCHASE LOG
        # ----------------------------------

        cursor.execute("""
            INSERT INTO machine_purchaselog
            (
                date_time,
                quantity,
                amount_paid,
                change_returned,
                product_id
            )
            VALUES
            (
                SYSDATETIMEOFFSET(),
                ?,
                ?,
                ?,
                ?
            )
        """, (
            quantity,
            amount_inserted,
            Decimal(change_amount),
            product_id
        ))

        # Get transaction ID
        cursor.execute("SELECT CAST(SCOPE_IDENTITY() AS BIGINT)")
        transaction_id = cursor.fetchone()[0]

        # ----------------------------------
        # 9. COMMIT ALL DATABASE CHANGES
        # ----------------------------------

        conn.commit()

        change_description = []

        for value in [20, 10, 5]:

            count = change_coins.get(value, 0)

            if count > 0:
                change_description.append(
                    f"{count} x Rs {value}"
                )

        if not change_description:
            change_description = ["No change required"]

        return {
            "success": True,
            "transaction_id": transaction_id,
            "product_name": product_name,
            "quantity": quantity,
            "total_price": total_price,
            "amount_paid": amount_inserted,
            "change_returned": Decimal(change_amount),
            "change_coins": change_description,
            "message": "Purchase completed successfully."
        }

    except Exception as e:

        if conn is not None:
            conn.rollback()

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        if conn is not None:
            conn.close()
