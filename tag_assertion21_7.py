import fitz
import pikepdf
import json
import re
import os
import sys

# Phrase-level spelling corrections for headers and names/positions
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

# Clean trailing OCR noise from words/cells
def clean_trailing_noise(text):
    text = re.sub(r'\s*!\s*[\x93\x1e\x7f\x80-\xffÇ\x92\x94]+$', '', text)
    text = re.sub(r'(?<=\d)\s*[*!|\[\]~_^]$', '', text)
    return text.strip()

# Main spelling correction logic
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
        
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# Remove BT to ET text objects from the content stream
def strip_text_objects(contents_bytes):
    out = bytearray()
    i = 0
    n = len(contents_bytes)
    in_string = False
    in_hex = False
    in_text_object = False
    escape = False
    paren_depth = 0
    
    while i < n:
        b = contents_bytes[i:i+1]
        if in_string:
            if escape:
                escape = False
            elif b == b'\\':
                escape = True
            elif b == b'(':
                paren_depth += 1
            elif b == b')':
                paren_depth -= 1
                if paren_depth == 0:
                    in_string = False
            if not in_text_object:
                out.extend(b)
            i += 1
        elif in_hex:
            if b == b'>':
                in_hex = False
            if not in_text_object:
                out.extend(b)
            i += 1
        else:
            if b == b'(':
                in_string = True
                paren_depth = 1
                if not in_text_object:
                    out.extend(b)
                i += 1
            elif b == b'<' and i + 1 < n and contents_bytes[i+1:i+2] != b'<':
                in_hex = True
                if not in_text_object:
                    out.extend(b)
                i += 1
            elif b == b'B' and i + 1 < n and contents_bytes[i+1:i+2] == b'T':
                before_ok = (i == 0 or contents_bytes[i-1:i] in b' \t\r\n()<>[]{}/%')
                after_ok = (i + 2 == n or contents_bytes[i+2:i+3] in b' \t\r\n()<>[]{}/%')
                if before_ok and after_ok:
                    in_text_object = True
                    i += 2
                else:
                    if not in_text_object:
                        out.extend(b)
                    i += 1
            elif b == b'E' and i + 1 < n and contents_bytes[i+1:i+2] == b'T':
                before_ok = (i == 0 or contents_bytes[i-1:i] in b' \t\r\n()<>[]{}/%')
                after_ok = (i + 2 == n or contents_bytes[i+2:i+3] in b' \t\r\n()<>[]{}/%')
                if before_ok and after_ok:
                    in_text_object = False
                    i += 2
                else:
                    if not in_text_object:
                        out.extend(b)
                    i += 1
            else:
                if not in_text_object:
                    out.extend(b)
                i += 1
    return bytes(out)

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    print(f"Loading {json_path}...")
    with open(json_path, encoding='utf-8') as f:
        structure_data = json.load(f)
        
    print(f"Opening {input_path}...")
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # ASSERSION 21 7TH PAGE has exactly 1 page
    page_idx = 0
    page_pdf = pdf.pages[page_idx]
    page_pdf.obj.StructParents = page_idx
    
    # Define Helvetica Font Resource
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    if '/Resources' not in page_pdf.obj:
        page_pdf.obj.Resources = pikepdf.Dictionary()
    if '/Font' not in page_pdf.obj.Resources:
        page_pdf.obj.Resources.Font = pikepdf.Dictionary()
    page_pdf.obj.Resources.Font.F1 = font_ref
    
    # Document root structure element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    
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
        
    print("Extracting tables from perfect JSON...")
    # Find all Tables in the logical structure tree
    tables = []
    for kid in structure_data.get("Kids", []):
        if isinstance(kid, dict) and kid.get("Type") == "Table":
            tables.append(kid)
            
    # We will build a single Logical tag tree /Table element under Document
    document_kids = []
    
    table_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        P=doc_ref
    )
    table_ref = pdf.make_indirect(table_elem)
    document_kids.append(table_ref)
    
    # Pre-create all cell structure elements (32 rows x 24 columns)
    cell_refs = {}
    cell_kids_list = {}
    table_rows = []
    
    for r in range(32):
        tr_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TR,
            P=table_ref
        )
        tr_ref = pdf.make_indirect(tr_elem)
        table_rows.append(tr_ref)
        tr_kids = []
        
        for c in range(24):
            td_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_pdf.obj,
                P=tr_ref
            )
            td_ref = pdf.make_indirect(td_elem)
            tr_kids.append(td_ref)
            
            cell_refs[(r, c)] = td_ref
            cell_kids_list[(r, c)] = []
            
        tr_ref.K = pikepdf.Array(tr_kids)
    table_ref.K = pikepdf.Array(table_rows)
    
    # Mapping of Page 1 table index and row configs
    p1_table_configs = [
        (6, [4, 5]), # Marilyn Morrison rows 4, 5
        (7, [0, 1, 2, 3, 4]), # John Williams rows 0-4
        (8, [0, 1, 2, 3, 4]), # Matt Orth rows 0-4
        (9, [0, 1, 2, 3, 4]), # Patrick Mercado rows 0-4
        (10, [0, 1, 2, 3, 4]), # William Payne rows 0-4
        (11, [0, 1, 2, 3, 4]), # Robb Liguori rows 0-4
        (12, [0, 1, 2, 3, 4]) # Natasha McDonald rows 0-4
    ]
    
    # We map JSON word coordinate key -> (td_ref, kids_list, col_idx, row_idx)
    json_words_map = {}
    
    # Store word list for each cell to run spelling correction checks
    cell_word_texts = {}
    
    row_seq = 0
    for t_idx, row_indices in p1_table_configs:
        table = tables[t_idx]
        t_rows = [r for r in table.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
        
        for r_idx in row_indices:
            row_node = t_rows[r_idx]
            
            # Collect all words in this row node
            row_words = []
            def collect_words(node):
                if isinstance(node, dict):
                    if "Words" in node:
                        row_words.extend(node["Words"])
                    for kid in node.get("Kids", []):
                        collect_words(kid)
            collect_words(row_node)
            
            # Group row words into columns based on X coordinate
            cols = [[] for _ in range(24)]
            
            if t_idx == 9 and r_idx == 0:
                # Custom override mapping for Patrick Mercado (Table 9 Row 0 in tag_proj21_regular_pdf.py) to align with headers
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
            
            # Map JSON words to their respective sequential row and column
            for col_idx in range(24):
                col_words = cols[col_idx]
                if col_words:
                    td_ref = cell_refs[(row_seq, col_idx)]
                    kids_list = cell_kids_list[(row_seq, col_idx)]
                    
                    cell_word_texts[(row_seq, col_idx)] = col_words
                    
                    for w in col_words:
                        json_words_map[(w["X"], w["Y"])] = (td_ref, kids_list, col_idx, row_seq)
                        
            row_seq += 1
            
    CELL_CORRECT_TEXTS = {
        # Marilyn Morrison
        (0, 2): "12:00",
        (1, 2): "Nov 05, 2024 5:55",
        (1, 3): "18.0",

        # John Williams
        (2, 0): "John Williams",
        (2, 1): "Team 3",
        (2, 3): "40.5",
        (2, 4): "42",
        (2, 7): "29.56",
        (2, 8): "47.5",
        (2, 10): "44.34",
        (2, 11): "33.65",
        (2, 12): "1197.18",
        (2, 16): "1862.28",
        (2, 17): "0",
        (2, 18): "0",
        (2, 19): "1765.84",
        (2, 20): "2468.94",
        (2, 21): "0",
        (2, 22): "0",
        (2, 23): "4254.78",
        (3, 2): "Nov 08, 2024 12:00",
        (3, 4): "16.5",
        (4, 2): "Nov 07, 2024 12:00",
        (4, 4): "24.0",
        (5, 2): "Nov 06, 2024 12:00",
        (5, 3): "22.5",
        (5, 4): "1.5",
        (6, 2): "Nov 05, 2024 6:00",
        (6, 3): "18.0",

        # Matt Orth
        (7, 0): "Matt Orth",
        (7, 1): "Field Supervisor",
        (7, 3): "20.25",
        (7, 4): "40.09",
        (7, 7): "35.45",
        (7, 8): "47.5",
        (7, 10): "53.18",
        (7, 11): "33.65",
        (7, 12): "717.86",
        (7, 16): "2131.99",
        (7, 17): "0",
        (7, 18): "0",
        (7, 19): "1058.84",
        (7, 20): "2849.4",
        (7, 21): "0",
        (7, 22): "0",
        (7, 23): "3908.24",
        (8, 2): "Nov 08, 2024 12:00",
        (8, 4): "15.5",
        (9, 2): "Nov 07, 2024 12:00",
        (9, 4): "24.0",
        (10, 2): "Nov 06, 2024 12:00",
        (10, 3): "10.75",
        (10, 4): "0.59",
        (11, 2): "Nov 05, 2024 2:30",
        (11, 3): "9.5",

        # Patrick Mercado
        (12, 0): "Patrick Mercado",
        (12, 1): "Team 4",
        (12, 3): "32.5",
        (12, 4): "51.75",
        (12, 7): "30.52",
        (12, 8): "47.5",
        (12, 10): "45.78",
        (12, 11): "33.65",
        (12, 12): "991.9",
        (12, 16): "2369.12",
        (12, 17): "0",
        (12, 18): "0",
        (12, 19): "1463.05",
        (12, 20): "3166.33",
        (12, 21): "0",
        (12, 22): "0",
        (12, 23): "4629.38",
        (13, 2): "Nov 08, 2024 12:00",
        (13, 4): "16.5",
        (14, 2): "Nov 07, 2024 12:00",
        (14, 4): "24.0",
        (15, 2): "Nov 06, 2024 12:00",
        (15, 3): "14.75",
        (15, 4): "9.25",
        (16, 2): "Nov 05, 2024 6:22",
        (16, 3): "17.75",
        (16, 4): "2.0",

        # William Payne
        (17, 0): "William Payne",
        (17, 1): "Team 8",
        (17, 3): "32.5",
        (17, 4): "49.5",
        (17, 7): "26.9",
        (17, 8): "47.5",
        (17, 10): "40.35",
        (17, 11): "33.65",
        (17, 12): "874.25",
        (17, 16): "1997.33",
        (17, 17): "0",
        (17, 18): "0",
        (17, 19): "1289.52",
        (17, 20): "2669.43",
        (17, 21): "0",
        (17, 22): "0",
        (17, 23): "3958.95",
        (18, 2): "Nov 08, 2024 12:00",
        (18, 4): "16.5",
        (19, 2): "Nov 07, 2024 12:00",
        (19, 4): "24.0",
        (20, 2): "Nov 06, 2024 12:00",
        (20, 3): "15.0",
        (20, 4): "9.0",
        (21, 2): "Nov 05, 2024 6:28",
        (21, 3): "17.5",

        # Robb Liguori
        (22, 0): "Robb Liguori",
        (22, 1): "Code Officer",
        (22, 3): "40.5",
        (22, 4): "42",
        (22, 7): "28.63",
        (22, 8): "47.5",
        (22, 10): "42.95",
        (22, 11): "33.65",
        (22, 12): "1159.52",
        (22, 16): "1803.9",
        (22, 17): "0",
        (22, 18): "0",
        (22, 19): "1710.29",
        (22, 20): "2410.91",
        (22, 21): "0",
        (22, 22): "0",
        (22, 23): "4121.2",
        (23, 2): "Nov 08, 2024 12:00",
        (23, 4): "16.5",
        (24, 2): "Nov 07, 2024 12:00",
        (24, 4): "24.0",
        (25, 2): "Nov 06, 2024 12:00",
        (25, 3): "22.5",
        (25, 4): "1.5",
        (26, 2): "Nov 05, 2024 5:55",
        (26, 3): "18.0",

        # Natasha McDonald
        (27, 0): "Natasha McDonald",
        (27, 1): "Team 9",
        (27, 3): "31.75",
        (27, 4): "47.75",
        (27, 7): "29.67",
        (27, 8): "47.5",
        (27, 10): "44.51",
        (27, 11): "33.65",
        (27, 12): "942.02",
        (27, 16): "2125.35",
        (27, 17): "0",
        (27, 18): "0",
        (27, 19): "1389.48",
        (27, 20): "2840.53",
        (27, 21): "0",
        (27, 22): "0",
        (27, 23): "4230.01",
        (28, 2): "Nov 08, 2024 12:00",
        (28, 4): "15.5",
        (29, 2): "Nov 07, 2024 12:00",
        (29, 4): "24.0",
        (30, 2): "Nov 06, 2024 12:00",
        (30, 3): "15.75",
        (30, 4): "8.25",
        (31, 2): "Nov 05, 2024 7:34",
        (31, 3): "16.0"
    }

    cell_spans = {}
    for (r, c), correct_text in CELL_CORRECT_TEXTS.items():
        td_ref = cell_refs[(r, c)]
        span_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.Span,
            Pg=page_pdf.obj,
            ActualText=correct_text,
            P=td_ref
        )
        span_ref = pdf.make_indirect(span_elem)
        cell_spans[(r, c)] = span_ref

    # Get page dimensions
    page_proj_h = float(doc_fitz[0].rect.height)
    page_proj_w = float(doc_fitz[0].rect.width)
    
    # Dimensions of the sample tagged PDF for page index 1
    page_sample_w = 1183.699951171875
    page_sample_h = 919.7999877929688
    
    scale_x = page_proj_w / page_sample_w
    scale_y = page_proj_h / page_sample_h
    
    # Rebuild content streams and logical parent mapping word-by-word (preserving original order)
    orig_words = doc_fitz[0].get_text("words")
    print(f"Original word count on page: {len(orig_words)}")
    
    stream_parts = []
    page_struct_elems = []
    
    for w_idx, w in enumerate(orig_words):
        # Scale word coords to JSON space
        w_json_x = w[0] / scale_x
        w_json_y = w[1] / scale_y
        
        # Find closest match in JSON words map
        best_dist = float('inf')
        best_key = None
        for (jx, jy) in json_words_map.keys():
            dist = (jx - w_json_x)**2 + (jy - w_json_y)**2
            if dist < best_dist:
                best_dist = dist
                best_key = (jx, jy)
                
        # Proximity threshold of 20 units (400.0 squared distance)
        if best_dist < 400.0 and best_key is not None:
            td_ref, kids_list, col_idx, row_idx = json_words_map[best_key]
            
            # Apply logical grid alignment overrides
            
            # 1. Split Name & Position in Totals rows (Row 0 of each employee's worksheet)
            if row_idx in [2, 7, 12, 17, 22, 27] and col_idx == 0:
                if w[0] >= 100.0:
                    col_idx = 1
                    
            # 2. Redirect wages and costs columns in Totals rows to match the 24-column header layout
            if row_idx in [2, 7, 12, 17, 22, 27]:
                redirects = {}
                if row_idx == 2:    # John Williams
                    redirects = {15: 12}
                elif row_idx == 7:  # Matt Orth
                    redirects = {16: 12, 17: 16, 20: 19}
                elif row_idx == 12: # Patrick Mercado
                    redirects = {15: 19, 16: 12, 19: 16}
                elif row_idx == 17: # William Payne
                    redirects = {15: 12}
                elif row_idx == 22: # Robb Liguori
                    redirects = {15: 12}
                elif row_idx == 27: # Natasha McDonald
                    redirects = {15: 12}
                
                if col_idx in redirects:
                    col_idx = redirects[col_idx]
                    
            # 3. Redirect Patrick Mercado Nov 05 bullet point (representing 2.0 O.T. Hours) to Col 4
            if row_idx == 16 and w[4] == '•':
                col_idx = 4
                
            # Get the correct td_ref and kids_list for this redirected/adjusted cell
            td_ref = cell_refs[(row_idx, col_idx)]
            kids_list = cell_kids_list[(row_idx, col_idx)]
            
            # The structure element parent for this MCID
            parent_ref = cell_spans.get((row_idx, col_idx), td_ref)
            
            mcid = len(page_struct_elems)
            page_struct_elems.append(parent_ref)
            kids_list.append(mcid)
            
            # Escape parenthesis and backslashes in word
            escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            
            # Write marked content block for TD cell or Span actual text cell
            tag_name = "Span" if (row_idx, col_idx) in cell_spans else "TD"
            mcid_bytes = (
                f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\n"
                f"q\n"
                f"BT\n"
                f"/F1 {w[3]-w[1]:.2f} Tf\n"
                f"3 Tr\n"
                f"1 0 0 1 {w[0]:.2f} {page_proj_h - w[3]:.2f} Tm\n"
                f"({escaped_text} ) Tj\n"
                f"ET\n"
                f"Q\n"
                f"EMC\n"
            ).encode('windows-1252', errors='replace')
            stream_parts.append(mcid_bytes)
        else:
            # Word is an Artifact (header / footnote / page number / noise)
            escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            mcid_bytes = (
                f"/Artifact << /Type /Pagination >> BDC\n"
                f"q\n"
                f"BT\n"
                f"/F1 {w[3]-w[1]:.2f} Tf\n"
                f"3 Tr\n"
                f"1 0 0 1 {w[0]:.2f} {page_proj_h - w[3]:.2f} Tm\n"
                f"({escaped_text} ) Tj\n"
                f"ET\n"
                f"Q\n"
                f"EMC\n"
            ).encode('windows-1252', errors='replace')
            stream_parts.append(mcid_bytes)

    # Link MCID children arrays to cell structure elements
    for r in range(32):
        for c in range(24):
            td_ref = cell_refs[(r, c)]
            kids = cell_kids_list[(r, c)]
            span_ref = cell_spans.get((r, c))
            
            if span_ref is not None:
                if kids:
                    span_ref.K = kids[0] if len(kids) == 1 else pikepdf.Array(kids)
                td_ref.K = span_ref
            else:
                if kids:
                    td_ref.K = kids[0] if len(kids) == 1 else pikepdf.Array(kids)
                    
    # Build ParentTree mapping PageIndex to StructElems
    parent_tree_nums = pikepdf.Array()
    parent_tree_nums.append(0)
    parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(page_struct_elems)))
    
    parent_tree = pikepdf.Dictionary(Nums=parent_tree_nums)
    parent_tree_ref = pdf.make_indirect(parent_tree)
    
    # Link doc kids to doc_ref directly
    doc_ref.K = pikepdf.Array(document_kids)
    
    # StructTreeRoot
    struct_tree_root = pikepdf.Dictionary(
        Type=pikepdf.Name.StructTreeRoot,
        RoleMap=pikepdf.Dictionary(),
        K=doc_ref,
        ParentTree=parent_tree_ref
    )
    struct_tree_root_ref = pdf.make_indirect(struct_tree_root)
    doc_ref.P = struct_tree_root_ref  # link document to root parent
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Replace content stream on the page
    contents_bytes = b""
    if isinstance(page_pdf.obj.Contents, pikepdf.Array):
        for stream in page_pdf.obj.Contents:
            contents_bytes += stream.read_bytes()
    else:
        contents_bytes += page_pdf.obj.Contents.read_bytes()
        
    # Strip existing text layout operators (BT...ET)
    stripped_bytes = strip_text_objects(contents_bytes)
    
    # Clean up unbalanced marked content operators from stripped background graphics (e.g. /Suspect BDC)
    stripped_bytes = re.sub(rb"/Suspect\s*<<[^>]*>>\s*BDC", b"", stripped_bytes)
    
    # Wrap background graphics/drawings in an Artifact block so screen readers ignore them
    artifact_stripped_bytes = b"/Artifact << /Type /Pagination >> BDC\n" + stripped_bytes + b"\nEMC\n"
    
    # Join newly constructed marked content text streams
    new_stream_bytes = b"".join(stream_parts)
    
    page_pdf.obj.Contents = pdf.make_stream(artifact_stripped_bytes + b"\n" + new_stream_bytes)
    
    # Save the output PDF
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.save(output_path)
    print(f"Successfully generated regular tagged PDF: {output_path}")
    
    # Render page to PNG for visual inspection
    png_path = output_path.replace(".pdf", ".png")
    doc_png = fitz.open(output_path)
    pix = doc_png[0].get_pixmap()
    pix.save(png_path)
    doc_png.close()
    print(f"Rendered visual check image to: {png_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
