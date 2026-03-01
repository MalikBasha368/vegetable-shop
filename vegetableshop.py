import pymysql


db = pymysql.connect(
    host="localhost",
    user="root",
    password="1234",  
    database="vegetableshop"
)

cursor = db.cursor()
cart = {} 
inventory = {}
# ---------- OWNER FUNCTIONS ----------
def add_item():
    name = input("Enter vegetable name: ").lower()
    price = float(input("Enter price per kg: "))
    qty = float(input("Enter quantity (kg): "))
    try:
        cursor.execute(
            "INSERT INTO products (name, price, qty) VALUES (%s,%s,%s)",
            (name, price, qty)
        )
        db.commit()
        print("Item added successfully!\n")
    except pymysql.err.IntegrityError:
        print("Item already exists. Use update to change price/qty.\n")

def update_item():
    name = input("Enter vegetable name to update: ").lower()
    cursor.execute("SELECT id FROM products WHERE name=%s", (name,))
    item = cursor.fetchone()
    if item:
        price = float(input("Enter new price: "))
        qty = float(input("Enter new quantity: "))
        cursor.execute(
            "UPDATE products SET price=%s, qty=%s WHERE id=%s",
            (price, qty, item[0])
        )
        db.commit()
        print("Item updated successfully!\n")
    else:
        print("Item not found!\n")

def remove_item():
    name = input("Enter vegetable name to remove: ").lower()
    cursor.execute("SELECT id FROM products WHERE name=%s", (name,))
    item = cursor.fetchone()
    if item:
        cursor.execute("DELETE FROM products WHERE id=%s", (item[0],))
        db.commit()
        print("Item removed successfully!\n")
    else:
        print("Item not found!\n")

def view_inventory():
    cursor.execute("SELECT id, name, price, qty FROM products")
    items = cursor.fetchall()
    if items:
        print("\n------------ INVENTORY ------------")
        for i in items:
            print(f"ID:{i[0]} | {i[1]} | ₹{i[2]} per kg | {i[3]} kg available")
        print()
    else:
        print("Inventory is empty\n")

def view_report():
    cursor.execute("SELECT SUM(total_amount) FROM sales")
    total = cursor.fetchone()[0]
    total = total if total else 0
    print(f"\nTotal Revenue: ₹{total}\n")

# ---------- USER FUNCTIONS ----------
def add_cart():
   
    cursor.execute("SELECT id, name, price, qty FROM products")
    items = cursor.fetchall()
    print("\n--- Available Vegetables ---")

    
    print(f"{'ID':<5}{'Name':<15}{'Price/kg':<12}{'Qty(kg)':<10}")
    print("-" * 45)

    
    for i in items:
        print(f"{i[0]:<5}{i[1]:<15}₹{i[2]:<11.2f}{i[3]:<10.2f}")

    print("-" * 45)
    '''print("\n--- Available Vegetables ---")
    print("ID\tName\tPrice/kg\tQty(kg)")
   
    for i in items:
        print(f"{i[0]}\t{i[1]}\t₹{i[2]}\t{i[3]}")
    print("---------------------------")
    '''
    
    try:
        veg_id = int(input("Enter vegetable ID to add to cart: "))
    except ValueError:
        print("Invalid input! Enter a number.\n")
        return

    qty = float(input("Enter quantity (kg): "))

    
    cursor.execute("SELECT name, price, qty FROM products WHERE id=%s", (veg_id,))
    row = cursor.fetchone()
    if not row:
        print("Item not found!\n")
        return

    name, price, stock = row
    if qty > stock:
        print("Insufficient stock\n")
        return

    
    cart[veg_id] = cart.get(veg_id, 0) + qty

    cursor.execute("UPDATE products SET qty = qty - %s WHERE id=%s", (qty, veg_id))
    db.commit()
    print(f"{name} added to cart!\n")


def view_cart():
    if not cart:
        print("Cart is empty\n")
        return

    print("\n--- Cart ---")
    print("Item\tQty(kg)\tPrice/kg\tTotal")
    print("-------------------------------")
    for veg_id, qty in cart.items():
        cursor.execute("SELECT name, price FROM products WHERE id=%s", (veg_id,))
        row = cursor.fetchone()
        if row:
            name, price = row
            total = price * qty
            print(f"{name}\t{qty}\t₹{price}\t₹{total}")
    print("-------------------------------\n")


def billing():
    if not cart:
        print("Cart is empty!\n")
        return

    total = 0
    print("\n--------- BILL ---------")
    print(f"{'Item':<15}{'Qty(kg)':<10}{'Price/kg':<10}{'Total':<10}")
    print("-" * 50)

    for veg_id, qty in cart.items():
        cursor.execute(
            "SELECT name, price FROM products WHERE id=%s", (veg_id,)
        )
        row = cursor.fetchone()
        if row:
            name, price = row
            cost = price * qty
            total += cost
            print(f"{name:<15}{qty:<10.2f}₹{price:<9.2f}₹{cost:<10.2f}")

    print("-" * 50)
    print(f"{'Grand Total:'} ₹{total:.2f}")
    print("Thank you for shopping!\n")

   
    cursor.execute(
        "INSERT INTO sales (total_amount) VALUES (%s)", (total,)
    )
    db.commit()

    cart.clear()


# ---------- MAIN MENU ----------
while True:
    print("==== VEGETABLE SHOP ====")
    print("1. SHOP KEEPER")
    print("2. CUSTOMER")
    print("3. EXIT")
    choice = input("Select role: ")

    if choice == "1":
        while True:
            print("\n--- SHOP KEEPER MENU ---")
            print("1. Add Item")
            print("2. Update Item")
            print("3. Remove Item")
            print("4. View Inventory")
            print("5. View Report")
            print("6. Exit")
            ch = input("Enter choice: ")

            if ch == "1":
                add_item()
            elif ch == "2":
                update_item()
            elif ch == "3":
                remove_item()
            elif ch == "4":
                view_inventory()
            elif ch == "5":
                view_report()
            elif ch == "6":
                break
            else:
                print("Invalid choice!\n")

    elif choice == "2":
        while True:
            print("\n--- CUSTOMER MENU ---")
            print("1. Add to Cart")
            print("2. View Cart")
            print("3. Billing")
            print("4. Exit")
            ch = input("Enter choice: ")

            if ch == "1":
                add_cart()
            elif ch == "2":
                view_cart()
            elif ch == "3":
                billing()
            elif ch == "4":
                break
            else:
                print("Invalid choice!\n")

    elif choice == "3":
        print("Thank you! Visit again ")
        break
    else:
        print("Invalid option!\n")
