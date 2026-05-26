import psycopg2
import os
import json

# Official average payout tiers based on the analytical report
PAYOUT_TIERS = {
    (5, 2): 10000000, (5, 1): 500000, (5, 0): 50000,
    (4, 2): 2000,     (4, 1): 130,    (4, 0): 50,
    (3, 2): 40,       (3, 1): 12,     (3, 0): 10,
    (2, 2): 15,       (1, 2): 7,      (2, 1): 6
}

def grade_matrix():
    print("🧠 Initiating Cloud ML Grading Loop...")
    
    # Securely grab the master key from the cloud environment
    db_url = os.environ.get("SUPABASE_URL")
    if not db_url:
        print("⚠️ SUPABASE_URL not found. Aborting.")
        return

    try:
        conn = psycopg2.connect(db_url)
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
        cursor.execute("SELECT m1, m2, m3, m4, m5, e1, e2 FROM historical_draws ORDER BY id DESC LIMIT 1")
        actual_draw = cursor.fetchone()
        
        if not actual_draw:
            print("⚠️ No historical draws found to grade against.")
            return
            
        actual_mains = set(actual_draw[:5])
        actual_euros = set(actual_draw[5:])
        
        print(f"🎯 Grading against actual drawn numbers: Mains {list(actual_mains)} | Euros {list(actual_euros)}")
        
        total_yield = 0.0
        
        # 3. Grade the lines
        for i, line in enumerate(lines_data, 1):
            main_hits = len(set(line["Main Numbers"]).intersection(actual_mains))
            euro_hits = len(set(line["Euro Numbers"]).intersection(actual_euros))
            
            payout = PAYOUT_TIERS.get((main_hits, euro_hits), 0)
            if payout > 0:
                print(f"✅ Line {i:>2}: Matched {main_hits}+{euro_hits}! Yield: €{payout}")
                total_yield += payout
                
        # 4. Update the cloud database with the ML Score
        cursor.execute("UPDATE generated_matrices SET win_score = %s WHERE id = %s", (total_yield, matrix_id))
        conn.commit()
        print(f"💾 ML Score (€{total_yield - 40.0}) successfully saved to Cloud DB.")
        
    except Exception as e:
        print(f"❌ Error during grading: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    grade_matrix()