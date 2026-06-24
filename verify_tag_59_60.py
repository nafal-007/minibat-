import pikepdf
import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    orig_path = r"new pdf\59-60_original.pdf"
    tagged_path = r"new pdf\59-60_tagged.pdf"
    
    # Allow passing file path as argument
    if len(sys.argv) > 1:
        tagged_path = sys.argv[1]
        
    print(f"=== Opening PDF {tagged_path} and inspecting StructTreeRoot ===")
    pdf = pikepdf.Pdf.open(tagged_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot not found in pdf.Root!")
        sys.exit(1)
        
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    doc_type = str(doc_ref.get('/S', ''))
    print(f"Root element type: {doc_type} (Expected: /Document)")
    if doc_type != '/Document':
        print(f"ERROR: Root element is not Document! Got {doc_type}")
        sys.exit(1)
        
    doc_kids = doc_ref.K
    print(f"Document Kids length: {len(doc_kids)} (Expected: 1)")
    if len(doc_kids) != 1:
        print(f"ERROR: Document Kids length is {len(doc_kids)}, expected 1!")
        sys.exit(1)
        
    table_ref = doc_kids[0]
    table_type = str(table_ref.get('/S', ''))
    print(f"Table element type: {table_type} (Expected: /Table)")
    if table_type != '/Table':
        print(f"ERROR: Table element type is {table_type}, expected /Table!")
        sys.exit(1)
        
    rows = table_ref.K
    expected_rows = 106
    print(f"Table contains {len(rows)} rows (Expected: {expected_rows})")
    if len(rows) != expected_rows:
        print(f"ERROR: Row count mismatch! Got {len(rows)}, expected {expected_rows}!")
        sys.exit(1)
        
    td_count = 0
    th_count = 0
    for r_idx, row in enumerate(rows):
        row_type = str(row.get('/S', ''))
        if row_type != '/TR':
            print(f"ERROR: Row {r_idx} is not TR! Got {row_type}")
            sys.exit(1)
            
        cells = row.K
        if len(cells) != 14:
            print(f"ERROR: Row {r_idx} does not have exactly 14 cells! Got {len(cells)}")
            sys.exit(1)
            
        for c_idx, cell in enumerate(cells):
            cell_type = str(cell.get('/S', ''))
            if cell_type == '/TD':
                td_count += 1
            elif cell_type == '/TH':
                th_count += 1
            else:
                print(f"ERROR: Cell {c_idx} in Row {r_idx} has invalid type: {cell_type}")
                sys.exit(1)
                
    print(f"Table Cell Counts:")
    print(f"  Total TD: {td_count} (Expected: {expected_rows * 14})")
    print(f"  Total TH: {th_count} (Expected: 0)")
    
    if td_count != expected_rows * 14 or th_count != 0:
        print("ERROR: Cell counts mismatch!")
        sys.exit(1)
        
    print("SUCCESS: Structure tree perfectly validated!")
    pdf.close()
    
    print("\n=== Verifying Text Identity across all pages ===")
    doc_orig = fitz.open(orig_path)
    doc_new = fitz.open(tagged_path)
    
    mismatch_found = False
    for p_idx in range(len(doc_orig)):
        words_orig = [w[4] for w in doc_orig[p_idx].get_text("words")]
        words_new = [w[4] for w in doc_new[p_idx].get_text("words")]
        
        print(f"Page {p_idx}: original words={len(words_orig)}, tagged words={len(words_new)}")
        if words_orig != words_new:
            print(f"ERROR: Text mismatch on Page {p_idx}!")
            mismatch_found = True
            for idx in range(max(len(words_orig), len(words_new))):
                o = words_orig[idx] if idx < len(words_orig) else "<EOF>"
                n = words_new[idx] if idx < len(words_new) else "<EOF>"
                if o != n:
                    print(f"  Mismatch at index {idx}: Original='{o}', Tagged='{n}'")
                    break
                    
    doc_orig.close()
    doc_new.close()
    
    if mismatch_found:
        sys.exit(1)
        
    print("SUCCESS: All pages verified with 100% exact text identity!")

if __name__ == '__main__':
    main()
