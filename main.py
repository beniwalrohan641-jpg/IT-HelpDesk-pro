import sqlite3
from database import create_table

create_table()

print("===== ADMIN LOGIN =====")

username = input("Enter username: ")
password = input("Enter password: ")

if username == "admin" and password == "admin123":
    print("Login Successful!")
else:
    print("Invalid Username or Password!")
    exit()


while True:
    print("\n===== TICKET MANAGEMENT SYSTEM =====")
    print("1. Add New Ticket")
    print("2. View All Tickets")
    print("3. Search Ticket")
    print("4. Update Ticket")
    print("5. Delete Ticket")
    print("6. Exit")

    choice = input("Enter your choice: ")

    if choice == "1":
        name = input("Enter customer name: ")
        issue = input("Enter problem: ")

        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO tickets (name, issue, status) VALUES (?, ?, 'Open')",
            (name, issue)
        )

        conn.commit()
        conn.close()

        print("Ticket added successfully!")

    elif choice == "2":
        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tickets")
        records = cursor.fetchall()

        
        for ticket in records:
         print("----------------------")
         print("Ticket ID:", ticket[0])
         print("Name:", ticket[1])
         print("Issue:", ticket[2])
         print("Status:", ticket[3])

        conn.close()

    
    elif choice == "3":
        tid = input("Enter Ticket ID to Search: ")

        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM tickets WHERE id = ?", (tid,)
        )
        ticket = cursor.fetchone()

        if ticket:
            print("\n===== TICKET DETAILS =====")
            print("Ticket ID:", ticket[0])
            print("Name:", ticket[1])
            print("Issue:", ticket[2])
            print("Status:", ticket[3])
        else:
            print("Ticket not found!")

        conn.close()

    elif choice == "4":
        tid = input("Enter Ticket ID to Update: ")

        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM tickets WHERE id = ?", (tid,))
        ticket = cursor.fetchone()

        if ticket:
            print("\n===== CURRENT TICKET DETAILS =====")
            print("Ticket ID:", ticket[0])
            print("Name:", ticket[1])
            print("Issue:", ticket[2])
            print("Status:", ticket[3])

            name = input("Enter New Name: ")
            issue = input("Enter New Issue: ")

            print("\nSelect New Status:")
            print("1. Open")
            print("2. Pending")
            print("3. Resolved")

            status_choice = input("Enter choice: ")

            if status_choice == "1":
                status = "Open"
            elif status_choice == "2":
                status = "Pending"
            elif status_choice == "3":
                status = "Resolved"
            else:
                print("Invalid Status Choice!")
                conn.close()
                continue

            cursor.execute(
                "UPDATE tickets SET name = ?, issue = ?, status = ? WHERE id = ?",
                (name, issue, status, tid)
            )

            conn.commit()
            print("Ticket Updated Successfully!")

        else:
            print("Ticket not found!")

        conn.close()

    elif choice == "5":
        tid = int(input("Enter Ticket ID to delete: "))

        conn = sqlite3.connect("tickets.db")
        cursor = conn.cursor()

        cursor.execute("DELETE FROM tickets WHERE id = ?", (tid,))
        conn.commit()

        if cursor.rowcount > 0:
            print("Ticket deleted successfully!")
        else:
            print("Ticket not found!")

        conn.close()

    elif choice == "6":
        print("Thank you!")
        break

    else:
        print("Invalid choice!")