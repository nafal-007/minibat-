import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"__pycache__\last 6 pages_tagged.pdf"
    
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
    print(f"Document Kids length: {len(doc_kids)} (Expected: 25)")
    if len(doc_kids) != 25:
        print("ERROR: Document Kids length is not 25!")
        sys.exit(1)
        
    expected_kids_types = [
        # Page 0 (indices 0-7)
        '/H2', '/Table', '/Table', '/P', '/P', '/P', '/P', '/P',
        # Page 1 (indices 8-13)
        '/H2', '/Table', '/Table', '/Table', '/P', '/P',
        # Page 2 (indices 14-15)
        '/H2', '/Table',
        # Page 3 (indices 16-18)
        '/H2', '/Table', '/P',
        # Page 4 (indices 19-21)
        '/H2', '/Table', '/Table',
        # Page 5 (indices 22-24)
        '/H2', '/Table', '/P'
    ]
    
    for idx, kid in enumerate(doc_kids):
        kid_type = str(kid.get('/S', ''))
        if kid_type != expected_kids_types[idx]:
            print(f"ERROR: Kid {idx} has type {kid_type}, expected {expected_kids_types[idx]}!")
            sys.exit(1)
            
    print("All 25 document kids have the correct structure type.")
    
    # helper function to validate table cells structure
    def validate_table(table_ref, t_name, expected_tr, expected_th, expected_td, expected_cols_per_row):
        tr_list = table_ref.K
        if len(tr_list) != expected_tr:
            print(f"ERROR: {t_name} has {len(tr_list)} rows, expected {expected_tr}!")
            sys.exit(1)
            
        th_count = 0
        td_count = 0
        for r_idx, tr in enumerate(tr_list):
            if str(tr.get('/S', '')) != '/TR':
                print(f"ERROR: {t_name} row {r_idx} is not TR!")
                sys.exit(1)
            cells = tr.K
            if len(cells) != expected_cols_per_row:
                print(f"ERROR: {t_name} row {r_idx} has {len(cells)} cells, expected {expected_cols_per_row}!")
                sys.exit(1)
            for c_idx, cell in enumerate(cells):
                cell_type = str(cell.get('/S', ''))
                if cell_type == '/TH':
                    th_count += 1
                elif cell_type == '/TD':
                    td_count += 1
                else:
                    print(f"ERROR: {t_name} row {r_idx} cell {c_idx} has invalid type: {cell_type}")
                    sys.exit(1)
                    
        if th_count != expected_th or td_count != expected_td:
            print(f"ERROR: {t_name} cell counts mismatch! TH: {th_count}/{expected_th}, TD: {td_count}/{expected_td}")
            sys.exit(1)
        print(f"  {t_name} is perfectly structured with {expected_tr} rows, {th_count} headers, {td_count} cells.")
        
    print("\nValidating Tables structures...")
    # Page 0 Tables
    validate_table(doc_kids[1], "Page 0 Table 1 (Summary Comparison)", 10, 12, 48, 6)
    validate_table(doc_kids[2], "Page 0 Table 2 (Compliance & Income)", 6, 6, 30, 6)
    
    # Page 1 Tables
    validate_table(doc_kids[9], "Page 1 Table 1 (Total Return)", 4, 10, 10, 5)
    validate_table(doc_kids[10], "Page 1 Table 2 (Yield to Maturity)", 4, 4, 4, 2)
    validate_table(doc_kids[11], "Page 1 Table 3 (Duration)", 3, 5, 10, 5)
    
    # Page 2 Tables
    validate_table(doc_kids[15], "Page 2 Table 1 (Maturity Distribution)", 13, 10, 55, 5)
    
    # Page 3 Tables
    validate_table(doc_kids[17], "Page 3 Table 1 (Security Distribution Matrix)", 12, 10, 110, 10)
    
    # Page 4 Tables
    validate_table(doc_kids[20], "Page 4 Table 1 (S&P Rating)", 14, 6, 36, 3)
    validate_table(doc_kids[21], "Page 4 Table 2 (Moody's Rating)", 14, 6, 36, 3)
    
    # Page 5 Tables
    validate_table(doc_kids[23], "Page 5 Table 1 (Security Distribution)", 19, 16, 136, 8)
    
    print("\nSUCCESS: All tables programmatically validated with 100% accuracy!")
    pdf.close()

if __name__ == '__main__':
    main()
