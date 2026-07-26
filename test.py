import pymysql
from connection import get_connection

# SQL statements to create tables (if not exists)
CREATE_TABLES = {
    "Admin": """
        CREATE TABLE IF NOT EXISTS Admin (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE,
            mobile VARCHAR(15) NOT NULL,
            password VARCHAR(100) NOT NULL,
            role VARCHAR(50) NOT NULL,
            status VARCHAR(20) DEFAULT 'Active'
        )
    """,
    "Staff": """
        CREATE TABLE IF NOT EXISTS Staff (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE,
            mobile VARCHAR(15) NOT NULL,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(100) NOT NULL,
            role VARCHAR(50) NOT NULL,
            status VARCHAR(20) DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "Doctor": """
        CREATE TABLE IF NOT EXISTS Doctor (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            specialization VARCHAR(100) NOT NULL,
            qualification VARCHAR(100) NOT NULL,
            mobile VARCHAR(15) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE,
            consultation_fee DECIMAL(10,2) NOT NULL,
            availability VARCHAR(20) DEFAULT 'Available',
            status VARCHAR(20) DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "Patient": """
        CREATE TABLE IF NOT EXISTS Patient (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            age INT NOT NULL,
            gender VARCHAR(10) NOT NULL,
            phone VARCHAR(15) NOT NULL,
            address VARCHAR(255) NOT NULL,
            blood_group VARCHAR(5) NOT NULL,
            medical_history TEXT,
            status VARCHAR(20) DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """,
    "Appointment": """
        CREATE TABLE IF NOT EXISTS Appointment (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT NOT NULL,
            doctor_id INT NOT NULL,
            appointment_date DATE NOT NULL,
            appointment_time TIME NOT NULL,
            status VARCHAR(20) DEFAULT 'Scheduled',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patient(id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES Doctor(id) ON DELETE CASCADE
        )
    """,
    "Billing": """
        CREATE TABLE IF NOT EXISTS Billing (
            id INT AUTO_INCREMENT PRIMARY KEY,
            patient_id INT NOT NULL,
            appointment_id INT NOT NULL,
            total_amount DECIMAL(10,2) NOT NULL,
            paid_amount DECIMAL(10,2) NOT NULL,
            payment_status VARCHAR(20) DEFAULT 'Unpaid',
            billing_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES Patient(id) ON DELETE CASCADE,
            FOREIGN KEY (appointment_id) REFERENCES Appointment(id) ON DELETE CASCADE
        )
    """,
    "Medicine": """
        CREATE TABLE IF NOT EXISTS Medicine (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            category VARCHAR(100) NOT NULL,
            quantity INT NOT NULL,
            price DECIMAL(10,2) NOT NULL,
            expiry_date DATE NOT NULL,
            status VARCHAR(20) DEFAULT 'Active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
}

# Sample data – 5 records per table
SAMPLE_DATA = {
    "Admin": [
        ("Super Admin", "admin@hospital.com", "9876543210", "admin123", "Admin", "Active"),
        ("John Manager", "john.manager@hospital.com", "9876543211", "manager456", "Admin", "Active"),
        ("Sarah Reception", "sarah.reception@hospital.com", "9876543212", "reception123", "Receptionist", "Active"),
        ("Mike Frontdesk", "mike.front@hospital.com", "9876543213", "mike456", "Receptionist", "Active"),
        ("Emily Clerk", "emily.clerk@hospital.com", "9876543214", "emily789", "Receptionist", "Inactive")
    ],
    "Staff": [
        ("Dr. Alice Nurse", "alice.nurse@hospital.com", "9876543215", "alice_n", "nurse123", "Nurse", "Active"),
        ("Bob Technician", "bob.tech@hospital.com", "9876543216", "bob_t", "tech456", "Technician", "Active"),
        ("Carol Receptionist", "carol.rec@hospital.com", "9876543217", "carol_r", "rec789", "Receptionist", "Active"),
        ("Dave Assistant", "dave.assist@hospital.com", "9876543218", "dave_a", "assist123", "Other", "Active"),
        ("Eve Staff", "eve.staff@hospital.com", "9876543219", "eve_s", "staff456", "Receptionist", "Inactive")
    ],
    "Doctor": [
        ("Dr. Abhay Sharma", "Cardiology", "MD", "9876543220", "abhay.sharma@hospital.com", 1500.00, "Available", "Active"),
        ("Dr. Priya Patel", "Dermatology", "MD", "9876543221", "priya.patel@hospital.com", 1200.00, "Available", "Active"),
        ("Dr. Rajesh Kumar", "Orthopedics", "MS", "9876543222", "rajesh.kumar@hospital.com", 1800.00, "Not Available", "Active"),
        ("Dr. Sunita Reddy", "Pediatrics", "MD", "9876543223", "sunita.reddy@hospital.com", 1000.00, "Available", "Active"),
        ("Dr. Vikram Singh", "Neurology", "DM", "9876543224", "vikram.singh@hospital.com", 2000.00, "Available", "Active")
    ],
    "Patient": [
        ("Rahul Verma", 45, "Male", "9876543226", "123 Main St, Mumbai", "O+", "Diabetes, Hypertension", "Active"),
        ("Sneha Iyer", 32, "Female", "9876543227", "456 Lake Rd, Chennai", "A+", "None", "Active"),
        ("Amit Singh", 28, "Male", "9876543228", "789 Hill Ave, Delhi", "B+", "Asthma", "Active"),
        ("Priya Nair", 55, "Female", "9876543229", "101 Palm St, Kochi", "AB+", "Heart condition", "Active"),
        ("Ravi Desai", 40, "Male", "9876543230", "202 Garden Lane, Bangalore", "O-", "Thyroid", "Active")
    ],
    "Appointment": [
        (1, 1, "2026-07-26", "09:30:00", "Scheduled"),
        (2, 2, "2026-07-26", "10:45:00", "Completed"),
        (3, 3, "2026-07-26", "11:15:00", "Scheduled"),
        (4, 4, "2026-07-27", "14:00:00", "Scheduled"),
        (5, 5, "2026-07-27", "15:30:00", "Cancelled")
    ],
    "Billing": [
        (1, 1, 1500.00, 1500.00, "Paid"),
        (2, 2, 1200.00, 1000.00, "Partial"),
        (3, 3, 1800.00, 0.00, "Unpaid"),
        (4, 4, 1000.00, 1000.00, "Paid"),
        (5, 5, 2000.00, 2000.00, "Paid")
    ],
    "Medicine": [
        ("Paracetamol", "Analgesic", 500, 5.00, "2027-01-01", "Active"),
        ("Amoxicillin", "Antibiotic", 300, 12.50, "2026-12-15", "Active"),
        ("Cetirizine", "Antihistamine", 200, 8.00, "2027-03-20", "Active"),
        ("Metformin", "Antidiabetic", 150, 15.00, "2026-11-30", "Active"),
        ("Atorvastatin", "Cholesterol", 100, 25.00, "2026-10-10", "Active")
    ]
}


def create_tables(connection):
    """Create all tables if they don't exist."""
    cursor = connection.cursor()
    for table_name, sql in CREATE_TABLES.items():
        try:
            cursor.execute(sql)
            print(f"✓ Table '{table_name}' created (or already exists).")
        except pymysql.Error as e:
            print(f"✗ Error creating table '{table_name}': {e}")
    cursor.close()


def insert_sample_data(connection):
    """Insert 5 sample records into each table, skipping if data already present."""
    cursor = connection.cursor()
    # For each table, check if empty; if so, insert.
    for table, records in SAMPLE_DATA.items():
        try:
            cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
            count = cursor.fetchone()['count']
            if count > 0:
                print(f"→ Table '{table}' already has data ({count} records). Skipping insert.")
                continue

            # Build INSERT statement based on table
            if table == "Admin":
                sql = """INSERT INTO Admin (name, email, mobile, password, role, status)
                         VALUES (%s, %s, %s, %s, %s, %s)"""
            elif table == "Staff":
                sql = """INSERT INTO Staff (name, email, mobile, username, password, role, status)
                         VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            elif table == "Doctor":
                sql = """INSERT INTO Doctor (name, specialization, qualification, mobile, email,
                         consultation_fee, availability, status)
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            elif table == "Patient":
                sql = """INSERT INTO Patient (name, age, gender, phone, address, blood_group,
                         medical_history, status)
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            elif table == "Appointment":
                sql = """INSERT INTO Appointment (patient_id, doctor_id, appointment_date,
                         appointment_time, status)
                         VALUES (%s, %s, %s, %s, %s)"""
            elif table == "Billing":
                sql = """INSERT INTO Billing (patient_id, appointment_id, total_amount,
                         paid_amount, payment_status)
                         VALUES (%s, %s, %s, %s, %s)"""
            elif table == "Medicine":
                sql = """INSERT INTO Medicine (name, category, quantity, price, expiry_date, status)
                         VALUES (%s, %s, %s, %s, %s, %s)"""
            else:
                print(f"✗ Unknown table '{table}' – skipping.")
                continue

            cursor.executemany(sql, records)
            connection.commit()
            print(f"✓ Inserted {len(records)} records into '{table}'.")

        except pymysql.Error as e:
            print(f"✗ Error inserting into '{table}': {e}")
            connection.rollback()
    cursor.close()


def main():
    conn = None
    try:
        conn = get_connection()
        print("Connected to database successfully.\n")

        # Create tables
        create_tables(conn)

        # Insert sample data
        insert_sample_data(conn)

        print("\n✅ Database setup complete. You can now run the Hospital Management System.")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
    finally:
        if conn:
            conn.close()
            print("Connection closed.")


if __name__ == "__main__":
    main()