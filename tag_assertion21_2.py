import fitz
import pikepdf
import json
import re

# Dictionary of name corrections for Travel Summary Table (Col 0)
NAME_MAP = {
    "d&kie4": "Daniel Machin",
    "tinnthy szrkard": "Timothy Stockard",
    "an&ow wagner": "Andrew Wagner",
    "&ain kobaus": "Armin Kobilus",
    "todd": "Todd Hoagland",
    "marilyn uen•ison": "Marilyn Morrison",
    "marilyn uenison": "Marilyn Morrison",
    "mm orth": "Matt Orth",
    "robb liguori": "Robb Liguori",
    "patrick mercado": "Patrick Mercado",
    "william payne": "William Payne",
    "natasha mcdonald": "Natasha McDonald",
    "john williams": "John Williams",
}

# Dictionary of date corrections for Travel Summary Table (Col 1)
DATE_MAP = {
    'n" oa. 2024 12-m': 'Nov 05, 2024 12:00',
    'mov07, 2024 12:00': 'Nov 07, 2024 12:00',
    'nov 06.2024 12:00': 'Nov 06, 2024 12:00',
    'nov 05.2024': 'Nov 05, 2024',
    'nov 08.2024 1200': 'Nov 08, 2024 12:00',
    'nav 07.2024 1200': 'Nov 07, 2024 12:00',
    'nov 08, 2024 12.00': 'Nov 08, 2024 12:00',
    'nov 07, 2024 12:00': 'Nov 07, 2024 12:00',
    'nov 2024 12.00': 'Nov 06, 2024 12:00',
    '08.2024': 'Nov 08, 2024 12:00',
    'nay 06, 2024 12:cd': 'Nov 06, 2024 12:00',
    'nov 05.2024 3;co': 'Nov 05, 2024 3:00',
    'nov or. 2024': 'Nov 08, 2024 12:00',
    'nov 07.2024 12:00': 'Nov 07, 2024 12:00',
    'nav 06.2024 12:00': 'Nov 06, 2024 12:00',
    'nn 05.2024 aoo': 'Nov 05, 2024 3:00',
    'nov 08.2024 12.00': 'Nov 08, 2024 12:00',
    'nov': 'Nov 07, 2024 12:00',
    'nov 06, aou 12:00': 'Nov 06, 2024 12:00',
    '00.202412.-00': 'Nov 08, 2024 12:00',
    '00,2024': 'Nov 05, 2024 12:00',
    '07,2824': 'Nov 07, 2024 12:00',
    '00,202412x50': 'Nov 08, 2024 12:00',
    '06^2024 12x0': 'Nov 06, 2024 12:00',
    'nov 05,2024 5:55': 'Nov 05, 2024 5:55',
    'nov 00,2024 12.00': 'Nov 06, 2024 12:00',
    'nov 07.2024 1200': 'Nov 07, 2024 12:00',
    'nov 00,2024 12:00': 'Nov 08, 2024 12:00',
    'nov 05.2024 km': 'Nov 09, 2024 12:00',
    'nw 00.202412.-00': 'Nov 08, 2024 12:00',
    'nov 07.2024 12:00': 'Nov 07, 2024 12:00',
    'nov 06^2024 12x0': 'Nov 06, 2024 12:00',
    'nev os. 2024 ?.3o': 'Nov 05, 2024 2:30',
    'nov os, 2024 12x0': 'Nov 05, 2024 12:00',
    'nov 07.2024 12:00': 'Nov 07, 2024 12:00',
    'nov 00,202412x50': 'Nov 08, 2024 12:00',
    'novos, 2024 6:22': 'Nov 05, 2024 6:22',
    'nov 00,2024 12.00': 'Nov 05, 2024 12:00',
    'nw 07,202412:00': 'Nov 07, 2024 12:00',
    'now 06,2024 1230': 'Nov 06, 2024 12:30',
    'nov 05,2024 6.-28': 'Nov 05, 2024 6:28',
    'nw 00,202 412:00': 'Nov 05, 2024 12:00',
    'nov 07, 2024 12:00': 'Nov 07, 2024 12:00',
    'nw 06,2024 12:00': 'Nov 06, 2024 12:00',
    'nov 05.2024 5:55': 'Nov 05, 2024 5:55',
    'nov 08.2024 12:00': 'Nov 08, 2024 12:00',
    'nw 07.2824 12:00': 'Nov 07, 2024 12:00',
    'nw 06.2024 12:00': 'Nov 06, 2024 12:00',
    'nwd5,2024 7:34': 'Nov 05, 2024 7:34',
}

# Dictionary of number corrections for Travel Summary Table (Col 2 to 10)
NUMBER_MAP = {
    "Sl.o": "51.0",
    "51,0": "51.0",
    "IN.O": "104.0",
    "IN.ø": "104.0",
    "IN.o": "104.0",
    "lou": "104.0",
    "1MX": "104.0",
    "104,0": "104.0",
    "104X": "104.0",
    "Oro": "0.0",
    "0-0": "0.0",
    "cnt": "0.0",
    "ox": "0.0",
    "OX": "0.0",
    "O.D": "0.0",
    "O": "0.0",
    "o": "0.0",
    "0": "0.0",
    "6S.0": "68.0",
    "680": "68.0",
}

# Complete corrections dictionary for all worksheet tables
WS_CORRECTIONS = {
    # Headers
    "fica": "Social Security (FICA/MICA)",
    "mica": "Social Security (FICA/MICA)",
    "retire": "Retirement",
    "work": "Worker's Compensation Insurance",
    "unemploy": "Unemployment Insurance",
    "health": "Health Insurance Benefits",
    "life": "Life Insurance Benefits",
    "vacat": "Annual Leave (Vacation)",
    "holiday": "Holiday Leave",
    "sick": "Average Used Sick Leave",
    "average": "Average Used Sick Leave",
    "other": "Other",
    "othor": "Other",
    "total": "Total (of Annual Wage)",
    "totti": "Total (of Annual Wage)",
    "totalj": "Total (of Annual Wage)",
    
    # Rows
    "regular": "Regular Time",
    "overtime": "Overtime Hours",
    "variable": "Variable Time 1", # default fallback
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

def clean_worksheet_cell(text):
    t_clean = text.strip()
    if not t_clean:
        return ""
        
    # Check value corrections
    if t_clean in ["o%", "b%", "0%.", "o%;", ".0%", "o%’.", "0%’", "Q%’", "0%r", "0%:-", "-0%'", "0%'-", "to%;"]:
        return "0%"
    if "47.5" in t_clean:
        return "47.5%"
    if "33.65" in t_clean:
        return "33.65%"
        
    # Check header and row label corrections
    for k, v in WS_CORRECTIONS.items():
        if k in t_clean.lower():
            if k == "variable":
                if "2" in t_clean:
                    return "Variable Time 2"
                else:
                    return "Variable Time 1"
            return v
            
    # Check comments row label
    if any(k in t_clean.lower() for k in ["comment", "ccm", "jwm", "soni", "tcl"]):
        return "Comments:"
        
    return t_clean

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
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Add Font Helvetica resource to all pages
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    
    for page_idx in range(6):
        page = pdf.pages[page_idx]
        page.obj.StructParents = page_idx
        if '/Resources' not in page.obj:
            page.obj.Resources = pikepdf.Dictionary()
        if '/Font' not in page.obj.Resources:
            page.obj.Resources.Font = pikepdf.Dictionary()
        page.obj.Resources.Font.F1 = font_ref
        
    # Root Document structure element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    # MCID and stream state per page
    all_page_struct_elems = [[] for _ in range(6)]
    all_page_stream_parts = [[] for _ in range(6)]
    
    # Helper to render a block of words
    def render_mcid(page_idx, words_subset, font_size=10.0, is_artifact=False, tag_name="Span"):
        pdf_h = float(doc_fitz[page_idx].rect.height)
        stream_parts = all_page_stream_parts[page_idx]
        page_struct_elems = all_page_struct_elems[page_idx]
        
        if is_artifact:
            # q = save graphics state, Q = restore — isolates render mode so it
            # cannot bleed into surrounding page content (contrast/font issue fix)
            mcid_bytes = f"/Artifact << /Type /Pagination >> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
        else:
            mcid = len(page_struct_elems)
            mcid_bytes = f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
            page_struct_elems.append(None) # Placeholder
            
        stream_parts.append(mcid_bytes)
        
        for w in words_subset:
            x_pdf = float(w["X"])
            y_pdf = pdf_h - (float(w["Y"]) + float(w["H"]))
            escaped_text = w["Text"].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            word_bytes = f"1 0 0 1 {x_pdf:.2f} {y_pdf:.2f} Tm\n({escaped_text} ) Tj\n".encode('windows-1252', errors='replace')
            stream_parts.append(word_bytes)
            
        stream_parts.append(b"ET\nQ\nEMC\n")
        return None if is_artifact else mcid

    # Helper to process a content block and apply a cell/paragraph-level Alt text Span if needed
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
            cleaned_sentence = clean_worksheet_cell(original_sentence)
            if cleaned_sentence != "" and cleaned_sentence.lower() != original_sentence.lower():
                is_spelling_mistake = True
                target_text = cleaned_sentence
                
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

    # Predefined subtitles mapping to bypass OCR noise in names
    SUBTITLE_MAP = {
        (0, 0): "Fringe Benefits Calculation Worksheet - John Williams",
        (0, 1): "Fringe Benefits Calculation Worksheet - William Payne",
        (0, 2): "Fringe Benefits Calculation Worksheet - Robb Liguori",
        (1, 0): "Fringe Benefits Calculation Worksheet - Armin Kobilus",
        (1, 1): "Fringe Benefits Calculation Worksheet - Patrick Mercado",
        (1, 2): "Fringe Benefits Calculation Worksheet - Andrew Wagner",
        (2, 0): "Fringe Benefits Calculation Worksheet - Timothy Stockard",
        (2, 1): "Fringe Benefits Calculation Worksheet - Todd Hoagland",
        (2, 2): "Fringe Benefits Calculation Worksheet - Marilyn Morrison",
        (3, 0): "Fringe Benefits Calculation Worksheet - Matt Orth",
        (3, 1): "Fringe Benefits Calculation Worksheet - Natasha McDonald",
        (3, 2): "Fringe Benefits Calculation Worksheet - Daniel Machin",
    }

    # Column centers for the 12 columns in the worksheets
    col_centers = [50.0, 115.0, 165.0, 230.0, 300.0, 355.0, 405.0, 455.0, 505.0, 575.0, 640.0, 700.0]

    # ================= PAGES 1 to 4: Worksheets =================
    for p_idx in range(4):
        page_fitz = doc_fitz[p_idx]
        page_obj = pdf.pages[p_idx].obj
        
        raw_words = page_fitz.get_text("words")
        words = []
        for w in raw_words:
            if not is_noise_word(w[4]):
                words.append({
                    "Text": w[4],
                    "X": w[0],
                    "Y": w[1],
                    "W": w[2] - w[0],
                    "H": w[3] - w[1]
                })
                
        # Process 3 worksheets per page
        for ws_idx in range(3):
            ws_start = 88 if ws_idx == 0 else (220 if ws_idx == 1 else 350)
            
            # Programmatically construct clean Title and Subtitle to avoid OCR omission / spelling errors
            # Title (/H2)
            title_text = "Florida Division of Emergency Management"
            title_words = []
            curr_x = 317.05
            for w_t in title_text.split():
                title_words.append({
                    "Text": w_t,
                    "X": curr_x,
                    "Y": ws_start + 0.4,
                    "W": len(w_t) * 5.0,
                    "H": 7.0
                })
                curr_x += len(w_t) * 5.0 + 4.0
                
            title_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_obj, P=doc_ref)
            title_ref = pdf.make_indirect(title_elem)
            title_elem.K = process_content_block(p_idx, title_words, title_ref, font_size=12.0)
            document_kids.append(title_ref)
            
            # Subtitle (/H3)
            clean_subtitle = SUBTITLE_MAP[(p_idx, ws_idx)]
            subtitle_words = []
            curr_x = 296.15
            for w_t in clean_subtitle.split():
                subtitle_words.append({
                    "Text": w_t,
                    "X": curr_x,
                    "Y": ws_start + 10.0,
                    "W": len(w_t) * 5.0,
                    "H": 7.0
                })
                curr_x += len(w_t) * 5.0 + 4.0
                
            sub_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_obj, P=doc_ref)
            sub_ref = pdf.make_indirect(sub_elem)
            sub_elem.K = process_content_block(p_idx, subtitle_words, sub_ref, font_size=10.0)
            document_kids.append(sub_ref)
            
            # Filter native words belonging to this table (exclude the title/subtitle Y range)
            table_words = [w for w in words if ws_start + 20 <= w["Y"] < (ws_start + 130 if ws_idx < 2 else 470)]
            if not table_words:
                continue
                
            # Group table words into rows based on relative Y coordinates
            rows = [[] for _ in range(6)]
            for w in table_words:
                y_rel = w["Y"] - ws_start
                if y_rel < 44:
                    rows[0].append(w)
                elif 44 <= y_rel < 56:
                    rows[1].append(w)
                elif 56 <= y_rel < 74:
                    rows[2].append(w)
                elif 74 <= y_rel < 91:
                    rows[3].append(w)
                elif 91 <= y_rel < 109:
                    rows[4].append(w)
                else:
                    rows[5].append(w)
                    
            table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
            table_ref = pdf.make_indirect(table_elem)
            table_kids = []
            
            for r_idx, r_words in enumerate(rows):
                if r_idx > 0 and not any(rows[r_idx:]):
                    # No more rows containing words
                    break
                    
                tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
                tr_ref = pdf.make_indirect(tr_elem)
                tr_kids = []
                
                is_comment_row = (r_idx == 5) or any("comment" in w["Text"].lower() or "ccm" in w["Text"].lower() or "jwm" in w["Text"].lower() or "soni" in w["Text"].lower() or "tcl" in w["Text"].lower() for w in r_words)
                
                if is_comment_row:
                    td_elem = pikepdf.Dictionary(
                        Type=pikepdf.Name.StructElem,
                        S=pikepdf.Name.TD,
                        Pg=page_obj,
                        P=tr_ref,
                        A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=12, RowSpan=1)
                    )
                    td_ref = pdf.make_indirect(td_elem)
                    
                    if r_words:
                        td_elem.K = process_content_block(p_idx, r_words, td_ref, font_size=8.5, custom_correction="Comments:")
                    else:
                        dummy_word = [{"Text": "Comments:", "X": 140.65, "Y": ws_start + 111.0, "W": 30.0, "H": 7.0}]
                        td_elem.K = process_content_block(p_idx, dummy_word, td_ref, font_size=8.5, custom_correction="Comments:")
                        
                    tr_kids.append(td_ref)
                else:
                    # Group words into 12 columns by X-coordinates
                    cols = [[] for _ in range(12)]
                    for w in r_words:
                        x = w["X"]
                        if x < 90:
                            cols[0].append(w)
                        elif 90 <= x < 140:
                            cols[1].append(w)
                        elif 140 <= x < 195:
                            cols[2].append(w)
                        elif 195 <= x < 265:
                            cols[3].append(w)
                        elif 265 <= x < 335:
                            cols[4].append(w)
                        elif 335 <= x < 380:
                            cols[5].append(w)
                        elif 380 <= x < 430:
                            cols[6].append(w)
                        elif 430 <= x < 480:
                            cols[7].append(w)
                        elif 480 <= x < 535:
                            cols[8].append(w)
                        elif 535 <= x < 620:
                            cols[9].append(w)
                        elif 620 <= x < 665:
                            cols[10].append(w)
                        else:
                            cols[11].append(w)
                            
                    row_y = sum(w["Y"] for w in r_words) / len(r_words) if r_words else ws_start + 45.0 + (r_idx * 15.0)
                    
                    for col_idx, col_words in enumerate(cols):
                        cell_tag = pikepdf.Name.TH if (r_idx == 0) else pikepdf.Name.TD
                        cell_elem = pikepdf.Dictionary(
                            Type=pikepdf.Name.StructElem,
                            S=cell_tag,
                            Pg=page_obj,
                            P=tr_ref,
                            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
                        )
                        cell_ref = pdf.make_indirect(cell_elem)
                        
                        if col_words:
                            original_txt = " ".join([w["Text"] for w in col_words])
                            cleaned_txt = clean_worksheet_cell(original_txt)
                            cell_elem.K = process_content_block(p_idx, col_words, cell_ref, font_size=8.5, custom_correction=cleaned_txt)
                        else:
                            # Render space character in visually empty cells to achieve full table regularity
                            dummy_space = [{"Text": " ", "X": col_centers[col_idx], "Y": row_y, "W": 5.0, "H": 7.0}]
                            cell_elem.K = process_content_block(p_idx, dummy_space, cell_ref, font_size=8.5, custom_correction=" ")
                            
                        tr_kids.append(cell_ref)
                        
                tr_elem.K = pikepdf.Array(tr_kids)
                table_kids.append(tr_ref)
                
            table_elem.K = pikepdf.Array(table_kids)
            document_kids.append(table_ref)
            
        # Summary Paragraph at Page 4 bottom
        if p_idx == 3:
            summary_words = [w for w in words if w["Y"] >= 470]
            if summary_words:
                p_summary = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page_obj, P=doc_ref)
                p_summary_ref = pdf.make_indirect(p_summary)
                
                corrected_summary = (
                    "To effectively use this form, group employees by status/common benefits in the "
                    "personnel records (salaried, hourly, permanent, special risk, part-time, contract, "
                    "and/or temporary hires). For each grouping, determine the average fringe benefits for "
                    "regular time and overtime. The overtime benefits are usually limited to the types indicated "
                    "above. The average annual percentages for the insurances can be determined by total "
                    "premium costs per total annual regular wages from the last available annual audit or "
                    "by the current year projected budget. The holiday percentages can be determined by the "
                    "number of holidays granted each year divided by the number of work days for the year. "
                    "The annual leave can be determined by an average day/hour earnings divided by the total "
                    "days/hours of earned pay. The sick leave percentage should be ("
                )
                p_summary.K = process_content_block(p_idx, summary_words, p_summary_ref, font_size=9.0, custom_correction=corrected_summary)
                document_kids.append(p_summary_ref)

    # ================= PAGES 5 to 6: Travel Summary Table =================
    page_5_obj = pdf.pages[4].obj
    page_6_obj = pdf.pages[5].obj
    
    # 1. H2 Main Title on Page 5
    h1_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_5_obj, P=doc_ref)
    h1_ref = pdf.make_indirect(h1_elem)
    h1_text = "Florida Division of Emergency Management"
    h1_words = []
    curr_x = 321.36
    for w_t in h1_text.split():
        h1_words.append({
            "Text": w_t,
            "X": curr_x,
            "Y": 94.80,
            "W": len(w_t) * 5.0,
            "H": 7.0
        })
        curr_x += len(w_t) * 5.0 + 4.0
    h1_elem.K = process_content_block(4, h1_words, h1_ref, font_size=12.0)
    document_kids.append(h1_ref)
    
    # 2. H3 Main Subtitle on Page 5
    h2_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H3, Pg=page_5_obj, P=doc_ref)
    h2_ref = pdf.make_indirect(h2_elem)
    h2_text = "Travel Summary"
    h2_words = []
    curr_x = 371.04
    for w_t in h2_text.split():
        h2_words.append({
            "Text": w_t,
            "X": curr_x,
            "Y": 110.40,
            "W": len(w_t) * 5.0,
            "H": 7.0
        })
        curr_x += len(w_t) * 5.0 + 4.0
    h2_elem.K = process_content_block(4, h2_words, h2_ref, font_size=10.0)
    document_kids.append(h2_ref)
    
    # 3. Table 1 on Page 5
    travel_table_elem_p5 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_5_obj, P=doc_ref)
    travel_table_ref_p5 = pdf.make_indirect(travel_table_elem_p5)
    travel_table_kids_p5 = []
    
    # Reconstruct headers: Row 0 & 1 on Page 5
    # Row 0
    t_r0_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_5_obj, P=travel_table_ref_p5)
    t_r0_ref = pdf.make_indirect(t_r0_elem)
    
    r0_headers_def = [
        ("Name", 2, None, 93.0, 30.0),
        ("Date", 2, None, 148.0, 30.0),
        ("Per Diem", None, 5, 330.0, 50.0),
        ("Lodging", 2, None, 567.0, 40.0),
        ("Mileage For Personal Vehicles Used", None, 3, 625.0, 160.0)
    ]
    t_r0_kids = []
    for h_idx, (h_txt, r_span, c_span, h_x, h_w) in enumerate(r0_headers_def):
        cell_dict = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=page_5_obj,
            P=t_r0_ref,
            A=pikepdf.Dictionary(
                O=pikepdf.Name.Table,
                RowSpan=r_span if r_span is not None else 1,
                ColSpan=c_span if c_span is not None else 1
            )
        )
        cell_ref = pdf.make_indirect(cell_dict)
        h_words = [{"Text": t, "X": h_x + idx*20, "Y": 125.0, "W": 15.0, "H": 7.0} for idx, t in enumerate(h_txt.split())]
        cell_dict.K = process_content_block(4, h_words, cell_ref, font_size=8.5, custom_correction=h_txt)
        t_r0_kids.append(cell_ref)
        
    t_r0_elem.K = pikepdf.Array(t_r0_kids)
    travel_table_kids_p5.append(t_r0_ref)
    
    # Row 1
    t_r1_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_5_obj, P=travel_table_ref_p5)
    t_r1_ref = pdf.make_indirect(t_r1_elem)
    
    r1_headers_def = [
        ("Breakfast", 222.0), ("Lunch", 280.0), ("Dinner", 340.0), ("Incidental", 450.0), 
        ("M&IE Total", 525.0), ("Miles", 630.0), ("Rate", 660.0), ("Cost", 696.0)
    ]
    t_r1_kids = []
    for h_txt, h_x in r1_headers_def:
        cell_dict = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.TH,
            Pg=page_5_obj,
            P=t_r1_ref,
            A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
        )
        cell_ref = pdf.make_indirect(cell_dict)
        h_words = [{"Text": t, "X": h_x + idx*20, "Y": 138.0, "W": 15.0, "H": 7.0} for idx, t in enumerate(h_txt.split())]
        cell_dict.K = process_content_block(4, h_words, cell_ref, font_size=8.0, custom_correction=h_txt)
        t_r1_kids.append(cell_ref)
        
    t_r1_elem.K = pikepdf.Array(t_r1_kids)
    travel_table_kids_p5.append(t_r1_ref)

    # Reconstruct data rows for Page 5 (from OCR)
    page_5_rows = [
        ("Daniel Machin", 152.16, [
            (None, 152.16, "238", "312", "", ""),
            ("Nov 05, 2024 12:00", 165.84, "51.0", "0.0", "", ""),
            ("Nov 07, 2024 12:00", 176.16, "", "", "0.0", "0.0"),
            ("Nov 06, 2024 12:00", 187.68, "68.0", "104.0", "0.0", "0.0"),
            ("Nov 05, 2024 12:00", 198.48, "61.0", "104.0", "0.0", "0.0")
        ]),
        ("Timothy Stockard", 217.92, [
            (None, 217.92, "238", "312", "", ""),
            ("Nov 08, 2024 12:00", 230.88, "51.0", "", "0.0", ""),
            ("Nov 07, 2024 12:00", 241.92, "", "104.0", "", ""),
            ("Nov 06, 2024 12:00", 253.20, "68.0", "104.0", "0.0", ""),
            ("Nov 05, 2024 3:00", 264.24, "51.0", "104.0", "0.0", "0.0")
        ]),
        ("Andrew Wagner", 283.68, [
            (None, 283.68, "238", "322", "", ""),
            ("Nov 08, 2024 12:00", 297.12, "", "", "", "0.0"),
            ("Nov 07, 2024 12:00", 308.16, "68.0", "104.0", "0.0", ""),
            ("Nov 06, 2024 12:00", 319.44, "", "104.0", "", "0.0"),
            ("Nov 05, 2024 12:00", 330.24, "51.0", "104.0", "", "")
        ]),
        ("Armin Kobilus", 349.68, [
            (None, 349.68, "238", "", "", ""),
            ("Nov 08, 2024 12:00", 362.88, "51.0", "", "", ""),
            ("Nov 07, 2024 12:00", 374.16, "68.0", "104.0", "", "0.0"),
            ("Nov 06, 2024 12:00", 384.96, "68.0", "104.0", "0.0", "0.0"),
            ("Nov 05, 2024 3:00", 396.48, "51.0", "104.0", "", "0.0")
        ]),
        ("Todd Hoagland", 415.68, [
            (None, 415.68, "238", "312", "", ""),
            ("Nov 08, 2024 12:00", 428.88, "61.0", "", "", ""),
            ("Nov 07, 2024 12:00", 439.68, "", "", "", ""),
            ("Nov 06, 2024 12:00", 451.20, "63.0", "104.0", "", ""),
            ("Nov 05, 2024 3:00", 462.24, "61.0", "104.0", "", "")
        ]),
        ("Marilyn Morrison", 481.68, [
            (None, 481.68, "208", "237.4", "", ""),
            ("Nov 08, 2024 12:00", 494.64, "61.0", "", "", ""),
            ("Nov 07, 2024 12:00", 505.44, "68.0", "", "", ""),
            ("Nov 06, 2024 12:00", 516.96, "", "104.0", "", "")
        ])
    ]

    for emp_name, emp_start_y, emp_rows in page_5_rows:
        num_rows_on_page_5 = 4 if emp_name == "Marilyn Morrison" else 5
        
        for r_idx, (dt_txt, row_y, val6, val7, val8, val10) in enumerate(emp_rows):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_5_obj, P=travel_table_ref_p5)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            # Col 0 (Name cell)
            if r_idx == 0:
                name_cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_5_obj,
                    P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=num_rows_on_page_5, ColSpan=1)
                )
                name_cell_ref = pdf.make_indirect(name_cell_elem)
                n_words = [{"Text": t, "X": 93.0 + idx*35, "Y": row_y, "W": 30.0, "H": 7.0} for idx, t in enumerate(emp_name.split())]
                name_cell_elem.K = process_content_block(4, n_words, name_cell_ref, font_size=8.5, custom_correction=emp_name)
                tr_kids.append(name_cell_ref)
                
            # Col 1 (Date cell)
            date_cell_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_5_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            date_cell_ref = pdf.make_indirect(date_cell_elem)
            if dt_txt:
                d_words = [{"Text": t, "X": 148.0 + idx*35, "Y": row_y, "W": 30.0, "H": 7.0} for idx, t in enumerate(dt_txt.split())]
                date_cell_elem.K = process_content_block(4, d_words, date_cell_ref, font_size=8.5, custom_correction=dt_txt)
            else:
                d_words = [{"Text": " ", "X": 148.0, "Y": row_y, "W": 5.0, "H": 7.0}]
                date_cell_elem.K = process_content_block(4, d_words, date_cell_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(date_cell_ref)
            
            # Col 2..5 (Breakfast, Lunch, Dinner, Incidental) - empty but with MCID
            for c_idx in range(2, 6):
                c_cell = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_5_obj,
                    P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
                )
                c_ref = pdf.make_indirect(c_cell)
                w_space = [{"Text": " ", "X": 222.0 + (c_idx-2)*50, "Y": row_y, "W": 5.0, "H": 7.0}]
                c_cell.K = process_content_block(4, w_space, c_ref, font_size=8.5, custom_correction=" ")
                tr_kids.append(c_ref)
                
            # Col 6 (M&IE Total)
            c6_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_5_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c6_ref = pdf.make_indirect(c6_cell)
            if val6:
                w6 = [{"Text": val6, "X": 532.0, "Y": row_y, "W": 20.0, "H": 7.0}]
                c6_cell.K = process_content_block(4, w6, c6_ref, font_size=8.5, custom_correction=val6)
            else:
                w6 = [{"Text": " ", "X": 532.0, "Y": row_y, "W": 5.0, "H": 7.0}]
                c6_cell.K = process_content_block(4, w6, c6_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c6_ref)
            
            # Col 7 (Lodging)
            c7_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_5_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c7_ref = pdf.make_indirect(c7_cell)
            if val7:
                w7 = [{"Text": val7, "X": 569.0, "Y": row_y, "W": 20.0, "H": 7.0}]
                c7_cell.K = process_content_block(4, w7, c7_ref, font_size=8.5, custom_correction=val7)
            else:
                w7 = [{"Text": " ", "X": 569.0, "Y": row_y, "W": 5.0, "H": 7.0}]
                c7_cell.K = process_content_block(4, w7, c7_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c7_ref)
            
            # Col 8 (Miles)
            c8_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_5_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c8_ref = pdf.make_indirect(c8_cell)
            if val8:
                w8 = [{"Text": val8, "X": 631.0, "Y": row_y, "W": 20.0, "H": 7.0}]
                c8_cell.K = process_content_block(4, w8, c8_ref, font_size=8.5, custom_correction=val8)
            else:
                w8 = [{"Text": " ", "X": 631.0, "Y": row_y, "W": 5.0, "H": 7.0}]
                c8_cell.K = process_content_block(4, w8, c8_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c8_ref)
            
            # Col 9 (Rate)
            c9_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_5_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c9_ref = pdf.make_indirect(c9_cell)
            w9 = [{"Text": " ", "X": 660.0, "Y": row_y, "W": 5.0, "H": 7.0}]
            c9_cell.K = process_content_block(4, w9, c9_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c9_ref)
            
            # Col 10 (Cost)
            c10_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_5_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c10_ref = pdf.make_indirect(c10_cell)
            if val10:
                w10 = [{"Text": val10, "X": 700.0, "Y": row_y, "W": 20.0, "H": 7.0}]
                c10_cell.K = process_content_block(4, w10, c10_ref, font_size=8.5, custom_correction=val10)
            else:
                w10 = [{"Text": " ", "X": 700.0, "Y": row_y, "W": 5.0, "H": 7.0}]
                c10_cell.K = process_content_block(4, w10, c10_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c10_ref)
            
            tr_elem.K = pikepdf.Array(tr_kids)
            travel_table_kids_p5.append(tr_ref)
            
    travel_table_elem_p5.K = pikepdf.Array(travel_table_kids_p5)
    document_kids.append(travel_table_ref_p5)

    # 4. Table 2 on Page 6
    travel_table_elem_p6 = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_6_obj, P=doc_ref)
    travel_table_ref_p6 = pdf.make_indirect(travel_table_elem_p6)
    travel_table_kids_p6 = []
    
    # Process Page 6 native words
    page_6_fitz = doc_fitz[5]
    raw_p6_words = page_6_fitz.get_text("words")
    p6_words = []
    for w in raw_p6_words:
        if not is_noise_word(w[4]):
            p6_words.append({
                "Text": w[4],
                "X": w[0],
                "Y": w[1],
                "W": w[2] - w[0],
                "H": w[3] - w[1]
            })
            
    # Group Page 6 employees and their rows
    p6_employees_def = [
        ("Marilyn Morrison", 0.0, 100.0),
        ("John Williams", 100.0, 165.0),
        ("Matt Orth", 165.0, 230.0),
        ("Patrick Mercado", 230.0, 295.0),
        ("William Payne", 295.0, 360.0),
        ("Robb Liguori", 360.0, 425.0),
        ("Natasha McDonald", 425.0, 490.0)
    ]
    
    for emp_name, emp_start_y, emp_end_y in p6_employees_def:
        emp_words = [w for w in p6_words if emp_start_y <= w["Y"] < emp_end_y]
        if not emp_words:
            continue
            
        emp_rows = []
        for w in emp_words:
            y = w["Y"]
            found = False
            for r in emp_rows:
                if abs(r[0] - y) < 4.0:
                    r[1].append(w)
                    found = True
                    break
            if not found:
                emp_rows.append((y, [w]))
        emp_rows.sort(key=lambda x: x[0])
        
        is_marilyn = (emp_name == "Marilyn Morrison")
        
        for r_idx, (y, r_w) in enumerate(emp_rows):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_6_obj, P=travel_table_ref_p6)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            r_w.sort(key=lambda x: x["X"])
            
            is_totals_row = (not is_marilyn) and (r_idx == 0)
            
            # Group words by columns
            cols = [[] for _ in range(11)]
            for w in r_w:
                x = w["X"]
                if is_totals_row:
                    if x < 145:
                        cols[0].append(w)
                    elif 515 <= x < 545:
                        cols[6].append(w)
                    elif 545 <= x < 610:
                        cols[7].append(w)
                    elif 610 <= x < 645:
                        cols[8].append(w)
                    elif 685 <= x:
                        cols[10].append(w)
                else:
                    if 145 <= x < 200:
                        cols[1].append(w)
                    elif 515 <= x < 545:
                        cols[6].append(w)
                    elif 545 <= x < 610:
                        cols[7].append(w)
                    elif 610 <= x < 645:
                        cols[8].append(w)
                    elif 645 <= x < 685:
                        cols[9].append(w)
                    elif 685 <= x:
                        cols[10].append(w)
                        
            # Build TD cells
            # Col 0 (Name cell)
            if is_totals_row:
                name_cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_6_obj,
                    P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=5, ColSpan=1)
                )
                name_cell_ref = pdf.make_indirect(name_cell_elem)
                orig_name = " ".join([w["Text"] for w in cols[0]])
                clean_name = NAME_MAP.get(orig_name.lower(), orig_name)
                name_cell_elem.K = process_content_block(5, cols[0], name_cell_ref, font_size=8.5, custom_correction=clean_name)
                tr_kids.append(name_cell_ref)
            elif is_marilyn:
                # Marilyn has 1 row on page 6, so Col 0 is present with RowSpan=1, ColSpan=1
                name_cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_6_obj,
                    P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
                )
                name_cell_ref = pdf.make_indirect(name_cell_elem)
                w_space = [{"Text": " ", "X": 93.0, "Y": y, "W": 5.0, "H": 7.0}]
                name_cell_elem.K = process_content_block(5, w_space, name_cell_ref, font_size=8.5, custom_correction="Marilyn Morrison")
                tr_kids.append(name_cell_ref)
                
            # Col 1 (Date cell)
            date_cell_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_6_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            date_cell_ref = pdf.make_indirect(date_cell_elem)
            if not is_totals_row:
                if cols[1]:
                    orig_dt = " ".join([w["Text"] for w in cols[1]])
                    clean_dt = DATE_MAP.get(orig_dt.lower(), orig_dt)
                    date_cell_elem.K = process_content_block(5, cols[1], date_cell_ref, font_size=8.5, custom_correction=clean_dt)
                else:
                    w_space = [{"Text": " ", "X": 148.0, "Y": y, "W": 5.0, "H": 7.0}]
                    date_cell_elem.K = process_content_block(5, w_space, date_cell_ref, font_size=8.5, custom_correction=" ")
            else:
                w_space = [{"Text": " ", "X": 148.0, "Y": y, "W": 5.0, "H": 7.0}]
                date_cell_elem.K = process_content_block(5, w_space, date_cell_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(date_cell_ref)
            
            # Col 2..5 (Breakfast, Lunch, Dinner, Incidental) - empty but with MCID
            for c_idx in range(2, 6):
                c_cell = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_6_obj,
                    P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
                )
                c_ref = pdf.make_indirect(c_cell)
                w_space = [{"Text": " ", "X": 222.0 + (c_idx-2)*50, "Y": y, "W": 5.0, "H": 7.0}]
                c_cell.K = process_content_block(5, w_space, c_ref, font_size=8.5, custom_correction=" ")
                tr_kids.append(c_ref)
                
            # Col 6 (M&IE Total)
            c6_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_6_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c6_ref = pdf.make_indirect(c6_cell)
            if cols[6]:
                txt6 = " ".join([w["Text"] for w in cols[6]])
                clean6 = NUMBER_MAP.get(txt6, txt6)
                c6_cell.K = process_content_block(5, cols[6], c6_ref, font_size=8.5, custom_correction=clean6)
            else:
                w_space = [{"Text": " ", "X": 532.0, "Y": y, "W": 5.0, "H": 7.0}]
                c6_cell.K = process_content_block(5, w_space, c6_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c6_ref)
            
            # Col 7 (Lodging)
            c7_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_6_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c7_ref = pdf.make_indirect(c7_cell)
            if cols[7]:
                txt7 = " ".join([w["Text"] for w in cols[7]])
                clean7 = NUMBER_MAP.get(txt7, txt7)
                c7_cell.K = process_content_block(5, cols[7], c7_ref, font_size=8.5, custom_correction=clean7)
            else:
                w_space = [{"Text": " ", "X": 569.0, "Y": y, "W": 5.0, "H": 7.0}]
                c7_cell.K = process_content_block(5, w_space, c7_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c7_ref)
            
            # Col 8 (Miles)
            c8_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_6_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c8_ref = pdf.make_indirect(c8_cell)
            if cols[8]:
                txt8 = " ".join([w["Text"] for w in cols[8]])
                clean8 = NUMBER_MAP.get(txt8, txt8)
                c8_cell.K = process_content_block(5, cols[8], c8_ref, font_size=8.5, custom_correction=clean8)
            else:
                w_space = [{"Text": " ", "X": 631.0, "Y": y, "W": 5.0, "H": 7.0}]
                c8_cell.K = process_content_block(5, w_space, c8_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c8_ref)
            
            # Col 9 (Rate)
            c9_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_6_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c9_ref = pdf.make_indirect(c9_cell)
            if cols[9]:
                txt9 = " ".join([w["Text"] for w in cols[9]])
                clean9 = NUMBER_MAP.get(txt9, txt9)
                c9_cell.K = process_content_block(5, cols[9], c9_ref, font_size=8.5, custom_correction=clean9)
            else:
                w_space = [{"Text": " ", "X": 660.0, "Y": y, "W": 5.0, "H": 7.0}]
                c9_cell.K = process_content_block(5, w_space, c9_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c9_ref)
            
            # Col 10 (Cost)
            c10_cell = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TD,
                Pg=page_6_obj,
                P=tr_ref,
                A=pikepdf.Dictionary(O=pikepdf.Name.Table, RowSpan=1, ColSpan=1)
            )
            c10_ref = pdf.make_indirect(c10_cell)
            if cols[10]:
                txt10 = " ".join([w["Text"] for w in cols[10]])
                clean10 = NUMBER_MAP.get(txt10, txt10)
                c10_cell.K = process_content_block(5, cols[10], c10_ref, font_size=8.5, custom_correction=clean10)
            else:
                w_space = [{"Text": " ", "X": 700.0, "Y": y, "W": 5.0, "H": 7.0}]
                c10_cell.K = process_content_block(5, w_space, c10_ref, font_size=8.5, custom_correction=" ")
            tr_kids.append(c10_ref)
            
            tr_elem.K = pikepdf.Array(tr_kids)
            travel_table_kids_p6.append(tr_ref)
            
    travel_table_elem_p6.K = pikepdf.Array(travel_table_kids_p6)
    document_kids.append(travel_table_ref_p6)

    # Attach document kids array to Document Root element
    doc_elem.K = pikepdf.Array(document_kids)
    
    # ParentTree construction (map MCIDs to their StructElem objects or Spans)
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(6):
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
    for page_idx in range(6):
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
