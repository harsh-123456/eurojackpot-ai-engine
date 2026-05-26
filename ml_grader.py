import sqlite3
import json

# Official average payout tiers based on the analytical report
PAYOUT_TIERS = {
    (5, 2): 10000000, (5, 1): 500000, (5, 0): 50000,
    (4, 2): 2000,     (4, 1): 130,    (4, 0): 50,
    (3, 2): 40,       (3, 1): 12,     (3, 0): 10,
    (2, 2): 15,       (1, 2): 7,      (2, 1): 6
}

def grade_matrix(db_filepath="eurojackpot_engine.db"):
    print("🧠 Initiating Machine Learning Grading Loop...")
    conn = sqlite3.connect(db_filepath)
    cursor = conn.cursor()
    
    # 1. Fetch the most recently generated matrix
    cursor.execute("SELECT id, matrix_data FROM generated_matrices ORDER BY id DESC LIMIT 1")
    saved_matrix = cursor.fetchone()
    
    if not saved_matrix:
        print("⚠️ No generated matrices found in the database.")
        return
        
    matrix_id, matrix_json = saved_matrix
    lines_data = json.loads(matrix_json)
    
    # 2. Fetch the most recent ACTUAL draw to grade against
    # (In a fully live system, this runs after the API ingestion pulls the newest draw)
    cursor.execute("SELECT m1, m2, m3, m4, m5, e1, e2 FROM historical_draws ORDER BY id DESC LIMIT 1")
    actual_draw = cursor.fetchone()
    
    if not actual_draw:
        print("⚠️ No historical draws found to grade against.")
        return
        
    actual_mains = set(actual_draw[:5])
    actual_euros = set(actual_draw[5:])
    
    print(f"🎯 Grading against actual drawn numbers: Mains {list(actual_mains)} | Euros {list(actual_euros)}")
    print("-" * 50)
    
    total_yield = 0.0
    
    # 3. Grade every single line in the matrix
    for i, line in enumerate(lines_data, 1):
        line_mains = set(line["Main Numbers"])
        line_euros = set(line["Euro Numbers"])
        
        main_hits = len(line_mains.intersection(actual_mains))
        euro_hits = len(line_euros.intersection(actual_euros))
        
        match_tuple = (main_hits, euro_hits)
        payout = PAYOUT_TIERS.get(match_tuple, 0)
        
        if payout > 0:
            print(f"✅ Line {i:>2}: Matched {main_hits}+{euro_hits}! Yield: €{payout}")
            total_yield += payout
            
    # 4. Update the database with the final ML Score
    print("-" * 50)
    print(f"💶 Total Matrix Cost: €40.00")
    print(f"💰 Total Matrix Yield: €{total_yield}")
    
    roi = total_yield - 40.0
    print(f"📈 Net Profit/Loss (The Loss Function): €{roi}")
    
    cursor.execute("UPDATE generated_matrices SET win_score = ? WHERE id = ?", (total_yield, matrix_id))
    conn.commit()
    conn.close()
    print("💾 ML Score successfully saved to database for future algorithm weighting.")

if __name__ == "__main__":
    grade_matrix()