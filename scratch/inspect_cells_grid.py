import fitz
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Same logic as tag_assertion21_7.py
PHRASE_CORRECTIONS = {
    "Wort Unit˸ j": "Work Unit:",
    "Wort Unit˸": "Work Unit:",
    "Pfeaaa apacify tha name and poattton tor": "Please specify the name and position for",
    "Comments˸": "Comments:",
    "Nome": "Name",
    "Rate VT2 Hour*": "Rate VT2 Hours",
    "VT2 Hours Benefit Rale": "VT2 Hours Benefit Rate",
    "Darnel MÇchn": "Daniel Machin",
    "T mot by Stocxanj": "Timothy Stockard",
    "Ar m'n KobiUS": "Armin Kobilus",
    "Marily n Morrison [ Code Officer": "Marilyn Morrison | Code Officer",
    "Marily n Morrison": "Marilyn Morrison",
    "Mat! Orth": "Matt Orth",
    "Patrik MÆfcado ! \x93Ç": "Patrick Mercado",
    "Patrik MÆfcado": "Patrick Mercado",
    "W*am Payre 1 TkaHl": "William Payne | Team 1",
    "W*am Payre": "William Payne",
    "Robb Liguori | Coda Dffiew": "Robb Liguori | Code Official",
    "Robb Liguori": "Robb Liguori",
    "Natali* McDonald | Team ˺": "Natasha McDonald | Team 3",
    "Natali* McDonald": "Natasha McDonald",
    "| Team 10": "Team 10",
    "| Building Inspector": "Building Inspector",
    "| Plans Examiner": "Plans Examiner",
    "| Team 1": "Team 1",
    "| FiÆki Suetter": "Field Surveyor",
    "| mmi": "Team 1",
    "Ç.n pi pro pes |": "Plans Examiner",
}

def clean_trailing_noise(text):
    text = re.sub(r'\s*!\s*[\x93\x1e\x7f\x80-\xffÇ\x92\x94]+$', '', text)
    text = re.sub(r'(?<=\d)\s*[*!|\[\]~_^]$', '', text)
    return text.strip()

def clean_text(text):
    text = clean_trailing_noise(text)
    text = re.sub(r'\s+', ' ', text).strip()
    for k, v in PHRASE_CORRECTIONS.items():
        if text == k:
            text = v
            break
        if k in text:
            text = text.replace(k, v)
    trans = {
        '˶': '8',
        'ˣ': '7',
        '˵': '5',
        'ˤ': '6',
        '˺': '3',
        '˸': ':',
        '˹': '9',
        '⁃': '-',
        '\u2061': '',
    }
    for c, r in trans.items():
        text = text.replace(c, r)
    return re.sub(r'\s+', ' ', text).strip()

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
    
    # Let's map coordinates to check grouping
    json_words_map = {}
    cell_word_texts = {}
    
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
            # Wait, let's look at the general assignment using get_col_idx
            if t_idx == 9 and r_idx == 0:
                # Custom override mapping for Patrick Mercado Row 0 to match headers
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
                    cell_word_texts[(row_seq, col_idx)] = col_words
            row_seq += 1
            
    # Print the resulting texts in the table grid
    for r in range(32):
        print(f"Row {r:02d}:")
        for c in range(24):
            if (r, c) in cell_word_texts:
                sorted_words = sorted(cell_word_texts[(r, c)], key=lambda w: w["X"])
                orig = " ".join(w["Text"] for w in sorted_words).strip()
                cleaned = clean_text(orig)
                print(f"  Col {c:02d}: [Orig] {repr(orig)} -> [Cleaned] {repr(cleaned)}")
                
    doc_fitz.close()

if __name__ == '__main__':
    main()
