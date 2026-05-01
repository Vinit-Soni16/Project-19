from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import mysql.connector

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "supersecretkey123"  # Change this to a secure random key

# MySQL Database Config
db_config = {
    "host": "localhost",
    "user": "root",        # change to your MySQL user
    "password": "password", # change to your MySQL password
    "database": "darkaegis_db"
}

def get_db_connection():
    """Establishes a connection to the MySQL database."""
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print("❌ Error connecting to MySQL:", err)
        return None

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

# ---------------- FORM SUBMISSION ----------------
@app.route("/submit", methods=["POST"])
def submit_form():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    message = data.get("message")

    if not name or not email or not message:
        return jsonify({"success": False, "message": "All fields are required!"}), 400

    conn = get_db_connection()
    if conn is None:
        return jsonify({"success": False, "message": "❌ Server Error: Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        query = "INSERT INTO contact_form (name, email, message) VALUES (%s, %s, %s)"
        cursor.execute(query, (name, email, message))
        conn.commit()  # Add conn.commit() to save the data
        cursor.close()
        return jsonify({"success": True, "message": "Message sent successfully!"}), 200
    except Exception as e:
        conn.rollback()
        print("❌ Error saving form data:", e)
        return jsonify({"success": False, "message": "❌ Error saving data to database"}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()

# ---------------- AUTHENTICATION & ADMIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Admin credentials
        # Note: In a real application, you should never hardcode credentials like this.
        if username == "methiji" and password == "P@ssw0rd":
            session["admin_logged_in"] = True
            return redirect(url_for("view_messages"))
        else:
            return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("login"))

# ---------------- PROTECTED ADMIN PAGE ----------------
@app.route("/messages")
def view_messages():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = get_db_connection()
    if conn is None:
        return render_template("messages.html", error="Database connection failed")

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, email, message, submitted_at FROM contact_form ORDER BY submitted_at DESC")
        messages = cursor.fetchall()
        cursor.close()
        return render_template("messages.html", messages=messages)
    except Exception as e:
        print("❌ Error fetching messages:", e)  # log error
        return render_template("messages.html", error="Error fetching messages from database")
    finally:
        if conn and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    app.run(debug=True)
