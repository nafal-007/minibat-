import fitz
import pikepdf
from pikepdf import parse_content_stream, unparse_content_stream
import sys
import os

# Column index helpers
def get_col_idx_p0(y):
    if y >= 600.0: return 0
    elif 500.0 <= y < 600.0: return 1
    elif 380.0 <= y < 500.0: return 2
    elif 260.0 <= y < 380.0: return 3
    elif 120.0 <= y < 260.0: return 4
    else: return 5

def get_col_idx_p1_t1(y):
    if y >= 500.0: return 0
    elif 400.0 <= y < 500.0: return 1
    elif 300.0 <= y < 400.0: return 2
    elif 180.0 <= y < 300.0: return 3
    else: return 4

def get_col_idx_p1_t2(y):
    if y >= 500.0: return 0
    else: return 1

def get_col_idx_p2(y):
    if y >= 600.0: return 0
    elif 430.0 <= y < 600.0: return 1
    elif 300.0 <= y < 430.0: return 2
    elif 150.0 <= y < 300.0: return 3
    else: return 4

def get_col_idx_p3(y):
    if y >= 660.0: return 0
    elif 580.0 <= y < 660.0: return 1
    elif 520.0 <= y < 580.0: return 2
    elif 450.0 <= y < 520.0: return 3
    elif 380.0 <= y < 450.0: return 4
    elif 310.0 <= y < 380.0: return 5
    elif 240.0 <= y < 310.0: return 6
    elif 170.0 <= y < 240.0: return 7
    elif 100.0 <= y < 170.0: return 8
    else: return 9

def get_col_idx_p4(y):
    if y >= 500.0: return 0
    elif 380.0 <= y < 500.0: return 1
    else: return 2

def get_col_idx_p5(y):
    if y >= 600.0: return 0
    elif 500.0 <= y < 600.0: return 1
    elif 430.0 <= y < 500.0: return 2
    elif 320.0 <= y < 430.0: return 3
    elif 260.0 <= y < 320.0: return 4
    elif 200.0 <= y < 260.0: return 5
    elif 130.0 <= y < 200.0: return 6
    else: return 7

def group_words_to_rows(words, tolerance=5.0):
    rows = []
    for w in words:
        added = False
        for r in rows:
            avg_x = sum(item[0] for item in r) / len(r)
            if abs(w[0] - avg_x) < tolerance:
                r.append(w)
                added = True
                break
        if not added:
            rows.append([w])
    rows.sort(key=lambda r: sum(item[0] for item in r) / len(r))
    return rows

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    input_path = r"__pycache__\last 6 pages.pdf"
    output_path = r"__pycache__\last 6 pages_tagged.pdf"
    alternative_dir = r"tagedd"
    alternative_path = os.path.join(alternative_dir, "last 6 pages.pdf")
    
    # 1. Open PDF with fitz
    doc_fitz = fitz.open(input_path)
    total_pages = len(doc_fitz)
    print(f"Total pages in PDF: {total_pages}")
    
    # 2. Open PDF with pikepdf
    pdf = pikepdf.Pdf.open(input_path)
    
    # StructTreeRoot & Document Root element
    doc_elem = pikepdf.Dictionary(
        Type=pikepdf.Name.StructElem,
        S=pikepdf.Name.Document
    )
    doc_ref = pdf.make_indirect(doc_elem)
    document_kids = []
    
    all_page_struct_elems = [[] for _ in range(total_pages)]
    
    for p_idx in range(total_pages):
        page_fitz = doc_fitz[p_idx]
        page_pdf = pdf.pages[p_idx]
        page_pdf.obj.StructParents = p_idx
        
        words = page_fitz.get_text("words")
        print(f"Page {p_idx}: Extracted {len(words)} words.")
        
        # Classify words based on vertical boundaries (X) and horizontal bounds (Y)
        title_words = []
        t1_words = []
        t2_words = []
        t3_words = []
        f_words = []
        artifact_words = []
        
        for w in words:
            x = w[0]
            y = w[1]
            
            # Artifact check for page number (always bottom of page)
            if x >= 580.0:
                artifact_words.append(w)
                continue
                
            if p_idx == 0:
                if x < 110.0:
                    title_words.append(w)
                elif 110.0 <= x < 260.0:
                    t1_words.append(w)
                elif 260.0 <= x < 370.0:
                    t2_words.append(w)
                elif 500.0 <= x < 583.0:
                    f_words.append(w)
                else:
                    artifact_words.append(w)
                    
            elif p_idx == 1:
                if x < 100.0:
                    title_words.append(w)
                elif 110.0 <= x < 185.0:
                    t1_words.append(w)
                elif 185.0 <= x < 265.0:
                    t2_words.append(w)
                elif 265.0 <= x < 360.0:
                    t3_words.append(w)
                elif 360.0 <= x < 550.0:
                    artifact_words.append(w)
                elif 550.0 <= x < 583.0:
                    f_words.append(w)
                else:
                    artifact_words.append(w)
                    
            elif p_idx == 2:
                if x < 130.0:
                    title_words.append(w)
                elif 130.0 <= x < 350.0:
                    t1_words.append(w)
                elif 350.0 <= x < 550.0:
                    artifact_words.append(w)
                elif 550.0 <= x < 583.0:
                    f_words.append(w)
                else:
                    artifact_words.append(w)
                    
            elif p_idx == 3:
                if x < 110.0:
                    title_words.append(w)
                elif 110.0 <= x < 320.0:
                    t1_words.append(w)
                elif 320.0 <= x < 550.0:
                    artifact_words.append(w)
                elif 550.0 <= x < 583.0:
                    f_words.append(w)
                else:
                    artifact_words.append(w)
                    
            elif p_idx == 4:
                if y < 345.0:
                    artifact_words.append(w)
                elif x < 120.0:
                    title_words.append(w)
                elif 120.0 <= x < 350.0:
                    t1_words.append(w)
                elif 350.0 <= x < 570.0:
                    t2_words.append(w)
                else:
                    artifact_words.append(w)
                    
            elif p_idx == 5:
                if x < 115.0:
                    title_words.append(w)
                elif 115.0 <= x < 400.0:
                    t1_words.append(w)
                elif 400.0 <= x < 550.0:
                    artifact_words.append(w)
                elif 550.0 <= x < 583.0:
                    f_words.append(w)
                else:
                    artifact_words.append(w)

        # Create structural elements
        # Title H2
        title_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.H2, Pg=page_pdf.obj, P=doc_ref)
        title_ref = pdf.make_indirect(title_elem)
        document_kids.append(title_ref)
        title_kids = []
        
        # Configure tables per page
        t1_cells = {}
        t1_kids = {}
        t2_cells = {}
        t2_kids = {}
        t3_cells = {}
        t3_kids = {}
        
        table_configs = []
        if p_idx == 0:
            table_configs = [
                {"name": "T1", "words": t1_words, "col_func": get_col_idx_p0, "num_rows": 10, "num_cols": 6, "num_header_rows": 2, "cells": t1_cells, "kids": t1_kids},
                {"name": "T2", "words": t2_words, "col_func": get_col_idx_p0, "num_rows": 6, "num_cols": 6, "num_header_rows": 1, "cells": t2_cells, "kids": t2_kids}
            ]
        elif p_idx == 1:
            table_configs = [
                {"name": "T1", "words": t1_words, "col_func": get_col_idx_p1_t1, "num_rows": 4, "num_cols": 5, "num_header_rows": 2, "cells": t1_cells, "kids": t1_kids},
                {"name": "T2", "words": t2_words, "col_func": get_col_idx_p1_t2, "num_rows": 4, "num_cols": 2, "num_header_rows": 2, "cells": t2_cells, "kids": t2_kids},
                {"name": "T3", "words": t3_words, "col_func": get_col_idx_p1_t1, "num_rows": 3, "num_cols": 5, "num_header_rows": 1, "cells": t3_cells, "kids": t3_kids}
            ]
        elif p_idx == 2:
            table_configs = [
                {"name": "T1", "words": t1_words, "col_func": get_col_idx_p2, "num_rows": 13, "num_cols": 5, "num_header_rows": 2, "cells": t1_cells, "kids": t1_kids}
            ]
        elif p_idx == 3:
            table_configs = [
                {"name": "T1", "words": t1_words, "col_func": get_col_idx_p3, "num_rows": 12, "num_cols": 10, "num_header_rows": 1, "cells": t1_cells, "kids": t1_kids}
            ]
        elif p_idx == 4:
            table_configs = [
                {"name": "T1", "words": t1_words, "col_func": get_col_idx_p4, "num_rows": 14, "num_cols": 3, "num_header_rows": 2, "cells": t1_cells, "kids": t1_kids},
                {"name": "T2", "words": t2_words, "col_func": get_col_idx_p4, "num_rows": 14, "num_cols": 3, "num_header_rows": 2, "cells": t2_cells, "kids": t2_kids}
            ]
        elif p_idx == 5:
            table_configs = [
                {"name": "T1", "words": t1_words, "col_func": get_col_idx_p5, "num_rows": 19, "num_cols": 8, "num_header_rows": 2, "cells": t1_cells, "kids": t1_kids}
            ]
            
        for config in table_configs:
            num_rows = config["num_rows"]
            num_cols = config["num_cols"]
            num_header_rows = config["num_header_rows"]
            cells_dict = config["cells"]
            kids_dict = config["kids"]
            
            table_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.Table, Pg=page_pdf.obj, P=doc_ref)
            table_ref = pdf.make_indirect(table_elem)
            document_kids.append(table_ref)
            config["ref"] = table_ref
            
            tr_refs = []
            for r in range(num_rows):
                tr_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.TR, Pg=page_pdf.obj, P=table_ref)
                tr_ref = pdf.make_indirect(tr_elem)
                tr_refs.append(tr_ref)
                
                row_cells = []
                for c in range(num_cols):
                    cell_tag = pikepdf.Name.TH if r < num_header_rows else pikepdf.Name.TD
                    cell_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=cell_tag, Pg=page_pdf.obj, P=tr_ref)
                    cell_ref = pdf.make_indirect(cell_elem)
                    row_cells.append(cell_ref)
                    
                    cells_dict[(r, c)] = cell_ref
                    kids_dict[(r, c)] = []
                tr_elem.K = pikepdf.Array(row_cells)
            table_elem.K = pikepdf.Array(tr_refs)
            
        # Footnotes Paragraphs
        footnote_refs = []
        config_f_kids = []
        if f_words:
            f_paras = group_words_to_rows(f_words)
            for p_idx_f, p_words in enumerate(f_paras):
                p_elem = pikepdf.Dictionary(Type=pikepdf.Name.StructElem, S=pikepdf.Name.P, Pg=page_pdf.obj, P=doc_ref)
                p_ref = pdf.make_indirect(p_elem)
                document_kids.append(p_ref)
                footnote_refs.append((p_ref, p_words))
                
        # Build word targets map
        word_info_map = {}
        for w in title_words:
            word_info_map[w] = {"target_ref": title_ref, "kids_list": title_kids}
            
        for config in table_configs:
            t_words = config["words"]
            col_func = config["col_func"]
            num_rows = config["num_rows"]
            num_cols = config["num_cols"]
            cells_dict = config["cells"]
            kids_dict = config["kids"]
            
            grouped_rows = group_words_to_rows(t_words)
            for r_idx, r_words in enumerate(grouped_rows):
                row_idx = min(r_idx, num_rows - 1)
                for w in r_words:
                    col_idx = col_func(w[1])
                    col_idx = min(max(col_idx, 0), num_cols - 1)
                    
                    target_cell_ref = cells_dict[(row_idx, col_idx)]
                    target_kids_list = kids_dict[(row_idx, col_idx)]
                    
                    word_info_map[w] = {
                        "target_ref": target_cell_ref,
                        "kids_list": target_kids_list
                    }
                    
        for p_ref, p_words in footnote_refs:
            p_kids = []
            for w in p_words:
                word_info_map[w] = {
                    "target_ref": p_ref,
                    "kids_list": p_kids
                }
            config_f_kids.append((p_ref, p_kids))
            
        for w in artifact_words:
            word_info_map[w] = {
                "target_ref": "Artifact",
                "kids_list": None
            }
            
        # 3. Parse content stream of page
        cs = parse_content_stream(page_pdf)
        cleaned_cs = [inst for inst in cs if str(inst[1]) not in ("BDC", "BMC", "EMC")]
        
        new_cs = []
        Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
        Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
        leading = 0.0
        Tf_size = 1.0
        mat = page_fitz.rotation_matrix
        page_struct_elems = all_page_struct_elems[p_idx]
        
        for inst in cleaned_cs:
            op = str(inst[1])
            operands = inst[0]
            
            if op == "BT":
                Tm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
                Tlm = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
                leading = 0.0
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
            elif op == "TD":
                tx, ty = float(operands[0]), float(operands[1])
                leading = -ty
                new_e = tx * Tlm[0] + ty * Tlm[2] + Tlm[4]
                new_f = tx * Tlm[1] + ty * Tlm[3] + Tlm[5]
                Tlm[4] = new_e
                Tlm[5] = new_f
                Tm = list(Tlm)
                new_cs.append(inst)
            elif op == "T*":
                tx, ty = 0.0, -leading
                new_e = tx * Tlm[0] + ty * Tlm[2] + Tlm[4]
                new_f = tx * Tlm[1] + ty * Tlm[3] + Tlm[5]
                Tlm[4] = new_e
                Tlm[5] = new_f
                Tm = list(Tlm)
                new_cs.append(inst)
            elif op == "Tf":
                Tf_size = float(operands[1])
                new_cs.append(inst)
            elif op == "TJ":
                for item in operands[0]:
                    if not isinstance(item, (str, bytes, pikepdf.String)):
                        w_val = float(item)
                        tx = - (w_val / 1000.0) * Tf_size
                        Tm[4] += tx * Tm[0]
                        Tm[5] += tx * Tm[1]
                        new_cs.append(([pikepdf.Array([item])], "TJ"))
                    else:
                        pt_user = fitz.Point(Tm[4], Tm[5])
                        pt_fitz = pt_user * mat
                        x_swapped, y_swapped = pt_fitz.y, pt_fitz.x
                        
                        best_w = None
                        min_dist = float('inf')
                        for w in words:
                            dist = (x_swapped - w[0])**2 + (y_swapped - w[3])**2
                            if dist < min_dist:
                                min_dist = dist
                                best_w = w
                                
                        if best_w is not None and min_dist < 20000.0:
                            info = word_info_map.get(best_w)
                            if info:
                                target_ref = info["target_ref"]
                                kids_list = info["kids_list"]
                                
                                if target_ref == "Artifact":
                                    tag = pikepdf.Name("/Artifact")
                                    properties = pikepdf.Dictionary(Type=pikepdf.Name("/Pagination"))
                                    new_cs.append(([tag, properties], "BDC"))
                                    new_cs.append(([pikepdf.Array([item])], "TJ"))
                                    new_cs.append(([], "EMC"))
                                elif target_ref is not None:
                                    mcid = len(page_struct_elems)
                                    page_struct_elems.append(target_ref)
                                    kids_list.append(mcid)
                                    
                                    tag = pikepdf.Name("/Span")
                                    properties = pikepdf.Dictionary(MCID=mcid)
                                    new_cs.append(([tag, properties], "BDC"))
                                    new_cs.append(([pikepdf.Array([item])], "TJ"))
                                    new_cs.append(([], "EMC"))
                                else:
                                    new_cs.append(([pikepdf.Array([item])], "TJ"))
                            else:
                                new_cs.append(([pikepdf.Array([item])], "TJ"))
                        else:
                            new_cs.append(([pikepdf.Array([item])], "TJ"))
                            
                        tx = (len(str(item)) / 2.0) * 0.55 * Tf_size
                        Tm[4] += tx * Tm[0]
                        Tm[5] += tx * Tm[1]
            elif op in ("Tj", "'", "\""):
                pt_user = fitz.Point(Tm[4], Tm[5])
                pt_fitz = pt_user * mat
                x_swapped, y_swapped = pt_fitz.y, pt_fitz.x
                
                best_w = None
                min_dist = float('inf')
                for w in words:
                    dist = (x_swapped - w[0])**2 + (y_swapped - w[3])**2
                    if dist < min_dist:
                        min_dist = dist
                        best_w = w
                        
                if best_w is not None and min_dist < 20000.0:
                    info = word_info_map.get(best_w)
                    if info:
                        target_ref = info["target_ref"]
                        kids_list = info["kids_list"]
                        
                        if target_ref == "Artifact":
                            tag = pikepdf.Name("/Artifact")
                            properties = pikepdf.Dictionary(Type=pikepdf.Name("/Pagination"))
                            new_cs.append(([tag, properties], "BDC"))
                            new_cs.append(inst)
                            new_cs.append(([], "EMC"))
                        elif target_ref is not None:
                            mcid = len(page_struct_elems)
                            page_struct_elems.append(target_ref)
                            kids_list.append(mcid)
                            
                            tag = pikepdf.Name("/Span")
                            properties = pikepdf.Dictionary(MCID=mcid)
                            new_cs.append(([tag, properties], "BDC"))
                            new_cs.append(inst)
                            new_cs.append(([], "EMC"))
                        else:
                            new_cs.append(inst)
                    else:
                        new_cs.append(inst)
                else:
                    new_cs.append(inst)
                    
                tx = (len(str(operands[0])) / 2.0) * 0.55 * Tf_size
                Tm[4] += tx * Tm[0]
                Tm[5] += tx * Tm[1]
            else:
                new_cs.append(inst)
                
        # Link children to structural elements
        if title_kids:
            title_elem.K = title_kids[0] if len(title_kids) == 1 else pikepdf.Array(title_kids)
            
        for config in table_configs:
            cells_dict = config["cells"]
            kids_dict = config["kids"]
            for (r, c), kids in kids_dict.items():
                if kids:
                    cell_ref = cells_dict[(r, c)]
                    cell_ref.K = kids[0] if len(kids) == 1 else pikepdf.Array(kids)
                    
        for p_ref, p_kids in config_f_kids:
            if p_kids:
                p_ref.K = p_kids[0] if len(p_kids) == 1 else pikepdf.Array(p_kids)
                
        # Rebuild page content stream
        new_bytes = unparse_content_stream(new_cs)
        page_pdf.obj.Contents = pdf.make_stream(new_bytes)
        print(f"Page {p_idx}: Content stream successfully rewritten.")
        
    # Link doc kids
    doc_elem.K = pikepdf.Array(document_kids)
    
    # Build ParentTree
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
    doc_elem.P = struct_tree_root_ref
    pdf.Root.StructTreeRoot = struct_tree_root_ref
    
    # MarkInfo
    pdf.Root.MarkInfo = pikepdf.Dictionary(
        Type=pikepdf.Name.MarkInfo,
        Marked=True
    )
    
    # Save output PDFs
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    os.makedirs(alternative_dir, exist_ok=True)
    
    pdf.save(output_path)
    print(f"Successfully saved tagged PDF to {output_path}")
    
    pdf.save(alternative_path)
    print(f"Successfully saved tagged PDF to {alternative_path}")
    
    doc_fitz.close()
    pdf.close()

if __name__ == '__main__':
    main()
