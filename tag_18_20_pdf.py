import fitz
import pikepdf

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

def get_matching_span(w, spans):
    best_span = None
    max_overlap = -1.0
    for s in spans:
        s_bbox = s["bbox"]
        x_overlap = max(0, min(w[2], s_bbox[2]) - max(w[0], s_bbox[0]))
        y_overlap = max(0, min(w[3], s_bbox[3]) - max(w[1], s_bbox[1]))
        overlap = x_overlap * y_overlap
        if overlap > max_overlap:
            max_overlap = overlap
            best_span = s
            
    if max_overlap <= 0:
        min_dist = float('inf')
        w_center = ((w[0] + w[2])/2, (w[1] + w[3])/2)
        for s in spans:
            s_bbox = s["bbox"]
            s_center = ((s_bbox[0] + s_bbox[2])/2, (s_bbox[1] + s_bbox[3])/2)
            dist = (w_center[0] - s_center[0])**2 + (w_center[1] - s_center[1])**2
            if dist < min_dist:
                min_dist = dist
                best_span = s
    return best_span

def get_col_idx(y):
    if y > 700: return 0
    elif 520 <= y <= 700: return 1
    elif 465 <= y <= 520: return 2
    elif 400 <= y <= 465: return 3
    elif 310 <= y <= 400: return 4
    elif 230 <= y <= 310: return 5
    elif 145 <= y <= 230: return 6
    elif 80 <= y <= 145: return 7
    else: return 8

def build_font_map(page_fitz):
    fonts = page_fitz.get_fonts()
    font_map = {}
    
    oblique_res = "/T1_0"
    normal_res = "/T1_1"
    bold_res = "/T1_1"
    
    for f in fonts:
        xref, ext, ftype, name, res_name, encoding = f
        name_lower = name.lower()
        if "oblique" in name_lower or "italic" in name_lower:
            oblique_res = "/" + res_name
        elif "bold" in name_lower:
            bold_res = "/" + res_name
        else:
            normal_res = "/" + res_name
            
    if not any("bold" in f[3].lower() for f in fonts):
        bold_res = normal_res
        
    return {
        "normal": normal_res,
        "oblique": oblique_res,
        "bold": bold_res
    }

def main():
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\18-20_original.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\18-20_tagged.pdf"
    
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Root Document structure element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    # MCID and stream state per page
    all_page_struct_elems = [[] for _ in range(3)]
    
    # Pre-configure page StructParents
    for p_idx in range(3):
        pdf.pages[p_idx].obj.StructParents = p_idx
        
    # Page 0 tagging
    print("Tagging Page 0...")
    page0_fitz = doc_fitz[0]
    page0_pdf = pdf.pages[0]
    font_map0 = build_font_map(page0_fitz)
    
    # Extract words and spans
    words0 = page0_fitz.get_text("words")
    dict0 = page0_fitz.get_text("dict")
    spans0 = []
    for b in dict0["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    spans0.append(s)
                    
    # Group into lines
    lines0 = []
    for w in words0:
        added = False
        for line in lines0:
            if abs(w[0] - line[0][0]) < 1.0:
                line.append(w)
                added = True
                break
        if not added:
            lines0.append([w])
    lines0.sort(key=lambda line: line[0][0])
    
    # Process lines Page 0
    stream_parts0 = []
    page_struct_elems0 = all_page_struct_elems[0]
    document_kids0 = []
    
    # Create Table on Page 0
    table_elem0 = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=page0_pdf.obj,
        P=doc_ref
    )
    table_ref0 = pdf.make_indirect(table_elem0)
    table_kids0 = []
    
    for line_idx, line in enumerate(lines0):
        line.sort(key=lambda w: w[1], reverse=True)
        
        # Paragraph lines: (0, 1, 2, 54)
        if line_idx in (0, 1, 2, 54):
            p_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.P,
                Pg=page0_pdf.obj,
                P=doc_ref
            )
            p_ref = pdf.make_indirect(p_elem)
            document_kids0.append(p_ref)
            p_kids = []
            
            for w in line:
                mcid = len(page_struct_elems0)
                page_struct_elems0.append(p_ref)
                p_kids.append(mcid)
                
                span = get_matching_span(w, spans0)
                font_name = span["font"] if span else "Helvetica"
                size = span["size"] if span else 9.0
                color = span["color"] if span else 0
                origin = span["origin"] if span else (w[0], w[3])
                
                font_name_lower = font_name.lower()
                if "oblique" in font_name_lower or "italic" in font_name_lower:
                    font_res = font_map0["oblique"]
                elif "bold" in font_name_lower:
                    font_res = font_map0["bold"]
                else:
                    font_res = font_map0["normal"]
                    
                x_pdf = float(origin[0])
                y_pdf = 792.0 - float(w[3])
                R = (color >> 16) & 255
                G = (color >> 8) & 255
                B = color & 255
                escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                
                mcid_bytes = (
                    f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                    f"BT\n"
                    f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                    f"{font_res} {size:.2f} Tf\n"
                    f"0 Tr\n"
                    f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                    f"({escaped_text} ) Tj\n"
                    f"ET\n"
                    f"EMC\n"
                ).encode('windows-1252', errors='replace')
                stream_parts0.append(mcid_bytes)
                
            if p_kids:
                p_elem.K = p_kids[0] if len(p_kids) == 1 else pikepdf.Array(p_kids)
                
        # Table lines Page 0: 3..53
        else:
            tr_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TR,
                Pg=page0_pdf.obj,
                P=table_ref0
            )
            tr_ref = pdf.make_indirect(tr_elem)
            table_kids0.append(tr_ref)
            tr_kids = []
            
            columns = [[] for _ in range(9)]
            for w in line:
                span = get_matching_span(w, spans0)
                y_val = span["origin"][1] if (span and span["origin"]) else w[1]
                col_idx = get_col_idx(y_val)
                columns[col_idx].append((w, span))
                
            for col_idx in range(9):
                cell_tag = pikepdf.Name.TH if line_idx == 3 else pikepdf.Name.TD
                cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=cell_tag,
                    Pg=page0_pdf.obj,
                    P=tr_ref
                )
                cell_ref = pdf.make_indirect(cell_elem)
                tr_kids.append(cell_ref)
                cell_kids = []
                
                columns[col_idx].sort(key=lambda item: item[0][1], reverse=True)
                for w, span in columns[col_idx]:
                    mcid = len(page_struct_elems0)
                    page_struct_elems0.append(cell_ref)
                    cell_kids.append(mcid)
                    
                    font_name = span["font"] if span else "Helvetica"
                    size = span["size"] if span else 6.0
                    color = span["color"] if span else 0
                    origin = span["origin"] if span else (w[0], w[3])
                    
                    font_name_lower = font_name.lower()
                    if "oblique" in font_name_lower or "italic" in font_name_lower:
                        font_res = font_map0["oblique"]
                    elif "bold" in font_name_lower:
                        font_res = font_map0["bold"]
                    else:
                        font_res = font_map0["normal"]
                        
                    x_pdf = float(origin[0])
                    y_pdf = 792.0 - float(w[3])
                    R = (color >> 16) & 255
                    G = (color >> 8) & 255
                    B = color & 255
                    escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                    
                    mcid_bytes = (
                        f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                        f"BT\n"
                        f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                        f"{font_res} {size:.2f} Tf\n"
                        f"0 Tr\n"
                        f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                        f"({escaped_text} ) Tj\n"
                        f"ET\n"
                        f"EMC\n"
                    ).encode('windows-1252', errors='replace')
                    stream_parts0.append(mcid_bytes)
                    
                if cell_kids:
                    cell_elem.K = cell_kids[0] if len(cell_kids) == 1 else pikepdf.Array(cell_kids)
            tr_elem.K = pikepdf.Array(tr_kids)
            
    table_elem0.K = pikepdf.Array(table_kids0)
    
    # Document kids on Page 0
    p0_ref0 = document_kids0[0]
    p1_ref0 = document_kids0[1]
    p2_ref0 = document_kids0[2]
    p54_ref0 = document_kids0[3]
    document_kids.extend([p0_ref0, p1_ref0, p2_ref0, table_ref0, p54_ref0])
    
    # Rebuild Page 0 contents
    contents_bytes0 = b""
    if isinstance(page0_pdf.obj.Contents, pikepdf.Array):
        for stream in page0_pdf.obj.Contents:
            contents_bytes0 += stream.read_bytes()
    else:
        contents_bytes0 += page0_pdf.obj.Contents.read_bytes()
    stripped_bytes0 = strip_text_objects(contents_bytes0)
    new_stream0 = b"".join(stream_parts0)
    page0_pdf.obj.Contents = pdf.make_stream(stripped_bytes0 + b"\n" + new_stream0)
    
    # Page 1 tagging
    print("Tagging Page 1...")
    page1_fitz = doc_fitz[1]
    page1_pdf = pdf.pages[1]
    font_map1 = build_font_map(page1_fitz)
    
    words1 = page1_fitz.get_text("words")
    dict1 = page1_fitz.get_text("dict")
    spans1 = []
    for b in dict1["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    spans1.append(s)
                    
    lines1 = []
    for w in words1:
        added = False
        for line in lines1:
            if abs(w[0] - line[0][0]) < 1.0:
                line.append(w)
                added = True
                break
        if not added:
            lines1.append([w])
    lines1.sort(key=lambda line: line[0][0])
    
    stream_parts1 = []
    page_struct_elems1 = all_page_struct_elems[1]
    document_kids1 = []
    
    table_elem1 = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=page1_pdf.obj,
        P=doc_ref
    )
    table_ref1 = pdf.make_indirect(table_elem1)
    table_kids1 = []
    
    for line_idx, line in enumerate(lines1):
        line.sort(key=lambda w: w[1], reverse=True)
        
        # Paragraph lines: (0, 1, 55)
        if line_idx in (0, 1, 55):
            p_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.P,
                Pg=page1_pdf.obj,
                P=doc_ref
            )
            p_ref = pdf.make_indirect(p_elem)
            document_kids1.append(p_ref)
            p_kids = []
            
            for w in line:
                mcid = len(page_struct_elems1)
                page_struct_elems1.append(p_ref)
                p_kids.append(mcid)
                
                span = get_matching_span(w, spans1)
                font_name = span["font"] if span else "Helvetica"
                size = span["size"] if span else 9.0
                color = span["color"] if span else 0
                origin = span["origin"] if span else (w[0], w[3])
                
                font_name_lower = font_name.lower()
                if "oblique" in font_name_lower or "italic" in font_name_lower:
                    font_res = font_map1["oblique"]
                elif "bold" in font_name_lower:
                    font_res = font_map1["bold"]
                else:
                    font_res = font_map1["normal"]
                    
                x_pdf = float(origin[0])
                y_pdf = 792.0 - float(w[3])
                R = (color >> 16) & 255
                G = (color >> 8) & 255
                B = color & 255
                escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                
                mcid_bytes = (
                    f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                    f"BT\n"
                    f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                    f"{font_res} {size:.2f} Tf\n"
                    f"0 Tr\n"
                    f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                    f"({escaped_text} ) Tj\n"
                    f"ET\n"
                    f"EMC\n"
                ).encode('windows-1252', errors='replace')
                stream_parts1.append(mcid_bytes)
                
            if p_kids:
                p_elem.K = p_kids[0] if len(p_kids) == 1 else pikepdf.Array(p_kids)
                
        # Table lines Page 1: 2..54
        else:
            tr_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TR,
                Pg=page1_pdf.obj,
                P=table_ref1
            )
            tr_ref = pdf.make_indirect(tr_elem)
            table_kids1.append(tr_ref)
            tr_kids = []
            
            columns = [[] for _ in range(9)]
            for w in line:
                span = get_matching_span(w, spans1)
                y_val = span["origin"][1] if (span and span["origin"]) else w[1]
                col_idx = get_col_idx(y_val)
                columns[col_idx].append((w, span))
                
            for col_idx in range(9):
                cell_tag = pikepdf.Name.TH if line_idx == 2 else pikepdf.Name.TD
                cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=cell_tag,
                    Pg=page1_pdf.obj,
                    P=tr_ref
                )
                cell_ref = pdf.make_indirect(cell_elem)
                tr_kids.append(cell_ref)
                cell_kids = []
                
                columns[col_idx].sort(key=lambda item: item[0][1], reverse=True)
                for w, span in columns[col_idx]:
                    mcid = len(page_struct_elems1)
                    page_struct_elems1.append(cell_ref)
                    cell_kids.append(mcid)
                    
                    font_name = span["font"] if span else "Helvetica"
                    size = span["size"] if span else 6.0
                    color = span["color"] if span else 0
                    origin = span["origin"] if span else (w[0], w[3])
                    
                    font_name_lower = font_name.lower()
                    if "oblique" in font_name_lower or "italic" in font_name_lower:
                        font_res = font_map1["oblique"]
                    elif "bold" in font_name_lower:
                        font_res = font_map1["bold"]
                    else:
                        font_res = font_map1["normal"]
                        
                    x_pdf = float(origin[0])
                    y_pdf = 792.0 - float(w[3])
                    R = (color >> 16) & 255
                    G = (color >> 8) & 255
                    B = color & 255
                    escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                    
                    mcid_bytes = (
                        f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                        f"BT\n"
                        f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                        f"{font_res} {size:.2f} Tf\n"
                        f"0 Tr\n"
                        f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                        f"({escaped_text} ) Tj\n"
                        f"ET\n"
                        f"EMC\n"
                    ).encode('windows-1252', errors='replace')
                    stream_parts1.append(mcid_bytes)
                    
                if cell_kids:
                    cell_elem.K = cell_kids[0] if len(cell_kids) == 1 else pikepdf.Array(cell_kids)
            tr_elem.K = pikepdf.Array(tr_kids)
            
    table_elem1.K = pikepdf.Array(table_kids1)
    
    p0_ref1 = document_kids1[0]
    p1_ref1 = document_kids1[1]
    p55_ref1 = document_kids1[2]
    document_kids.extend([p0_ref1, p1_ref1, table_ref1, p55_ref1])
    
    # Rebuild Page 1 contents
    contents_bytes1 = b""
    if isinstance(page1_pdf.obj.Contents, pikepdf.Array):
        for stream in page1_pdf.obj.Contents:
            contents_bytes1 += stream.read_bytes()
    else:
        contents_bytes1 += page1_pdf.obj.Contents.read_bytes()
    stripped_bytes1 = strip_text_objects(contents_bytes1)
    new_stream1 = b"".join(stream_parts1)
    page1_pdf.obj.Contents = pdf.make_stream(stripped_bytes1 + b"\n" + new_stream1)
    
    # Page 2 tagging
    print("Tagging Page 2...")
    page2_fitz = doc_fitz[2]
    page2_pdf = pdf.pages[2]
    font_map2 = build_font_map(page2_fitz)
    
    words2 = page2_fitz.get_text("words")
    dict2 = page2_fitz.get_text("dict")
    spans2 = []
    for b in dict2["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    spans2.append(s)
                    
    lines2 = []
    for w in words2:
        added = False
        for line in lines2:
            if abs(w[0] - line[0][0]) < 1.0:
                line.append(w)
                added = True
                break
        if not added:
            lines2.append([w])
    lines2.sort(key=lambda line: line[0][0])
    
    stream_parts2 = []
    page_struct_elems2 = all_page_struct_elems[2]
    document_kids2 = []
    
    table_elem2 = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=page2_pdf.obj,
        P=doc_ref
    )
    table_ref2 = pdf.make_indirect(table_elem2)
    table_kids2 = []
    
    for line_idx, line in enumerate(lines2):
        line.sort(key=lambda w: w[1], reverse=True)
        
        # Paragraph lines: (0, 1, 24, 25, 26, 27, 28)
        if line_idx in (0, 1, 24, 25, 26, 27, 28):
            p_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.P,
                Pg=page2_pdf.obj,
                P=doc_ref
            )
            p_ref = pdf.make_indirect(p_elem)
            document_kids2.append(p_ref)
            p_kids = []
            
            for w in line:
                mcid = len(page_struct_elems2)
                page_struct_elems2.append(p_ref)
                p_kids.append(mcid)
                
                span = get_matching_span(w, spans2)
                font_name = span["font"] if span else "Helvetica"
                size = span["size"] if span else 9.0
                color = span["color"] if span else 0
                origin = span["origin"] if span else (w[0], w[3])
                
                font_name_lower = font_name.lower()
                if "oblique" in font_name_lower or "italic" in font_name_lower:
                    font_res = font_map2["oblique"]
                elif "bold" in font_name_lower:
                    font_res = font_map2["bold"]
                else:
                    font_res = font_map2["normal"]
                    
                x_pdf = float(origin[0])
                y_pdf = 792.0 - float(w[3])
                R = (color >> 16) & 255
                G = (color >> 8) & 255
                B = color & 255
                escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                
                mcid_bytes = (
                    f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                    f"BT\n"
                    f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                    f"{font_res} {size:.2f} Tf\n"
                    f"0 Tr\n"
                    f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                    f"({escaped_text} ) Tj\n"
                    f"ET\n"
                    f"EMC\n"
                ).encode('windows-1252', errors='replace')
                stream_parts2.append(mcid_bytes)
                
            if p_kids:
                p_elem.K = p_kids[0] if len(p_kids) == 1 else pikepdf.Array(p_kids)
                
        # Table lines Page 2: 2..23
        else:
            tr_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TR,
                Pg=page2_pdf.obj,
                P=table_ref2
            )
            tr_ref = pdf.make_indirect(tr_elem)
            table_kids2.append(tr_ref)
            tr_kids = []
            
            columns = [[] for _ in range(9)]
            for w in line:
                span = get_matching_span(w, spans2)
                y_val = span["origin"][1] if (span and span["origin"]) else w[1]
                col_idx = get_col_idx(y_val)
                columns[col_idx].append((w, span))
                
            for col_idx in range(9):
                cell_tag = pikepdf.Name.TH if line_idx == 2 else pikepdf.Name.TD
                cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=cell_tag,
                    Pg=page2_pdf.obj,
                    P=tr_ref
                )
                cell_ref = pdf.make_indirect(cell_elem)
                tr_kids.append(cell_ref)
                cell_kids = []
                
                columns[col_idx].sort(key=lambda item: item[0][1], reverse=True)
                for w, span in columns[col_idx]:
                    mcid = len(page_struct_elems2)
                    page_struct_elems2.append(cell_ref)
                    cell_kids.append(mcid)
                    
                    font_name = span["font"] if span else "Helvetica"
                    size = span["size"] if span else 6.0
                    color = span["color"] if span else 0
                    origin = span["origin"] if span else (w[0], w[3])
                    
                    font_name_lower = font_name.lower()
                    if "oblique" in font_name_lower or "italic" in font_name_lower:
                        font_res = font_map2["oblique"]
                    elif "bold" in font_name_lower:
                        font_res = font_map2["bold"]
                    else:
                        font_res = font_map2["normal"]
                        
                    x_pdf = float(origin[0])
                    y_pdf = 792.0 - float(w[3])
                    R = (color >> 16) & 255
                    G = (color >> 8) & 255
                    B = color & 255
                    escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                    
                    mcid_bytes = (
                        f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                        f"BT\n"
                        f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                        f"{font_res} {size:.2f} Tf\n"
                        f"0 Tr\n"
                        f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                        f"({escaped_text} ) Tj\n"
                        f"ET\n"
                        f"EMC\n"
                    ).encode('windows-1252', errors='replace')
                    stream_parts2.append(mcid_bytes)
                    
                if cell_kids:
                    cell_elem.K = cell_kids[0] if len(cell_kids) == 1 else pikepdf.Array(cell_kids)
            tr_elem.K = pikepdf.Array(tr_kids)
            
    table_elem2.K = pikepdf.Array(table_kids2)
    
    p0_ref2 = document_kids2[0]
    p1_ref2 = document_kids2[1]
    p24_ref2 = document_kids2[2]
    p25_ref2 = document_kids2[3]
    p26_ref2 = document_kids2[4]
    p27_ref2 = document_kids2[5]
    p28_ref2 = document_kids2[6]
    document_kids.extend([p0_ref2, p1_ref2, table_ref2, p24_ref2, p25_ref2, p26_ref2, p27_ref2, p28_ref2])
    
    # Rebuild Page 2 contents
    contents_bytes2 = b""
    if isinstance(page2_pdf.obj.Contents, pikepdf.Array):
        for stream in page2_pdf.obj.Contents:
            contents_bytes2 += stream.read_bytes()
    else:
        contents_bytes2 += page2_pdf.obj.Contents.read_bytes()
    stripped_bytes2 = strip_text_objects(contents_bytes2)
    new_stream2 = b"".join(stream_parts2)
    page2_pdf.obj.Contents = pdf.make_stream(stripped_bytes2 + b"\n" + new_stream2)
    
    # Link doc kids to doc elem
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Build ParentTree
    parent_tree_nums = pikepdf.Array()
    parent_tree_nums.append(0)
    parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[0])))
    parent_tree_nums.append(1)
    parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[1])))
    parent_tree_nums.append(2)
    parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[2])))
    
    parent_tree = pikepdf.Dictionary(
        Nums=parent_tree_nums
    )
    
    struct_tree_root = pikepdf.Dictionary(
        Type=pikepdf.Name.StructTreeRoot,
        RoleMap=pikepdf.Dictionary(),
        K=doc_ref,
        ParentTree=pdf.make_indirect(parent_tree)
    )
    struct_tree_root_ref = pdf.make_indirect(struct_tree_root)
    doc_elem.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    pdf.save(output_path)
    print(f"Successfully tagged multi-page PDF saved to: {output_path}")
    
    doc_fitz.close()
    pdf.close()
    
    # Render all 3 pages to PNG for visual inspection
    doc_png = fitz.open(output_path)
    for p_idx in range(3):
        png_path = output_path.replace(".pdf", f"_page_{p_idx}.png")
        pix = doc_png[p_idx].get_pixmap()
        pix.save(png_path)
        print(f"Rendered page {p_idx} to image: {png_path}")
    doc_png.close()

if __name__ == '__main__':
    main()
