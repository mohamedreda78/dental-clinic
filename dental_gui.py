import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

DB_NAME = "dental_db.db"

class DentalApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Dental Clinic Management System")
        self.geometry("1280x850")
        
        self.conn = sqlite3.connect(DB_NAME)
        self.cursor = self.conn.cursor()
        self.create_tables()
        
        self.patient_id = None
        self.gender_var = ctk.StringVar(value="Male")
        
        self.create_widgets()

    def create_tables(self):
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            date_of_birth TEXT,
            contact_number TEXT,
            address TEXT,
            medical_history TEXT,
            allergies TEXT,
            chief_complaint TEXT,
            diagnosis TEXT,
            treatment_plan TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )''')
        
        self.cursor.execute('''CREATE TABLE IF NOT EXISTS teeth_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            tooth_number INTEGER NOT NULL,
            status TEXT,
            notes TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )''')
        self.conn.commit()

    def create_widgets(self):
        # Main Title
        title = ctk.CTkLabel(self, text="Dental Clinic Management System", 
                             font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(pady=20)

        # Main Container Frame
        main_container = ctk.CTkFrame(self)
        main_container.pack(fill="both", expand=True, padx=30, pady=10)

        # ================== Left Side: Patient Information ==================
        left_frame = ctk.CTkFrame(main_container)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 15))

        ctk.CTkLabel(left_frame, text="Patient Information", 
                     font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)

        fields = [
            ("Patient Name", "patient_name"),
            ("Age", "age"),
            ("Gender", "gender"),
            ("Date of Birth", "date_of_birth"),
            ("Contact Number", "contact_number"),
            ("Address", "address"),
            ("Medical History", "medical_history"),
            ("Allergies", "allergies"),
            ("Chief Complaint", "chief_complaint"),
            ("Diagnosis", "diagnosis"),
            ("Treatment Plan", "treatment_plan"),
        ]

        self.entries = {}
        for i, (label_text, key) in enumerate(fields):
            frame = ctk.CTkFrame(left_frame)
            frame.pack(fill="x", padx=10, pady=6)

            lbl = ctk.CTkLabel(frame, text=label_text + ":", width=140, anchor="e", 
                               font=ctk.CTkFont(weight="bold"))
            lbl.pack(side="left", padx=10)

            if key == "gender":
                menu = ctk.CTkOptionMenu(frame, values=["Male", "Female"], 
                                         variable=self.gender_var, width=250)
                menu.pack(side="left", padx=10)
                self.entries[key] = self.gender_var
            else:
                entry = ctk.CTkEntry(frame, width=250, placeholder_text=label_text)
                entry.pack(side="left", padx=10)
                self.entries[key] = entry

        # Save Button
        ctk.CTkButton(left_frame, text="Save New Patient", height=45, 
                      font=ctk.CTkFont(size=16), command=self.save_patient).pack(pady=20)

        # ================== Right Side: Teeth Status ==================
        right_frame = ctk.CTkFrame(main_container, width=500)
        right_frame.pack(side="right", fill="both", padx=(15, 0))

        ctk.CTkLabel(right_frame, text="Teeth Status", 
                     font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)

        # Teeth Input Fields
        teeth_input_frame = ctk.CTkFrame(right_frame)
        teeth_input_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(teeth_input_frame, text="Tooth Number:").pack(anchor="w", padx=10, pady=5)
        self.tooth_entry = ctk.CTkEntry(teeth_input_frame, width=300, placeholder_text="1 - 32")
        self.tooth_entry.pack(padx=10, pady=5)

        ctk.CTkLabel(teeth_input_frame, text="Status:").pack(anchor="w", padx=10, pady=5)
        self.status_entry = ctk.CTkEntry(teeth_input_frame, width=300, 
                                         placeholder_text="Caries, Missing, Filling, Normal...")
        self.status_entry.pack(padx=10, pady=5)

        ctk.CTkLabel(teeth_input_frame, text="Notes:").pack(anchor="w", padx=10, pady=5)
        self.notes_entry = ctk.CTkEntry(teeth_input_frame, width=300)
        self.notes_entry.pack(padx=10, pady=5)

        ctk.CTkButton(right_frame, text="Add Tooth Status", height=40,
                      command=self.add_tooth_status).pack(pady=15)

        # ================== Bottom Buttons ==================
        bottom_frame = ctk.CTkFrame(self)
        bottom_frame.pack(fill="x", pady=20, padx=30)

        ctk.CTkButton(bottom_frame, text="View Database", height=45, 
                      fg_color="green", font=ctk.CTkFont(size=16),
                      command=self.show_database).pack(side="left", padx=10)

        ctk.CTkButton(bottom_frame, text="Clear Entire Database", height=45,
                      fg_color="#8B0000", hover_color="#660000",
                      font=ctk.CTkFont(size=16),
                      command=self.clear_database).pack(side="right", padx=10)

    def save_patient(self):
        data = {}
        for key, widget in self.entries.items():
            if key == "gender":
                data[key] = widget.get()
            elif key == "age":
                try:
                    data[key] = int(widget.get()) if widget.get() else None
                except:
                    data[key] = None
            else:
                data[key] = widget.get().strip()

        if not data.get("patient_name"):
            messagebox.showerror("Error", "Patient Name is required!")
            return

        try:
            self.cursor.execute('''INSERT INTO patients 
                (patient_name, age, gender, date_of_birth, contact_number, address,
                 medical_history, allergies, chief_complaint, diagnosis, treatment_plan)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (data["patient_name"], data["age"], data["gender"], data["date_of_birth"],
                 data["contact_number"], data["address"], data["medical_history"],
                 data["allergies"], data["chief_complaint"], data["diagnosis"], data["treatment_plan"]))
            
            self.patient_id = self.cursor.lastrowid
            self.conn.commit()
            messagebox.showinfo("Success", f"Patient saved successfully!\nPatient ID: {self.patient_id}")
            
            # Clear fields after save
            for key, widget in self.entries.items():
                if key != "gender" and isinstance(widget, ctk.CTkEntry):
                    widget.delete(0, "end")
            self.gender_var.set("Male")
            
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def add_tooth_status(self):
        if not self.patient_id:
            messagebox.showwarning("Warning", "Please save the patient first!")
            return

        try:
            tooth_num = int(self.tooth_entry.get().strip())
            if not 1 <= tooth_num <= 32:
                raise ValueError
        except:
            messagebox.showerror("Error", "Tooth number must be between 1 and 32")
            return

        status = self.status_entry.get().strip()
        if not status:
            messagebox.showerror("Error", "Status is required!")
            return

        self.cursor.execute("""
            INSERT INTO teeth_status (patient_id, tooth_number, status, notes) 
            VALUES (?, ?, ?, ?)
        """, (self.patient_id, tooth_num, status, self.notes_entry.get().strip()))
        
        self.conn.commit()
        messagebox.showinfo("Success", f"Tooth {tooth_num} status added successfully!")

        # Clear teeth fields
        self.tooth_entry.delete(0, "end")
        self.status_entry.delete(0, "end")
        self.notes_entry.delete(0, "end")

    def show_database(self):
        db_win = ctk.CTkToplevel(self)
        db_win.title("Database - All Patients")
        db_win.geometry("1400x780")

        columns = ("ID", "Name", "Age", "Gender", "Phone", "Diagnosis", "Created At")
        tree = ttk.Treeview(db_win, columns=columns, show="headings", height=25)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100 if col in ["ID", "Age", "Gender"] else 200 if col == "Name" else 180)

        tree.pack(padx=20, pady=15, fill="both", expand=True)

        self.load_patients(tree)

        # Buttons
        btn_frame = ctk.CTkFrame(db_win)
        btn_frame.pack(pady=10)

        ctk.CTkButton(btn_frame, text="Refresh", command=lambda: self.load_patients(tree)).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="View Full Record", fg_color="blue", 
                      command=lambda: self.view_full_record(tree, db_win)).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="Edit Patient", fg_color="#FF8C00", 
                      command=lambda: self.edit_patient(tree, db_win)).pack(side="left", padx=8)
        ctk.CTkButton(btn_frame, text="Delete Patient", fg_color="red", 
                      command=lambda: self.delete_patient(tree, db_win)).pack(side="left", padx=8)

    def load_patients(self, tree):
        for item in tree.get_children():
            tree.delete(item)
        self.cursor.execute("""
            SELECT id, patient_name, age, gender, contact_number, diagnosis, created_at 
            FROM patients ORDER BY id DESC
        """)
        for row in self.cursor.fetchall():
            tree.insert("", "end", values=row)

    def get_selected_id(self, tree):
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a patient!")
            return None
        return tree.item(selected[0])["values"][0]

    def view_full_record(self, tree, parent):
        pid = self.get_selected_id(tree)
        if not pid: return
        # ... (نفس الكود السابق لعرض السجل الكامل - يمكنك نسخه من الرد السابق إذا أردت)

    def edit_patient(self, tree, parent):
        # ... (نفس كود التعديل السابق)
        pass   # لو عايز أضيفه كامل قولي

    def delete_patient(self, tree, parent):
        pid = self.get_selected_id(tree)
        if not pid: return
        if messagebox.askyesno("Confirm", f"Delete patient ID {pid} and all teeth data?"):
            self.cursor.execute("DELETE FROM teeth_status WHERE patient_id=?", (pid,))
            self.cursor.execute("DELETE FROM patients WHERE id=?", (pid,))
            self.conn.commit()
            messagebox.showinfo("Success", "Patient deleted successfully.")
            self.load_patients(tree)

    def clear_database(self):
        if messagebox.askyesno("WARNING", "Delete ALL patients and teeth data?\nThis action cannot be undone!"):
            if messagebox.askyesno("FINAL CONFIRMATION", "Are you absolutely sure?"):
                try:
                    self.cursor.execute("DELETE FROM teeth_status")
                    self.cursor.execute("DELETE FROM patients")
                    self.cursor.execute("DELETE FROM sqlite_sequence WHERE name='patients'")
                    self.conn.commit()
                    messagebox.showinfo("Success", "Database has been completely cleared.\nID numbering has been reset.")
                except Exception as e:
                    messagebox.showerror("Error", str(e))

    def on_closing(self):
        if messagebox.askokcancel("Exit", "Close the program?"):
            self.conn.close()
            self.destroy()

if __name__ == "__main__":
    app = DentalApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()