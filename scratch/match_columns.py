import json

def match_columns():
    with open("sample_structure_perfect.json", encoding="utf-8") as f:
        data = json.load(f)
        
    tables = []
    def find_tables(node):
        if isinstance(node, dict):
            if node.get("Type") == "Table":
                tables.append(node)
            for kid in node.get("Kids", []):
                find_tables(kid)
    find_tables(data)
    
    # Let's get header ranges from Table 0 Row 1
    table_0 = tables[0]
    row_1 = [r for r in table_0.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"][1]
    
    col_ranges = []
    for idx, cell in enumerate(row_1.get("Kids", [])):
        words = []
        def get_words(n):
            if isinstance(n, dict):
                if "Words" in n:
                    words.extend(n["Words"])
                for k in n.get("Kids", []):
                    get_words(k)
        get_words(cell)
        if words:
            min_x = min(w["X"] for w in words)
            max_x = max(w["X"] + w["W"] for w in words)
            col_ranges.append((idx, min_x, max_x, " ".join(w["Text"] for w in words)))
        else:
            col_ranges.append((idx, None, None, "Empty"))
            
    # Define approximate center coordinates or bounds for all 24 columns
    # We will fill in the empty columns based on surrounding bounds:
    # 0: Nome (approx 107-121)
    # 1: Position (approx 178-205)
    # 2: Date (approx 255-270)
    # 3: Reg Hours (approx 304-322)
    # 4: O.T. Hours (approx 336-356)
    # 5: VT1 Hours (empty) -> around 370-395
    # 6: VT2 Hours (approx 402-421)
    # 7: Reg Rate (empty) -> around 422-450
    # 8: O.T. Rate (empty) -> around 451-485
    # 9: Rate O.T Hours (approx 500-520)
    # 10: VT1 Rate (empty) -> around 523-534
    # 11: VT2 Rate (empty) -> around 535-550
    # 12: Reg Wages (empty) -> around 551-585
    # 13: Rate VT2 Hour* (approx 631-650)
    # 14: VT2 Hours Benefit Rale (approx 662-686)
    # 15: VT1 Wages (empty) -> around 687-730
    # 16: Overtime Wages (approx 732-765)
    # 17: VT1 Time Wages (approx 770-805)
    # 18: VT2 Wages (approx 814-835)
    # 19: Reg Cost (empty) -> around 836-880
    # 20: O.T. Cost (empty) -> around 881-925
    # 21: VT1 Total Cost (approx 943-978)
    # 22: VT2 Total Cost (approx 990-1024)
    # 23: Total Cost (approx 1054-1085)
    
    col_bounds = [
        (0, 140),     # 0
        (140, 220),   # 1
        (220, 295),   # 2
        (295, 325),   # 3
        (325, 360),   # 4
        (360, 395),   # 5
        (395, 421),   # 6
        (421, 450),   # 7
        (450, 485),   # 8
        (485, 522),   # 9
        (522, 534),   # 10
        (534, 550),   # 11
        (550, 585),   # 12
        (585, 620),   # 13
        (620, 655),   # 14
        (655, 720),   # 15
        (720, 765),   # 16
        (765, 805),   # 17
        (805, 838),   # 18
        (838, 880),   # 19
        (880, 925),   # 20
        (925, 978),   # 21
        (978, 1024),  # 22
        (1024, 1150)  # 23
    ]
    
    # Let's map a given X coordinate to the column index
    def get_col_idx(x):
        for idx, (low, high) in enumerate(col_bounds):
            if low <= x < high:
                return idx
        return 23 # fallback
        
    with open("scratch/match_out.txt", "w", encoding="utf-8") as out:
        out.write("Mapping test:\n")
        for t_idx, table in enumerate(tables):
            out.write(f"\n--- TABLE {t_idx} ---\n")
            rows = []
            def find_rows(node):
                if isinstance(node, dict):
                    if node.get("Type") == "TR":
                        rows.append(node)
                    for kid in node.get("Kids", []):
                        find_rows(kid)
            find_rows(table)
            
            for r_idx, row in enumerate(rows):
                out.write(f"  Row {r_idx}:\n")
                for c_idx, cell in enumerate(row.get("Kids", [])):
                    if not isinstance(cell, dict):
                        continue
                    words = []
                    def get_words(n):
                        if isinstance(n, dict):
                            if "Words" in n:
                                words.extend(n["Words"])
                            for k in n.get("Kids", []):
                                get_words(k)
                    get_words(cell)
                    if words:
                        min_x = min(w["X"] for w in words)
                        max_x = max(w["X"] + w["W"] for w in words)
                        mid_x = (min_x + max_x) / 2
                        col_idx = get_col_idx(mid_x)
                        text = " ".join(w["Text"] for w in words).strip()
                        out.write(f"    Cell {c_idx} -> Column {col_idx} (X=[{min_x:.1f}, {max_x:.1f}]) Text='{text}'\n")


if __name__ == "__main__":
    match_columns()
