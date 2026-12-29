
import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, session
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

CUSTOM_ISSUE = "Other / Custom Issue"


# Login Protection
def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect("/")
        return route_function(*args, **kwargs)
    return wrapper


# Database Connection
def get_db_connection():
    conn = sqlite3.connect("tickets.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create Database Table Automatically
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            issue TEXT NOT NULL,
            status TEXT DEFAULT 'Open'
        )
    """)

    conn.commit()
    conn.close()


# Capitalize Customer Name
def capitalize_name(name):
    return " ".join(
        word.capitalize() for word in name.strip().split()
    )


# Allowed IT Problems
ALLOWED_ISSUES = [
    "Laptop / Computer Not Working",
    "Internet / Wi-Fi Not Working",
    "Printer / Scanner Issue",
    "Software Installation Issue",
    "Login / Password Issue",
    "Email Not Working",
    "Keyboard / Mouse Issue",
    "Operating System Error",
    "Network Connection Issue",
    "Hardware Malfunction",
    "Data Access / File Permission Issue",
    "Application Error / Crash",
    "Computer Running Slow",
    "Virus / Security Alert",
    "Audio / Microphone / Speaker Issue"
]


# Validate and Prepare Issue
def prepare_issue(form):
    category = form.get("issue", "").strip()

    if category == CUSTOM_ISSUE:
        detail = form.get("custom_issue", "").strip()

        if len(detail) < 15:
            return None

        return CUSTOM_ISSUE + ": " + detail

    if category in ALLOWED_ISSUES:
        return category

    return None


# Correct Old Customer Names
def update_old_names():
    conn = get_db_connection()

    tickets = conn.execute(
        "SELECT id, name FROM tickets"
    ).fetchall()

    for ticket in tickets:
        correct_name = capitalize_name(ticket["name"])

        conn.execute(
            "UPDATE tickets SET name = ? WHERE id = ?",
            (correct_name, ticket["id"])
        )

    conn.commit()
    conn.close()


# Initialize Database for Local and Online Server
create_table()
update_old_names()


# Home Page
@app.route("/")
def home():
    if session.get("logged_in"):
        return redirect("/dashboard")

    return render_template("login.html")


# Admin Login
@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")

    admin_username = os.environ.get("ADMIN_USERNAME")
    admin_password = os.environ.get("ADMIN_PASSWORD")

    if (
        admin_username
        and admin_password
        and username == admin_username
        and password == admin_password
    ):
        session.clear()
        session["logged_in"] = True
        return redirect("/dashboard")

    return "<h2>Invalid Username or Password!</h2><a href='/'>Try Again</a>"


# Logout
@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect("/")


# Dashboard
@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM tickets"
    ).fetchone()[0]

    open_count = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE status='Open'"
    ).fetchone()[0]

    pending_count = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE status='Pending'"
    ).fetchone()[0]

    resolved_count = conn.execute(
        "SELECT COUNT(*) FROM tickets WHERE status='Resolved'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_tickets=total,
        open_tickets=open_count,
        pending_tickets=pending_count,
        resolved_tickets=resolved_count
    )


# Add New Ticket
@app.route("/add-ticket", methods=["GET", "POST"])
@login_required
def add_ticket():
    if request.method == "POST":
        name = capitalize_name(request.form.get("name", ""))
        issue = prepare_issue(request.form)

        if not name or not issue:
            return "Please enter a valid name and IT problem. Custom issue must be at least 15 characters.", 400

        conn = get_db_connection()

        conn.execute(
            "INSERT INTO tickets (name, issue, status) VALUES (?, ?, ?)",
            (name, issue, "Open")
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_ticket.html")


# View All Tickets
@app.route("/view-tickets")
@login_required
def view_tickets():
    conn = get_db_connection()

    tickets = conn.execute(
        "SELECT * FROM tickets ORDER BY id ASC"
    ).fetchall()

    conn.close()

    return render_template(
        "view_tickets.html",
        tickets=tickets
    )


# Search Ticket
@app.route("/search-ticket", methods=["GET", "POST"])
@login_required
def search_ticket():
    tickets = []
    searched = False

    if request.method == "POST":
        search_value = request.form.get("search", "").strip()
        searched = True

        conn = get_db_connection()

        if search_value.isdigit():
            tickets = conn.execute(
                "SELECT * FROM tickets WHERE id = ?",
                (int(search_value),)
            ).fetchall()
        else:
            tickets = conn.execute(
                "SELECT * FROM tickets WHERE name LIKE ? ORDER BY id ASC",
                ("%" + search_value + "%",)
            ).fetchall()

        conn.close()

    return render_template(
        "search_ticket.html",
        tickets=tickets,
        searched=searched
    )


# Edit Ticket
@app.route("/edit-ticket/<int:ticket_id>", methods=["GET", "POST"])
@login_required
def edit_ticket(ticket_id):
    conn = get_db_connection()

    if request.method == "POST":
        name = capitalize_name(request.form.get("name", ""))
        issue = prepare_issue(request.form)

        if not name or not issue:
            conn.close()
            return "Please enter a valid name and IT problem. Custom issue must be at least 15 characters.", 400

        conn.execute(
            "UPDATE tickets SET name = ?, issue = ? WHERE id = ?",
            (name, issue, ticket_id)
        )

        conn.commit()
        conn.close()

        return redirect("/view-tickets")

    ticket = conn.execute(
        "SELECT * FROM tickets WHERE id = ?",
        (ticket_id,)
    ).fetchone()

    conn.close()

    if ticket is None:
        return "Ticket Not Found", 404

    saved_issue = ticket["issue"]

    if saved_issue.startswith(CUSTOM_ISSUE + ": "):
        current_issue = CUSTOM_ISSUE
        custom_issue = saved_issue[len(CUSTOM_ISSUE) + 2:]
    else:
        current_issue = saved_issue
        custom_issue = ""

    return render_template(
        "edit_ticket.html",
        ticket=ticket,
        current_issue=current_issue,
        custom_issue=custom_issue
    )


# Update Ticket Status
@app.route("/update-status/<int:ticket_id>", methods=["POST"])
@login_required
def update_status(ticket_id):
    status = request.form.get("status", "")

    if status not in ["Open", "Pending", "Resolved"]:
        return "Invalid Status", 400

    conn = get_db_connection()

    conn.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (status, ticket_id)
    )

    conn.commit()
    conn.close()

    return redirect("/view-tickets")


# Delete Ticket
@app.route("/delete-ticket/<int:ticket_id>", methods=["POST"])
@login_required
def delete_ticket(ticket_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM tickets WHERE id = ?",
        (ticket_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/view-tickets")


# Run Flask App Locally
if __name__ == "__main__":
    app.run(debug=True)
