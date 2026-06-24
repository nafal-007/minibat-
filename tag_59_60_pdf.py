import fitz
import pikepdf
import os
import shutil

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
    if y >= 715.0: return 0
    elif 650.0 <= y < 715.0: return 1
    elif 500.0 <= y < 650.0: return 2
    elif 460.0 <= y < 500.0: return 3
    elif 420.0 <= y < 460.0: return 4
    elif 390.0 <= y < 420.0: return 5
    elif 350.0 <= y < 390.0: return 6
    elif 315.0 <= y < 350.0: return 7
    elif 285.0 <= y < 315.0: return 8
    elif 230.0 <= y < 285.0: return 9
    elif 160.0 <= y < 230.0: return 10
    elif 90.0 <= y < 160.0: return 11
    elif 50.0 <= y < 90.0: return 12
    else: return 13

def get_font_res(font_name, p_idx):
    fn_lower = font_name.lower()
    if "bold" in fn_lower:
        return "/T1_2"
    elif "oblique" in fn_lower or "italic" in fn_lower:
        return "/T1_1"
    else:
        return "/T1_0"

def main():
    orig_path = r"new pdf\59-60.pdf"
    backup_path = r"new pdf\59-60_original.pdf"
    tagged_path = r"new pdf\59-60_tagged.pdf"
    
    # Backup original file if not already backed up
    if not os.path.exists(backup_path):
        shutil.copy(orig_path, backup_path)
        print(f"Backed up original file to: {backup_path}")
        
    doc_fitz = fitz.open(backup_path)
    pdf = pikepdf.Pdf.open(backup_path)
    total_pages = len(pdf.pages)
    
    # Retrieve or create Document root struct element
    if '/StructTreeRoot' in pdf.Root and '/K' in pdf.Root.StructTreeRoot:
        doc_elem = pdf.Root.StructTreeRoot.K
        doc_ref = pdf.make_indirect(doc_elem)
    else:
        doc_elem = pikepdf.Dictionary(
            Type=pikepdf.Name.StructElem,
            S=pikepdf.Name.Document
        )
        doc_ref = pdf.make_indirect(doc_elem)
        
    # Create the single Table StructElem
    table_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=pdf.pages[0].obj,
        P=doc_ref
    )
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    all_page_struct_elems = [[] for _ in range(total_pages)]
    
    # Page table configurations:
    # Page 0: 54 rows (Row 0: headers, Rows 1-53: data)
    # Page 1: 52 rows (Row 0: headers, Rows 1-51: data)
    page_table_rows = [54, 52]
    
    # Dict to map (p_idx, row_idx, col_idx) to cell_ref StructElem
    cell_refs_map = {}
    cell_kids_map = {}
    
    # 1. Pre-create the logical structure elements for the table rows and cells page by page
    for p_idx in range(total_pages):
        page_pdf = pdf.pages[p_idx]
        num_rows = page_table_rows[p_idx]
        
        for r in range(num_rows):
            tr_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.TR,
                Pg=page_pdf.obj,
                P=table_ref
            )
            tr_ref = pdf.make_indirect(tr_elem)
            table_kids.append(tr_ref)
            tr_kids = []
            
            for c in range(14):
                cell_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TD,
                    Pg=page_pdf.obj,
                    P=tr_ref
                )
                cell_ref = pdf.make_indirect(cell_elem)
                tr_kids.append(cell_ref)
                
                cell_refs_map[(p_idx, r, c)] = cell_ref
                cell_kids_map[(p_idx, r, c)] = []
                
            tr_elem.K = pikepdf.Array(tr_kids)
            
    table_elem.K = pikepdf.Array(table_kids)
    doc_elem.K = pikepdf.Array([table_ref])
    
    # 2. Tag and process all pages
    for p_idx in range(total_pages):
        page_fitz = doc_fitz[p_idx]
        page_pdf = pdf.pages[p_idx]
        page_pdf.obj.StructParents = p_idx
        
        words = page_fitz.get_text("words")
        text_dict = page_fitz.get_text("dict")
        spans = []
        for b in text_dict["blocks"]:
            if "lines" in b:
                for l in b["lines"]:
                    for s in l["spans"]:
                        spans.append(s)
                        
        print(f"Processing Page {p_idx}: {len(words)} words, {len(spans)} styling spans.")
        
        # Group words by X coordinate with 1.0 unit tolerance
        lines = []
        for w in words:
            added = False
            for line in lines:
                if abs(w[0] - line[0][0]) < 1.0:
                    line.append(w)
                    added = True
                    break
            if not added:
                lines.append([w])
        
        lines.sort(key=lambda line: line[0][0])
        print(f"  Page {p_idx} has {len(lines)} X-grouped lines.")
        
        # Determine logical targets for words
        word_targets = {}
        
        for line_idx, line in enumerate(lines):
            line.sort(key=lambda w: w[1], reverse=True)
            
            is_table_row = False
            target_row_idx = -1
            
            # Check line type based on page index
            if line_idx in (0, 1):
                # Page header paragraphs
                pass
            elif line_idx in (2, 3, 4):
                # Table headers (grouped into row 0)
                is_table_row = True
                target_row_idx = 0
            elif line_idx == len(lines) - 1:
                # Page footer pagination line
                pass
            else:
                is_table_row = True
                target_row_idx = line_idx - 4  # Shift because rows 2,3,4 are mapped to row 0
                
            for w in line:
                if is_table_row:
                    col_idx = get_col_idx(w[1])
                    cell_ref = cell_refs_map[(p_idx, target_row_idx, col_idx)]
                    kids_list = cell_kids_map[(p_idx, target_row_idx, col_idx)]
                    word_targets[w] = {"ref": cell_ref, "kids": kids_list}
                else:
                    word_targets[w] = {"ref": "Artifact", "kids": None}
                    
        # 3. Strip text and rewrite content stream for the page
        stream_parts = []
        page_struct_elems = all_page_struct_elems[p_idx]
        
        for w in words:
            span = get_matching_span(w, spans)
            font_name = span["font"] if span else "Helvetica"
            size = span["size"] if span else 9.0
            color = span["color"] if span else 0
            
            font_res = get_font_res(font_name, p_idx)
            
            # Using the new coordinate mapping formula
            if span and span["origin"] and span["bbox"]:
                dx = span["bbox"][2] - span["origin"][0]
                dy = span["bbox"][3] - span["origin"][1]
                word_origin_x = w[2] - dx
                word_origin_y = w[3] - dy
            else:
                word_origin_x = w[0]
                word_origin_y = w[3]
                
            x_pdf = word_origin_x
            y_pdf = 792.0 - word_origin_y
            
            R = (color >> 16) & 255
            G = (color >> 8) & 255
            B = color & 255
            
            escaped_text = w[4].replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
            
            target = word_targets[w]
            target_ref = target["ref"]
            kids_list = target["kids"]
            
            if target_ref == "Artifact":
                mcid_bytes = (
                    f"/Artifact <<\n  /Type /Pagination\n>> BDC\n"
                    f"BT\n"
                    f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                    f"{font_res} {size:.2f} Tf\n"
                    f"0 Tr\n"
                    f"0 1 -1 0 {x_pdf:.4f} {y_pdf:.4f} Tm\n"
                    f"({escaped_text}) Tj\n"
                    f"ET\n"
                    f"EMC\n"
                ).encode('windows-1252', errors='replace')
            else:
                mcid = len(page_struct_elems)
                page_struct_elems.append(target_ref)
                kids_list.append(mcid)
                
                mcid_bytes = (
                    f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                    f"BT\n"
                    f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                    f"{font_res} {size:.2f} Tf\n"
                    f"0 Tr\n"
                    f"0 1 -1 0 {x_pdf:.4f} {y_pdf:.4f} Tm\n"
                    f"({escaped_text}) Tj\n"
                    f"ET\n"
                    f"EMC\n"
                ).encode('windows-1252', errors='replace')
            stream_parts.append(mcid_bytes)
            
        contents_bytes = b""
        if isinstance(page_pdf.obj.Contents, pikepdf.Array):
            for stream in page_pdf.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page_pdf.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        new_stream_bytes = b"".join(stream_parts)
        
        page_pdf.obj.Contents = pdf.make_stream(stripped_bytes + b"\n" + new_stream_bytes)
        print(f"  Page {p_idx}: Content stream successfully rewritten with {len(page_struct_elems)} logical elements.")
        
    # 4. Link children MCIDs to TD cells
    for p_idx in range(total_pages):
        num_rows = page_table_rows[p_idx]
        for r in range(num_rows):
            for c in range(14):
                cell_ref = cell_refs_map[(p_idx, r, c)]
                kids = cell_kids_map[(p_idx, r, c)]
                if kids:
                    cell_ref.K = kids[0] if len(kids) == 1 else pikepdf.Array(kids)
                    
    # 5. Build ParentTree
    parent_tree_nums = pikepdf.Array()
    for p_idx in range(total_pages):
        parent_tree_nums.append(p_idx)
        parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[p_idx])))
        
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
    doc_ref.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Save the tagged PDF
    pdf.save(tagged_path)
    print(f"SUCCESS: Tagged PDF saved to: {tagged_path}")
    
    doc_fitz.close()
    pdf.close()
    
    # Overwrite source path with tagged version
    shutil.copy(tagged_path, orig_path)
    print(f"SUCCESS: Overwrote source path {orig_path} with tagged version.")

if __name__ == '__main__':
    main()
