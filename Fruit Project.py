import pymysql

con = pymysql.connect(
    host="localhost",
    user="root",
    password="MYsql@07",
    database="fruits"
)

cursor = con.cursor()


# ---------------- MOBILE VALIDATION ----------------
def check_mobile(mobile):
    return len(mobile) == 10 and mobile.isdigit()


# ---------------- ADMIN REGISTER ----------------
def admin_register():
    name = input("Enter admin name: ")
    password = input("Enter password: ")

    cursor.execute(
        "INSERT INTO admin (name, password) VALUES (%s,%s)",
        (name, password)
    )

    con.commit()
    print("Admin Registered Successfully!")


# ---------------- ADMIN LOGIN ----------------
def admin_login():
    name = input("Enter admin name: ")
    password = input("Enter password: ")

    cursor.execute(
        "SELECT * FROM admin WHERE name=%s AND password=%s",
        (name, password)
    )

    result = cursor.fetchone()

    if result:
        print("Login Successful!")

        while True:
            print("\n1.View Fruits")
            print("2.Add Fruit")
            print("3.Remove Fruit")
            print("4.View Profit")
            print("5.Logout")

            ch = input("Enter choice: ")

            # -------- VIEW FRUITS --------
            if ch == "1":
                cursor.execute("SELECT * FROM fruits")

                data = cursor.fetchall()

                for row in data:
                    print(row)

            # -------- ADD FRUIT --------
            elif ch == "2":

                while True:
                    fruit_name = input("Fruit name: ")
                    qty = int(input("Quantity: "))
                    price = int(input("Price: "))

                    cursor.execute(
                        "SELECT quantity FROM fruits WHERE name=%s",
                        (fruit_name,)
                    )

                    data = cursor.fetchone()

                    # SAME FRUIT UPDATE
                    if data:
                        new_qty = data[0] + qty

                        cursor.execute(
                            "UPDATE fruits SET quantity=%s, price=%s WHERE name=%s",
                            (new_qty, price, fruit_name)
                        )

                        print("Fruit quantity updated!")

                    # NEW FRUIT
                    else:
                        cursor.execute(
                            "INSERT INTO fruits(name, quantity, price) VALUES(%s,%s,%s)",
                            (fruit_name, qty, price)
                        )

                        print("Fruit added successfully!")

                    con.commit()

                    more = input("Add another fruit? (yes/no): ")

                    if more.lower() != "yes":
                        break

            # -------- REMOVE FRUIT --------
            elif ch == "3":

                while True:
                    fruit_name = input("Fruit name: ")
                    qty = int(input("How much quantity to remove: "))

                    cursor.execute(
                        "SELECT quantity FROM fruits WHERE name=%s",
                        (fruit_name,)
                    )

                    data = cursor.fetchone()

                    if data:

                        # FULL REMOVE
                        if qty >= data[0]:
                            cursor.execute(
                                "DELETE FROM fruits WHERE name=%s",
                                (fruit_name,)
                            )

                            print("Fruit removed completely!")

                        # PARTIAL REMOVE
                        else:
                            new_qty = data[0] - qty

                            cursor.execute(
                                "UPDATE fruits SET quantity=%s WHERE name=%s",
                                (new_qty, fruit_name)
                            )

                            print("Quantity updated!")

                        con.commit()

                    else:
                        print("Fruit not found!")

                    more = input("Remove another fruit? (yes/no): ")

                    if more.lower() != "yes":
                        break

            # -------- VIEW PROFIT --------
            elif ch == "4":

                cursor.execute(
                    "SELECT SUM(total_amount) FROM sales"
                )

                profit = cursor.fetchone()[0]

                print("Total Profit:", profit if profit else 0)

            # -------- LOGOUT --------
            elif ch == "5":
                print("Admin Logout Successful!")
                break

    else:
        print("Invalid Admin!")


# ---------------- USER REGISTER ----------------
def user_register():

    name = input("Enter name: ")
    password = input("Enter password: ")
    mobile = input("Enter mobile number: ")

    if not check_mobile(mobile):
        print("Invalid number! Please enter exactly 10 digits.")
        return

    cursor.execute(
        "INSERT INTO users(name, password, mobile) VALUES(%s,%s,%s)",
        (name, password, mobile)
    )

    con.commit()

    print("User Registered Successfully!")


# ---------------- USER LOGIN ----------------
def user_login():

    name = input("Enter name: ")
    password = input("Enter password: ")

    cursor.execute(
        "SELECT * FROM users WHERE name=%s AND password=%s",
        (name, password)
    )

    result = cursor.fetchone()

    if result:
        print("Login Successful!")
        user_panel(name)

    else:
        print("Invalid Login!")


# ---------------- USER PANEL ----------------
def user_panel(username):

    cart = []
    total = 0

    cursor.execute(
        "SELECT mobile FROM users WHERE name=%s",
        (username,)
    )

    mobile = cursor.fetchone()[0]

    while True:

        print("\n1.View Fruits")
        print("2.Add to Cart")
        print("3.Remove Cart")
        print("4.Generate Bill")
        print("5.Logout")

        ch = input("Enter choice: ")

        # -------- VIEW FRUITS --------
        if ch == "1":

            cursor.execute("SELECT * FROM fruits")

            for row in cursor.fetchall():
                print(row)

        # -------- ADD TO CART --------
        elif ch == "2":

            while True:

                fruit = input("Fruit name: ")
                qty = int(input("Quantity: "))

                cursor.execute(
                    "SELECT quantity, price FROM fruits WHERE name=%s",
                    (fruit,)
                )

                data = cursor.fetchone()

                if data:

                    stock_qty = data[0]
                    price = data[1]

                    if qty <= stock_qty:

                        amount = qty * price

                        cart.append((fruit, qty, amount))

                        total += amount

                        new_qty = stock_qty - qty

                        cursor.execute(
                            "UPDATE fruits SET quantity=%s WHERE name=%s",
                            (new_qty, fruit)
                        )

                        con.commit()

                        print("Added to cart!")

                    else:
                        print("Not enough stock!")

                else:
                    print("Fruit not found!")

                more = input("Add another fruit? (yes/no): ")

                if more.lower() != "yes":
                    break

        # -------- REMOVE FROM CART --------
        elif ch == "3":

            while True:

                fruit = input("Fruit name: ")
                qty = int(input("Quantity to remove: "))

                found = False

                for item in cart:

                    if item[0] == fruit:

                        found = True

                        # FULL REMOVE
                        if qty >= item[1]:

                            total -= item[2]

                            cart.remove(item)

                        # PARTIAL REMOVE
                        else:

                            price_per_qty = item[2] / item[1]

                            new_qty = item[1] - qty
                            new_amount = new_qty * price_per_qty

                            total -= qty * price_per_qty

                            cart.remove(item)

                            cart.append(
                                (fruit, int(new_qty), int(new_amount))
                            )

                        print("Cart updated!")
                        break

                if not found:
                    print("Fruit not found in cart!")

                more = input("Remove another fruit? (yes/no): ")

                if more.lower() != "yes":
                    break

        # -------- GENERATE BILL --------
        elif ch == "4":

            print("\n========== BILL ==========")

            print("Customer Name :", username)
            print("Mobile Number :", mobile)

            print("\nItems:")

            for item in cart:

                print(
                    item[0],
                    "x",
                    item[1],
                    "=",
                    item[2]
                )

            print("\nTotal Amount :", total)

            print("\n😊 Thank You! Visit Again")

            cursor.execute(
                "INSERT INTO sales(customer_name, mobile, total_amount) VALUES(%s,%s,%s)",
                (username, mobile, total)
            )

            con.commit()

        # -------- LOGOUT --------
        elif ch == "5":

            print("User Logout Successful!")
            break


# ---------------- MAIN MENU ----------------
while True:

    print("\n1.Admin")
    print("2.User")
    print("3.Exit")

    choice = input("Enter choice: ")

    # -------- ADMIN --------
    if choice == "1":

        print("\n1.Register")
        print("2.Login")

        ch = input("Enter choice: ")

        if ch == "1":
            admin_register()

        elif ch == "2":
            admin_login()

    # -------- USER --------
    elif choice == "2":

        print("\n1.Register")
        print("2.Login")

        ch = input("Enter choice: ")

        if ch == "1":
            user_register()

        elif ch == "2":
            user_login()

    # -------- EXIT --------
    elif choice == "3":

        print("😊 Thank You!")
        break
