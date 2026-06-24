import fitz
import pikepdf
import re
import os
import sys

# Phrase level spelling corrections for page texts
PAGE_CORRECTIONS = {
    0: {
        "(Rulo 17-3.402, 17-3.404 - 17-3.406)": "(Rule 17-3.402, 17-3.404 - 17-3.406)",
        "6M02763": "GMS 5236M02763",
        "Dato": "Date",
        ".or Ing Wo J 1 i 4": "Monitoring Well #4",
        "4 Kell Type:.": "Well Type:",
        "Name CCC- 4": "Name: CCC-4",
        "Comp Hance": "Compliance",
        "ilflcatlon": "Classification",
        "G-II": "G-II",
        ".e Collection (Yes/No’। ' YES______": "Sample Collection (Yes/No) YES",
        "072020:(NGVD) ?* 0\" _ft": "072020: (NGVD) 21.0'",
        "see well #1": "see well #1",
        "T . Parameter Sampling Analysis Analysis Sample Preser­": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "Honltored Ho thod Hot hod Result Units fllterod/Unflltered vatives": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "10 pH'(field) §ee S.M. 423 7.0 std. unfiltered None": "00400 pH (field) see S.M. 423 7.0 std. unfiltered None",
        ")4 Specific #1 S.M. 205 950 uohms/c m- ft": "00094 Specific Conductance (field) S.M. 205 950 umhos/cm unfiltered None",
        "Conductance": "Conductance",
        "(field)": "(field)",
        ";o Chloride S.M. 407A 45 ppm It II": "00940 Chloride S.M. 407A 45 ppm unfiltered None",
        "15 Sul fa te S.M. 426C 170 ppm It (1": "00945 Sulfate S.M. 426C 170 ppm unfiltered None",
        ">9 Sodium ■ EPA 273.1 25.3 ppm II HNO3": "00929 Sodium EPA 273.1 25.3 ppm unfiltered HNO3",
        "16^": "31616",
        "\"Tecal": "Fecal",
        "Coliform": "Coliform",
        "4 10 #/100mI None": "<10 #/100mL unfiltered None",
        "iO Total Organi - EPA 415.1 48.0 ppm II H_SO.": "00680 Total Organic Carbon EPA 415.1 48.0 ppm unfiltered H2SO4",
        "Carbon 2 4": "Carbon 2 4",
        ")0 Total S.M. 209B 862 ppm 11 None": "70300 Total Dissolved Solids S.M. 209B 862 ppm unfiltered None",
        "Dissolved": "Dissolved",
        "Solid s": "Solids",
        ">0 Nitrate (N) S.M. 418C 0.04 PPm « h2so4": "00620 Nitrate (N) S.M. 418C 0.04 ppm unfiltered H2SO4",
        "1 development Is the process of pumping the well prior to sampling In order .to obtain": "Well development is the process of pumping the well prior to sampling in order to obtain",
        "esent at lye ground water sample.": "representative ground water sample.",
        "fgg|i7-i.216(2)": "Form 17-1.216(2)",
        "c MiSt January 1, 198 3 Page -1 cf 1": "Effective January 1, 1983 Page 5 of 13"
    },
    1: {
        "(Rulo 17-3.402, 17-3.404 - 7-3 . 406)": "(Rule 17-3.402, 17-3.404 - 17-3.406)",
        "5236M02763__________ , n .": "GMS 5236M02763",
        "5 e tn p 1 c _": "Sample Date",
        "nltorlng Woll t ______________": "Monitoring Well #5",
        "Name CCC~ 5__________ [X] Inter mediate": "Name: CCC-5 [X] Intermediate",
        "aaslflcatlon of Groundwater v C — T T": "Classification of Groundwater: G-II",
        "1-1______ •": "G-II",
        "Storet Code 072020:(NGVD) 21 4\" H": "Storet Code 072020: (NGVD) 21.4'",
        "see well #1________": "see well #1",
        "TRET Parameter Sampling Analysis Analysis • Sample Preser­": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "ado Honitorod Ho thod Ho thod Result Units E lltorod/Unfiltorod vatives": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "3400. pH (field) “ see S.M. 423 7.5 std. unfiltered None": "00400 pH (field) see S.M. 423 7.5 std. unfiltered None",
        "3094 Speci f ic #1 S.M. 205 600 uohms/c n • II": "00094 Specific Conductance (field) S.M. 205 600 umhos/cm unfiltered None",
        "39 4 0 Chloride S.M. 407A 35 ppm II II": "00940 Chloride S.M. 407A 35 ppm unfiltered None",
        "394S Sul fa t e S.M. 426C - 7.7 ppm II II": "00945 Sulfate S.M. 426C 7.7 ppm unfiltered None",
        "3929 Sodium EPA 273/1 15.4 ppm V II HN03": "00929 Sodium EPA 273.1 15.4 ppm unfiltered HNO3",
        "16 j 6 Fecal S.M. 909C < 10 #/100mL II None": "31616 Fecal Coliform S.M. 909C <10 #/100mL unfiltered None",
        ")6S0 Total Organi Carbon EPA 415.1 44.0 ppm II H2S°4": "00680 Total Organic Carbon EPA 415.1 44.0 ppm unfiltered H2SO4",
        "»300 Total S.M. 209B 446 ppmn II None": "70300 Total Dissolved Solids S.M. 209B 446 ppm unfiltered None",
        ")620 Nitrate (N) S.M. 418C 0.67 ppm It H2S°4": "00620 Nitrate (N) S.M. 418C 0.67 ppm unfiltered H2SO4",
        "oil development la the proceaa of pump ng the well prior to sampling In order .to obtain": "Well development is the process of pumping the well prior to sampling in order to obtain",
        "presoncatiye ground water sample.": "representative ground water sample.",
        "R >rn 17-1.216(2)": "Form 17-1.216(2)",
        "festive January 1, 1S63 Page of 13": "Effective January 1, 1983 Page 6 of 13"
    },
    2: {
        "hsT 5236M02763_____________ Sample Date ^unc 22nd, 1992": "GMS 5236M02763 Sample Date June 22nd, 1992",
        "o n 1 tor Ing Well / _______ 6__________": "Monitoring Well #6",
        "oil Name CCC~ 6______________": "Name: CCC-6",
        "1 a a a 1f1c atIon of Groundwater ^\"11_______": "Classification of Groundwater: G-II",
        "ell Developed* Prior to . Ground Water Elevation": "Developed* Prior to Ground Water Elevation",
        "ample Collection (Yca/Ho) ________ ^ES Storet Code 072020: (NGVD) 01 8\" i": "Sample Collection (Yes/No) YES Storet Code 072020: (NGVD) 20.8'",
        "see well #1_____________": "see well #1",
        "TORE T • Par e»c ter Sampling Analya 1 a Analysis . Sample Preser­": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "Coda Monitored Het hod Het hod Result Units flltered/Unflllerod vatives": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "00400 pH (field) see S.M. 423 7.0 std. unfiltered none": "00400 pH (field) see S.M. 423 7.0 std. unfiltered None",
        "30094 Specific #1 S.M. 205 11,000 uohms/c m' M": "00094 Specific Conductance (field) S.M. 205 11,000 umhos/cm unfiltered None",
        "3C94O Chloride S.M. 407. X 2840m ppm H II": "00940 Chloride S.M. 407A 2840 ppm unfiltered None",
        "3094 5 Sulfate S.M. 426C 524 ppm II «": "00945 Sulfate S.M. 426C 524 ppm unfiltered None",
        "3^1X9 Sodium ■ EPA 273.1 1820 Ppm It hno3": "00929 Sodium EPA 273.1 1820 ppm unfiltered HNO3",
        "31 Tre Fecal S.M. 909C C 10 #/100mI II None": "31616 Fecal Coliform S.M. 909C <10 #/100mL unfiltered None",
        "3O6SO Total Organ! Carbon EPA 415.1 76.0 Ppm II H_SO . 2 4": "00680 Total Organic Carbon EPA 415.1 76.0 ppm unfiltered H2SO4",
        "7O3OO Total S.M. 209B 6132 ppm II none": "70300 Total Dissolved Solids S.M. 209B 6132 ppm unfiltered None",
        "30620 Nitrate (N) S.M. 418C 0.0 ppm II H SO 2 4": "00620 Nitrate (N) S.M. 418C 0.0 ppm unfiltered H2SO4",
        "Well development 1 a the proc 533 of pump; .ng the veil prior t o sampling In order .to ob t a 11": "Well development is the process of pumping the well prior to sampling in order to obtain",
        "ep r ea c >n t a t iy e g rour id water s a« •pie.": "representative ground water sample.",
        "f iWSE i v e January 1, 1983 Page 1 of 13.": "Effective January 1, 1983 Page 7 of 13"
    },
    3: {
        "(Rule 17-3.402, 17-3.404 - 17-3.404) ‘": "(Rule 17-3.402, 17-3.404 - 17-3.406)",
        "s ( 5236M02763 Sample Date June 22nd, 1992": "GMS 5236M02763 Sample Date June 22nd, 1992",
        "nitoring Well i effluent weir": "Monitoring Well: Effluent Weir",
        "11 Hamo .Reclaimed Water": "Name: Reclaimed Water",
        "Basification of Groundwater": "Classification of Groundwater: G-II",
        "imple Collection (Yes/No) N'/A___________ Storet Code 072020:(NGVD) —n/a-------- f": "Sample Collection (Yes/No) N/A Storet Code 072020: (NGVD) n/a",
        "see well #1_______________": "see well #1",
        "OREL Parameter Sampling Analysis Analys i s . Sample Prcao r-": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "'code Monltored Ko thod He thod ‘ Reau 11 Units F lltered/Unflltcred vttlvea": "Storet Code Parameter Monitored Sampling Method Analysis Method Analysis Result Units Sample Filtered/Unfiltered Preservatives Added",
        "J0400 pH'(field) see S.M. 423 7.2 std. unfiltered None": "00400 pH (field) see S.M. 423 7.2 std. unfiltered None",
        "10094 Specific #1 S.M. 205 2100 uohms/ct n ' \" tt": "00094 Specific Conductance (field) S.M. 205 2100 umhos/cm unfiltered None",
        "10940 Chloride S.M. 407A 465 ppm 11 11": "00940 Chloride S.M. 407A 465 ppm unfiltered None",
        "1094 5 Sulfa te S.M. 426C 1033 ppm tt II": "00945 Sulfate S.M. 426C 1033 ppm unfiltered None",
        "2S Sodium • EPA 273.1 244 PPm II HN03' fl": "00929 Sodium EPA 273.1 244 ppm unfiltered HNO3",
        "HuJ.6 Fecal S.M. 909C <41 tl None": "31616 Fecal Coliform S.M. 909C <1 #/100mL unfiltered None",
        "10680 Total Organi Carbon EPA 415.1 6.2 PPm II cn X hJ o **": "00680 Total Organic Carbon EPA 415.1 6.2 ppm unfiltered None",
        "10 300 Total S.M. 209B 1350 PPm n None": "70300 Total Dissolved Solids S.M. 209B 1350 ppm unfiltered None",
        "10620 Nitrate (N) S.M. 418C 0.30 PPm ti w o CM": "00620 Nitrate (N) S.M. 418C 0.30 ppm unfiltered None",
        "Well devalapneat is the process of punping the well prior to sampling In order . to obtain": "Well development is the process of pumping the well prior to sampling in order to obtain",
        "epresoatetlve ground water sample.": "representative ground water sample.",
        "E 'ora 17-1.214(2)": "Form 17-1.216(2)",
        "i .ctlve January 1, 1583 Page 1 3q f 13": "Effective January 1, 1983 Page 8 of 13"
    }
}

# General word spelling checker/corrector
def check_spelling_corrections(text, page_idx):
    text_clean = text.strip()
    page_dict = PAGE_CORRECTIONS.get(page_idx, {})
    
    # Check direct phrase matches
    for k, v in page_dict.items():
        if k in text_clean:
            text_clean = text_clean.replace(k, v)
        elif text_clean in k:
            text_clean = v
            
    # Simple regex cleans
    text_clean = re.sub(r'\s+', ' ', text_clean).strip()
    return text_clean

# Noise word filter
def is_noise_word(text):
    t = text.strip()
    if not t:
        return True
    if len(t) > 15 and all(c in '■^H_~*M[]|/-+=:;., ' for c in t):
        return True
    if t in ['|', 'I', 'i', '■', '—', '_', '[', ']']:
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

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    
    input_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\4 pages_backup.pdf"
    output_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\4 pages_tagged.pdf"
    
    print(f"Opening input PDF: {input_path}")
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Define Helvetica font dictionary
    font_dict = pikepdf.Dictionary(
        Type=pikepdf.Name.Font,
        Subtype=pikepdf.Name.Type1,
        BaseFont=pikepdf.Name.Helvetica,
        Encoding=pikepdf.Name.WinAnsiEncoding
    )
    font_ref = pdf.make_indirect(font_dict)
    
    # Initialize structurally parents and font resources for each page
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
    
    # Track StructTreeRoot elements per page
    all_page_struct_elems = [[] for _ in range(len(pdf.pages))]
    all_page_stream_parts = [[] for _ in range(len(pdf.pages))]
    
    def render_mcid(page_idx, text_to_render, x, y, font_size=8.0, tag_name="Span", parent_ref=None, actual_text=None, is_artifact=False):
        pdf_h = float(doc_fitz[page_idx].rect.height)
        stream_parts = all_page_stream_parts[page_idx]
        page_struct_elems = all_page_struct_elems[page_idx]
        page_obj = pdf.pages[page_idx].obj
        
        if is_artifact:
            mcid_bytes = f"/Artifact << /Type /Pagination >> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
            stream_parts.append(mcid_bytes)
            return None
        else:
            mcid = len(page_struct_elems)
            
            if actual_text is not None and actual_text.strip() != text_to_render.strip():
                # Create a Span for spelling correction ActualText
                mcid_bytes = f"/Span <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
                stream_parts.append(mcid_bytes)
                
                span_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.Span,
                    Pg=page_obj,
                    ActualText=actual_text,
                    K=mcid,
                    P=parent_ref
                )
                span_ref = pdf.make_indirect(span_elem)
                page_struct_elems.append(span_ref)
                retval = span_ref
            else:
                mcid_bytes = f"/{tag_name} <<\n  /MCID {mcid}\n>> BDC\nq\nBT\n/F1 {font_size:.2f} Tf\n3 Tr\n12.00 TL\n".encode('ascii')
                stream_parts.append(mcid_bytes)
                page_struct_elems.append(parent_ref)
                retval = mcid
            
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
        return retval

    def process_content_block(page_idx, words_list, parent_ref, font_size=8.0, custom_text=None, x_fallback=100.0, y_fallback=100.0):
        if not words_list and custom_text is None:
            custom_text = " "
            
        original_text = ""
        if words_list:
            words_list.sort(key=lambda w: w[0])
            original_text = " ".join([w[4] for w in words_list]).strip()
            x_render = words_list[0][0]
            y_render = words_list[0][3]
        else:
            x_render = x_fallback
            y_render = y_fallback
            
        target_text = original_text if custom_text is None else custom_text
        clean_val = check_spelling_corrections(target_text, page_idx)
        
        tag_type_str = str(parent_ref.get('/S')).replace('/', '')
        
        if original_text.strip() and clean_val.strip() != original_text.strip():
            return render_mcid(page_idx, original_text, x_render, y_render, font_size, tag_name=tag_type_str, parent_ref=parent_ref, actual_text=clean_val)
        else:
            return render_mcid(page_idx, original_text if original_text else clean_val, x_render, y_render, font_size, tag_name=tag_type_str, parent_ref=parent_ref)

    def get_table_col_idx(x, page_idx):
        if page_idx == 0:
            bounds = [0, 25, 100, 165, 240, 310, 365, 480, 560]
        elif page_idx == 3:
            bounds = [0, 35, 100, 165, 240, 310, 365, 480, 560]
        else:
            bounds = [0, 25, 100, 165, 240, 310, 365, 480, 560]
            
        for idx in range(len(bounds) - 1):
            if bounds[idx] <= x < bounds[idx+1]:
                return idx
        return 7

    def get_semantic_row_idx(y, page_idx):
        if page_idx in (1, 3):
            thresholds = [255, 285, 330, 355, 380, 390, 435, 470, 515, 545]
        else:
            thresholds = [255, 285, 330, 355, 380, 390, 435, 470, 515]
            
        for idx, t in enumerate(thresholds):
            if y < t:
                return idx - 1
        return len(thresholds) - 1

    # Iterate through all 4 pages
    for page_idx in range(len(doc_fitz)):
        print(f"Processing Page {page_idx}...")
        page_fitz = doc_fitz[page_idx]
        page_obj = pdf.pages[page_idx].obj
        
        words = page_fitz.get_text("words")
        words = [w for w in words if not is_noise_word(w[4])]
        
        # Outside words vs Table words
        outside_words = [w for w in words if w[1] < 210 or w[1] > 600]
        table_words = [w for w in words if 210 <= w[1] <= 600]
        
        # Group outside words into paragraphs
        outside_lines = {}
        for w in outside_words:
            y_center = (w[1] + w[3]) / 2.0
            found = False
            for y_group in outside_lines.keys():
                if abs(y_center - y_group) < 5.0:
                    outside_lines[y_group].append(w)
                    found = True
                    break
            if not found:
                outside_lines[y_center] = [w]
                
        for y_line in sorted(outside_lines.keys()):
            line_w = outside_lines[y_line]
            line_str = " ".join([w[4] for w in line_w]).strip()
            
            # Check if this is a footer page number
            is_page_number = False
            if len(line_w) <= 3 and any(p in line_str for p in ["Page", "cf", "13"]):
                if y_line > 700:
                    is_page_number = True
            elif len(line_w) == 1 and line_str.isdigit() and y_line > 700:
                is_page_number = True
                
            if is_page_number:
                render_mcid(page_idx, line_str, line_w[0][0], line_w[0][3], font_size=9.0, tag_name="Span", is_artifact=True)
                continue
                
            tag_type = pikepdf.Name.P
            if line_str.startswith(("PARAMETER", "Rule", "5236M02763", "GMS", "hsT", "s ( 5236M02763")):
                tag_type = pikepdf.Name.H2
            elif len(line_str) < 40 and line_str.isupper() and len(line_w) < 5:
                tag_type = pikepdf.Name.H3
                
            p_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=tag_type, Pg=page_obj, P=doc_ref)
            p_ref = pdf.make_indirect(p_elem)
            p_elem.K = process_content_block(page_idx, line_w, p_ref, font_size=9.0)
            document_kids.append(p_ref)
            
        # Construct Table
        table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
        table_ref = pdf.make_indirect(table_elem)
        table_kids = []
        
        # Separate header words vs data words
        header_words = [w for w in table_words if w[1] < 255]
        data_words = [w for w in table_words if w[1] >= 255]
        
        col_bounds = [0, 25, 100, 165, 240, 310, 365, 480, 560]
        if page_idx == 3:
            col_bounds = [0, 35, 100, 165, 240, 310, 365, 480, 560]
        
        # Group header words into rows by Y coordinate
        header_lines = {}
        for w in header_words:
            y_center = (w[1] + w[3]) / 2.0
            found = False
            for y_group in header_lines.keys():
                if abs(y_center - y_group) < 6.0:
                    header_lines[y_group].append(w)
                    found = True
                    break
            if not found:
                header_lines[y_center] = [w]
                
        sorted_header_y = sorted(header_lines.keys())
        
        # Group data words into semantic rows based on get_semantic_row_idx
        num_semantic_rows = 10 if page_idx in (1, 3) else 9
        semantic_rows = [[] for _ in range(num_semantic_rows)]
        for w in data_words:
            y_center = (w[1] + w[3]) / 2.0
            r_idx = get_semantic_row_idx(y_center, page_idx)
            if 0 <= r_idx < num_semantic_rows:
                semantic_rows[r_idx].append(w)
                
        # Header rows mapping
        for h_w_list in [header_lines[y] for y in sorted_header_y]:
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            if h_w_list:
                y_line = (h_w_list[0][1] + h_w_list[0][3]) / 2.0
            else:
                y_line = 230.0
                
            cols = [[] for _ in range(8)]
            for w in h_w_list:
                c_idx = get_table_col_idx((w[0] + w[2])/2.0, page_idx)
                cols[c_idx].append(w)
                
            for col_idx in range(8):
                th_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem, S=pikepdf.Name.TH, Pg=page_obj, P=tr_ref,
                    A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=1, RowSpan=1)
                )
                th_ref = pdf.make_indirect(th_elem)
                th_elem.K = process_content_block(page_idx, cols[col_idx], th_ref, font_size=8.0, x_fallback=col_bounds[col_idx]+5.0, y_fallback=y_line)
                tr_kids.append(th_ref)
                
            tr_elem.K = pikepdf.Array(tr_kids)
            table_kids.append(tr_ref)
            
        # Data rows mapping
        col2_words = []
        for r_words in semantic_rows:
            for w in r_words:
                c_idx = get_table_col_idx((w[0] + w[2])/2.0, page_idx)
                if c_idx == 2:
                    col2_words.append(w)
                    
        for r_idx, r_words in enumerate(semantic_rows):
            tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
            tr_ref = pdf.make_indirect(tr_elem)
            tr_kids = []
            
            if r_words:
                y_coords = sorted([(w[1] + w[3]) / 2.0 for w in r_words])
                row_y = y_coords[len(y_coords)//2]
            else:
                row_y = 265.0 + r_idx * 30.0
                
            cols = [[] for _ in range(8)]
            for w in r_words:
                c_idx = get_table_col_idx((w[0] + w[2])/2.0, page_idx)
                if c_idx != 2:
                    cols[c_idx].append(w)
                    
            for col_idx in range(8):
                if col_idx == 2:
                    if r_idx == 0:
                        td_elem = pikepdf.Dictionary(
                            Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_obj, P=tr_ref,
                            A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=1, RowSpan=num_semantic_rows)
                        )
                        td_ref = pdf.make_indirect(td_elem)
                        td_elem.K = process_content_block(page_idx, col2_words, td_ref, font_size=8.0, x_fallback=col_bounds[2]+5.0, y_fallback=row_y)
                        tr_kids.append(td_ref)
                    else:
                        pass
                else:
                    td_elem = pikepdf.Dictionary(
                        Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_obj, P=tr_ref,
                        A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=1, RowSpan=1)
                    )
                    td_ref = pdf.make_indirect(td_elem)
                    td_elem.K = process_content_block(page_idx, cols[col_idx], td_ref, font_size=8.0, x_fallback=col_bounds[col_idx]+5.0, y_fallback=row_y)
                    tr_kids.append(td_ref)
                    
            tr_elem.K = pikepdf.Array(tr_kids)
            table_kids.append(tr_ref)
            
        table_elem.K = pikepdf.Array(table_kids)
        document_kids.append(table_ref)
        
    doc_elem.K = pikepdf.Array(document_kids)
    
    # ParentTree construction
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(len(pdf.pages)):
        parent_tree_nums.append(page_idx)
        parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[page_idx])))
        
    parent_tree = pikepdf.Dictionary(Nums=parent_tree_nums)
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
    
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Replace content streams for all pages
    for page_idx in range(len(pdf.pages)):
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
        
    pdf.save(output_path)
    print(f"Successfully generated tagged PDF: {output_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
