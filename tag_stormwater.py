import fitz
import pikepdf
import re
import os
import sys

# Phrase level spelling corrections for page texts
PAGE_CORRECTIONS = {
    0: {
        "Hob Manincz. Governor": "Bob Martinez, Governor",
        "Dale Twachonann, S ecretary": "Dale Twachtmann, Secretary",
        "Philip Edwards. Deputy Assistant Secretary": "Philip Edwards, Deputy Assistant Secretary",
        "523 GMO 27 63": "523 GMS 27 63",
        "tallation Name": "Installation Name",
        ".O. Box 150027'": "P.O. Box 150027",
        "ress": "Address",
        "er or Authorized Representative’s Name": "Owner or Authorized Representative's Name",
        "hod of Discharge": "Method of Discharge",
        "e of Industry Wastwater Treatment;": "Type of Industry Wastewater Treatment;",
        "ort for Period June 1, 1992 to Sept.- 1, 1992": "Report for Period June 1, 1992 to Sept. 1, 1992",
        "ach monitoring data as approved in monil": "each monitoring data as approved in monitoring",
        "n? When applicable, attach additional": "plan? When applicable, attach additional",
        "k und water quality and the discharge": "ground water quality and the discharge",
        "lude any changes in size, direction of n": "include any changes in size, direction of",
        "iges of plume constituents in violation": "changes of plume constituents in violation",
        "E: Pursuant to Rule 17-28.700(6)(k)3.,": "NOTE: Pursuant to Rule 17-28.700(6)(k)3.,",
        "Jine, location or chemical, physical or m": "volume, location or chemical, physical or",
        "ne, the permittee shall notify the depar": "composition, the permittee shall notify the department",
        "nit a new report stating the volume and >": "submit a new report stating the volume and physical, chemical or microbiological",
        "positions of the discharge at the point <": "compositions of the discharge at the point of connection",
        "Lev monitoring report": "ground water monitoring report",
        "ranges in the": "changes in the",
        "lorted description,": "detailed description,",
        "it, and concentration": "limit, and concentration",
        "rds.": "standards.",
        "hange in the permitted": "change in the permitted",
        "on of the discharge": "composition of the discharge",
        "y the department,": "by the department,",
        "icrobiological": "microbiological",
        "th the ground water at": "with the ground water at",
        "srtify under penalty of law that I have y": "certify under penalty of law that I have",
        "armation submitted in this document and. a": "information submitted in this document and",
        "-hose": "those",
        "CERT I": "I CERTIFY",
        "im familiar with the": "I am familiar with the",
        "sr or Authorized Reprc/bntative*s": "Owner or Authorized Representative's",
        "i the information": "that the information",
        "lificant/penaltics^-for": "significant penalties for",
        "f ine": "fine",
        "F»rm": "Form",
        "t. ve": "Effective",
        "1S 8 3": "1983",
        "Page -L of 1 $": "Page 1 of 13"
    },
    1: {
        "B?6M0 27 63": "GMS 5236M02763",
        "(Rule 17-3.A02, 17-3.AOA - 17-3.AOA)": "(Rule 17-3.402, 17-3.404 - 17-3.406)",
        "orlng Woll i -1-": "Monitoring Well #1",
        "CCC—1": "CCC-1",
        "iflcetion": "Classification",
        "Well Typo:.": "Well Type:",
        "C ] Intermediate": "[ ] Intermediate",
        "[ ] C orap1 1 anc e": "[ ] Compliance",
        "0 f Laboratory: C3ity of CAPE CORAL Vtfater": "Name of Laboratory: City of Cape Coral Water",
        "He t hod ’": "Method",
        "Proaer- • v a t i v 0 s": "Preservatives Added",
        "uohms/c m •": "umhos/cm",
        "Sul fa te": "Sulfate",
        "collectei": "collected",
        "Total Organi Carbon": "Total Organic Carbon",
        "Solid s": "Solids",
        "S.M’.": "S.M.",
        "H_SO . 2 4": "H2SO4",
        "stapling": "sampling",
        "~o-m^l7-l.": "Form 17-1.216(2)",
        "Page of 13": "Page 2 of 13"
    },
    2: {
        "I 5236M02763": "GMS 5236M02763",
        "Semple Oete": "Sample Date",
        "Loring Well i 3": "Monitoring Well #2",
        "CCC- 2": "CCC-2",
        "Frio I e Collection": "Prior to Sample Collection",
        "uohms/c": "umhos/cm",
        "S.M.■423": "S.M. 423",
        "S.M. 407?": "S.M. 407A",
        "Sulfa re": "Sulfate",
        "EPA 273.J": "EPA 273.1",
        "S.M. 90 9(": "S.M. 909C",
        "EPA 415.]": "EPA 415.1",
        "S.M. 2091 1": "S.M. 209B",
        "S.M. 418(": "S.M. 418C",
        "VOC'S (annually - )": "VOC's (annually)",
        "t.v e": "Effective",
        "1S 8 3": "1983"
    },
    3: {
        "CITY OF MEMO CAPE CORAL WATER RECLAMATION PLANT": "CITY OF CAPE CORAL WATER RECLAMATION PLANT MEMO",
        "JOE, THE RETEST OF MONITORING WELL «2 SHOWED THAT THERE WERE <10 FECALS PER 100mL.": "Joe, the retest of Monitoring Well #2 showed that there were <10 fecals per 100mL."
    },
    4: {
        "Rulo 17-3.402, 17-3.AOA - 17-3.404": "(Rule 17-3.402, 17-3.404 - 17-3.406)",
        "JX.36M02763": "GMS 5236M02763",
        "ir Ing Wall i 3": "Monitoring Well #3",
        "CCC~ 3": "CCC-3",
        "Ificatlon": "Classification",
        "uohms / ci": "umhos/cm",
        "gS.M.": "S.M.",
        "S,M. 9090": "S.M. 909C",
        "EPA 415.": "EPA 415.1",
        "S.M. 209E": "S.M. 209B",
        "ppmp": "ppm",
        "#/100m:": "#/100mL",
        "4 10": "<10",
        "HnSOz": "H2SO4",
        "H„SO„ 2 4": "H2SO4",
        "Page 4af13": "Page 4 of 13"
    },
    5: {
        "6M02763": "GMS 5236M02763",
        "Rulo": "Rule",
        ".or Ing Wo J 1 i 4": "Monitoring Well #4",
        "CCC- 4": "CCC-4",
        "YES______": "YES",
        "uohms/c m-": "umhos/cm",
        "§ee well": "see well #1",
        "h2so4": "H2SO4",
        "4 10": "<10",
        "#/100mI": "#/100mL"
    },
    6: {
        "PARAMETER MONITORING REPORT (Rulo 17-3.402, 17-3.404 - 7-3 . 406)": "PARAMETER MONITORING REPORT (Rule 17-3.402, 17-3.404 - 17-3.406)",
        "nltorlng Woll t": "Monitoring Well #5",
        "CCC~ 5": "CCC-5",
        "v 1-1": "G-II",
        "3400.": "00400",
        "3094": "00094",
        "39 4 0": "00940",
        "394S": "00945",
        "3929": "00929",
        "16 j 6": "31616",
        ")6S0": "00680",
        "»300": "70300",
        ")620": "00620",
        "EPA 273/1": "EPA 273.1",
        "ppmn": "ppm",
        "uohms/c": "umhos/cm"
    },
    7: {
        "hsT 5236M02763_____________": "GMS 5236M02763",
        "Sample Date ^unc": "Sample Date June",
        "o n 1 tor Ing Well / _______ 6__________": "Monitoring Well #6",
        "CCC~ 6": "CCC-6",
        '1 a a a 1f1c atIon ... ^"11': "Classification of Groundwater: G-II",
        "Yca/Ho ... ^ES": "Yes/No ... YES",
        "30094": "00094",
        "3C94O": "00940",
        "3094 5": "00945",
        "3^1X9": "00929",
        "31 Tre": "31616",
        "3O6SO": "00680",
        "7O3OO": "70300",
        "30620": "00620",
        "X 2840m": "2840",
        "C 10": "<10",
        "uohms/c": "umhos/cm"
    },
    8: {
        "effluent weir ... Reclaimed Water": "Effluent Weir ... Reclaimed Water",
        "J0400 10094 10940 1094 5 2S HuJ.6 10680 10 300 10620": "00400 00094 00940 00945 00929 31616 00680 70300 00620",
        "<41": "<1",
        "uohms/ct": "umhos/cm"
    },
    9: {
        "^WELL ICCC-1;": "WELL #CCC-1:",
        "Specific Location: ^t": "Specific Location: At",
        "WELL ftCCC-4": "WELL #CCC-4",
        "^ELL #CCC-6": "WELL #CCC-6"
    },
    10: {
        "WELL ttccc-ll;": "WELL #CCC-11:"
    },
    15: {
        "leech": "leach",
        "leech field bottom": "leach field bottom"
    },
    16: {
        ".12 Technologies": "7.12 Technologies",
        "SCAD A": "SCADA"
    },
    18: {
        ".13 Multi-Use Resources": "7.13 Multi-Use Resources"
    },
    19: {
        ".14 Priority Criteria": "7.14 Priority Criteria",
        "Protection public health": "Protecting public health"
    },
    20: {
        "DATA BASE": "DATABASE",
        "NON-CONVENTION AL": "NON-CONVENTIONAL"
    },
    22: {
        "DAT AH": "DATAH",
        "DAT AC": "DATAC",
        "DAT AM": "DATAM"
    },
    23: {
        "SFWMD TP 88-7 TECH PUBL": "SFWMD TP 88-7 TECH PUB"
    },
    24: {
        "PAT AH": "DATAH"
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
    
    input_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
    output_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\Stormwater_Master_Plan_1993-2_Part7.pdf"
    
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
            # Sort words left to right
            words_list.sort(key=lambda w: w[0])
            original_text = " ".join([w[4] for w in words_list]).strip()
            # Determine rendering origin
            x_render = words_list[0][0]
            y_render = words_list[0][3]
        else:
            x_render = x_fallback
            y_render = y_fallback
            
        target_text = original_text if custom_text is None else custom_text
        clean_val = check_spelling_corrections(target_text, page_idx)
        
        tag_type_str = str(parent_ref.get('/S')).replace('/', '')
        
        # Check if spelling correction is needed
        if original_text.strip() and clean_val.strip() != original_text.strip():
            return render_mcid(page_idx, original_text, x_render, y_render, font_size, tag_name=tag_type_str, parent_ref=parent_ref, actual_text=clean_val)
        else:
            return render_mcid(page_idx, original_text if original_text else clean_val, x_render, y_render, font_size, tag_name=tag_type_str, parent_ref=parent_ref)

    # Column boundaries definitions for Parameter Tables
    col_bounds = [0, 35, 105, 170, 240, 310, 370, 490, 560]
    def get_table_col_idx(x):
        for idx in range(len(col_bounds) - 1):
            if col_bounds[idx] <= x < col_bounds[idx+1]:
                return idx
        return 7

    # Iterate through all 25 pages
    for page_idx in range(len(doc_fitz)):
        print(f"Processing Page {page_idx}...")
        page_fitz = doc_fitz[page_idx]
        page_obj = pdf.pages[page_idx].obj
        
        words = page_fitz.get_text("words")
        # Clean noise words
        words = [w for w in words if not is_noise_word(w[4])]
        
        # 1. Map pages 11, 12, 13, 14 as Figures
        if page_idx in (11, 12, 13, 14):
            alt_texts = {
                11: "Map of Cape Coral Regional Water Reuse System - Monitor Well Locations (Overview Map)",
                12: "Map of Cape Coral Regional Water Reuse System - Monitor Well Locations (Detailed Map 1)",
                13: "Map of Cape Coral Regional Water Reuse System - Monitor Well Locations (Detailed Map 2)",
                14: "Map of Cape Coral Regional Water Reuse System - Monitor Well Locations (Detailed Map 3)"
            }
            fig_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Figure,
                Pg=page_obj,
                Alt=alt_texts[page_idx],
                P=doc_ref
            )
            fig_ref = pdf.make_indirect(fig_elem)
            document_kids.append(fig_ref)
            
            # Map words if any exist on the page
            fig_kids = []
            if words:
                mcid = render_mcid(page_idx, "Map Labels", 20.0, 20.0, font_size=8.0, tag_name="Figure", parent_ref=fig_ref)
                fig_kids.append(mcid)
            if fig_kids:
                fig_elem.K = fig_kids[0] if len(fig_kids) == 1 else pikepdf.Array(fig_kids)
            continue
            
        # 2. Map Table pages (1, 2, 4, 5, 6, 7, 8)
        if page_idx in (1, 2, 4, 5, 6, 7, 8):
            # Outside words (e.g. Y < 210 or Y > 600)
            outside_words = [w for w in words if w[1] < 210 or w[1] > 600]
            # Table words (210 <= Y <= 600)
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
                p_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page_obj, P=doc_ref)
                p_ref = pdf.make_indirect(p_elem)
                p_elem.K = process_content_block(page_idx, outside_lines[y_line], p_ref, font_size=9.0)
                document_kids.append(p_ref)
                
            # Construct Table
            table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_obj, P=doc_ref)
            table_ref = pdf.make_indirect(table_elem)
            table_kids = []
            
            # Group table words into rows by Y coordinate
            row_lines = {}
            for w in table_words:
                y_center = (w[1] + w[3]) / 2.0
                found = False
                for y_group in row_lines.keys():
                    if abs(y_center - y_group) < 6.0:
                        row_lines[y_group].append(w)
                        found = True
                        break
                if not found:
                    row_lines[y_center] = [w]
                    
            sorted_y = sorted(row_lines.keys())
            
            # Classify Header rows (TH) vs Data rows (TD)
            header_rows = []
            data_rows = []
            for y_line in sorted_y:
                # Header rows are generally above Y=255
                if y_line < 255:
                    header_rows.append(row_lines[y_line])
                else:
                    data_rows.append(row_lines[y_line])
                    
            # 2a. Header rows mapping
            for h_w_list in header_rows:
                tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
                tr_ref = pdf.make_indirect(tr_elem)
                tr_kids = []
                
                if h_w_list:
                    y_line = (h_w_list[0][1] + h_w_list[0][3]) / 2.0
                else:
                    y_line = 230.0
                
                cols = [[] for _ in range(8)]
                for w in h_w_list:
                    c_idx = get_table_col_idx((w[0] + w[2])/2.0)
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
                
            # 2b. Data rows mapping
            # Collect all words in Col 2 (Sampling Method) to handle spanned note cell
            col2_words = []
            for r_words in data_rows:
                for w in r_words:
                    c_idx = get_table_col_idx((w[0] + w[2])/2.0)
                    if c_idx == 2:
                        col2_words.append(w)
                        
            num_data_rows = len(data_rows)
            
            for r_idx, r_words in enumerate(data_rows):
                tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_obj, P=table_ref)
                tr_ref = pdf.make_indirect(tr_elem)
                tr_kids = []
                
                if r_words:
                    row_y = (r_words[0][1] + r_words[0][3]) / 2.0
                else:
                    row_y = 300.0
                
                cols = [[] for _ in range(8)]
                for w in r_words:
                    c_idx = get_table_col_idx((w[0] + w[2])/2.0)
                    if c_idx != 2: # handle col 2 separately for spanned cell
                        cols[c_idx].append(w)
                        
                for col_idx in range(8):
                    if col_idx == 2:
                        if r_idx == 0:
                            # Create Spanned cell in Row 0 for Col 2
                            td_elem = pikepdf.Dictionary(
                                Type=pikepdf.Name.StructElem, S=pikepdf.Name.TD, Pg=page_obj, P=tr_ref,
                                A=pikepdf.Dictionary(O=pikepdf.Name.Table, ColSpan=1, RowSpan=num_data_rows)
                            )
                            td_ref = pdf.make_indirect(td_elem)
                            td_elem.K = process_content_block(page_idx, col2_words, td_ref, font_size=8.0, x_fallback=col_bounds[2]+5.0, y_fallback=row_y)
                            tr_kids.append(td_ref)
                        else:
                            # Spanned cell covers this, so skip adding TD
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
            continue
            
        # 3. Map all other text-heavy report / memo / list / bibliography pages
        # Group words into horizontal lines
        lines_dict = {}
        for w in words:
            y_center = (w[1] + w[3]) / 2.0
            found = False
            for y_group in lines_dict.keys():
                if abs(y_center - y_group) < 5.0:
                    lines_dict[y_group].append(w)
                    found = True
                    break
            if not found:
                lines_dict[y_center] = [w]
                
        # Group lines into paragraphs (new paragraph if Y gap > 12.0)
        paragraphs_list = []
        curr_p = []
        prev_y = None
        for y_line in sorted(lines_dict.keys()):
            line_w = lines_dict[y_line]
            if prev_y is not None and y_line - prev_y > 12.0:
                if curr_p:
                    paragraphs_list.append(curr_p)
                curr_p = [line_w]
            else:
                curr_p.append(line_w)
            prev_y = y_line
        if curr_p:
            paragraphs_list.append(curr_p)
            
        # Tag each paragraph
        for p_idx, p_lines in enumerate(paragraphs_list):
            # Flatten paragraph lines into single word list
            p_words = []
            for line in p_lines:
                p_words.extend(line)
                
            # Classify tag type: H2/H3 for section headings, otherwise P
            p_text = " ".join([w[4] for w in p_words]).strip()
            
            # Filter page numbers / footers as Artifacts
            # If the paragraph is just a single number at the bottom of the page
            is_page_number = False
            if len(p_words) == 1 and p_text.isdigit():
                # Y coordinate is near the bottom
                if p_words[0][1] > 700:
                    is_page_number = True
                    
            if is_page_number:
                render_mcid(page_idx, p_text, p_words[0][0], p_words[0][3], font_size=9.0, tag_name="Span", is_artifact=True)
                continue
                
            tag_type = pikepdf.Name.P
            if p_text.startswith((".12", ".13", ".14", "7.12", "7.13", "7.14", "APPENDIX", "Trace", "Water Table", "Septic Tank")):
                tag_type = pikepdf.Name.H2
            elif len(p_text) < 40 and p_text.isupper() and len(p_words) < 5:
                tag_type = pikepdf.Name.H3
                
            p_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=tag_type,
                Pg=page_obj,
                P=doc_ref
            )
            p_ref = pdf.make_indirect(p_elem)
            p_elem.K = process_content_block(page_idx, p_words, p_ref, font_size=9.5)
            document_kids.append(p_ref)
            
    # Attach document kids array to Document Root element
    doc_elem.K = pikepdf.Array(document_kids)
    
    # ParentTree construction (map MCIDs to their StructElem objects or Spans)
    parent_tree_nums = pikepdf.Array()
    for page_idx in range(len(pdf.pages)):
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
    for page_idx in range(len(pdf.pages)):
        page = pdf.pages[page_idx]
        contents_bytes = b""
        if isinstance(page.obj.Contents, pikepdf.Array):
            for stream in page.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        
        # Wrap background graphics/drawings in an Artifact block so screen readers ignore them
        artifact_stripped_bytes = b"/Artifact << /Type /Pagination >> BDC\n" + stripped_bytes + b"\nEMC\n"
        
        # Join newly constructed marked content text streams
        new_stream_bytes = b"".join(all_page_stream_parts[page_idx])
        
        page.obj.Contents = pdf.make_stream(artifact_stripped_bytes + b"\n" + new_stream_bytes)
        
    # Save tagged file
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.save(output_path)
    print(f"Successfully generated tagged PDF: {output_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
