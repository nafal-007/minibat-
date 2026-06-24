import fitz
import pikepdf
import json
import re
import os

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
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21_tagged.pdf"
    json_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\sample_structure_perfect.json"
    
    with open(json_path, encoding='utf-8') as f:
        structure_data = json.load(f)
        
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    
    num_pages = len(pdf.pages)
    for page_idx in range(num_pages):
        page = pdf.pages[page_idx]
        page.obj.StructParents = page_idx
        if '/Resources' not in page.obj:
            page.obj.Resources = pikepdf.Dictionary()
        if '/Font' not in page.obj.Resources:
            page.obj.Resources.Font = pikepdf.Dictionary()
        page.obj.Resources.Font.F1 = font_ref
        
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    
    all_page_stream_parts = [[] for _ in range(num_pages)]
    all_page_struct_elems = [[] for _ in range(num_pages)]
    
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

    # Render words for an MCID and setup structure reference
    def render_words_for_mcid(page_idx, words, parent_ref, parent_type):
        page_obj = pdf.pages[page_idx].obj
        page_struct_elems = all_page_struct_elems[page_idx]
        stream_parts = all_page_stream_parts[page_idx]
        
        original_text = " ".join(w["Text"] for w in words).strip()
        cleaned_text = clean_text(original_text)
        
        is_spelling_mistake = False
        if original_text and cleaned_text != original_text:
            is_spelling_mistake = True
            
        mcid = len(page_struct_elems)
        page_struct_elems.append(None)
        
        page_proj_h = float(doc_fitz[page_idx].rect.height)
        page_proj_w = float(doc_fitz[page_idx].rect.width)
        
        page_sample_w = 1184.050048828125 if page_idx == 0 else 1183.699951171875
        page_sample_h = 920.5 if page_idx == 0 else 919.7999877929688
        
        scale_x = page_proj_w / page_sample_w
        scale_y = page_proj_h / page_sample_h
        
        tag_name = parent_type if not is_spelling_mistake else "Span"
        mcid_bytes = f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n"
        stream_parts.append(mcid_bytes.encode('ascii'))
        
        for w in words:
            w_x = w["X"] * scale_x
            w_y = w["Y"] * scale_y
            w_w = w["W"] * scale_x
            w_h = w["H"] * scale_y
            
            y_pdf = page_proj_h - (w_y + w_h)
            font_size = w_h
            
            escaped_text = w["Text"].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            word_bytes = f"/F1 {font_size:.2f} Tf\n3 Tr\n1 0 0 1 {w_x:.2f} {y_pdf:.2f} Tm\n({escaped_text} ) Tj\n".encode('windows-1252', errors='replace')
            stream_parts.append(word_bytes)
            
        stream_parts.append(b"ET\nQ\nEMC\n")
        
        if is_spelling_mistake:
            span_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Span,
                Pg=page_obj,
                Alt=cleaned_text,
                K=mcid,
                P=parent_ref
            )
            span_ref = pdf.make_indirect(span_elem)
            page_struct_elems[mcid] = span_ref
            return span_ref
        else:
            page_struct_elems[mcid] = parent_ref
            return mcid

    print("Extracting elements from perfect JSON...")
    # Find the paragraph Title (P) and all Tables at the top level
    p_node = None
    tables = []
    for kid in structure_data.get("Kids", []):
        if isinstance(kid, dict):
            if kid.get("Type") == "P":
                p_node = kid
            elif kid.get("Type") == "Table":
                tables.append(kid)
    
    # Rebuild tag elements under Document
    document_kids = []
    
    # 1. Rebuild Title element (P)
    if p_node:
        p_words = []
        def get_words(n):
            if isinstance(n, dict):
                if "Words" in n:
                    p_words.extend(n["Words"])
                for k in n.get("Kids", []):
                    get_words(k)
        get_words(p_node)
        
        p_page = 0
        for w in p_words:
            if "Page" in w:
                p_page = w["Page"]
                break
                
        p_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.P,
            Pg=pdf.pages[p_page].obj,
            P=doc_ref
        )
        p_ref = pdf.make_indirect(p_elem)
        new_mcid = render_words_for_mcid(p_page, p_words, p_ref, "P")
        p_elem.K = new_mcid
        document_kids.append(p_ref)
        
    # 2. Rebuild single regular table
    table_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        P=doc_ref
    )
    table_ref = pdf.make_indirect(table_elem)
    document_kids.append(table_ref)
    
    table_rows = []
    
    # Process Table 0 (headers)
    table_0 = tables[0]
    t0_rows = [r for r in table_0.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
    
    # Table 0 Row 0: Work Unit / Comments
    row_0_node = t0_rows[0]
    tr_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TR,
        P=table_ref
    )
    tr_ref = pdf.make_indirect(tr_elem)
    table_rows.append(tr_ref)
    
    # We will build exactly 2 cells for Row 0:
    # Cell 0 spans 2 columns (Name, Position)
    # Cell 1 spans 22 columns (Comments)
    row_0_cells = []
    for cell_idx, cell in enumerate(row_0_node.get("Kids", [])):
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
        
        colspan = 2 if cell_idx == 0 else 22
        th_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=pdf.pages[row_0_node["Page"]].obj,
            P=tr_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=colspan)
        )
        th_ref = pdf.make_indirect(th_elem)
        new_mcid = render_words_for_mcid(row_0_node["Page"], words, th_ref, "TH")
        th_elem.K = new_mcid
        row_0_cells.append(th_ref)
    tr_elem.K = pikepdf.Array(row_0_cells)
    
    # Table 0 Row 1: 24 header cells
    row_1_node = t0_rows[1]
    tr_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TR,
        P=table_ref
    )
    tr_ref = pdf.make_indirect(tr_elem)
    table_rows.append(tr_ref)
    
    row_1_cells = []
    for cell in row_1_node.get("Kids", []):
        if not isinstance(cell, dict):
            continue
        words = []
        get_words(cell)
        
        th_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=pdf.pages[row_1_node["Page"]].obj,
            P=tr_ref
        )
        th_ref = pdf.make_indirect(th_elem)
        if words:
            new_mcid = render_words_for_mcid(row_1_node["Page"], words, th_ref, "TH")
            th_elem.K = new_mcid
        row_1_cells.append(th_ref)
    tr_elem.K = pikepdf.Array(row_1_cells)
    
    # Process Table 1 to 12 (Employee data tables)
    for t_idx in range(1, len(tables)):
        table = tables[t_idx]
        t_rows = [r for r in table.get("Kids", []) if isinstance(r, dict) and r.get("Type") == "TR"]
        
        for r_idx, row_node in enumerate(t_rows):
            tr_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TR,
                P=table_ref
            )
            tr_ref = pdf.make_indirect(tr_elem)
            table_rows.append(tr_ref)
            
            # 1. Collect all words in the row
            row_words = []
            def collect_words(node):
                if isinstance(node, dict):
                    if "Words" in node:
                        row_words.extend(node["Words"])
                    for kid in node.get("Kids", []):
                        collect_words(kid)
            collect_words(row_node)
            
            # 2. Group row words into columns based on X coordinate (with overrides for shifted rows)
            cols = [[] for _ in range(24)]
            if t_idx == 1 and r_idx == 0:
                # Custom override mapping for Daniel Machin (Table 1 Row 0) to align with headers
                for w in row_words:
                    t = w["Text"]
                    x = w["X"]
                    if t in ["Darnel", "MÇchn"] or (t == " " and x < 120):
                        cols[0].append(w)
                    elif t in ["|", "Team", "10"] and x < 200:
                        cols[1].append(w)
                    elif t == "˶":
                        cols[3].append(w)
                    elif t == "ˣ3.2˵":
                        cols[7].append(w)
                    elif t == "14.4˺":
                        cols[8].append(w)
                    elif t in ["]*ˣ", "˵"] and x < 480:
                        cols[14].append(w)
                    elif t == "======" and x < 500:
                        cols[9].append(w)
                    elif t == "====":
                        cols[10].append(w)
                    elif t == "1" and 610 < x < 630:
                        cols[11].append(w)
                    elif t == "1" and 640 < x < 670:
                        cols[13].append(w)
                    elif t == "H*":
                        cols[15].append(w)
                    elif t == "======" and 700 < x < 750:
                        cols[16].append(w)
                    elif t == "F\"":
                        cols[17].append(w)
                    elif t == "1⁃" and 800 < x < 820:
                        cols[18].append(w)
                    elif t == "^2*˺˶":
                        cols[19].append(w)
                    elif t == "^˵33.ˣˤ":
                        cols[20].append(w)
                    elif t == "1⁃" and 920 < x < 950:
                        cols[21].append(w)
                    elif t == "I\"":
                        cols[22].append(w)
                    elif t in ["|", "ˣOS˶.ˣ4"] or (t == " " and x > 1000):
                        cols[23].append(w)
            elif t_idx == 9 and r_idx == 0:
                # Custom override mapping for Patrick Mercado (Table 9 Row 0) to align with headers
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
                
            # Manual Adjustment for Table 6 Row 3 (12.5 and 11.5 combined at Column 3 bounds)
            if t_idx == 6 and r_idx == 3:
                cols[4] = [w for w in cols[3] if '11' in w['Text']]
                cols[3] = [w for w in cols[3] if '12' in w['Text']]
                
            # 3. Create exactly 24 TD cells
            row_cells = []
            pg_idx = row_node["Page"]
            pg_obj = pdf.pages[pg_idx].obj
            
            for col_idx in range(24):
                td_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=pg_obj,
                    P=tr_ref
                )
                td_ref = pdf.make_indirect(td_elem)
                
                col_words = cols[col_idx]
                if col_words:
                    # Sort words by X coordinate
                    col_words.sort(key=lambda w: w["X"])
                    new_mcid = render_words_for_mcid(pg_idx, col_words, td_ref, "TD")
                    td_elem.K = new_mcid
                    
                row_cells.append(td_ref)
            tr_elem.K = pikepdf.Array(row_cells)
            
    table_elem.K = pikepdf.Array(table_rows)
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Build ParentTree
    print("Constructing ParentTree mapping...")
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(num_pages):
        parent_tree_nums.append(page_idx)
        parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[page_idx])))
        
    parent_tree = pikepdf.Dictionary(Nums=parent_tree_nums)
    parent_tree_ref = pdf.make_indirect(parent_tree)
    
    # StructTreeRoot
    struct_tree_root = pikepdf.Dictionary(
        Type=pikepdf.Name.StructTreeRoot,
        RoleMap=pikepdf.Dictionary(),
        K=doc_ref,
        ParentTree=parent_tree_ref
    )
    struct_tree_root_ref = pdf.make_indirect(struct_tree_root)
    doc_elem.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Strip original OCR layer and save merged new content streams
    print("Stripping original OCR text and writing new invisible text layer...")
    for page_idx in range(num_pages):
        page = pdf.pages[page_idx]
        contents_bytes = b""
        if isinstance(page.obj.Contents, pikepdf.Array):
            for stream in page.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        
        # Wrap background image/graphics in Artifact block so screen readers ignore them
        artifact_stripped_bytes = b"/Artifact << /Type /Pagination >> BDC\n" + stripped_bytes + b"\nEMC\n"
        new_stream_bytes = b"".join(all_page_stream_parts[page_idx])
        
        page.obj.Contents = pdf.make_stream(artifact_stripped_bytes + b"\n" + new_stream_bytes)
        
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.save(output_path)
    print(f"Successfully generated regular tagged PDF: {output_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
