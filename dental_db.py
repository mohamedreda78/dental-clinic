import sqlite3
import datetime

# ====================== إنشاء الداتا بيز ======================
conn = sqlite3.connect('dental_clinic.db')
cursor = conn.cursor()

# جدول المريض الأساسي
cursor.execute('''
CREATE TABLE IF NOT EXISTS patients (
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
    dentist_signature TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
''')

# جدول الأسنان (كل سن له رقم + حالته)
cursor.execute('''
CREATE TABLE IF NOT EXISTS teeth_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    tooth_number INTEGER NOT NULL,   -- رقم السن (1 إلى 32 أو 17 إلى 32 للفك السفلي)
    status TEXT,                     -- مثل: "Caries", "Missing", "Filling", "Crown", "Normal", "Impacted" ...
    notes TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
)
''')

conn.commit()
print("✅ تم إنشاء الداتا بيز بنجاح")

# ====================== دالة إضافة مريض جديد ======================
def add_patient():
    print("\n=== إدخال بيانات المريض ===")
    
    name = input("اسم المريض: ")
    age = int(input("العمر: ") or 0)
    gender = input("النوع (Male/Female): ")
    dob = input("تاريخ الميلاد (YYYY-MM-DD): ")
    phone = input("رقم التليفون: ")
    address = input("العنوان: ")
    med_history = input("التاريخ المرضي: ")
    allergies = input("الحساسية: ")
    complaint = input("الشكوى الرئيسية: ")
    diagnosis = input("التشخيص: ")
    plan = input("خطة العلاج: ")
    signature = input("توقيع الدكتور: ")

    cursor.execute('''
        INSERT INTO patients (
            patient_name, age, gender, date_of_birth, contact_number, address,
            medical_history, allergies, chief_complaint, diagnosis, treatment_plan, dentist_signature
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, age, gender, dob, phone, address, med_history, allergies, 
          complaint, diagnosis, plan, signature))
    
    patient_id = cursor.lastrowid
    conn.commit()
    print(f"✅ تم حفظ المريض رقم: {patient_id}")
    return patient_id

# ====================== دالة إضافة حالة الأسنان ======================
def add_teeth_status(patient_id):
    print("\n=== إدخال حالة الأسنان ===")
    print("هتدخل رقم السن (من 1 لـ 32) وحالته. اكتب 'done' لما تخلص.")

    while True:
        tooth = input("\nرقم السن (أو 'done' للانتهاء): ")
        if tooth.lower() == 'done':
            break
            
        try:
            tooth_num = int(tooth)
            if not 1 <= tooth_num <= 32:
                print("❌ رقم السن لازم يكون من 1 إلى 32")
                continue
                
            status = input(f"حالة السن رقم {tooth_num} (مثال: Caries, Missing, Filling, Normal...): ")
            notes = input("ملاحظات إضافية (اختياري): ")
            
            cursor.execute('''
                INSERT INTO teeth_status (patient_id, tooth_number, status, notes)
                VALUES (?, ?, ?, ?)
            ''', (patient_id, tooth_num, status, notes))
            
            conn.commit()
            print(f"✅ تم حفظ حالة السن {tooth_num}")
            
        except ValueError:
            print("❌ برجاء إدخال رقم صحيح")

# ====================== تشغيل البرنامج ======================
if __name__ == "__main__":
    patient_id = add_patient()
    add_teeth_status(patient_id)
    
    print("\n🎉 تم حفظ كل البيانات بنجاح!")
    conn.close()
    