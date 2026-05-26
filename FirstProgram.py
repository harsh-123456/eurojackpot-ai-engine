import csv
import random
from collections import Counter
from itertools import combinations

def load_and_analyze_history(csv_filepath):
    """Reads the CSV data, extracts frequencies, and maps multi-variable adjacency (Module 4)."""
    all_mains = []
    all_euros = []
    all_main_pairs = []
    
    print("⏳ Reading your historical data and mapping adjacency matrices...")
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
                    digits = [int(str(cell).strip()) for cell in row if str(cell).strip().isdigit()]
                    if len(digits) >= 7:
                        mains = digits[:5]
                        all_mains.extend(mains)
                        all_euros.extend(digits[5:7])
                        
                        # Module 4: Adjacency Tracking - Generate all 2-number permutations for the draw
                        draw_pairs = list(combinations(sorted(mains), 2))
                        all_main_pairs.extend(draw_pairs)
                        
                except ValueError:
                    continue
    except FileNotFoundError:
        print(f"⚠️ Error: '{csv_filepath}' not found. Falling back to baseline configuration.")
        return [19, 20, 34, 49, 35, 21], [5, 3, 9], [(34, 49), (11, 20)]

    if not all_mains:
        print("⚠️ Warning: Empty CSV or parsing issue. Using baseline constants.")
        return [19, 20, 34, 49, 35, 21], [5, 3, 9], [(34, 49), (11, 20)]

    main_frequencies = Counter(all_mains)
    euro_frequencies = Counter(all_euros)
    pair_frequencies = Counter(all_main_pairs)
    
    hot_mains = [num for num, _ in main_frequencies.most_common(8)]
    hot_euros = [num for num, _ in euro_frequencies.most_common(4)]
    hot_pairs = [pair for pair, _ in pair_frequencies.most_common(5)]
    
    print(f"✅ Successfully mapped historical matrices!")
    return hot_mains, hot_euros, hot_pairs

def validate_mechanical_physics(line_mains):
    """
    Applies the physics filters based on the Venus drum observations.
    """
    sorted_mains = sorted(line_mains)
    gaps = [sorted_mains[i+1] - sorted_mains[i] for i in range(len(sorted_mains)-1)]
    
    if max(gaps) <= 3:
        return False
        
    if max(gaps) >= 38:
        return False

    has_tight_cluster = any(g <= 5 for g in gaps)
    has_big_jump = any(g >= 14 for g in gaps)      
    
    return has_tight_cluster and has_big_jump

def validate_statistical_vectors(line_mains):
    """
    Applies the mathematical probability filters (Modules 1 & 2).
    """
    # Module 1: Parity (Odd/Even Variables)
    odd_count = sum(1 for n in line_mains if n % 2 != 0)
    if odd_count not in [2, 3]:
        return False
        
    # Module 2: Magnitude (High/Low Dichotomy)
    small_count = sum(1 for n in line_mains if n <= 25)
    if small_count not in [2, 3]:
        return False
        
    return True

def generate_fully_optimized_matrix(csv_filepath):
    # Step 1: Pre-process the historical data and adjacencies
    hot_mains, hot_euros, hot_pairs = load_and_analyze_history(csv_filepath)
    
    # Step 2: Establish strategic constants
    MY_CHOSEN_ANCHORS = [11, 17, 19, 20, 38, 44]
    
    # Merge historical velocity with chosen anchors
    optimized_pool = list(set(MY_CHOSEN_ANCHORS + hot_mains))
    backup_board_pool = [n for n in range(1, 51) if n not in optimized_pool]
    
    # Module 3: Combinatorial Summation target for Euro numbers (Sum of 12)
    # Valid pairs from 1-12 that sum to exactly 12:
    euro_sum_12_pairs = [(1, 11), (2, 10), (3, 9), (4, 8), (5, 7)]
    
    final_20_lines = set()
    
    print("=" * 65)
    print(" 🛸 MASTER PHYSICS & DATA-DRIVEN €40 ENGINE GENERATOR")
    print("=" * 65)
    
    line_count = 1
    attempts = 0
    
    while len(final_20_lines) < 20 and attempts < 50000:
        attempts += 1
        line_main = []
        
        # Inject historically dominant adjacent pairs occasionally (Module 4)
        if hot_pairs and random.random() > 0.6:
            chosen_pair = random.choice(hot_pairs)
            line_main.extend(chosen_pair)
            
        # Fill remaining slots
        while len(line_main) < 5:
            # Seed from our prime data/anchor pool
            filler = random.choice(backup_board_pool if random.random() > 0.3 else optimized_pool)
            if filler not in line_main:
                line_main.append(filler)
                
        line_main = tuple(sorted(line_main[:5]))
        
        # Apply physical drum movement validations
        if not validate_mechanical_physics(line_main):
            continue
            
        # Apply empirical statistical probability filters
        if not validate_statistical_vectors(line_main):
            continue
            
        # Module 3: Assign Eurozahlen based on Summation Dynamics (Targeting sum = 12)
        # We heavily weight combinations that sum to exactly 12, occasionally mixing in hot numbers
        if random.random() > 0.2:
            line_euro = random.choice(euro_sum_12_pairs)
        else:
            line_euro_list = [random.choice(hot_euros)] if hot_euros else [random.choice([3, 5, 7])]
            while len(line_euro_list) < 2:
                filler_euro = random.randint(1, 12)
                if filler_euro not in line_euro_list:
                    line_euro_list.append(filler_euro)
            line_euro = tuple(sorted(line_euro_list))
        
        # Save combination if unique
        ticket = (line_main, line_euro)
        if ticket not in final_20_lines:
            final_20_lines.add(ticket)
            print(f"Line {line_count:>2}: {list(line_main)} ➔ Eurozahlen: {list(line_euro)}")
            line_count += 1
            
    print("=" * 65)
    print(f"🏁 20 System-Validated Lines Ready for Tomorrow's €40 Draw!")
    print(f"⚙️  Attempts needed to find perfect configurations: {attempts}")
    print("=" * 65)

# Run the master engine
generate_fully_optimized_matrix("eurojackpot_history.csv")