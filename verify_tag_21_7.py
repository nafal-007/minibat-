import pikepdf
import fitz
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    orig_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE.pdf"
    tagged_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\ASSERSION 21 7TH PAGE_tagged.pdf"
    
    print("=== Opening PDF and inspecting StructTreeRoot ===")
    pdf = pikepdf.Pdf.open(tagged_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot not found in pdf.Root!")
        sys.exit(1)
        
    root = pdf.Root.StructTreeRoot
    print("StructTreeRoot keys:", list(root.keys()))
    
    doc_ref = root.get('/K')
    print("Document type/class:", type(doc_ref))
    print("Document keys:", list(doc_ref.keys()) if hasattr(doc_ref, 'keys') else "N/A")
    
    doc_type = str(doc_ref.get('/S', ''))
    print(f"Root element type: {doc_type} (Expected: /Document)")
    if doc_type != '/Document':
        print(f"ERROR: Root element is not Document! Got {doc_type}")
        sys.exit(1)
        
    doc_kids = doc_ref.get('/K')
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
        
    rows = table_ref.get('/K')
    expected_rows = 32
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
            
        cells = row.get('/K')
        if len(cells) != 24:
            print(f"ERROR: Row {r_idx} does not have exactly 24 cells! Got {len(cells)}")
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
    print(f"  Total TD: {td_count} (Expected: {expected_rows * 24})")
    print(f"  Total TH: {th_count} (Expected: 0)")
    
    # Check MarkInfo
    if '/MarkInfo' not in pdf.Root or not pdf.Root.MarkInfo.Marked:
        print("ERROR: MarkInfo not marked!")
        sys.exit(1)
        
    print("SUCCESS: Structure tree perfectly validated!")
    pdf.close()
    
    print("\n=== Verifying Text Identity (Ignoring StructTreeRoot) ===")
    import io
    # Open tagged PDF with pikepdf to temporarily strip the structure tree for layout comparison
    pdf_p = pikepdf.Pdf.open(tagged_path)
    if '/StructTreeRoot' in pdf_p.Root:
        del pdf_p.Root.StructTreeRoot
    if '/MarkInfo' in pdf_p.Root:
        del pdf_p.Root.MarkInfo
    buf = io.BytesIO()
    pdf_p.save(buf)
    buf.seek(0)
    pdf_p.close()
    
    doc_orig = fitz.open(orig_path)
    doc_new = fitz.open("pdf", buf.read())
    
    words_orig = [w[4] for w in doc_orig[0].get_text("words")]
    words_new = [w[4] for w in doc_new[0].get_text("words")]
    
    print(f"Original words={len(words_orig)}, Tagged words={len(words_new)}")
    if words_orig != words_new:
        print("ERROR: Text mismatch!")
        for idx in range(max(len(words_orig), len(words_new))):
            o = words_orig[idx] if idx < len(words_orig) else "<EOF>"
            n = words_new[idx] if idx < len(words_new) else "<EOF>"
            if o != n:
                print(f"  Mismatch at index {idx}: Original='{o}', Tagged='{n}'")
                break
        sys.exit(1)
        
    doc_orig.close()
    doc_new.close()
    print("SUCCESS: Text identity verified with 100% exact match!")

if __name__ == '__main__':
    main()
