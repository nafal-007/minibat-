import json
import sys
import fitz

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    
    with open(json_path, encoding='utf-8') as f:
        structure_data = json.load(f)
        
    doc_fitz = fitz.open(pdf_path)
    
    # 24 column coordinate intervals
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
        
    tables = []
    for kid in structure_data.get("Kids", []):
        if isinstance(kid, dict) and kid.get("Type") == "Table":
            tables.append(kid)
            
    p1_table_configs = [
        (6, [4, 5]), # Marilyn Morrison rows 4, 5
        (7, [0, 1, 2, 3, 4]), # John Williams rows 0-4
        (8, [0, 1, 2, 3, 4]), # Matt Orth rows 0-4
        (9, [0, 1, 2, 3, 4]), # Patrick Mercado rows 0-4
        (10, [0, 1, 2, 3, 4]), # William Payne rows 0-4
        (11, [0, 1, 2, 3, 4]), # Robb Liguori rows 0-4
        (12, [0, 1, 2, 3, 4]) # Natasha McDonald rows 0-4
    ]
    
    row_seq = 0
    for t_idx, row_indices in p1_table_configs:
        table = tables[t_idx]
        t_rows = [r for r in table.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
        
        for r_idx in row_indices:
            row_node = t_rows[r_idx]
            
            row_words = []
            def collect_words(node):
                if isinstance(node, dict):
                    if "Words" in node:
                        row_words.extend(node["Words"])
                    for kid in node.get("Kids", []):
                        collect_words(kid)
            collect_words(row_node)
            
            cols = [[] for _ in range(24)]
            
            # Use same column grouping logic
            if t_idx == 9 and r_idx == 0:
                for w in row_words:
                    t = w["Text"]
                    x = w["X"]
                    if t in ["Patrik", "MÆfcado", "!", "“Ç"] or (t == " " and x < 130):
                        cols[0].append(w)
                    elif t in ["Ç.n", "pi", "pro", "pes"] or (t == "|" and 140 < x < 560) or (t == " " and 130 <= x < 560):
                        cols[1].append(w)
                    elif t == "32.˵":
                        cols[3].append(w)
                    elif t == "˵1.ˣ˵":
                        cols[4].append(w)
                    elif t in ["|l˹ˤ3", "0˵"] or (t == " " and 830 <= x < 880):
                        cols[15].append(w)
                    elif t == "^˺1˺":
                        cols[16].append(w)
                    elif t in ["|23ˤ˺", "'2"] or (t == " " and 710 <= x < 760):
                        cols[19].append(w)
                    elif t in ["|j1ˤˤ", "33"] or (t == " " and 880 <= x < 920):
                        cols[20].append(w)
                    elif t == "|o" and 750 < x < 780:
                        cols[17].append(w)
                    elif t == "o" and 790 < x < 820:
                        cols[18].append(w)
                    elif t == "|o" and 920 < x < 950:
                        cols[21].append(w)
                    elif t == "|o" and 970 < x < 995:
                        cols[22].append(w)
                    elif t in ["|", "4ˤ2˺.3˶"] or (t == " " and x > 1000):
                        cols[23].append(w)
            else:
                for w in row_words:
                    col_idx = get_col_idx(w["X"])
                    cols[col_idx].append(w)
            
            # Print only Row 0 name and position columns
            # For Marilyn Morrison, let's print row 4, 5
            if t_idx == 6:
                for col_idx in [1, 2, 3, 4]:
                    col_words = cols[col_idx]
                    if col_words:
                        col_words.sort(key=lambda w: w["X"])
                        txt = " ".join(w["Text"] for w in col_words)
                        print(f"Marilyn Morrison Table {t_idx} Row {r_idx} Col {col_idx}: {repr(txt)}")
            elif r_idx == 0:
                name_words = cols[0]
                pos_words = cols[1]
                
                name_words.sort(key=lambda w: w["X"])
                pos_words.sort(key=lambda w: w["X"])
                
                name_txt = " ".join(w["Text"] for w in name_words)
                pos_txt = " ".join(w["Text"] for w in pos_words)
                print(f"Table {t_idx} (sequential Row {row_seq}): Name_OCR={repr(name_txt)}, Pos_OCR={repr(pos_txt)}")
                
            row_seq += 1
            
    doc_fitz.close()

if __name__ == '__main__':
    main()
