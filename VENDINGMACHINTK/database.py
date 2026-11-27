
import pyodbc

def connect_db():
    conn = pyodbc.connect(
        'DRIVER={ODBC Driver 18 for SQL Server};'
        'SERVER=DESKTOP-07C428F\\SQLEXPRESS;'
        'DATABASE=VendingMachineDB;'
        'Trusted_Connection=yes;'
        'TrustServerCertificate=yes;'
    )
    return conn


# Test connection
try:
    conn = connect_db()
    print("Connected to VendingMachineDB successfully!")

    conn.close()

except Exception as e:
    print("Database connection failed:", e)
