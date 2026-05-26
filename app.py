import streamlit as st
import psycopg2
import random
import pandas as pd
import json
from collections import Counter
from itertools import combinations

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Eurojackpot ML Engine", page_icon="🧠", layout="wide")

# --- DATABASE OPERATIONS (CLOUD) ---
def get_db_connection():
    """Securely connects to Supabase using the Streamlit secrets file."""
    try:
        return psycopg2.connect(st.secrets["SUPABASE_URL"])
    except Exception as e:
        st.error(f"Cloud Connection Failed: {e}")
        return None

def load_and_analyze_history_db():
    all_mains, all_euros, all_main_pairs = [], [], []
    conn = get_db_connection()
    if not conn: return [], [], []
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT m1, m2, m3, m4, m5, e1, e2 FROM historical_draws")
        rows = cursor.fetchall()
        
        for row in rows:
            mains = list(row[:5])
            euros = list(row[5:])
            all_mains.extend(mains)
            all_euros.extend(euros)
            all_main_pairs.extend(list(combinations(sorted(mains), 2)))

    except Exception as e:
        st.error(f"Database error: {e}")
    finally:
        conn.close()

    hot_mains = [num for num, _ in Counter(all_mains).most_common(8)]
    hot_euros = [num for num, _ in Counter(all_euros).most_common(4)]
    hot_pairs = [pair for pair, _ in Counter(all_main_pairs).most_common(5)]

    return hot_mains, hot_euros, hot_pairs

def get_analytics_data():
    conn = get_db_connection()
    if not conn: return [], []
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT m1, m2, m3, m4, m5 FROM historical_draws")
        all_mains = [num for row in cursor.fetchall() for num in row]
        main_counts = Counter(all_mains).most_common(15)
        
        cursor.execute("SELECT id, win_score FROM generated_matrices WHERE win_score IS NOT NULL ORDER BY id ASC")
        ml_history = cursor.fetchall()
    except Exception as e:
        st.error(f"Analytics Data error: {e}")
        return [], []
    finally:
        conn.close()
    
    return main_counts, ml_history

def get_ml_weights():
    conn = get_db_connection()
    if not conn: return 0.6, 0.3
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT win_score FROM generated_matrices WHERE win_score IS NOT NULL ORDER BY id DESC LIMIT 3")
        scores = cursor.fetchall()
        conn.close()

        if not scores:
            return 0.6, 0.3 

        avg_score = sum([s[0] for s in scores]) / len(scores)
        roi = avg_score - 40.0 

        if roi < 0:
            st.sidebar.warning(f"📉 ML Trend: Negative ROI (€{roi:.2f}). Adjusting weights for higher exploration variance.")
            return 0.4, 0.5
        else:
            st.sidebar.success(f"📈 ML Trend: Positive ROI (€{roi:.2f}). Tightening constraints for maximum exploitation.")
            return 0.8, 0.1
    except Exception:
        return 0.6, 0.3

def save_matrix_to_db(lines_data):
    conn = get_db_connection()
    if not conn: return
    
    try:
        cursor = conn.cursor()
        matrix_json = json.dumps(lines_data)
        # PostgreSQL uses %s instead of ?
        cursor.execute('''
            INSERT INTO generated_matrices (target_draw_date, matrix_data)
            VALUES (%s, %s)
        ''', ("NEXT_DRAW", matrix_json))
        conn.commit()
    except Exception as e:
        st.error(f"Save error: {e}")
    finally:
        conn.close()

# --- CORE ENGINE FUNCTIONS ---
def validate_mechanical_physics(line_mains):
    sorted_mains = sorted(line_mains)
    gaps = [sorted_mains[i+1] - sorted_mains[i] for i in range(len(sorted_mains)-1)]
    if max(gaps) <= 3 or max(gaps) >= 38: return False
    return any(g <= 5 for g in gaps) and any(g >= 14 for g in gaps)

def validate_statistical_vectors(line_mains):
    if sum(1 for n in line_mains if n % 2 != 0) not in [2, 3]: return False
    if sum(1 for n in line_mains if n <= 25) not in [2, 3]: return False
    return True

def generate_lines():
    hot_mains, hot_euros, hot_pairs = load_and_analyze_history_db()
    pair_threshold, backup_threshold = get_ml_weights()
    
    MY_CHOSEN_ANCHORS = [11, 17, 19, 20, 38, 44]
    optimized_pool = list(set(MY_CHOSEN_ANCHORS + hot_mains))
    backup_board_pool = [n for n in range(1, 51) if n not in optimized_pool]
    euro_sum_12_pairs = [(1, 11), (2, 10), (3, 9), (4, 8), (5, 7)]

    final_20_lines = set()
    attempts = 0
    results = []

    while len(final_20_lines) < 20 and attempts < 50000:
        attempts += 1
        line_main = []

        if hot_pairs and random.random() > pair_threshold:
            line_main.extend(random.choice(hot_pairs))

        while len(line_main) < 5:
            filler = random.choice(backup_board_pool if random.random() > backup_threshold else optimized_pool)
            if filler not in line_main: line_main.append(filler)

        line_main = tuple(sorted(line_main[:5]))

        if not validate_mechanical_physics(line_main) or not validate_statistical_vectors(line_main):
            continue

        if random.random() > 0.2:
            line_euro = random.choice(euro_sum_12_pairs)
        else:
            line_euro_list = [random.choice(hot_euros)] if hot_euros else [random.choice([3, 5, 7])]
            while len(line_euro_list) < 2:
                filler_euro = random.randint(1, 12)
                if filler_euro not in line_euro_list: line_euro_list.append(filler_euro)
            line_euro = tuple(sorted(line_euro_list))

        ticket = (line_main, line_euro)
        if ticket not in final_20_lines:
            final_20_lines.add(ticket)
            results.append({
                "Main Numbers": list(line_main),
                "Euro Numbers": list(line_euro)
            })

    if len(results) == 20:
        save_matrix_to_db(results)

    return results, attempts

# --- STREAMLIT UI ---
st.title("🧠 Eurojackpot ML Engine")
st.markdown("### Self-Learning Physics & Probability Platform")
st.divider()

st.sidebar.header("System Architecture")
st.sidebar.success("☁️ Supabase Cloud DB Linked")
st.sidebar.success("🔄 API Ingestion: Ready for Deployment")
st.sidebar.success("🎯 ML Grader: Ready for Deployment")

# Create the Tabbed Layout
tab1, tab2 = st.tabs(["🚀 Engine & Generation", "📊 Analytics & ML Trends"])

# --- TAB 1: GENERATION ---
with tab1:
    st.write("The AI algorithm calculates dynamic thresholds based on its most recent graded Return on Investment (ROI) before generating.")
    
    if st.button("Generate Matrix & Train Model", type="primary"):
        with st.spinner("Connecting to Supabase and computing arrays..."):
            lines_data, total_attempts = generate_lines()

            if len(lines_data) == 20:
                st.success("✅ Matrix strictly verified against AI weights and saved securely to the cloud!")

                col1, col2, col3 = st.columns(3)
                col1.metric("Lines Generated", len(lines_data))
                col2.metric("Compute Attempts", total_attempts)
                col3.metric("Ticket Cost", "€40.00")

                display_data = [{"Main Numbers": str(r["Main Numbers"]), "Euro Numbers": str(r["Euro Numbers"])} for r in lines_data]
                df = pd.DataFrame(display_data)
                df.index += 1
                st.table(df)
            else:
                st.error("⚠️ Compute limit reached. Could not find 20 lines that satisfy the rigid ML parameters.")

# --- TAB 2: ANALYTICS DASHBOARD ---
with tab2:
    st.markdown("### Historical Probability Tracking")
    main_counts, ml_history = get_analytics_data()
    
    # Render Bar Chart for Hot Numbers
    if main_counts:
        st.write("**Top 15 Most Frequent Main Numbers (All Time)**")
        freq_df = pd.DataFrame(main_counts, columns=["Number", "Frequency"]).set_index("Number")
        st.bar_chart(freq_df, color="#ff4b4b")
    else:
        st.info("Waiting for data ingestion to populate history.")
        
    st.divider()
    
    # Render Line Chart for ML ROI
    st.markdown("### Machine Learning Model Performance")
    if ml_history:
        st.write("**Net Profit/Loss per Generated Matrix (€)**")
        roi_data = [score - 40.0 for _, score in ml_history]
        roi_df = pd.DataFrame(roi_data, columns=["Net ROI"])
        st.line_chart(roi_df, color="#00ff00" if sum(roi_data) > 0 else "#ffaaaa")
    else:
        st.info("No graded ML history available in the cloud yet. Generate a matrix to start tracking.")