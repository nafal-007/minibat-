import fitz
import pikepdf
import re
import math

# Name, date, and number corrections maps for the Travel Summary table
NAME_CORRECTIONS = {
    "0--- ir-ii": "Daniel Machin",
    "l1mccl,y s,ocu ... i": "Timothy Stockard",
    "l1mccl,y s,ocu ... I": "Timothy Stockard",
    "andrewwagf'let' &iiii": "Andrew Wagner",
    "-\"\"n;,tkoblus": "Armin Kobilus",
    "todd,_,.,.": "Todd Hoagland",
    "marilyn mofflson li3iii:iiiii1": "Marilyn Morrison",
    "1_too 1io": "Marilyn Morrison",
    "johnwltams l t-'j": "John Williams",
    ".... 011, 1 .. ,": "Matt Orth",
    ",._........, i siiii:a": "Patrick Mercado",
    ",._........, I": "Patrick Mercado",
    "siiii:a": "Patrick Mercado",
    "wfliam payne iaiiii.i": "William Payne",
    "wfliam payne iaiiii.i": "William Payne",
    "-- 1~": "Robb Liguori",
    "liie.3": "Natasha McDonald"
}

DATE_CORRECTIONS = {
    "new oa. 2024 12,00": "Nov 05, 2024 12:00",
    "n0¥07,2024 12.00": "Nov 07, 2024 12:00",
    "new 06, 2024 12:00": "Nov 06, 2024 12:00",
    "new~. 2024 1'00": "Nov 05, 2024 12:00",
    "ncw00,2024 11'00": "Nov 08, 2024 12:00",
    "no¥07. 2024 121)0": "Nov 07, 2024 12:00",
    "novo&, 2024 12·00": "Nov 06, 2024 12:00",
    "hoy0s.2024 3:00": "Nov 05, 2024 3:00",
    "noyol.2024 121)0": "Nov 08, 2024 12:00",
    "new 07, 2024 1200": "Nov 07, 2024 12:00",
    "noy06, 2024 1200": "Nov 06, 2024 12:00",
    "novO!t. 2024 s-00": "Nov 05, 2024 12:00",
    "noyol.2024 12,00": "Nov 08, 2024 12:00",
    "ncw07, 2024 12:00": "Nov 07, 2024 12:00",
    "ncw08, 2024 12:00": "Nov 06, 2024 12:00",
    "novos.. 202, s:00": "Nov 05, 2024 3:00",
    "-01.2024 121>0": "Nov 08, 2024 12:00",
    "ncw07, 202, 12:00": "Nov 07, 2024 12:00",
    "n0¥06, 2024 12:00": "Nov 06, 2024 12:00",
    "nov05, 2024 3 00": "Nov 05, 2024 3:00",
    "nov05, 2024 3 00": "Nov 05, 2024 3:00",
    "-oa. 2024 12'00": "Nov 08, 2024 12:00",
    "no,,,07,2024 121)0": "Nov 07, 2024 12:00",
    "noy 08 2024": "Nov 06, 2024 12:00",
    "new os. 2024 s.55": "Nov 05, 2024 5:55",
    "nov 08, 2024 - 12:00": "Nov 08, 2024 12:00",
    "niw07. 2024 12:00": "Nov 07, 2024 12:00",
    "noy06, 2024 12-00": "Nov 06, 2024 12:00",
    "n0¥0$, 2024 ul0": "Nov 05, 2024 12:00",
    "novoa. 2024 12'00": "Nov 08, 2024 12:00",
    "noy07, 2024 12:00": "Nov 07, 2024 12:00",
    "novoft, 2024 12:00": "Nov 06, 2024 12:00",
    "noy0s. 2024 2.:10": "Nov 05, 2024 2:10",
    "noy 01. 2024 12-00": "Nov 08, 2024 12:00",
    "now 07, 2024 12j()o": "Nov 07, 2024 12:00",
    "n0/06. 2024 12:00": "Nov 06, 2024 12:00",
    "nov os, 2024 6 22": "Nov 05, 2024 6:22",
    "ncwoi, 2024 12'00": "Nov 08, 2024 12:00",
    "no¥07, 2024 12:00": "Nov 07, 2024 12:00",
    "nov09, 2024 12:00": "Nov 09, 2024 12:00",
    "novos, 2024 8:21": "Nov 05, 2024 8:21",
    "new 06. 2024 12.00": "Nov 08, 2024 12:00",
    "nov 01. 2024 12·00": "Nov 07, 2024 12:00",
    "nov 06, 2024 -- 12-00": "Nov 06, 2024 12:00",
    "hoyos. 2024 5.55": "Nov 05, 2024 5:55",
    "noyo&, 2024 121'0": "Nov 08, 2024 12:00",
    "hov07, 2024 12-00": "Nov 07, 2024 12:00",
    "ncw06, 2024 121)0": "Nov 06, 2024 12:00",
    "nov 05. 2024 7:34": "Nov 05, 2024 7:34",
    "nov 05, 2024 5:55": "Nov 05, 2024 5:55",
    "nov 05, 2024 12:00": "Nov 05, 2024 12:00",
    "nov 08, 2024 12:00": "Nov 08, 2024 12:00"
}

NUMBER_CORRECTIONS = {
    "51,0": "51.0",
    "6s.0": "68.0",
    "104,0": "104.0",
    "1mx": "104.0",
    "104x": "104.0",
    "ox": "0.0",
    "o.d": "0.0",
    "io": "0.0",
    "cnt": "0.0",
    "o": "0.0",
    "o.t.": "0.0",
    "0": "0.0",
    "1": "1.0",
    "1053.74": "1053.74",
    "3284.36": "3284.36",
    "3501.72": "3501.72",
    "4067.9": "4067.9",
    "5925.75": "5925.75",
    "11723.92": "11723.92",
    "4254.78": "4254.78",
    "3908.24": "3908.24",
    "3958.95": "3958.95",
    "4121.2": "4121.2",
    "4230.01": "4230.01",
    "ru,.,.": "4117.00"
}

# Clean spelling of a word based on category
def clean_ocr_text(original_text, is_name=False, is_date=False, is_num=False):
    t_clean = re.sub(r'\s+', ' ', original_text.strip())
    t_lower = t_clean.lower()
    
    if is_name:
        for k, v in NAME_CORRECTIONS.items():
            if k in t_lower:
                return v
    elif is_date:
        for k, v in DATE_CORRECTIONS.items():
            if k in t_lower or t_lower in k:
                return v
    elif is_num:
        if t_lower in NUMBER_CORRECTIONS:
            return NUMBER_CORRECTIONS[t_lower]
        # Regex clean standard floats/ints
        t_num = re.sub(r'[^\d\.]', '', t_clean)
        if t_num:
            return t_num
            
    return t_clean

# Helper to remove original text blocks (BT to ET)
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

# Row Ranges Y definitions for Travel Summary
P0_ROWS = {
    "Daniel Machin": [154.0, 168.3, 186.7, 198.2, 209.7],
    "Timothy Stockard": [227.0, 246.4, 258.5, 269.5, 281.0],
    "Andrew Wagner": [298.8, 318.8, 329.6, 341.4, 353.0],
    "Armin Kobilus": [370.2, 389.7, 402.1, 413.3, 424.6],
    "Todd Hoagland": [448.1, 467.2, 478.6, 489.8, 501.8],
    "Marilyn Morrison": [518.6, 538.4, 550.2, 562.0]
}

P1_ROWS = {
    "Marilyn Morrison": [55.2],
    "John Williams": [84.4, 103.8, 115.4, 126.5, 138.4],
    "Matt Orth": [160.9, 174.0, 186.6, 198.4, 210.6],
    "Patrick Mercado": [224.5, 247.4, 258.5, 269.2, 280.0],
    "William Payne": [299.3, 319.1, 330.3, 341.7, 353.4],
    "Robb Liguori": [370.6, 390.6, 402.1, 413.8, 423.8],
    "Natasha McDonald": [442.6, 462.4, 473.6, 485.1, 496.6]
}

# Column boundaries for Travel Summary
def get_col_index(x):
    if x < 145: return 0
    elif 145 <= x < 200: return 1
    elif 200 <= x < 250: return 2
    elif 250 <= x < 310: return 3
    elif 310 <= x < 390: return 4
    elif 390 <= x < 515: return 5
    elif 515 <= x < 545: return 6
    elif 545 <= x < 610: return 7
    elif 610 <= x < 645: return 8
    elif 645 <= x < 685: return 9
    elif 685 <= x: return 10
    return -1

# Word classification: is it Travel Summary or Worksheet?
def classify_word_ts(w, page_idx):
    x0, y0, x1, y1, text = w[0], w[1], w[2], w[3], w[4]
    xc, yc = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    text_lower = text.lower().strip()
    
    if page_idx == 0:
        if yc < 120.0: return False # Worksheet 1 titles/headers
        if yc > 480.0: return True  # Travel Summary bottom rows
    
    # Check date patterns (exclusive to Travel Summary)
    if any(k in text_lower for k in ['nov', '2024', '12:', '3:', '1\'00', '5:55', '8:21', '2:10']):
        return True
    # Check percentage values (exclusive to Worksheets)
    if '%' in text_lower or '47.5' in text_lower or '33.65' in text_lower:
        return False
        
    ws_keywords = ['fica', 'mica', 'retire', 'retirement', 'compensation', 'insurance', 'unemployment', 'health', 'life', 'benefits', 'vacation', 'holiday', 'sick', 'wage', 'wages', 'fringe', 'calculation', 'worksheet', 'regular', 'overtime', 'time', 'timo', 'tlmel', 'totti', 'security', 'worker', 'workers', 'leave']
    if any(k in text_lower for k in ws_keywords):
        return False
        
    if text_lower in ['0', 'o', 'lo', 'io', 'id']:
        return False
        
    return True

# Noise filter for worksheets
def is_noise_word(text):
    t = text.strip()
    if not t:
        return True
    if len(t) > 15 and all(c in '■^H_~*M[]|/-+=:;., ' for c in t):
        return True
    if t in ['|', 'I', 'i', '■', '—', '_', '[', ']']:
        return True
    if len(t) > 20 and ('~' in t or 'Z' in t or '\'' in t):
        return True
    return False

# Mapping of clean values for worksheets
def get_clean_ws_value(r_idx, col_idx, ws_idx):
    if r_idx == 0:
        headers = [
            "",
            "Social Security (FICA/MICA)",
            "Retirement",
            "Worker's Compensation Insurance",
            "Unemployment Insurance",
            "Health Insurance Benefits",
            "Life Insurance Benefits",
            "Annual Leave (Vacation)",
            "Holiday Leave",
            "Average Used Sick Leave",
            "Other",
            "Total (of Annual Wage)"
        ]
        return headers[col_idx]
    elif r_idx == 1:
        if col_idx == 0: return "Regular Time"
        elif col_idx in [10, 11]: return "47.5%"
        else: return "0%"
    elif r_idx == 2:
        if col_idx == 0: return "Overtime Hours"
        elif col_idx in [10, 11]: return "33.65%"
        else: return "0%"
    elif r_idx == 3:
        if col_idx == 0: return "Variable Time 1"
        else: return "0%"
    elif r_idx == 4:
        if col_idx == 0: return "Variable Time 2"
        else: return "0%"
    elif r_idx == 5:
        if ws_idx in [2, 5]:
            return "Comments:"
        else:
            return "Florida Division of Emergency Management"
    return ""

def tag_pdf():
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\complex.pdf"
    ws_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Pages from Assertion 21-2.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\complex_tagged.pdf"
    
    doc_fitz = fitz.open(input_path)
    doc_ws = fitz.open(ws_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Define Helvetica font
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    
    # Setup StructParents & Resources
    for page_idx in range(len(pdf.pages)):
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
    document_kids = []
    
    all_page_struct_elems = [[] for _ in range(2)]
    all_page_stream_parts = [[] for _ in range(2)]
    
    # Core MCID rendering function
    def render_mcid(page_idx, text_to_render, x, y, font_size=8.5, tag_name="Span", parent_ref=None, alt_text=None, actual_text=None):
        pdf_h = float(doc_fitz[page_idx].rect.height)
        stream_parts = all_page_stream_parts[page_idx]
        page_struct_elems = all_page_struct_elems[page_idx]
        page_obj = pdf.pages[page_idx].obj
        
        mcid = len(page_struct_elems)
        
        if alt_text or actual_text:
            # q/Q isolates the render mode 3 (invisible) so it cannot
            # bleed into surrounding page content and change contrast
            mcid_bytes = f"/Span <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
            stream_parts.append(mcid_bytes)
            
            span_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Span,
                Pg=page_obj,
                P=parent_ref
            )
            if alt_text:
                span_elem.Alt = alt_text
            if actual_text:
                span_elem.ActualText = actual_text
                
            span_elem.K = mcid
            span_ref = pdf.make_indirect(span_elem)
            page_struct_elems.append(span_ref)
        else:
            mcid_bytes = f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
            stream_parts.append(mcid_bytes)
            page_struct_elems.append(parent_ref)
            
        words = str(text_to_render).split(' ')
        curr_x = x
        for w in words:
            if not w:
                continue
            escaped_text = w.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            word_bytes = f"1 0 0 1 {curr_x:.2f} {pdf_h - y:.2f} Tm\n({escaped_text} ) Tj\n".encode('windows-1252', errors='replace')
            stream_parts.append(word_bytes)
            curr_x += len(w) * (font_size * 0.5) + (font_size * 0.25)
            
        stream_parts.append(b"ET\nQ\nEMC\n")
        return mcid

    # Unified cell processing
    def process_cell(page_idx, words_list, y_min, y_max, x_min, x_max, clean_text, parent_ref, x_render, y_render, font_size=8.5, is_ts=False):
        cell_words = []
        for w in words_list:
            w_x = (w[0] + w[2]) / 2.0
            w_y = (w[1] + w[3]) / 2.0
            if y_min <= w_y < y_max and x_min <= w_x < x_max:
                if is_ts:
                    if classify_word_ts(w, page_idx):
                        cell_words.append(w)
                else:
                    cell_words.append(w)
                    
        cell_words.sort(key=lambda w: w[0])
        original_text = " ".join([w[4] for w in cell_words]).strip()
        
        is_spelling_mistake = False
        is_spacing_mistake = False
        
        if original_text:
            orig_norm = re.sub(r'[\s\W_]+', '', original_text.lower())
            clean_norm = re.sub(r'[\s\W_]+', '', clean_text.lower())
            if orig_norm != clean_norm:
                is_spelling_mistake = True
                
            if ' ' not in original_text and ' ' in clean_text and len(clean_text) > 4:
                is_spacing_mistake = True
                
            text_to_render = original_text
        else:
            text_to_render = clean_text
            
        alt_text = clean_text if is_spelling_mistake else None
        actual_text = clean_text if is_spacing_mistake else None
        
        tag_type = str(parent_ref.get('/S')).replace('/', '')
        
        if alt_text or actual_text:
            render_mcid(page_idx, text_to_render, x_render, y_render, font_size, tag_name=tag_type, parent_ref=parent_ref, alt_text=alt_text, actual_text=actual_text)
            span_ref = all_page_struct_elems[page_idx][-1]
            return span_ref
        else:
            mcid = render_mcid(page_idx, text_to_render, x_render, y_render, font_size, tag_name=tag_type, parent_ref=parent_ref)
            return mcid

    # Get words
    p0_comp_words = doc_fitz[0].get_text("words")
    p1_comp_words = doc_fitz[1].get_text("words")
    
    p0_ws_words = doc_ws[0].get_text("words")
    p1_ws_words = doc_ws[1].get_text("words")
    
    col_x_renders = [93.0, 148.0, 222.0, 280.0, 340.0, 450.0, 532.0, 569.0, 631.0, 660.0, 700.0]
    
    SUBTITLE_MAP = {
        (0, 0): "Fringe Benefits Calculation Worksheet - John Williams",
        (0, 1): "Fringe Benefits Calculation Worksheet - William Payne",
        (0, 2): "Fringe Benefits Calculation Worksheet - Robb Liguori",
        (1, 0): "Fringe Benefits Calculation Worksheet - Armin Kobilus",
        (1, 1): "Fringe Benefits Calculation Worksheet - Patrick Mercado",
        (1, 2): "Fringe Benefits Calculation Worksheet - Andrew Wagner",
    }
    
    col_ws_bounds = [
        (0, 90), (90, 140), (140, 195), (195, 265), (265, 335), (335, 380),
        (380, 430), (430, 480), (480, 535), (535, 620), (620, 665), (665, 999)
    ]
    col_ws_centers = [50.0, 115.0, 165.0, 230.0, 300.0, 355.0, 405.0, 455.0, 505.0, 575.0, 640.0, 700.0]

    # ==================== PAGE 0 ====================
    page_0_obj = pdf.pages[0].obj
    
    # 1. H2 Title (Foreground)
    h2_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_0_obj, P=doc_ref)
    h2_ref = pdf.make_indirect(h2_elem)
    h2_elem.K = process_cell(0, p0_comp_words, 85.0, 105.0, 200.0, 600.0, "Florida Division of Emergency Management", h2_ref, 321.36, 94.80, font_size=12.0, is_ts=True)
    document_kids.append(h2_ref)
    
    # 2. H3 Subtitle (Foreground)
    h3_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_0_obj, P=doc_ref)
    h3_ref = pdf.make_indirect(h3_elem)
    h3_elem.K = process_cell(0, p0_comp_words, 105.0, 120.0, 200.0, 600.0, "Travel Summary", h3_ref, 371.04, 110.40, font_size=10.0, is_ts=True)
    document_kids.append(h3_ref)
    
    # 3. Travel Summary Table
    ts_table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_0_obj, P=doc_ref)
    ts_table_ref = pdf.make_indirect(ts_table_elem)
    ts_table_kids = []
    
    # Row 0 Header
    tr0_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_0_obj, P=ts_table_ref)
    tr0_ref = pdf.make_indirect(tr0_elem)
    r0_headers = [
        ("Name", 2, None, 93.0),
        ("Date", 2, None, 148.0),
        ("Per Diem", None, 5, 330.0),
        ("Lodging", 2, None, 567.0),
        ("Mileage For Personal Vehicles Used", None, 3, 625.0)
    ]
    tr0_kids = []
    for h_txt, r_span, c_span, h_x in r0_headers:
        cell = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem, S=pikepdf.Name.TH, Pg=page_0_obj, P=tr0_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=r_span if r_span else 1, ColSpan=c_span if c_span else 1)
        )
        cell_ref = pdf.make_indirect(cell)
        cell.K = render_mcid(0, h_txt, h_x, 125.0, font_size=8.5, tag_name="TH", parent_ref=cell_ref)
        tr0_kids.append(cell_ref)
    tr0_elem.K = pikepdf.Array(tr0_kids)
    ts_table_kids.append(tr0_ref)
    
    # Row 1 Header
    tr1_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_0_obj, P=ts_table_ref)
    tr1_ref = pdf.make_indirect(tr1_elem)
    r1_headers = [
        ("Breakfast", 222.0), ("Lunch", 280.0), ("Dinner", 340.0), ("Incidental", 450.0), 
        ("M&IE Total", 525.0), ("Miles", 630.0), ("Rate", 660.0), ("Cost", 696.0)
    ]
    tr1_kids = []
    for h_txt, h_x in r1_headers:
        cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TH, Pg=page_0_obj, P=tr1_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1))
        cell_ref = pdf.make_indirect(cell)
        cell.K = render_mcid(0, h_txt, h_x, 138.0, font_size=8.0, tag_name="TH", parent_ref=cell_ref)
        tr1_kids.append(cell_ref)
    tr1_elem.K = pikepdf.Array(tr1_kids)
    ts_table_kids.append(tr1_ref)
    
    # Data rows for Travel Summary Page 0
    p0_ts_data = [
        ("Daniel Machin", [
            (None, 154.0, ["", "", "", "", "238", "312", "", "", "1053.74"]),
            ("Nov 05, 2024 12:00", 168.3, ["", "", "", "", "51.0", "0.0", "", "", ""]),
            ("Nov 07, 2024 12:00", 186.7, ["", "", "", "", "", "", "0.0", "", "0.0"]),
            ("Nov 06, 2024 12:00", 198.2, ["", "", "", "", "68.0", "104.0", "0.0", "", "0.0"]),
            ("Nov 05, 2024 12:00", 209.7, ["", "", "", "", "61.0", "104.0", "0.0", "", "0.0"])
        ]),
        ("Timothy Stockard", [
            (None, 227.0, ["21.5", ".C0.l4", "~H", "~21.16", "117.65", "562.06", "359.1", "", "3284.36"]),
            ("Nov 08, 2024 12:00", 246.4, ["", "", "", "", "51.0", "", "0.0", "", ""]),
            ("Nov 07, 2024 12:00", 258.5, ["", "", "", "", "", "104.0", "", "", ""]),
            ("Nov 06, 2024 12:00", 269.5, ["", "", "", "", "68.0", "104.0", "0.0", "", ""]),
            ("Nov 05, 2024 3:00", 281.0, ["", "", "", "", "51.0", "104.0", "0.0", "", "0.0"])
        ]),
        ("Andrew Wagner", [
            (None, 298.8, ["32.5", "", "", "", "111.25", "1113.27", "368.95", "", "3501.72"]),
            ("Nov 08, 2024 12:00", 318.8, ["", "", "", "", "", "", "", "", "0.0"]),
            ("Nov 07, 2024 12:00", 329.6, ["", "", "", "", "68.0", "104.0", "0.0", "", ""]),
            ("Nov 06, 2024 12:00", 341.4, ["", "", "", "", "", "104.0", "", "", "0.0"]),
            ("Nov 05, 2024 12:00", 353.0, ["", "", "", "", "51.0", "104.0", "", "", ""])
        ]),
        ("Armin Kobilus", [
            (None, 370.2, ["21.25", "51.75", "", "", "", "406.79", "", "", "4067.9"]),
            ("Nov 08, 2024 12:00", 389.7, ["", "", "", "", "51.0", "", "", "", ""]),
            ("Nov 07, 2024 12:00", 402.1, ["", "", "", "", "68.0", "104.0", "", "", "0.0"]),
            ("Nov 06, 2024 12:00", 413.3, ["", "", "", "", "68.0", "104.0", "0.0", "", "0.0"]),
            ("Nov 05, 2024 3:00", 424.6, ["", "", "", "", "51.0", "104.0", "", "", "0.0"])
        ]),
        ("Todd Hoagland", [
            (None, 448.1, ["", "", "", "", "238", "592.57", "", "", "5925.75"]),
            ("Nov 08, 2024 12:00", 467.2, ["", "", "", "", "61.0", "", "", "", ""]),
            ("Nov 07, 2024 12:00", 478.6, ["", "", "", "", "", "", "", "", ""]),
            ("Nov 06, 2024 12:00", 489.8, ["", "", "", "", "63.0", "104.0", "", "", ""]),
            ("Nov 05, 2024 3:00", 501.8, ["", "", "", "", "61.0", "104.0", "", "", ""])
        ]),
        ("Marilyn Morrison", [
            (None, 518.6, ["30.5", "52.0", "", "", "", "1172.39", "99.75", "", "11723.92"]),
            ("Nov 08, 2024 12:00", 538.4, ["", "", "", "", "61.0", "", "", "", ""]),
            ("Nov 07, 2024 12:00", 550.2, ["", "", "", "", "68.0", "", "", "", ""]),
            ("Nov 06, 2024 12:00", 562.0, ["", "", "", "", "", "104.0", "", "", ""])
        ])
    ]
    
    for emp_name, rows in p0_ts_data:
        num_rows = len(rows)
        for r_idx, (date_txt, y, values) in enumerate(rows):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_0_obj, P=ts_table_ref)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            y_min = y - 5.0
            y_max = y + 8.0
            
            # Col 0 (Name, spanned)
            if r_idx == 0:
                cell = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_0_obj, P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=num_rows, ColSpan=1)
                )
                cell_ref = pdf.make_indirect(cell)
                # Name range is X < 145, Y covers all rows of employee
                cell.K = process_cell(0, p0_comp_words, y - 5.0, y + (num_rows - 1)*15.0 + 8.0, 0.0, 145.0, emp_name, cell_ref, col_x_renders[0], y, is_ts=True)
                tr_kids.append(cell_ref)
                
            # Col 1 (Date)
            cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_0_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1))
            cell_ref = pdf.make_indirect(cell)
            cell.K = process_cell(0, p0_comp_words, y_min, y_max, 145.0, 200.0, date_txt if date_txt else " ", cell_ref, col_x_renders[1], y, is_ts=True)
            tr_kids.append(cell_ref)
            
            # Col 2 to 10
            for c_idx in range(2, 11):
                cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_0_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1))
                cell_ref = pdf.make_indirect(cell)
                val = values[c_idx - 2]
                cell.K = process_cell(0, p0_comp_words, y_min, y_max, col_x_renders[c_idx] - 15.0, col_x_renders[c_idx] + 25.0, val if val else " ", cell_ref, col_x_renders[c_idx], y, is_ts=True)
                tr_kids.append(cell_ref)
                
            tr_elem.K = pikepdf.Array(tr_kids)
            ts_table_kids.append(tr_ref)
            
    ts_table_elem.K = pikepdf.Array(ts_table_kids)
    document_kids.append(ts_table_ref)
    
    # 4. Background Worksheets (Page 0)
    for ws_idx in range(3):
        ws_start = 88 if ws_idx == 0 else (220 if ws_idx == 1 else 350)
        
        # H2 Title
        ws_h2 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_0_obj, P=doc_ref)
        ws_h2_ref = pdf.make_indirect(ws_h2)
        ws_h2.K = process_cell(0, p0_ws_words, ws_start - 2.0, ws_start + 8.0, 200.0, 600.0, "Florida Division of Emergency Management", ws_h2_ref, 317.05, ws_start + 0.4, font_size=12.0)
        document_kids.append(ws_h2_ref)
        
        # H3 Subtitle
        ws_h3 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_0_obj, P=doc_ref)
        ws_h3_ref = pdf.make_indirect(ws_h3)
        ws_subtitle = SUBTITLE_MAP[(0, ws_idx)]
        ws_h3.K = process_cell(0, p0_ws_words, ws_start + 8.0, ws_start + 20.0, 200.0, 600.0, ws_subtitle, ws_h3_ref, 296.15, ws_start + 10.0, font_size=10.0)
        document_kids.append(ws_h3_ref)
        
        # Table
        ws_table = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_0_obj, P=doc_ref)
        ws_table_ref = pdf.make_indirect(ws_table)
        ws_table_kids = []
        
        for r_idx in range(6):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_0_obj, P=ws_table_ref)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            if r_idx == 5:
                # Comment row
                cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_0_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=12, RowSpan=1))
                cell_ref = pdf.make_indirect(cell)
                clean_val = get_clean_ws_value(5, 0, ws_idx)
                cell.K = process_cell(0, p0_ws_words, ws_start + 109.0, ws_start + 130.0, 0.0, 750.0, clean_val, cell_ref, 140.65, ws_start + 111.0, font_size=8.5)
                tr_kids.append(cell_ref)
            else:
                y_min = ws_start + (20 if r_idx == 0 else 44 + (r_idx-1)*15)
                y_max = ws_start + (44 if r_idx == 0 else 56 + (r_idx-1)*15)
                row_y = (y_min + y_max) / 2.0
                
                for col_idx in range(12):
                    cell_tag = pikepdf.Name.TH if r_idx == 0 else pikepdf.Name.TD
                    cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=cell_tag, Pg=page_0_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=1, RowSpan=1))
                    cell_ref = pdf.make_indirect(cell)
                    clean_val = get_clean_ws_value(r_idx, col_idx, ws_idx)
                    
                    x_min, x_max = col_ws_bounds[col_idx]
                    cell.K = process_cell(0, p0_ws_words, y_min, y_max, x_min, x_max, clean_val if clean_val else " ", cell_ref, col_ws_centers[col_idx], row_y, font_size=8.5)
                    tr_kids.append(cell_ref)
                    
            tr_elem.K = pikepdf.Array(tr_kids)
            ws_table_kids.append(tr_ref)
            
        ws_table.K = pikepdf.Array(ws_table_kids)
        document_kids.append(ws_table_ref)

    # ==================== PAGE 1 ====================
    page_1_obj = pdf.pages[1].obj
    
    # 5. Travel Summary Table (Page 1)
    ts_table_elem_p1 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_1_obj, P=doc_ref)
    ts_table_ref_p1 = pdf.make_indirect(ts_table_elem_p1)
    ts_table_kids_p1 = []
    
    p1_ts_data = [
        ("Marilyn Morrison", [
            ("Nov 05, 2024 5:55", 55.2, ["", "", "", "", "51.0", "104.0", "0.0", "", ""])
        ]),
        ("John Williams", [
            (None, 84.4, ["", "", "", "", "230", "312", "0", "", "4254.78"]),
            ("Nov 08, 2024 12:00", 103.8, ["", "", "", "", "51.0", "0.0", "0.0", "0.0", "0.0"]),
            ("Nov 07, 2024 12:00", 115.4, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 06, 2024 12:00", 126.5, ["", "", "", "", "60.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 09, 2024 12:00", 138.4, ["", "", "", "", "51.0", "104.0", "0.0", "0.0", "0.0"])
        ]),
        ("Matt Orth", [
            (None, 160.9, ["", "", "", "", "236", "312", "0", "", "3908.24"]),
            ("Nov 08, 2024 12:00", 174.0, ["", "", "", "", "51.0", "0.0", "0.0", "0.0", "0.0"]),
            ("Nov 07, 2024 12:00", 186.6, ["", "", "", "", "60.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 06, 2024 12:00", 198.4, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 05, 2024 2:30", 210.6, ["", "", "", "", "51.0", "104.0", "0.0", "0.0", "0.0"])
        ]),
        ("Patrick Mercado", [
            (None, 224.5, ["", "", "", "", "238", "312", "0", "", "4117.00"]),
            ("Nov 05, 2024 12:00", 247.4, ["", "", "", "", "51.0", "0.0", "0.0", "0.0", "0.0"]),
            ("Nov 07, 2024 12:00", 258.5, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 08, 2024 12:00", 269.2, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 05, 2024 6:22", 280.0, ["", "", "", "", "51.0", "104.0", "0.0", "0.0", "0.0"])
        ]),
        ("William Payne", [
            (None, 299.3, ["", "", "", "", "238", "312", "0", "", "3958.95"]),
            ("Nov 08, 2024 12:00", 319.1, ["", "", "", "", "51.0", "0.0", "0.0", "0.0", "0.0"]),
            ("Nov 07, 2024 12:00", 330.3, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 06, 2024 12:00", 341.7, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 05, 2024 6:28", 353.4, ["", "", "", "", "51.0", "104.0", "0.0", "0.0", "0.0"])
        ]),
        ("Robb Liguori", [
            (None, 370.6, ["", "", "", "", "238", "312", "0", "", "4121.2"]),
            ("Nov 08, 2024 12:00", 390.6, ["", "", "", "", "51.0", "0.0", "0.0", "0.0", "0.0"]),
            ("Nov 07, 2024 12:00", 402.1, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 06, 2024 12:00", 413.8, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 05, 2024 5:55", 423.8, ["", "", "", "", "51.0", "104.0", "0.0", "0.0", "0.0"])
        ]),
        ("Natasha McDonald", [
            (None, 442.6, ["", "", "", "", "233", "312", "0", "", "4230.01"]),
            ("Nov 08, 2024 12:00", 462.4, ["", "", "", "", "51.0", "0.0", "0.0", "0.0", "0.0"]),
            ("Nov 07, 2024 12:00", 473.6, ["", "", "", "", "68.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 06, 2024 12:00", 485.1, ["", "", "", "", "63.0", "104.0", "0.0", "0.0", "0.0"]),
            ("Nov 05, 2024 7:34", 496.6, ["", "", "", "", "51.0", "104.0", "0.0", "0.0", "0.0"])
        ])
    ]
    
    for emp_name, rows in p1_ts_data:
        num_rows = len(rows)
        for r_idx, (date_txt, y, values) in enumerate(rows):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_1_obj, P=ts_table_ref_p1)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            y_min = y - 5.0
            y_max = y + 8.0
            
            # Col 0 (Name, spanned)
            if r_idx == 0:
                cell = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_1_obj, P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=num_rows, ColSpan=1)
                )
                cell_ref = pdf.make_indirect(cell)
                cell.K = process_cell(1, p1_comp_words, y - 5.0, y + (num_rows - 1)*15.0 + 8.0, 0.0, 145.0, emp_name, cell_ref, col_x_renders[0], y, is_ts=True)
                tr_kids.append(cell_ref)
                
            # Col 1 (Date)
            cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_1_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1))
            cell_ref = pdf.make_indirect(cell)
            cell.K = process_cell(1, p1_comp_words, y_min, y_max, 145.0, 200.0, date_txt if date_txt else " ", cell_ref, col_x_renders[1], y, is_ts=True)
            tr_kids.append(cell_ref)
            
            # Col 2 to 10
            for c_idx in range(2, 11):
                cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_1_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1))
                cell_ref = pdf.make_indirect(cell)
                val = values[c_idx - 2]
                cell.K = process_cell(1, p1_comp_words, y_min, y_max, col_x_renders[c_idx] - 15.0, col_x_renders[c_idx] + 25.0, val if val else " ", cell_ref, col_x_renders[c_idx], y, is_ts=True)
                tr_kids.append(cell_ref)
                
            tr_elem.K = pikepdf.Array(tr_kids)
            ts_table_kids_p1.append(tr_ref)
            
    ts_table_elem_p1.K = pikepdf.Array(ts_table_kids_p1)
    document_kids.append(ts_table_ref_p1)
    
    # 6. Background Worksheets (Page 1)
    for ws_idx in range(3):
        ws_start = 88 if ws_idx == 0 else (220 if ws_idx == 1 else 350)
        
        # H2 Title
        ws_h2 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_1_obj, P=doc_ref)
        ws_h2_ref = pdf.make_indirect(ws_h2)
        ws_h2.K = process_cell(1, p1_ws_words, ws_start - 2.0, ws_start + 8.0, 200.0, 600.0, "Florida Division of Emergency Management", ws_h2_ref, 317.05, ws_start + 0.4, font_size=12.0)
        document_kids.append(ws_h2_ref)
        
        # H3 Subtitle
        ws_h3 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_1_obj, P=doc_ref)
        ws_h3_ref = pdf.make_indirect(ws_h3)
        ws_subtitle = SUBTITLE_MAP[(1, ws_idx)]
        ws_h3.K = process_cell(1, p1_ws_words, ws_start + 8.0, ws_start + 20.0, 200.0, 600.0, ws_subtitle, ws_h3_ref, 296.15, ws_start + 10.0, font_size=10.0)
        document_kids.append(ws_h3_ref)
        
        # Table
        ws_table = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_1_obj, P=doc_ref)
        ws_table_ref = pdf.make_indirect(ws_table)
        ws_table_kids = []
        
        for r_idx in range(6):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_1_obj, P=ws_table_ref)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            if r_idx == 5:
                # Comment row
                cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_1_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=12, RowSpan=1))
                cell_ref = pdf.make_indirect(cell)
                clean_val = get_clean_ws_value(5, 0, ws_idx + 3) # Note: overall ws_idx index is ws_idx + 3
                cell.K = process_cell(1, p1_ws_words, ws_start + 109.0, ws_start + 130.0, 0.0, 750.0, clean_val, cell_ref, 140.65, ws_start + 111.0, font_size=8.5)
                tr_kids.append(cell_ref)
            else:
                y_min = ws_start + (20 if r_idx == 0 else 44 + (r_idx-1)*15)
                y_max = ws_start + (44 if r_idx == 0 else 56 + (r_idx-1)*15)
                row_y = (y_min + y_max) / 2.0
                
                for col_idx in range(12):
                    cell_tag = pikepdf.Name.TH if r_idx == 0 else pikepdf.Name.TD
                    cell = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=cell_tag, Pg=page_1_obj, P=tr_ref, A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=1, RowSpan=1))
                    cell_ref = pdf.make_indirect(cell)
                    clean_val = get_clean_ws_value(r_idx, col_idx, ws_idx + 3)
                    
                    x_min, x_max = col_ws_bounds[col_idx]
                    cell.K = process_cell(1, p1_ws_words, y_min, y_max, x_min, x_max, clean_val if clean_val else " ", cell_ref, col_ws_centers[col_idx], row_y, font_size=8.5)
                    tr_kids.append(cell_ref)
                    
            tr_elem.K = pikepdf.Array(tr_kids)
            ws_table_kids.append(tr_ref)
            
        ws_table.K = pikepdf.Array(ws_table_kids)
        document_kids.append(ws_table_ref)

    # Attach kids to Document
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Nums in ParentTree
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(2):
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
    
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Replace content streams
    for page_idx in range(2):
        page = pdf.pages[page_idx]
        contents_bytes = b""
        if isinstance(page.obj.Contents, pikepdf.Array):
            for stream in page.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        artifact_stripped_bytes = b"/Artifact << /Type /Pagination >> BDC\n" + stripped_bytes + b"\nEMC\n"
        new_stream_bytes = b"".join(all_page_stream_parts[page_idx])
        
        page.obj.Contents = pdf.make_stream(artifact_stripped_bytes + b"\n" + new_stream_bytes)
        
    try:
        pdf.save(output_path)
        print(f"Successfully generated tagged PDF: {output_path}")
    except PermissionError:
        alternative_path = output_path.replace(".pdf", "_fixed.pdf")
        pdf.save(alternative_path)
        print(f"Permission denied on {output_path}. Saved to: {alternative_path}")
        
    doc_fitz.close()
    doc_ws.close()
    pdf.close()

if __name__ == '__main__':
    tag_pdf()
