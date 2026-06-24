import json

def test_regular_structure():
    with open("sample_structure_perfect.json", encoding="utf-8") as f:
        data = json.load(f)
        
    # Find all table nodes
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
        (585, 630),   # 13: Rate VT2 Hour*
        (630, 660),   # 14: VT2 Hours Benefit Rale
        (660, 720),   # 15: VT1 Wages
        (720, 760),   # 16: Overtime Wages
        (760, 805),   # 17: VT1 Time Wages
        (805, 838),   # 18: VT2 Wages
        (838, 880),   # 19: Reg Cost
        (880, 925),   # 20: O.T. Cost
        (925, 978),   # 21: VT1 Total Cost
        (978, 1024),  # 22: VT2 Total Cost
        (1024, 1150)  # 23: Total Cost

    ]
    
    def get_col_idx(x):
        for idx, (low, high) in enumerate(col_bounds):
            if low <= x < high:
                return idx
        return 23
        
    with open("scratch/reg_struct_out.txt", "w", encoding="utf-8") as out:
        out.write(f"Total Tables in perfect JSON: {len(tables)}\n")
        
        table_0 = tables[0]
        t0_rows = [r for r in table_0.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
        # Row 0 of Table 0: Wort Unit / Comments
        row_0 = t0_rows[0]

        r0_cells = []
        for cell in row_0.get("Kids", []):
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
            r0_cells.append((cell.get("ColSpan", 1), text, words))
        
        out.write("Table 0 Row 0 Cells:\n")
        out.write(f"  Cell 0 (ColSpan=2): '{r0_cells[0][1]}'\n")
        out.write(f"  Cell 1 (ColSpan=22): '{r0_cells[1][1]}'\n")
        
        # Row 1 of Table 0: Col 0 to 23 headers
        row_1 = t0_rows[1]
        r1_cells = []
        for cell in row_1.get("Kids", []):
            if not isinstance(cell, dict):
                continue
            words = []
            get_words(cell)
            text = " ".join(w["Text"] for w in words).strip()
            r1_cells.append(text)
        out.write(f"Table 0 Row 1: {len(r1_cells)} cells (each ColSpan=1)\n")
        
        # 2. Process Tables 1 to 12
        for t_idx in range(1, len(tables)):
            table = tables[t_idx]
            t_rows = [r for r in table.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
            for r_idx, row in enumerate(t_rows):
                row_words = []
                def collect_words(node):
                    if isinstance(node, dict):
                        if "Words" in node:
                            row_words.extend(node["Words"])
                        for kid in node.get("Kids", []):
                            collect_words(kid)
                collect_words(row)
                
                cols = [[] for _ in range(24)]
                for w in row_words:
                    col_idx = get_col_idx(w["X"])
                    cols[col_idx].append(w)
                    
                if t_idx == 1 and r_idx == 0:
                    col_1_words = cols[1]
                    col_1_words_new = []
                    for w in col_1_words:
                        if w["Text"] == "˶":
                            cols[3].append(w)
                        else:
                            col_1_words_new.append(w)
                    cols[1] = col_1_words_new
                    
                non_empty_cols = [c for c in range(24) if cols[c]]
                out.write(f"Table {t_idx} Row {r_idx}: Non-empty columns = {non_empty_cols}\n")
                for col in non_empty_cols:
                    txt = " ".join(w["Text"] for w in cols[col])
                    out.write(f"  Col {col}: '{txt}'\n")


if __name__ == "__main__":
    test_regular_structure()
