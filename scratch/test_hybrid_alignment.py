import json

def test_alignment():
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
    
    col_bounds = [
        (0, 140),     # 0: Name
        (140, 220),   # 1: Position
        (220, 295),   # 2: Date
        (295, 325),   # 3: Reg Hours
        (325, 360),   # 4: O.T. Hours
        (360, 395),   # 5: VT1 Hours
        (395, 421),   # 6: VT2 Hours
        (421, 450),   # 7: Reg Rate
        (450, 485),   # 8: O.T. Rate
        (485, 522),   # 9: Rate O.T Hours
        (522, 534),   # 10: VT1 Rate
        (534, 550),   # 11: VT2 Rate
        (550, 585),   # 12: Reg Wages
        (585, 620),   # 13: Rate VT2 Hour*
        (620, 655),   # 14: VT2 Hours Benefit Rale
        (655, 720),   # 15: VT1 Wages
        (720, 765),   # 16: Overtime Wages
        (765, 805),   # 17: VT1 Time Wages
        (805, 838),   # 18: VT2 Wages
        (838, 880),   # 19: Reg Cost
        (880, 925),   # 20: O.T. Cost
        (925, 978),   # 21: VT1 Total Cost
        (978, 1024),  # 22: VT2 Total Cost
        (1024, 1150)  # 23: Total Cost
    ]
    
    def get_candidate_col(x):
        for idx, (low, high) in enumerate(col_bounds):
            if low <= x < high:
                return idx
        return 23
        
    with open("scratch/alignment_out.txt", "w", encoding="utf-8") as out:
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
                if t_idx == 0:
                    continue
                    
                cells_with_info = []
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
                    text = " ".join(w["Text"] for w in words).strip()
                    if not text:
                        continue
                    if words:
                        min_x = min(w["X"] for w in words)
                        max_x = max(w["X"] + w["W"] for w in words)
                        mid_x = (min_x + max_x) / 2
                        cand = get_candidate_col(mid_x)
                        cells_with_info.append({
                            "idx": c_idx,
                            "text": text,
                            "cand": cand,
                            "mid_x": mid_x
                        })

                
                mapped = []
                curr_col = 0
                for i, cell in enumerate(cells_with_info):
                    col = max(curr_col, cell["cand"])
                    if mapped:
                        col = max(col, mapped[-1] + 1)
                    if col > 23:
                        col = 23
                    mapped.append(col)
                    curr_col = col + 1
                    
                out.write(f"  Row {r_idx}:\n")
                for i, cell in enumerate(cells_with_info):
                    out.write(f"    Cell {cell['idx']} ('{cell['text']}') -> Column {mapped[i]} (candidate {cell['cand']})\n")


if __name__ == "__main__":
    test_alignment()
