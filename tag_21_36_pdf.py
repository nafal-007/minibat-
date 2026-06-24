import fitz
import pikepdf
import sys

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
    if y > 720: return 0
    elif 660 <= y <= 720: return 1
    elif 620 <= y <= 660: return 2
    elif 590 <= y <= 620: return 3
    elif 550 <= y <= 590: return 4
    elif 510 <= y <= 550: return 5
    elif 450 <= y <= 510: return 6
    elif 400 <= y <= 450: return 7
    elif 350 <= y <= 400: return 8
    elif 290 <= y <= 350: return 9
    elif 220 <= y <= 290: return 10
    elif 150 <= y <= 220: return 11
    elif 75 <= y <= 150: return 12
    else: return 13

def build_font_map(page_fitz):
    fonts = page_fitz.get_fonts()
    font_map = {}
    for f in fonts:
        xref, ext, ftype, name, res_name, encoding = f
        font_map[name] = "/" + res_name
    return font_map

def get_font_res(span_font, font_map):
    if span_font in font_map:
        return font_map[span_font]
    # case-insensitive match
    for name, res in font_map.items():
        if span_font.lower() in name.lower() or name.lower() in span_font.lower():
            return res
    # fallback style match
    for name, res in font_map.items():
        if "oblique" in name.lower() or "italic" in name.lower():
            if "oblique" in span_font.lower() or "italic" in span_font.lower():
                return res
        if "bold" in name.lower():
            if "bold" in span_font.lower():
                return res
    return list(font_map.values())[0] if font_map else "/T1_0"

PAGE_CONFIG = {
    0: {
        "p_lines": {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 33, 42},
        "th_lines": {20, 21, 22, 34, 35, 36},
        "invisible_lines": {2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18}
    },
    1: {
        "p_lines": {0, 1, 13, 49, 58},
        "th_lines": {2, 3, 4, 14, 15, 16, 50, 51, 52},
        "invisible_lines": set()
    },
    2: {
        "p_lines": {0, 1, 9, 63},
        "th_lines": {2, 3, 4, 10, 11, 12},
        "invisible_lines": set()
    },
    3: {
        "p_lines": {0, 1, 47, 56},
        "th_lines": {2, 3, 4, 48, 49, 50},
        "invisible_lines": set()
    },
    4: {
        "p_lines": {0, 1, 9, 20, 28, 36, 46, 54},
        "th_lines": {2, 3, 4, 10, 11, 12, 21, 22, 23, 29, 30, 31, 37, 38, 39, 47, 48, 49},
        "invisible_lines": set()
    },
    5: {
        "p_lines": {0, 1, 2, 10, 18, 26, 32, 33},
        "th_lines": {3, 4, 5, 11, 12, 13, 19, 20, 21, 27, 28, 29},
        "invisible_lines": set()
    },
    6: {
        "p_lines": {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 42, 43},
        "th_lines": {14, 15, 16, 17},
        "invisible_lines": {2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}
    },
    7: {
        "p_lines": {0, 1, 16, 66},
        "th_lines": {2, 3, 4, 5, 17, 18, 19, 20},
        "invisible_lines": set()
    },
    8: {
        "p_lines": {0, 1, 9, 26, 40, 51, 59},
        "th_lines": {2, 3, 4, 5, 10, 11, 12, 13, 27, 28, 29, 30, 41, 42, 43, 44, 52, 53, 54, 55},
        "invisible_lines": set()
    },
    9: {
        "p_lines": {0, 1, 9, 65},
        "th_lines": {2, 3, 4, 5, 10, 11, 12, 13},
        "invisible_lines": set()
    },
    10: {
        "p_lines": {0, 1, 69},
        "th_lines": {2, 3, 4, 5},
        "invisible_lines": set()
    },
    11: {
        "p_lines": {0, 1, 24, 32, 33},
        "th_lines": {2, 3, 4, 5, 25, 26, 27, 28},
        "invisible_lines": set()
    },
    12: {
        "p_lines": {0, 1, 69},
        "th_lines": {2, 3, 4},
        "invisible_lines": set()
    },
    13: {
        "p_lines": {0, 1, 69},
        "th_lines": {2, 3, 4},
        "invisible_lines": set()
    },
    14: {
        "p_lines": {0, 1, 69},
        "th_lines": {2, 3, 4},
        "invisible_lines": set()
    },
    15: {
        "p_lines": {0, 1, 69},
        "th_lines": {2, 3, 4},
        "invisible_lines": set()
    }
}

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\21-36_original.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\21-36_tagged.pdf"
    
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Root Document structure element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    # StructParents list per page
    all_page_struct_elems = [[] for _ in range(16)]
    
    # Mark pages with StructParents
    for p_idx in range(16):
        pdf.pages[p_idx].obj.StructParents = p_idx
        
    for p_idx in range(16):
        print(f"Tagging Page {p_idx}...")
        page_fitz = doc_fitz[p_idx]
        page_pdf = pdf.pages[p_idx]
        
        font_map = build_font_map(page_fitz)
        config = PAGE_CONFIG[p_idx]
        p_lines = config["p_lines"]
        th_lines = config["th_lines"]
        
        words = page_fitz.get_text("words")
        text_dict = page_fitz.get_text("dict")
        
        spans = []
        for b in text_dict["blocks"]:
            if "lines" in b:
                for l in b["lines"]:
                    for s in l["spans"]:
                        spans.append(s)
                        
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
        
        stream_parts = []
        page_struct_elems = all_page_struct_elems[p_idx]
        
        current_table_ref = None
        table_kids = []
        
        for line_idx, line in enumerate(lines):
            line.sort(key=lambda w: w[1], reverse=True)
            
            # 1. Paragraph
            if line_idx in p_lines:
                if current_table_ref is not None:
                    # Close current table
                    current_table_ref.K = pikepdf.Array(table_kids)
                    current_table_ref = None
                    table_kids = []
                    
                for w in line:
                    span = get_matching_span(w, spans)
                    font_name = span["font"] if span else "Helvetica"
                    size = span["size"] if span else 9.0
                    color = span["color"] if span else 0
                    origin = span["origin"] if span else (w[0], w[3])
                    
                    font_res = get_font_res(font_name, font_map)
                    x_pdf = float(origin[0])
                    y_pdf = 792.0 - float(w[3])
                    
                    R = (color >> 16) & 255
                    G = (color >> 8) & 255
                    B = color & 255
                    
                    escaped_text = w[4]
                    if "symbol" in font_name.lower():
                        escaped_text = escaped_text.replace("≠", "\xb9")
                    escaped_text = escaped_text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                    
                    invisible_lines = config.get("invisible_lines", set())
                    tr_mode = "3" if line_idx in invisible_lines else "0"
                    
                    mcid_bytes = (
                        f"BT\n"
                        f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                        f"{font_res} {size:.2f} Tf\n"
                        f"{tr_mode} Tr\n"
                        f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                        f"({escaped_text} ) Tj\n"
                        f"ET\n"
                    ).encode('windows-1252', errors='replace')
                    stream_parts.append(mcid_bytes)
                    
            # 2. Table Row (TH or TD)
            else:
                if current_table_ref is None:
                    # Open new table
                    table_elem = pikepdf.Dictionary(
                        Type=pikepdf.Name.StructElem,
                        S=pikepdf.Name.Table,
                        Pg=page_pdf.obj,
                        P=doc_ref
                    )
                    current_table_ref = pdf.make_indirect(table_elem)
                    document_kids.append(current_table_ref)
                    table_kids = []
                    
                tr_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TR,
                    Pg=page_pdf.obj,
                    P=current_table_ref
                )
                tr_ref = pdf.make_indirect(tr_elem)
                table_kids.append(tr_ref)
                tr_kids = []
                
                # Group words in line into 14 columns
                columns = [[] for _ in range(14)]
                for w in line:
                    span = get_matching_span(w, spans)
                    y_val = span["origin"][1] if (span and span["origin"]) else w[1]
                    col_idx = get_col_idx(y_val)
                    columns[col_idx].append((w, span))
                    
                for col_idx in range(14):
                    cell_tag = pikepdf.Name.TH if line_idx in th_lines else pikepdf.Name.TD
                    cell_elem = pikepdf.Dictionary(
                        Type=pikepdf.Name.StructElem,
                        S=cell_tag,
                        Pg=page_pdf.obj,
                        P=tr_ref
                    )
                    cell_ref = pdf.make_indirect(cell_elem)
                    tr_kids.append(cell_ref)
                    cell_kids = []
                    
                    columns[col_idx].sort(key=lambda item: item[0][1], reverse=True)
                    for w, span in columns[col_idx]:
                        mcid = len(page_struct_elems)
                        page_struct_elems.append(cell_ref)
                        cell_kids.append(mcid)
                        
                        font_name = span["font"] if span else "Helvetica"
                        size = span["size"] if span else 6.0
                        color = span["color"] if span else 0
                        origin = span["origin"] if span else (w[0], w[3])
                        
                        font_res = get_font_res(font_name, font_map)
                        x_pdf = float(origin[0])
                        y_pdf = 792.0 - float(w[3])
                        
                        R = (color >> 16) & 255
                        G = (color >> 8) & 255
                        B = color & 255
                        
                        escaped_text = w[4]
                        if "symbol" in font_name.lower():
                            escaped_text = escaped_text.replace("≠", "\xb9")
                        escaped_text = escaped_text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
                        
                        mcid_bytes = (
                            f"/Span <<\n  /MCID {mcid}\n>> BDC\n"
                            f"q\n"
                            f"BT\n"
                            f"{R/255.0:.3f} {G/255.0:.3f} {B/255.0:.3f} rg\n"
                            f"{font_res} {size:.2f} Tf\n"
                            f"0 Tr\n"
                            f"0 1 -1 0 {x_pdf:.2f} {y_pdf:.2f} Tm\n"
                            f"({escaped_text} ) Tj\n"
                            f"ET\n"
                            f"Q\n"
                            f"EMC\n"
                        ).encode('windows-1252', errors='replace')
                        stream_parts.append(mcid_bytes)
                        
                    if cell_kids:
                        cell_elem.K = cell_kids[0] if len(cell_kids) == 1 else pikepdf.Array(cell_kids)
                        
                tr_elem.K = pikepdf.Array(tr_kids)
                
        # Close any open table at the end of the page
        if current_table_ref is not None:
            current_table_ref.K = pikepdf.Array(table_kids)
            
        # Rebuild page content stream
        contents_bytes = b""
        if isinstance(page_pdf.obj.Contents, pikepdf.Array):
            for stream in page_pdf.obj.Contents:
                contents_bytes += stream.read_bytes()
        else:
            contents_bytes += page_pdf.obj.Contents.read_bytes()
            
        stripped_bytes = strip_text_objects(contents_bytes)
        new_stream = b"".join(stream_parts)
        page_pdf.obj.Contents = pdf.make_stream(stripped_bytes + b"\n" + new_stream)
        
    # Link doc kids to doc elem
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Build ParentTree
    parent_tree_nums = pikepdf.Array()
    for p_idx in range(16):
        parent_tree_nums.append(p_idx)
        parent_tree_nums.append(pdf.make_indirect(pikepdf.Array(all_page_struct_elems[p_idx])))
        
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
    
    # Save the output PDF
    pdf.save(output_path)
    print(f"Successfully tagged PDF saved to: {output_path}")
    
    doc_fitz.close()
    pdf.close()
    
    # Render all pages to PNG
    print("Rendering all pages to PNG...")
    doc_png = fitz.open(output_path)
    for p_idx in range(16):
        png_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\21-36_tagged_page_" + str(p_idx) + ".png"
        pix = doc_png[p_idx].get_pixmap()
        pix.save(png_path)
        print(f"  Rendered page {p_idx} to {png_path}")
    doc_png.close()
    print("Done!")

if __name__ == '__main__':
    main()
