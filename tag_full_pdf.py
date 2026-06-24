import fitz
import pikepdf
from pikepdf import parse_content_stream, unparse_content_stream
import sys

def get_col_idx_for_page(p_idx, y_val, is_bottom_table=False):
    if p_idx == 0:
        # Rating distribution tables (3 columns)
        if y_val > 600: return 0
        elif 400 <= y_val <= 600: return 1
        else: return 2
    elif p_idx in (1, 2):
        # Security distribution tables (7 columns)
        if y_val > 620: return 0
        elif 500 <= y_val <= 620: return 1
        elif 440 <= y_val <= 500: return 2
        elif 380 <= y_val <= 440: return 3
        elif 310 <= y_val <= 380: return 4
        elif 220 <= y_val <= 310: return 5
        else: return 6
    elif p_idx in (3, 4):
        # Quarterly Transactions
        if is_bottom_table:
            # Bottom table (2 columns)
            if y_val > 600: return 0
            else: return 1
        else:
            # Main table (11 columns)
            if y_val > 680: return 0
            elif 630 <= y_val <= 680: return 1
            elif 570 <= y_val <= 630: return 2
            elif 510 <= y_val <= 570: return 3
            elif 370 <= y_val <= 510: return 4
            elif 315 <= y_val <= 370: return 5
            elif 260 <= y_val <= 315: return 6
            elif 190 <= y_val <= 260: return 7
            elif 150 <= y_val <= 190: return 8
            elif 100 <= y_val <= 150: return 9
            else: return 10
    elif p_idx in (9, 10, 11, 12, 13):
        # Holdings Report (8 columns)
        if y_val > 570: return 0
        elif 500 <= y_val <= 570: return 1
        elif 400 <= y_val <= 500: return 2
        elif 360 <= y_val <= 400: return 3
        elif 300 <= y_val <= 360: return 4
        elif 180 <= y_val <= 300: return 5
        elif 100 <= y_val <= 180: return 6
        else: return 7
    elif p_idx in (14, 15, 16):
        # Income Detail Report (10 columns)
        if y_val > 650: return 0
        elif 530 <= y_val <= 650: return 1
        elif 450 <= y_val <= 530: return 2
        elif 380 <= y_val <= 450: return 3
        elif 320 <= y_val <= 380: return 4
        elif 260 <= y_val <= 320: return 5
        elif 200 <= y_val <= 260: return 6
        elif 140 <= y_val <= 200: return 7
        elif 60 <= y_val <= 140: return 8
        else: return 9
    elif p_idx in (17, 18, 19):
        # Realized Gain Loss Report (9 columns)
        if y_val > 700: return 0
        elif 520 <= y_val <= 700: return 1
        elif 465 <= y_val <= 520: return 2
        elif 400 <= y_val <= 465: return 3
        elif 310 <= y_val <= 400: return 4
        elif 230 <= y_val <= 310: return 5
        elif 145 <= y_val <= 230: return 6
        elif 80 <= y_val <= 145: return 7
        else: return 8
    elif p_idx in range(20, 36):
        # Mapped Concentration, Security Type, Portfolio Activity (14 columns)
        if y_val > 720: return 0
        elif 660 <= y_val <= 720: return 1
        elif 620 <= y_val <= 660: return 2
        elif 590 <= y_val <= 620: return 3
        elif 550 <= y_val <= 590: return 4
        elif 510 <= y_val <= 550: return 5
        elif 450 <= y_val <= 510: return 6
        elif 400 <= y_val <= 450: return 7
        elif 350 <= y_val <= 400: return 8
        elif 290 <= y_val <= 350: return 9
        elif 220 <= y_val <= 290: return 10
        elif 150 <= y_val <= 220: return 11
        elif 75 <= y_val <= 150: return 12
        else: return 13
    return 0

# Page Configuration Dictionary
PAGE_CONFIG = {
    0: {
        "p_lines": {0, 1, 2, 3, 4, 5, 6, 7, 11, 12, 14, 15, 16, 18, 20, 26, 27, 28, 29, 30, 34, 35, 36, 37, 38, 43, 47},
        "th_lines": set(),
        "cols_count": 3
    },
    1: {
        "p_lines": {0, 1, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47},
        "th_lines": {2, 3},
        "cols_count": 7
    },
    2: {
        "p_lines": {0, 1, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51},
        "th_lines": {2, 3},
        "cols_count": 7
    },
    3: {
        "p_lines": {0, 1, 2, 40},
        "th_lines": {3, 4, 5},
        "cols_count": 11,
        "has_bottom_table": True,
        "bottom_split_x": 530.0
    },
    4: {
        "p_lines": {0, 1, 2, 3, 18},
        "th_lines": {4, 5, 6, 7},
        "cols_count": 11,
        "has_bottom_table": True,
        "bottom_split_x": 530.0
    },
    5: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 },
    6: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 },
    7: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 },
    8: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 },
    
    9: { "p_lines": {0, 1, 70}, "th_lines": {2, 3, 4, 5}, "cols_count": 8 },
    10: { "p_lines": {0, 1, 70}, "th_lines": {2, 3, 4, 5}, "cols_count": 8 },
    11: { "p_lines": {0, 1, 70}, "th_lines": {2, 3, 4, 5}, "cols_count": 8 },
    12: { "p_lines": {0, 1, 70}, "th_lines": {2, 3, 4, 5}, "cols_count": 8 },
    13: { "p_lines": {0, 1, 50, 51}, "th_lines": {2, 3, 4, 5}, "cols_count": 8 },
    
    14: { "p_lines": {0, 1, 65}, "th_lines": {2, 3, 4, 5}, "cols_count": 10 },
    15: { "p_lines": {0, 1, 65}, "th_lines": {2, 3, 4, 5}, "cols_count": 10 },
    16: { "p_lines": {0, 1, 49, 50}, "th_lines": {2, 3, 4, 5}, "cols_count": 10 },
    
    17: { "p_lines": {0, 1, 2, 54}, "th_lines": {3}, "cols_count": 9 },
    18: { "p_lines": {0, 1, 55}, "th_lines": {2}, "cols_count": 9 },
    19: { "p_lines": {0, 1, 24, 25, 26, 27, 28}, "th_lines": {2}, "cols_count": 9 },
    
    20: { "p_lines": {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 33, 42}, "th_lines": {20, 21, 22, 34, 35, 36}, "invisible_lines": {2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18}, "cols_count": 14 },
    21: { "p_lines": {0, 1, 13, 49, 58}, "th_lines": {2, 3, 4, 14, 15, 16, 50, 51, 52}, "cols_count": 14 },
    22: { "p_lines": {0, 1, 9, 63}, "th_lines": {2, 3, 4, 10, 11, 12}, "cols_count": 14 },
    23: { "p_lines": {0, 1, 47, 56}, "th_lines": {2, 3, 4, 48, 49, 50}, "cols_count": 14 },
    24: { "p_lines": {0, 1, 9, 20, 28, 36, 46, 54}, "th_lines": {2, 3, 4, 10, 11, 12, 21, 22, 23, 29, 30, 31, 37, 38, 39, 47, 48, 49}, "cols_count": 14 },
    25: { "p_lines": {0, 1, 2, 10, 18, 26, 32, 33}, "th_lines": {3, 4, 5, 11, 12, 13, 19, 20, 21, 27, 28, 29}, "cols_count": 14 },
    26: { "p_lines": {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 42, 43}, "th_lines": {14, 15, 16, 17}, "invisible_lines": {2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12}, "cols_count": 14 },
    27: { "p_lines": {0, 1, 16, 66}, "th_lines": {2, 3, 4, 5, 17, 18, 19, 20}, "cols_count": 14 },
    28: { "p_lines": {0, 1, 9, 26, 40, 51, 59}, "th_lines": {2, 3, 4, 5, 10, 11, 12, 13, 27, 28, 29, 30, 41, 42, 43, 44, 52, 53, 54, 55}, "cols_count": 14 },
    29: { "p_lines": {0, 1, 9, 65}, "th_lines": {2, 3, 4, 5, 10, 11, 12, 13}, "cols_count": 14 },
    30: { "p_lines": {0, 1, 69}, "th_lines": {2, 3, 4, 5}, "cols_count": 14 },
    31: { "p_lines": {0, 1, 24, 32, 33}, "th_lines": {2, 3, 4, 5, 25, 26, 27, 28}, "cols_count": 14 },
    32: { "p_lines": {0, 1, 69}, "th_lines": {2, 3, 4}, "cols_count": 14 },
    33: { "p_lines": {0, 1, 69}, "th_lines": {2, 3, 4}, "cols_count": 14 },
    34: { "p_lines": {0, 1, 69}, "th_lines": {2, 3, 4}, "cols_count": 14 },
    35: { "p_lines": {0, 1, 69}, "th_lines": {2, 3, 4}, "cols_count": 14 },
    
    36: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 },
    37: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 },
    38: { "p_lines": set(range(100)), "th_lines": set(), "cols_count": 0 }
}

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    input_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\FULL PDF.pdf"
    output_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\FULL PDF_tagged.pdf"
    
    doc_fitz = fitz.open(input_path)
    pdf = pikepdf.Pdf.open(input_path)
    
    # Root Document structure element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    total_pages = len(pdf.pages)
    print(f"Total pages: {total_pages}")
    
    # ParentTree list mapping page indices to structural elements
    all_page_struct_elems = [[] for _ in range(total_pages)]
    
    for p_idx in range(total_pages):
        pdf.pages[p_idx].obj.StructParents = p_idx
        
    for p_idx in range(total_pages):
        page_fitz = doc_fitz[p_idx]
        page_pdf = pdf.pages[p_idx]
        config = PAGE_CONFIG[p_idx]
        
        # If page has no tables, skip content stream modifications to preserve native encoding
        if config["cols_count"] == 0:
            print(f"Page {p_idx:02d}: No tables. Preserved original encoding.")
            continue
            
        print(f"Page {p_idx:02d}: Processing table structure...")
        words = page_fitz.get_text("words")
        
        # Group words by X coordinate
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
        
        # Build tables list
        tables_list = []
        current_table = None
        current_is_bottom = False
        
        p_lines = config["p_lines"]
        th_lines = config["th_lines"]
        cols_count = config["cols_count"]
        has_bottom_table = config.get("has_bottom_table", False)
        bottom_split_x = config.get("bottom_split_x", 0.0)
        
        for line_idx, line in enumerate(lines):
            is_paragraph = line_idx in p_lines
            if is_paragraph:
                if current_table is not None:
                    tables_list.append(current_table)
                    current_table = None
                continue
                
            line_x = line[0][0]
            is_bottom = False
            if has_bottom_table and line_x > bottom_split_x:
                is_bottom = True
                
            if has_bottom_table and current_table is not None and is_bottom != current_is_bottom:
                tables_list.append(current_table)
                current_table = None
                
            if current_table is None:
                current_is_bottom = is_bottom
                t_cols = cols_count
                if has_bottom_table:
                    t_cols = 2 if is_bottom else 11
                current_table = {
                    "cols": t_cols,
                    "rows": []
                }
                
            current_table["rows"].append({
                "line_idx": line_idx,
                "is_th": line_idx in th_lines,
                "is_bottom": is_bottom
            })
            
        if current_table is not None:
            tables_list.append(current_table)
            
        # Map words to table cell coordinates (table_idx, row_idx, col_idx)
        word_cell_map = {}
        for table_idx, t in enumerate(tables_list):
            for row_idx, r in enumerate(t["rows"]):
                line_idx = r["line_idx"]
                line = lines[line_idx]
                line.sort(key=lambda w: w[1], reverse=True)
                
                is_bottom = r["is_bottom"]
                table_words = []
                for w in line:
                    y_val = w[1]
                    if p_idx == 0 and y_val < 300.0:
                        # Pie chart label
                        continue
                    table_words.append(w)
                    
                for w in table_words:
                    y_val = w[1]
                    col_idx = get_col_idx_for_page(p_idx, y_val, is_bottom)
                    word_cell_map[w] = {
                        "table_idx": table_idx,
                        "row_idx": row_idx,
                        "col_idx": col_idx,
                        "is_bottom": is_bottom
                    }
                    
        # Word info list (checks invisibility)
        word_infos = []
        for w in words:
            line_idx = -1
            for idx, line in enumerate(lines):
                if w in line:
                    line_idx = idx
                    break
            
            is_invisible = False
            invisible_lines = config.get("invisible_lines", set())
            if line_idx in invisible_lines:
                is_invisible = True
            if p_idx == 0 and w[1] < 300.0:
                is_invisible = True
                
            cell_info = word_cell_map.get(w, None)
            word_infos.append({
                "word": w,
                "is_invisible": is_invisible,
                "cell_info": cell_info
            })
            
        # Pre-create logical structure elements in correct order
        cell_refs = {}
        cell_kids = {}
        
        for table_idx, t in enumerate(tables_list):
            table_elem = pikepdf.Dictionary(
                Type=pikepdf.Name.StructElem,
                S=pikepdf.Name.Table,
                P=doc_ref,
                Pg=page_pdf.obj
            )
            table_ref = pdf.make_indirect(table_elem)
            document_kids.append(table_ref)
            
            row_kids = []
            for row_idx, r in enumerate(t["rows"]):
                tr_elem = pikepdf.Dictionary(
                    Type=pikepdf.Name.StructElem,
                    S=pikepdf.Name.TR,
                    P=table_ref,
                    Pg=page_pdf.obj
                )
                tr_ref = pdf.make_indirect(tr_elem)
                row_kids.append(tr_ref)
                
                cells = []
                for col_idx in range(t["cols"]):
                    cell_tag = pikepdf.Name.TH if r["is_th"] else pikepdf.Name.TD
                    cell_elem = pikepdf.Dictionary(
                        Type=pikepdf.Name.StructElem,
                        S=cell_tag,
                        P=tr_ref,
                        Pg=page_pdf.obj
                    )
                    cell_ref = pdf.make_indirect(cell_elem)
                    cells.append(cell_ref)
                    
                    cell_key = (table_idx, row_idx, col_idx)
                    cell_refs[cell_key] = cell_ref
                    cell_kids[cell_key] = []
                    
                tr_elem.K = pikepdf.Array(cells)
            table_elem.K = pikepdf.Array(row_kids)
            
        # Parse page content stream
        cs = parse_content_stream(page_pdf)
        
        # Clean existing BDC, BMC, EMC operators
        cleaned_cs = [inst for inst in cs if str(inst[1]) not in ("BDC", "BMC", "EMC")]
        
        new_cs = []
        Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
        Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
        mat = page_fitz.rotation_matrix
        page_struct_elems = all_page_struct_elems[p_idx]
        
        for inst in cleaned_cs:
            op = str(inst[1])
            operands = inst[0]
            
            if op == "BT":
                Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
                Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
                new_cs.append(inst)
            elif op == "Tm":
                Tm = [float(x) for x in operands]
                Tlm = list(Tm)
                new_cs.append(inst)
            elif op == "Td":
                tx, ty = float(operands[0]), float(operands[1])
                new_e = tx * Tlm[0] + ty * Tlm[2] + Tlm[4]
                new_f = tx * Tlm[1] + ty * Tlm[3] + Tlm[5]
                Tlm[4] = new_e
                Tlm[5] = new_f
                Tm = list(Tlm)
                new_cs.append(inst)
            elif op in ("Tj", "TJ", "'", "\""):
                # Position in fitz coordinates
                pt_user = fitz.Point(Tm[4], Tm[5])
                pt_fitz = pt_user * mat
                x_fitz, y_fitz = pt_fitz.y, pt_fitz.x
                
                # Find closest fitz word
                best_info = None
                min_dist = float('inf')
                for info in word_infos:
                    w = info["word"]
                    dist = (x_fitz - w[0])**2 + (y_fitz - w[3])**2
                    if dist < min_dist:
                        min_dist = dist
                        best_info = info
                        
                wrap_cell = False
                is_invisible = False
                cell_key = None
                
                if best_info is not None and min_dist < 1000.0:
                    is_invisible = best_info["is_invisible"]
                    cell_info = best_info["cell_info"]
                    if cell_info is not None:
                        wrap_cell = True
                        table_idx = cell_info["table_idx"]
                        row_idx = cell_info["row_idx"]
                        col_idx = cell_info["col_idx"]
                        cell_key = (table_idx, row_idx, col_idx)
                        
                if wrap_cell:
                    mcid = len(page_struct_elems)
                    cell_ref = cell_refs[cell_key]
                    page_struct_elems.append(cell_ref)
                    cell_kids[cell_key].append(mcid)
                    
                    tag = pikepdf.Name("/Span")
                    properties = pikepdf.Dictionary(MCID=mcid)
                    new_cs.append(([tag, properties], "BDC"))
                    
                if is_invisible:
                    new_cs.append(([3], "Tr"))
                    
                new_cs.append(inst)
                
                if is_invisible:
                    new_cs.append(([0], "Tr"))
                    
                if wrap_cell:
                    new_cs.append(([], "EMC"))
            else:
                new_cs.append(inst)
                
        # Link children to cells
        for cell_key, kids in cell_kids.items():
            if kids:
                cell_ref = cell_refs[cell_key]
                cell_ref.K = kids[0] if len(kids) == 1 else pikepdf.Array(kids)
                
        # Serialize and save content stream
        new_bytes = unparse_content_stream(new_cs)
        page_pdf.obj.Contents = pdf.make_stream(new_bytes)
        
    # Link doc kids to doc elem
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Build ParentTree
    parent_tree_nums = pikepdf.Array()
    for p_idx in range(total_pages):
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
    print(f"Successfully generated tagged PDF: {output_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
