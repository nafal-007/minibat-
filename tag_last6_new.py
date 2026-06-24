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
    if y >= 640.0: return 0
    elif 580.0 <= y < 640.0: return 1
    elif 520.0 <= y < 580.0: return 2
    elif 465.0 <= y < 520.0: return 3
    elif 415.0 <= y < 465.0: return 4
    elif 360.0 <= y < 415.0: return 5
    elif 310.0 <= y < 360.0: return 6
    elif 235.0 <= y < 310.0: return 7
    elif 185.0 <= y < 235.0: return 8
    elif 135.0 <= y < 185.0: return 9
    elif 70.0 <= y < 135.0: return 10
    else: return 11

def get_font_res(font_name, p_idx):
    fn_lower = font_name.lower()
    if p_idx in (0, 1, 2):
        if "oblique" in fn_lower or "italic" in fn_lower:
            return "/F2"
        else:
            return "/F1"
    elif p_idx == 3:
        if "bold" in fn_lower:
            return "/F3"
        elif "oblique" in fn_lower or "italic" in fn_lower:
            return "/F2"
        else:
            return "/F1"
    elif p_idx == 4:
        return "/F1"
    elif p_idx == 5:
        if "bold" in fn_lower:
            return "/TT1"
        elif "arial" in fn_lower:
            return "/TT3"
        else:
            return "/TT2"

def main():
    orig_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\LAST 6.pdf"
    backup_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\LAST 6_original.pdf"
    tagged_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\LAST 6_tagged.pdf"
    
    # Backup original file if not already backed up
    if not os.path.exists(backup_path):
        shutil.copy(orig_path, backup_path)
        print(f"Backed up original file to: {backup_path}")
        
    doc_fitz = fitz.open(backup_path)
    pdf = pikepdf.Pdf.open(backup_path)
    total_pages = len(pdf.pages)
    
    # Retrieve the Document struct element (root element)
    doc_elem = pdf.Root.StructTreeRoot.K
    doc_ref = pdf.make_indirect(doc_elem)
    
    # Create the single Table StructElem
    table_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Table,
        Pg=pdf.pages[0].obj,  # Set primary page
        P=doc_ref
    )
    table_ref = pdf.make_indirect(table_elem)
    table_kids = []
    
    all_page_struct_elems = [[] for _ in range(total_pages)]
    
    # We will build cells dict for row & col mapping on pages 0, 1, 2, 3
    # Page table configurations:
    # Page 0: 65 rows (Row 0: header, Rows 1-64: data)
    # Page 1: 65 rows (Row 0: header, Rows 1-64: data)
    # Page 2: 65 rows (Row 0: header, Rows 1-64: data)
    # Page 3: 46 rows (Row 0: header, Rows 1-42: data, Rows 43-45: totals)
    page_table_rows = [65, 65, 65, 46]
    
    # Dict to map (p_idx, row_idx, col_idx) to cell_ref StructElem
    cell_refs_map = {}
    cell_kids_map = {}
    
    # 1. Pre-create the logical structure elements for the table rows and cells page by page
    for p_idx in range(4):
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
            
            for c in range(12):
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
        if p_idx not in (0, 1, 2, 3):
            print(f"Skipping Page {p_idx} content rewriting (no table elements).")
            continue
            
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
        
        # Determine logical targets for words
        word_targets = {}
        
        if p_idx in (0, 1, 2, 3):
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
            
            # Map lines to row indices in the table
            for line_idx, line in enumerate(lines):
                line.sort(key=lambda w: w[1], reverse=True)
                
                is_table_row = False
                target_row_idx = -1
                
                # Check line type based on page index
                if line_idx in (0, 1):
                    # Page header paragraphs
                    pass
                elif line_idx in (2, 3, 4):
                    # Table headers
                    is_table_row = True
                    target_row_idx = 0  # Grouped to row 0
                else:
                    # Check footer pagination lines
                    is_footer = False
                    if p_idx in (0, 1, 2) and line_idx == len(lines) - 1:
                        is_footer = True
                    elif p_idx == 3:
                        if line_idx == len(lines) - 1: # page number
                            is_footer = True
                        elif line_idx == len(lines) - 2: # footnote paragraph
                            is_footer = True
                            
                    if is_footer:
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
        else:
            # Page 4 and 5 are completely Artifacts
            for w in words:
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
            x_pdf = 792.0 - float(w[3])
            y_pdf = 612.0 - float(span["origin"][0]) if (span and span["origin"]) else 612.0 - float(w[0])
            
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
                    f"1 0 0 1 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                    f"({escaped_text} ) Tj\n"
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
                    f"1 0 0 1 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                    f"({escaped_text} ) Tj\n"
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
    for p_idx in range(4):
        num_rows = page_table_rows[p_idx]
        for r in range(num_rows):
            for c in range(12):
                cell_ref = cell_refs_map[(p_idx, r, c)]
                kids = cell_kids_map[(p_idx, r, c)]
                if kids:
                    cell_ref.K = kids[0] if len(kids) == 1 else pikepdf.Array(kids)
                    
    # 5. Build ParentTree
    parent_tree_nums = pikepdf.Array()
    for p_idx in (0, 1, 2, 3):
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
    doc_elem.P = struct_tree_root_ref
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

if __name__ == '__main__':
    main()
