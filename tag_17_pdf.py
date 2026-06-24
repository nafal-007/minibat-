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
    if y > 650: return 0
    elif 530 <= y <= 650: return 1
    elif 450 <= y <= 530: return 2
    elif 380 <= y <= 450: return 3
    elif 320 <= y <= 380: return 4
    elif 260 <= y <= 320: return 5
    elif 200 <= y <= 260: return 6
    elif 140 <= y <= 200: return 7
    elif 60 <= y <= 140: return 8
    else: return 9

def main():
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\17_original.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\17_tagged.pdf"
    png_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\17_tagged.png"
    
    # 1. Extract words and spans from page using fitz
    doc_fitz = fitz.open(input_path)
    page_fitz = doc_fitz[0]
    native_words = page_fitz.get_text("words")
    print(f"Extracted {len(native_words)} words from Page 0.")
    
    text_dict = page_fitz.get_text("dict")
    spans = []
    for b in text_dict["blocks"]:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    spans.append(s)
    print(f"Extracted {len(spans)} styling spans from Page 0.")
    
    # Group words by X coordinate with 1.0 unit tolerance
    lines = []
    for w in native_words:
        added = False
        for line in lines:
            if abs(w[0] - line[0][0]) < 1.0:
                line.append(w)
                added = True
                break
        if not added:
            lines.append([w])
            
    # Sort lines by X coordinate ascending (top to bottom physically)
    lines.sort(key=lambda line: line[0][0])
    print(f"Grouped into {len(lines)} horizontal lines.")
    
    # 2. Open PDF with pikepdf
    pdf = pikepdf.Pdf.open(input_path)
    page = pdf.pages[0]
    page.obj.StructParents = 0
    
    # State for content stream and logical structure tree
    stream_parts = []
    page_struct_elems = []
    
    # StructTreeRoot & Document Root element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    # Create Table element
    table_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=page.obj,
        P=doc_ref
    )
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    # Process lines
    for line_idx, line in enumerate(lines):
        # Sort words in line by Y coordinate descending (left to right physically)
        line.sort(key=lambda w: w[1], reverse=True)
        
        # Line 0, 1, 49, 50: Paragraphs outside the Table
        if line_idx in (0, 1, 49, 50):
            p_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.P,
                Pg=page.obj,
                P=doc_ref
            )
            p_ref = pdf.make_indirect(p_elem)
            document_kids.append(p_ref)
            p_kids = []
            
            for w in line:
                mcid = len(page_struct_elems)
                page_struct_elems.append(p_ref)
                p_kids.append(mcid)
                
                # Retrieve style
                span = get_matching_span(w, spans)
                font_name = span["font"] if span else "Helvetica"
                size = span["size"] if span else 9.0
                color = span["color"] if span else 0
                origin = span["origin"] if span else (w[0], w[3])
                
                font_name_lower = font_name.lower()
                if "symbol" in font_name_lower:
                    font_res = "/T1_1"
                elif "oblique" in font_name_lower or "italic" in font_name_lower:
                    font_res = "/T1_2"
                elif "bold" in font_name_lower:
                    font_res = "/T1_3"
                else:
                    font_res = "/T1_0"
                
                x_pdf = float(origin[0])
                y_pdf = 792.0 - float(w[3])
                
                R = (color >> 16) & 255
                G = (color >> 8) & 255
                B = color & 255
                
                escaped_text = w[4]
                if font_res == "/T1_1":
                    escaped_text = escaped_text.replace("≠", "\xb9")
                escaped_text = escaped_text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                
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
                stream_parts.append(mcid_bytes)
                
            if p_kids:
                p_elem.K = p_kids[0] if len(p_kids) == 1 else pikepdf.Array(p_kids)
                
        # Lines 2 to 48: Table Rows
        else:
            tr_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TR,
                Pg=page.obj,
                P=table_ref
            )
            tr_ref = pdf.make_indirect(tr_elem)
            table_kids.append(tr_ref)
            tr_kids = []
            
            # Group words in line into 10 columns
            columns = [[] for _ in range(10)]
            for w in line:
                span = get_matching_span(w, spans)
                y_val = span["origin"][1] if (span and span["origin"]) else w[1]
                col_idx = get_col_idx(y_val)
                columns[col_idx].append((w, span))
                
            # Render each column cell
            for col_idx in range(10):
                cell_tag = pikepdf.Name.TH if line_idx < 5 else pikepdf.Name.TD
                cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=cell_tag,
                    Pg=page.obj,
                    P=tr_ref
                )
                cell_ref = pdf.make_indirect(cell_elem)
                tr_kids.append(cell_ref)
                cell_kids = []
                
                # Sort words in column by Y coordinate descending (left to right physically)
                columns[col_idx].sort(key=lambda item: item[0][1], reverse=True)
                
                for w, span in columns[col_idx]:
                    mcid = len(page_struct_elems)
                    page_struct_elems.append(cell_ref)
                    cell_kids.append(mcid)
                    
                    font_name = span["font"] if span else "Helvetica"
                    size = span["size"] if span else 6.0
                    color = span["color"] if span else 0
                    origin = span["origin"] if span else (w[0], w[3])
                    
                    font_name_lower = font_name.lower()
                    if "symbol" in font_name_lower:
                        font_res = "/T1_1"
                    elif "oblique" in font_name_lower or "italic" in font_name_lower:
                        font_res = "/T1_2"
                    elif "bold" in font_name_lower:
                        font_res = "/T1_3"
                    else:
                        font_res = "/T1_0"
                    
                    x_pdf = float(origin[0])
                    y_pdf = 792.0 - float(w[3])
                    
                    R = (color >> 16) & 255
                    G = (color >> 8) & 255
                    B = color & 255
                    
                    escaped_text = w[4]
                    if font_res == "/T1_1":
                        escaped_text = escaped_text.replace("≠", "\xb9")
                    escaped_text = escaped_text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                    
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
                    stream_parts.append(mcid_bytes)
                    
                if cell_kids:
                    cell_elem.K = cell_kids[0] if len(cell_kids) == 1 else pikepdf.Array(cell_kids)
                    
            tr_elem.K = pikepdf.Array(tr_kids)
            
    table_elem.K = pikepdf.Array(table_kids)
    
    # Rebuild document kids to include paragraphs and table in order
    p0_ref = document_kids[0]
    p1_ref = document_kids[1]
    p49_ref = document_kids[2]
    p50_ref = document_kids[3]
    
    doc_elem.K = pikepdf.Array([p0_ref, p1_ref, table_ref, p49_ref, p50_ref])
    
    # Build ParentTree
    parent_tree_nums = pikepdf.Array()
    parent_tree_nums.append(0)
    parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(page_struct_elems)))
    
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
    
    # Process page contents (remove old text layout, append new)
    contents_bytes = b""
    if isinstance(page.obj.Contents, pikepdf.Array):
        for stream in page.obj.Contents:
            contents_bytes += stream.read_bytes()
    else:
        contents_bytes += page.obj.Contents.read_bytes()
        
    stripped_bytes = strip_text_objects(contents_bytes)
    new_stream_bytes = b"".join(stream_parts)
    
    page.obj.Contents = pdf.make_stream(stripped_bytes + b"\n" + new_stream_bytes)
    
    # Save tagged file
    pdf.save(output_path)
    print(f"Successfully tagged PDF saved to: {output_path}")
    
    doc_fitz.close()
    pdf.close()
    
    # 3. Render tagged PDF page to PNG for visual inspection
    doc_png = fitz.open(output_path)
    pix = doc_png[0].get_pixmap()
    pix.save(png_path)
    doc_png.close()
    print(f"Rendered tagged PDF page to image: {png_path}")

if __name__ == '__main__':
    main()
