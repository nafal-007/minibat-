import fitz
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

def main():
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        structure_data = json.load(f)
        
    doc_fitz = fitz.open(input_path)
    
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
        (6, [4, 5]),
        (7, [0, 1, 2, 3, 4]),
        (8, [0, 1, 2, 3, 4]),
        (9, [0, 1, 2, 3, 4]),
        (10, [0, 1, 2, 3, 4]),
        (11, [0, 1, 2, 3, 4]),
        (12, [0, 1, 2, 3, 4])
    ]
    
    json_words_map = {}
    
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
            
            for col_idx in range(24):
                col_words = cols[col_idx]
                if col_words:
                    for w in col_words:
                        json_words_map[(w["X"], w["Y"])] = (row_seq, col_idx, w["Text"])
            row_seq += 1
            
    # Proximity matching
    page_proj_h = float(doc_fitz[0].rect.height)
    page_proj_w = float(doc_fitz[0].rect.width)
    page_sample_w = 1183.699951171875
    page_sample_h = 919.7999877929688
    
    scale_x = page_proj_w / page_sample_w
    scale_y = page_proj_h / page_sample_h
    
    orig_words = doc_fitz[0].get_text("words")
    
    matched_cells = {}
    for w in orig_words:
        w_json_x = w[0] / scale_x
        w_json_y = w[1] / scale_y
        
        best_dist = float('inf')
        best_key = None
        for (jx, jy) in json_words_map.keys():
            dist = (jx - w_json_x)**2 + (jy - w_json_y)**2
            if dist < best_dist:
                best_dist = dist
                best_key = (jx, jy)
                
        if best_dist < 400.0 and best_key is not None:
            r, c, json_text = json_words_map[best_key]
            if (r, c) not in matched_cells:
                matched_cells[(r, c)] = []
            matched_cells[(r, c)].append((w[4], json_text))
            
    for r in range(32):
        print(f"Row {r:02d}:")
        for c in range(24):
            if (r, c) in matched_cells:
                items = matched_cells[(r, c)]
                pdf_texts = [x[0] for x in items]
                json_texts = [x[1] for x in items]
                print(f"  Col {c:02d}: PDF={pdf_texts} | JSON={json_texts}")
                
    doc_fitz.close()

if __name__ == '__main__':
    main()
