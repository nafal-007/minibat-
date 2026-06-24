import fitz
import pikepdf
import json
import re

# Page 1 spelling corrections
P1_CORRECTIONS = {
    "880?": "8807",
    "0807": "8807",
    "m7«": "8807",
    "4«4-axle": "4x4-Axle",
    "44-axle": "4x4-Axle",
}

P1_HEADER_CORRECTIONS = {
    "operatowunh": "Operator/Unit",
    "mltes": "Miles",
    "tote!": "Total",
}

# Page 4 spelling corrections
P4_CORRECTIONS = {
    "1.dd": "1.00",
    "11/8z24": "11/8/24",
    "danie!": "Daniel",
    "lo/from": "to/from",
    "io": "to",
}

# Noise words to filter out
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

def tag_pdf():
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Pages from Assertion last.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion last_tagged.pdf"
    
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    
    for page_idx in range(4):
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
    
    all_page_struct_elems = [[] for _ in range(4)]
    all_page_stream_parts = [[] for _ in range(4)]
    
    def render_mcid(page_idx, words_subset, font_size=10.0, is_artifact=False, tag_name="Span"):
        pdf_h = float(doc_fitz[page_idx].rect.height)
        stream_parts = all_page_stream_parts[page_idx]
        page_struct_elems = all_page_struct_elems[page_idx]
        
        if is_artifact:
            # q/Q isolates render mode 3 so it cannot bleed into surrounding
            # page content and alter contrast of figures/fonts
            mcid_bytes = f"/Artifact << /Type /Pagination >> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
        else:
            mcid = len(page_struct_elems)
            mcid_bytes = f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
            page_struct_elems.append(None)
            
        stream_parts.append(mcid_bytes)
        
        for w in words_subset:
            x_pdf = float(w["X"])
            y_pdf = pdf_h - (float(w["Y"]) + float(w["H"]))
            escaped_text = w["Text"].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            word_bytes = f"1 0 0 1 {x_pdf:.2f} {y_pdf:.2f} Tm\n({escaped_text} ) Tj\n".encode('windows-1252', errors='replace')
            stream_parts.append(word_bytes)
            
        stream_parts.append(b"ET\nQ\nEMC\n")
        return None if is_artifact else mcid

    def process_content_block(page_idx, words_subset, parent_ref, font_size=10.0, custom_correction=None):
        if not words_subset:
            return None
            
        page_obj = pdf.pages[page_idx].obj
        page_struct_elems = all_page_struct_elems[page_idx]
        tag_type_str = str(parent_ref.get('/S')).replace('/', '')
        
        original_sentence = " ".join([w["Text"] for w in words_subset]).strip()
        is_spelling_mistake = False
        target_text = original_sentence
        
        if custom_correction is not None:
            if custom_correction.strip().lower() != original_sentence.lower():
                is_spelling_mistake = True
                target_text = custom_correction
        else:
            # Automatic check based on page specific corrections
            t_lower = original_sentence.lower()
            if page_idx == 0:
                # Page 1 corrections
                for k, v in P1_CORRECTIONS.items():
                    if k in t_lower:
                        is_spelling_mistake = True
                        target_text = original_sentence.replace(k, v)
                for k, v in P1_HEADER_CORRECTIONS.items():
                    if k in t_lower:
                        is_spelling_mistake = True
                        target_text = v
            elif page_idx == 3:
                # Page 4 corrections
                for k, v in P4_CORRECTIONS.items():
                    if k in t_lower:
                        is_spelling_mistake = True
                        target_text = original_sentence.replace(k, v)
                        
        if is_spelling_mistake:
            mcid = render_mcid(page_idx, words_subset, font_size, tag_name="Span")
            span_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Span,
                Pg=page_obj,
                Alt=target_text,
                K=mcid,
                P=parent_ref
            )
            span_ref = pdf.make_indirect(span_elem)
            page_struct_elems[mcid] = span_ref
            return span_ref
        else:
            mcid = render_mcid(page_idx, words_subset, font_size, tag_name=tag_type_str)
            page_struct_elems[mcid] = parent_ref
            return mcid

    # Column centers definitions
    col_centers_8 = [110.0, 235.0, 360.0, 450.0, 505.0, 545.0, 585.0, 680.0]
    col_centers_5 = [180.0, 385.0, 575.0, 630.0, 690.0]

    # ================= PAGE 1: Equipment Summary =================
    p_idx = 0
    page_obj = pdf.pages[p_idx].obj
    raw_words = doc_fitz[p_idx].get_text("words")
    words = []
    for w in raw_words:
        if not is_noise_word(w[4]):
            words.append({"Text": w[4], "X": w[0], "Y": w[1], "W": w[2]-w[0], "H": w[3]-w[1]})
            
    # Programmatic Headings
    title_words = []
    curr_x = 328.30
    for w_t in "Florida Division of Emergency Management".split():
        title_words.append({"Text": w_t, "X": curr_x, "Y": 91.0, "W": len(w_t)*5.0, "H": 7.0})
        curr_x += len(w_t)*5.0 + 4.0
        
    title_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_obj, P=doc_ref)
    title_ref = pdf.make_indirect(title_elem)
    title_elem.K = process_content_block(p_idx, title_words, title_ref, font_size=12.0)
    document_kids.append(title_ref)
    
    sub_words = [{"Text": "Equipment", "X": 369.35, "Y": 100.5, "W": 40.0, "H": 7.0},
                 {"Text": "Summary", "X": 412.30, "Y": 100.5, "W": 35.0, "H": 7.0}]
    sub_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_obj, P=doc_ref)
    sub_ref = pdf.make_indirect(sub_elem)
    sub_elem.K = process_content_block(p_idx, sub_words, sub_ref, font_size=10.0)
    document_kids.append(sub_ref)
    
    # Table 0: Equipment Summary
    table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    # Header Row (Row 0)
    tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
    tr_ref = pdf.make_indirect(tr_elem)
    tr_kids = []
    
    header_words = [w for w in words if 115.0 <= w["Y"] < 130.0]
    cols = [[] for _ in range(8)]
    for w in header_words:
        x = w["X"]
        if x < 200:
            cols[0].append(w)
        elif 200 <= x < 300:
            cols[1].append(w)
        elif 300 <= x < 400:
            cols[2].append(w)
        elif 400 <= x < 480:
            cols[3].append(w)
        elif 480 <= x < 530:
            cols[4].append(w)
        elif 530 <= x < 570:
            cols[5].append(w)
        elif 570 <= x < 630:
            cols[6].append(w)
        else:
            cols[7].append(w)
            
    header_texts = [
        "Equipment Description", "FEMA Equipment Code", "Name of Operator/Unit",
        "Date", "Total Hours/Miles", "Unit of Measurement", "Equipment Rate", "Total Cost"
    ]
    for col_idx, col_w in enumerate(cols):
        cell_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=page_obj,
            P=tr_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
        )
        cell_ref = pdf.make_indirect(cell_elem)
        cell_elem.K = process_content_block(p_idx, col_w, cell_ref, font_size=8.5, custom_correction=header_texts[col_idx])
        tr_kids.append(cell_ref)
        
    tr_elem.K = pikepdf.Array(tr_kids)
    table_kids.append(tr_ref)
    
    # Data Rows on Page 1
    data_words = [w for w in words if w["Y"] >= 130.0]
    rows = []
    for w in data_words:
        y = w["Y"]
        found = False
        for r in rows:
            if abs(r[0] - y) < 4.0:
                r[1].append(w)
                found = True
                break
        if not found:
            rows.append((y, [w]))
    rows.sort(key=lambda x: x[0])
    
    for r_idx, (row_y, r_w) in enumerate(rows):
        tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
        tr_ref = pdf.make_indirect(tr_elem)
        tr_kids = []
        
        cols = [[] for _ in range(8)]
        for w in r_w:
            x = w["X"]
            if 250 <= x < 400:
                cols[0].append(w)
            elif x < 250:
                cols[1].append(w)
            elif 400 <= x < 500:
                cols[4].append(w)
            elif 500 <= x < 550:
                cols[5].append(w)
            elif 550 <= x < 600:
                cols[6].append(w)
            elif 600 <= x:
                cols[7].append(w)
                
        for col_idx in range(8):
            cell_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            cell_ref = pdf.make_indirect(cell_elem)
            col_w = cols[col_idx]
            
            if col_w:
                cell_elem.K = process_content_block(p_idx, col_w, cell_ref, font_size=8.5)
            else:
                dummy_space = [{"Text": " ", "X": col_centers_8[col_idx], "Y": row_y, "W": 5.0, "H": 7.0}]
                cell_elem.K = process_content_block(p_idx, dummy_space, cell_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(cell_ref)
            
        tr_elem.K = pikepdf.Array(tr_kids)
        table_kids.append(tr_ref)
        
    table_elem.K = pikepdf.Array(table_kids)
    document_kids.append(table_ref)

    # ================= PAGE 2: Rental Equipment Summary =================
    p_idx = 1
    page_obj = pdf.pages[p_idx].obj
    raw_words = doc_fitz[p_idx].get_text("words")
    words = []
    for w in raw_words:
        if not is_noise_word(w[4]):
            words.append({"Text": w[4], "X": w[0], "Y": w[1], "W": w[2]-w[0], "H": w[3]-w[1]})
            
    # Headings
    title_words = []
    curr_x = 241.70
    for w_t in "Florida Division of Emergency Management".split():
        title_words.append({"Text": w_t, "X": curr_x, "Y": 69.21, "W": len(w_t)*5.0, "H": 7.0})
        curr_x += len(w_t)*5.0 + 4.0
        
    title_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_obj, P=doc_ref)
    title_ref = pdf.make_indirect(title_elem)
    title_elem.K = process_content_block(p_idx, title_words, title_ref, font_size=12.0)
    document_kids.append(title_ref)
    
    sub_words = [{"Text": "Rental", "X": 283.45, "Y": 87.22, "W": 25.0, "H": 7.0},
                 {"Text": "Equipment", "X": 337.20, "Y": 87.22, "W": 35.0, "H": 7.0},
                 {"Text": "Summary", "X": 425.30, "Y": 87.22, "W": 30.0, "H": 7.0}]
    sub_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_obj, P=doc_ref)
    sub_ref = pdf.make_indirect(sub_elem)
    sub_elem.K = process_content_block(p_idx, sub_words, sub_ref, font_size=10.0)
    document_kids.append(sub_ref)
    
    # Table 1: Rental Equipment Summary
    table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    # Header Row
    tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
    tr_ref = pdf.make_indirect(tr_elem)
    tr_kids = []
    
    header_words = [w for w in words if 107.0 <= w["Y"] < 135.0]
    cols = [[] for _ in range(5)]
    for w in header_words:
        x = w["X"]
        if x < 250:
            cols[0].append(w)
        elif 250 <= x < 450:
            cols[1].append(w)
        elif 450 <= x < 600:
            cols[2].append(w)
        elif 600 <= x < 660:
            cols[3].append(w)
        else:
            cols[4].append(w)
            
    header_texts = ["Description", "Vendor", "Invoice No.", "Payment Method", "Total Cost"]
    for col_idx, col_w in enumerate(cols):
        cell_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=page_obj,
            P=tr_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
        )
        cell_ref = pdf.make_indirect(cell_elem)
        cell_elem.K = process_content_block(p_idx, col_w, cell_ref, font_size=8.5, custom_correction=header_texts[col_idx])
        tr_kids.append(cell_ref)
        
    tr_elem.K = pikepdf.Array(tr_kids)
    table_kids.append(tr_ref)
    
    # Totals Row (Page 2 has no data rows, just totals row)
    tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
    tr_ref = pdf.make_indirect(tr_elem)
    tr_kids = []
    
    # Cell 0: Total Rental spanning columns 0 to 3
    cell0_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page_obj,
        P=tr_ref,
        A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=4)
    )
    cell0_ref = pdf.make_indirect(cell0_elem)
    c0_words = [{"Text": "Total", "X": 603.35, "Y": 154.14, "W": 15.0, "H": 7.0},
                {"Text": "Rental", "X": 630.25, "Y": 154.29, "W": 15.0, "H": 7.0}]
    cell0_elem.K = process_content_block(p_idx, c0_words, cell0_ref, font_size=8.5, custom_correction="Total Rental")
    tr_kids.append(cell0_ref)
    
    # Cell 1: $0.00 in Col 4
    cell1_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page_obj,
        P=tr_ref,
        A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
    )
    cell1_ref = pdf.make_indirect(cell1_elem)
    c1_words = [{"Text": "$0.00", "X": 696.50, "Y": 154.28, "W": 20.0, "H": 7.0}]
    cell1_elem.K = process_content_block(p_idx, c1_words, cell1_ref, font_size=8.5, custom_correction="$0.00")
    tr_kids.append(cell1_ref)
    
    tr_elem.K = pikepdf.Array(tr_kids)
    table_kids.append(tr_ref)
    
    table_elem.K = pikepdf.Array(table_kids)
    document_kids.append(table_ref)

    # ================= PAGE 3: Rental Vehicle Summary =================
    p_idx = 2
    page_obj = pdf.pages[p_idx].obj
    raw_words = doc_fitz[p_idx].get_text("words")
    words = []
    for w in raw_words:
        if not is_noise_word(w[4]):
            words.append({"Text": w[4], "X": w[0], "Y": w[1], "W": w[2]-w[0], "H": w[3]-w[1]})
            
    # Headings
    title_words = []
    curr_x = 243.10
    for w_t in "Florida Division of Emergency Management".split():
        title_words.append({"Text": w_t, "X": curr_x, "Y": 68.82, "W": len(w_t)*5.0, "H": 7.0})
        curr_x += len(w_t)*5.0 + 4.0
        
    title_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_obj, P=doc_ref)
    title_ref = pdf.make_indirect(title_elem)
    title_elem.K = process_content_block(p_idx, title_words, title_ref, font_size=12.0)
    document_kids.append(title_ref)
    
    sub_words = [{"Text": "Rental", "X": 297.85, "Y": 87.14, "W": 25.0, "H": 7.0},
                 {"Text": "Vehicle", "X": 350.90, "Y": 86.91, "W": 30.0, "H": 7.0},
                 {"Text": "Summary", "X": 412.80, "Y": 86.91, "W": 30.0, "H": 7.0}]
    sub_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_obj, P=doc_ref)
    sub_ref = pdf.make_indirect(sub_elem)
    sub_elem.K = process_content_block(p_idx, sub_words, sub_ref, font_size=10.0)
    document_kids.append(sub_ref)
    
    # Table 2: Rental Vehicle Summary
    table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    # Header Row
    tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
    tr_ref = pdf.make_indirect(tr_elem)
    tr_kids = []
    
    header_words = [w for w in words if 107.0 <= w["Y"] < 135.0]
    cols = [[] for _ in range(5)]
    for w in header_words:
        x = w["X"]
        if x < 250:
            cols[0].append(w)
        elif 250 <= x < 450:
            cols[1].append(w)
        elif 450 <= x < 600:
            cols[2].append(w)
        elif 600 <= x < 660:
            cols[3].append(w)
        else:
            cols[4].append(w)
            
    for col_idx, col_w in enumerate(cols):
        cell_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=page_obj,
            P=tr_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
        )
        cell_ref = pdf.make_indirect(cell_elem)
        cell_elem.K = process_content_block(p_idx, col_w, cell_ref, font_size=8.5, custom_correction=header_texts[col_idx])
        tr_kids.append(cell_ref)
        
    tr_elem.K = pikepdf.Array(tr_kids)
    table_kids.append(tr_ref)
    
    # Totals Row
    tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
    tr_ref = pdf.make_indirect(tr_elem)
    tr_kids = []
    
    # Cell 0: Total Rental spanning columns 0 to 3
    cell0_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page_obj,
        P=tr_ref,
        A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=4)
    )
    cell0_ref = pdf.make_indirect(cell0_elem)
    c0_words = [{"Text": "Total", "X": 604.80, "Y": 154.46, "W": 15.0, "H": 7.0},
                {"Text": "Rental", "X": 631.45, "Y": 154.61, "W": 15.0, "H": 7.0}]
    cell0_elem.K = process_content_block(p_idx, c0_words, cell0_ref, font_size=8.5, custom_correction="Total Rental")
    tr_kids.append(cell0_ref)
    
    # Cell 1: $0.00 in Col 4
    cell1_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.TD,
        Pg=page_obj,
        P=tr_ref,
        A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
    )
    cell1_ref = pdf.make_indirect(cell1_elem)
    c1_words = [{"Text": "$0.00", "X": 697.70, "Y": 154.21, "W": 20.0, "H": 7.0}]
    cell1_elem.K = process_content_block(p_idx, c1_words, cell1_ref, font_size=8.5, custom_correction="$0.00")
    tr_kids.append(cell1_ref)
    
    tr_elem.K = pikepdf.Array(tr_kids)
    table_kids.append(tr_ref)
    
    table_elem.K = pikepdf.Array(table_kids)
    document_kids.append(table_ref)

    # ================= PAGE 4: Materials and Other Summary =================
    p_idx = 3
    page_obj = pdf.pages[p_idx].obj
    raw_words = doc_fitz[p_idx].get_text("words")
    words = []
    for w in raw_words:
        if not is_noise_word(w[4]):
            words.append({"Text": w[4], "X": w[0], "Y": w[1], "W": w[2]-w[0], "H": w[3]-w[1]})
            
    # Programmatic Headings
    title_words = []
    curr_x = 317.05
    for w_t in "Florida Division of Emergency Management".split():
        title_words.append({"Text": w_t, "X": curr_x, "Y": 68.0, "W": len(w_t)*5.0, "H": 7.0})
        curr_x += len(w_t)*5.0 + 4.0
        
    title_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_obj, P=doc_ref)
    title_ref = pdf.make_indirect(title_elem)
    title_elem.K = process_content_block(p_idx, title_words, title_ref, font_size=12.0)
    document_kids.append(title_ref)
    
    sub_words = [{"Text": "Materials", "X": 317.50, "Y": 83.66, "W": 30.0, "H": 7.0},
                 {"Text": "and", "X": 365.50, "Y": 83.66, "W": 15.0, "H": 7.0},
                 {"Text": "Other", "X": 387.10, "Y": 83.65, "W": 20.0, "H": 7.0},
                 {"Text": "Summary", "X": 417.85, "Y": 83.68, "W": 35.0, "H": 7.0}]
    sub_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_obj, P=doc_ref)
    sub_ref = pdf.make_indirect(sub_elem)
    sub_elem.K = process_content_block(p_idx, sub_words, sub_ref, font_size=10.0)
    document_kids.append(sub_ref)
    
    # Table 3: Materials and Other Summary
    table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    # Header Row
    tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
    tr_ref = pdf.make_indirect(tr_elem)
    tr_kids = []
    
    header_words = [w for w in words if 94.0 <= w["Y"] < 115.0]
    cols = [[] for _ in range(8)]
    for w in header_words:
        x = w["X"]
        if x < 135:
            cols[0].append(w)
        elif 135 <= x < 250:
            cols[1].append(w)
        elif 250 <= x < 450:
            cols[2].append(w)
        elif 450 <= x < 550:
            cols[3].append(w)
        elif 550 <= x < 610:
            cols[4].append(w)
        elif 610 <= x < 645:
            cols[5].append(w)
        elif 645 <= x < 680:
            cols[6].append(w)
        else:
            cols[7].append(w)
            
    header_texts = [
        "Item Name", "Vendor/Supplier", "Description", "Date Ordered",
        "Date(s) Used", "Quantity", "Unit Price", "Total Cost"
    ]
    for col_idx, col_w in enumerate(cols):
        cell_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=page_obj,
            P=tr_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
        )
        cell_ref = pdf.make_indirect(cell_elem)
        cell_elem.K = process_content_block(p_idx, col_w, cell_ref, font_size=8.5, custom_correction=header_texts[col_idx])
        tr_kids.append(cell_ref)
        
    tr_elem.K = pikepdf.Array(tr_kids)
    table_kids.append(tr_ref)
    
    # Data Rows & Totals Row on Page 4
    data_words = [w for w in words if w["Y"] >= 115.0]
    rows = []
    for w in data_words:
        y = w["Y"]
        found = False
        for r in rows:
            if abs(r[0] - y) < 4.0:
                r[1].append(w)
                found = True
                break
        if not found:
            rows.append((y, [w]))
    rows.sort(key=lambda x: x[0])
    
    for r_idx, (row_y, r_w) in enumerate(rows):
        tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
        tr_ref = pdf.make_indirect(tr_elem)
        tr_kids = []
        
        # Check if Totals Row
        is_totals = any("total" in w["Text"].lower() for w in r_w)
        
        if is_totals:
            # Cell 0: Total Materials and Other spanning columns 0 to 6
            cell0_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=7)
            )
            cell0_ref = pdf.make_indirect(cell0_elem)
            c0_w = [w for w in r_w if w["X"] < 680.0]
            cell0_elem.K = process_content_block(p_idx, c0_w, cell0_ref, font_size=8.5, custom_correction="Total Materials and Other")
            tr_kids.append(cell0_ref)
            
            # Cell 1: Total amount in Col 7
            cell1_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            cell1_ref = pdf.make_indirect(cell1_elem)
            c1_w = [w for w in r_w if w["X"] >= 680.0]
            cell1_elem.K = process_content_block(p_idx, c1_w, cell1_ref, font_size=8.5)
            tr_kids.append(cell1_ref)
        else:
            cols = [[] for _ in range(8)]
            for w in r_w:
                x = w["X"]
                if x < 140:
                    cols[0].append(w)
                elif 140 <= x < 250:
                    cols[1].append(w)
                elif 250 <= x < 500:
                    cols[2].append(w)
                elif 500 <= x < 550:
                    cols[3].append(w)
                elif 550 <= x < 615:
                    cols[4].append(w)
                elif 615 <= x < 645:
                    cols[5].append(w)
                elif 645 <= x < 680:
                    cols[6].append(w)
                elif 680 <= x:
                    cols[7].append(w)
                    
            for col_idx in range(8):
                cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_obj,
                    P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
                )
                cell_ref = pdf.make_indirect(cell_elem)
                col_w = cols[col_idx]
                
                if col_w:
                    cell_elem.K = process_content_block(p_idx, col_w, cell_ref, font_size=8.5)
                else:
                    dummy_space = [{"Text": " ", "X": col_centers_8[col_idx], "Y": row_y, "W": 5.0, "H": 7.0}]
                    cell_elem.K = process_content_block(p_idx, dummy_space, cell_ref, font_size=8.5, custom_correction=" ")
                tr_kids.append(cell_ref)
                
        tr_elem.K = pikepdf.Array(tr_kids)
        table_kids.append(tr_ref)
        
    table_elem.K = pikepdf.Array(table_kids)
    document_kids.append(table_ref)

    # Attach document kids array to Document Root element
    doc_elem.K = pikepdf.Array(document_kids)
    
    # ParentTree construction (map MCIDs to their StructElem objects or Spans)
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(4):
        parent_tree_nums.append(page_idx)
        parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[page_idx])))
        
    parent_tree = pikepdf.Dictionary(
        Nums=parent_tree_nums
    )
    parent_tree_ref = pdf.make_indirect(parent_tree)
    
    # StructTreeRoot construction
    struct_tree_root = pikepdf.Dictionary(
        Type=pikepdf.Name.StructTreeRoot,
        RoleMap=pikepdf.Dictionary(),
        K=doc_ref,
        ParentTree=parent_tree_ref
    )
    struct_tree_root_ref = pdf.make_indirect(struct_tree_root)
    doc_elem.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo dictionary
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Replace content streams for all pages
    for page_idx in range(4):
        page = pdf.pages[page_idx]
        contents_bytes = b""
        if isinstance(page.obj.Contents, pikepdf.Array):
            for stream in page.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        
        # Wrap background drawings and images in an Artifact block
        artifact_stripped_bytes = b"/Artifact << /Type /Pagination >> BDC\n" + stripped_bytes + b"\nEMC\n"
        
        new_stream_bytes = b"".join(all_page_stream_parts[page_idx])
        
        page.obj.Contents = pdf.make_stream(artifact_stripped_bytes + b"\n" + new_stream_bytes)
        
    try:
        pdf.save(output_path)
        print(f"Successfully generated tagged PDF: {output_path}")
    except PermissionError:
        alternative_path = output_path.replace(".pdf", "_fixed.pdf")
        pdf.save(alternative_path)
        print(f"Permission denied on {output_path} (probably open in Acrobat). Saved to alternative path: {alternative_path}")
        
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    tag_pdf()
