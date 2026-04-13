from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

DB_NAME = "dental_db.db"   # اسم الداتا بيز الجديد

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# ====================== Home Page - Search ======================
@app.route("/", methods=["GET", "POST"])
def index():
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        search_term = request.form.get("search_term", "").strip()
        cursor.execute("""
            SELECT id, patient_name, age, gender, diagnosis, created_at 
            FROM patients 
            WHERE patient_name LIKE ? 
            ORDER BY id DESC
        """, (f"%{search_term}%",))
    else:
        cursor.execute("""
            SELECT id, patient_name, age, gender, diagnosis, created_at 
            FROM patients 
            ORDER BY id DESC
        """)

    patients = cursor.fetchall()
    conn.close()

    return render_template("index.html", patients=patients)

# ====================== Patient Details Page ======================
@app.route("/patient/<int:patient_id>")
def patient_detail(patient_id):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    patient = cursor.fetchone()

    if not patient:
        conn.close()
        return "<h2 class='text-danger text-center mt-5'>Patient not found</h2>", 404

    cursor.execute("""
        SELECT tooth_number, status, notes 
        FROM teeth_status 
        WHERE patient_id = ? 
        ORDER BY tooth_number
    """, (patient_id,))

    teeth = cursor.fetchall()
    conn.close()

    return render_template("patient.html", patient=patient, teeth=teeth)


if __name__ == "__main__":
    app.run(debug=True)