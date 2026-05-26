import sqlite3
import csv

def setup_database(db_name="eurojackpot_engine.db"):
    print(f"🗄️ Initializing SQLite database: {db_name}")
    # This creates the file if it doesn't exist, and connects to it
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Create table for historical draws
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS historical_draws (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draw_date TEXT UNIQUE,
            m1 INTEGER, m2 INTEGER, m3 INTEGER, m4 INTEGER, m5 INTEGER,
            e1 INTEGER, e2 INTEGER
        )
    ''')
    
    # Create table for the ML Feedback Loop (where we save your generated lines)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS generated_matrices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            target_draw_date TEXT,
            generation_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            matrix_data TEXT,
            win_score REAL DEFAULT 0.0
        )
    ''')
    
    conn.commit()
    print("✅ Database schema created successfully.")
    return conn

def migrate_csv_to_sqlite(csv_filepath, conn):
    print(f"⏳ Migrating data from {csv_filepath} to SQLite...")
    cursor = conn.cursor()
    
    success_count = 0
    try:
        with open(csv_filepath, mode='r', encoding='utf-8-sig', errors='ignore') as file:
            sample = file.read(2048)
            file.seek(0)
            delimiter = ';' if ';' in sample else ','
            reader = csv.reader(file, delimiter=delimiter)
            
            for row in reader:
                if not row or len(row) < 7:
                    continue
                try:
                    # Assuming Date is the first column, followed by numbers
                    draw_date = str(row[0]).strip()
                    digits = [int(str(cell).strip()) for cell in row[1:] if str(cell).strip().isdigit()]
                    
                    if len(digits) >= 7:
                        # INSERT OR IGNORE prevents duplicate draws if you run this twice
                        cursor.execute('''
                            INSERT OR IGNORE INTO historical_draws 
                            (draw_date, m1, m2, m3, m4, m5, e1, e2) 
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (draw_date, digits[0], digits[1], digits[2], digits[3], digits[4], digits[5], digits[6]))
                        success_count += 1
                except ValueError:
                    continue
        
        conn.commit()
        print(f"🚀 Migration complete! Successfully processed {success_count} historical draws.")
        
    except FileNotFoundError:
        print(f"⚠️ Error: '{csv_filepath}' not found. Make sure it's in the same folder.")

if __name__ == "__main__":
    print("=" * 65)
    print(" 🛠️ DATABASE INITIALIZATION & MIGRATION")
    print("=" * 65)
    
    # Connect to DB and migrate data
    db_connection = setup_database()
    migrate_csv_to_sqlite("eurojackpot_history.csv", db_connection)
    db_connection.close()