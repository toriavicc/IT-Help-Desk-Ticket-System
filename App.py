from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Connect to our database
def get_db_connection():
    connection = sqlite3.connect('tickets.db')
    connection.row_factory = sqlite3.Row
    return connection

# Create the tickets table
def create_table():
    connection = get_db_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            category TEXT NOT NULL,
            priority INTEGER NOT NULL,
            description TEXT NOT NULL,
            status TEXT DEFAULT 'Open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

# Display the form and all tickets
@app.route("/")
def home():
    connection = get_db_connection()

    tickets = connection.execute(
        "SELECT * FROM tickets ORDER BY id DESC"
    ).fetchall()

    total = connection.execute(
        "SELECT COUNT(*) FROM tickets"
    ).fetchone()[0]

    open_count = connection.execute(
        "SELECT COUNT(*) FROM tickets WHERE status = 'Open'"
    ).fetchone()[0]

    progress_count = connection.execute(
        "SELECT COUNT(*) FROM tickets WHERE status = 'In Progress'"
    ).fetchone()[0]

    resolved_count = connection.execute(
        "SELECT COUNT(*) FROM tickets WHERE status = 'Resolved'"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "index.html",
        tickets=tickets,
        total=total,
        open_count=open_count,
        progress_count=progress_count,
        resolved_count=resolved_count
    )

# Save a submitted ticket
@app.route("/submit", methods=["POST"])
def submit_ticket():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    category = request.form.get("category", "")
    priority = request.form.get("priority", "")
    description = request.form.get("description", "").strip()

    if not all([name, email, category, priority, description]):
        return "Please complete all fields.", 400

    connection = get_db_connection()

    conection = connection.execute("""
        INSERT INTO tickets 
        (name, email, category, priority, description)
        VALUES (?, ?, ?, ?, ?)
    """, (name, email, category, priority, description))

    connection.commit()
    connection.close()

    return redirect(url_for("home"))

#Update a ticket's status
@app.route("/update/<int:ticket_id>", methods=["POST"])
def update_ticket(ticket_id):
    new_status = request.form.get("status")

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        return "Invalid ticket status.", 400

    connection = get_db_connection()

    connection.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (new_status, ticket_id)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))

# Delete a ticket
@app.route("/delete/<int:ticket_id>", methods=["POST"])
def delete_ticket(ticket_id):
    connection = get_db_connection()

    connection.execute(
        "DELETE FROM tickets WHERE id = ?",
        (ticket_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("home"))

if __name__ == "__main__":
    create_table()
    app.run(debug=True)