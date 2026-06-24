import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 5 pages_tagged.pdf"
    
    print("Opening PDF and inspecting StructTreeRoot...")
    pdf = pikepdf.Pdf.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot not found in pdf.Root!")
        sys.exit(1)
        
    root = pdf.Root.StructTreeRoot
    
    # Verify root kids
    doc_ref = root.K
    doc_type = str(doc_ref.get('/S', ''))
    print(f"Root element type: {doc_type}")
    if doc_type != '/Document':
        print(f"ERROR: Root element is not Document! Got {doc_type}")
        sys.exit(1)
        
    # Traverse kids of document
    doc_kids = doc_ref.K
    print(f"Document Kids length: {len(doc_kids)} (Expected: 8)")
    if len(doc_kids) != 8:
        print(f"ERROR: Document Kids length is not 8! Got {len(doc_kids)}")
        sys.exit(1)
    
    # We expect 8 kids under Document:
    # 0: H2 (Title)
    # 1: Table 1
    # 2: Table 2
    # 3-7: P (Footnotes)
    
    expected_kids_types = ['/H2', '/Table', '/Table', '/P', '/P', '/P', '/P', '/P']
    for idx, kid in enumerate(doc_kids):
        kid_type = str(kid.get('/S', ''))
        print(f"  Kid {idx}: Type={kid_type}")
        if kid_type != expected_kids_types[idx]:
            print(f"ERROR: Kid {idx} has invalid type! Expected {expected_kids_types[idx]}, got {kid_type}")
            sys.exit(1)
            
    # Inspect Table 1
    table1 = doc_kids[1]
    t1_rows = table1.K
    print(f"\nTable 1 Rows Count: {len(t1_rows)} (Expected: 10)")
    if len(t1_rows) != 10:
        print("ERROR: Table 1 rows count is not 10!")
        sys.exit(1)
        
    t1_th_count = 0
    t1_td_count = 0
    
    for r_idx, row in enumerate(t1_rows):
        row_type = str(row.get('/S', ''))
        if row_type != '/TR':
            print(f"ERROR: Table 1 row {r_idx} is not TR! Got {row_type}")
            sys.exit(1)
            
        cells = row.K
        if len(cells) != 6:
            print(f"ERROR: Table 1 row {r_idx} does not have exactly 6 cells! Got {len(cells)}")
            sys.exit(1)
            
        for c_idx, cell in enumerate(cells):
            cell_type = str(cell.get('/S', ''))
            if cell_type == '/TH':
                t1_th_count += 1
                if r_idx >= 2:
                    print(f"ERROR: Table 1 row {r_idx} cell {c_idx} is TH but should be TD!")
                    sys.exit(1)
            elif cell_type == '/TD':
                t1_td_count += 1
                if r_idx < 2:
                    print(f"ERROR: Table 1 row {r_idx} cell {c_idx} is TD but should be TH!")
                    sys.exit(1)
            else:
                print(f"ERROR: Table 1 row {r_idx} cell {c_idx} has invalid type: {cell_type}")
                sys.exit(1)
                
    # Inspect Table 2
    table2 = doc_kids[2]
    t2_rows = table2.K
    print(f"Table 2 Rows Count: {len(t2_rows)} (Expected: 6)")
    if len(t2_rows) != 6:
        print("ERROR: Table 2 rows count is not 6!")
        sys.exit(1)
        
    t2_th_count = 0
    t2_td_count = 0
    
    for r_idx, row in enumerate(t2_rows):
        row_type = str(row.get('/S', ''))
        if row_type != '/TR':
            print(f"ERROR: Table 2 row {r_idx} is not TR! Got {row_type}")
            sys.exit(1)
            
        cells = row.K
        if len(cells) != 6:
            print(f"ERROR: Table 2 row {r_idx} does not have exactly 6 cells! Got {len(cells)}")
            sys.exit(1)
            
        for c_idx, cell in enumerate(cells):
            cell_type = str(cell.get('/S', ''))
            if cell_type == '/TH':
                t2_th_count += 1
                if r_idx >= 1:
                    print(f"ERROR: Table 2 row {r_idx} cell {c_idx} is TH but should be TD!")
                    sys.exit(1)
            elif cell_type == '/TD':
                t2_td_count += 1
                if r_idx < 1:
                    print(f"ERROR: Table 2 row {r_idx} cell {c_idx} is TD but should be TH!")
                    sys.exit(1)
            else:
                print(f"ERROR: Table 2 row {r_idx} cell {c_idx} has invalid type: {cell_type}")
                sys.exit(1)
                
    print(f"\nValidation Summary:")
    print(f"- Table 1 TR count: {len(t1_rows)} (Expected: 10)")
    print(f"- Table 1 TH count: {t1_th_count} (Expected: 12)")
    print(f"- Table 1 TD count: {t1_td_count} (Expected: 48)")
    print(f"- Table 2 TR count: {len(t2_rows)} (Expected: 6)")
    print(f"- Table 2 TH count: {t2_th_count} (Expected: 6)")
    print(f"- Table 2 TD count: {t2_td_count} (Expected: 30)")
    
    if (len(t1_rows) == 10 and t1_th_count == 12 and t1_td_count == 48 and
        len(t2_rows) == 6 and t2_th_count == 6 and t2_td_count == 30):
        print("\nSUCCESS: PDF accessibility tagging is 100% structured and accurate!")
    else:
        print("\nFAILURE: Structural element counts mismatch!")
        sys.exit(1)
        
    pdf.close()

if __name__ == '__main__':
    main()
