import pikepdf
import fitz

def main():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\18-20_tagged.pdf"
    
    print("Opening PDF and inspecting StructTreeRoot...")
    pdf = pikepdf.Pdf.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot not found in pdf.Root!")
        return
        
    root = pdf.Root.StructTreeRoot
    
    # Verify root kids
    doc_ref = root.K
    doc_type = str(doc_ref.get('/S', ''))
    print(f"Root elements: {doc_type}")
    
    # Traverse kids of document
    doc_kids = doc_ref.K
    print(f"Document Kids length: {len(doc_kids)}")
    
    tables = []
    for idx, kid in enumerate(doc_kids):
        kid_type = str(kid.get('/S', ''))
        if kid_type == '/Table':
            tables.append(kid)
            
    print(f"\nFound {len(tables)} Table elements under Document (Expected: 3)")
    
    if len(tables) != 3:
        print("ERROR: Expected exactly 3 tables!")
        return
        
    total_tr = 0
    total_th = 0
    total_td = 0
    
    expected_rows = [51, 53, 22]
    
    for t_idx, table in enumerate(tables):
        rows = table.K
        print(f"\nTable {t_idx} Rows Count: {len(rows)} (Expected: {expected_rows[t_idx]})")
        total_tr += len(rows)
        
        for r_idx, row in enumerate(rows):
            row_type = str(row.get('/S', ''))
            if row_type != '/TR':
                print(f"ERROR: Table {t_idx} Row {r_idx} is not of type TR! Got {row_type}")
                continue
                
            cells = row.K
            if len(cells) != 9:
                print(f"ERROR: Table {t_idx} Row {r_idx} does not have exactly 9 cells! Got {len(cells)}")
                
            for c_idx, cell in enumerate(cells):
                cell_type = str(cell.get('/S', ''))
                if cell_type == '/TH':
                    total_th += 1
                elif cell_type == '/TD':
                    total_td += 1
                else:
                    print(f"ERROR: Table {t_idx} Row {r_idx} Cell {c_idx} has invalid type: {cell_type}")
                    
    print(f"\nValidation Summary:")
    print(f"- Total rows (TR) counted: {total_tr} (Expected: 126)")
    print(f"- Total headers (TH) counted: {total_th} (Expected: 27)")
    print(f"- Total cells (TD) counted: {total_td} (Expected: 1107)")
    
    if total_tr == 126 and total_th == 27 and total_td == 1107:
        print("\nSUCCESS: All 3 tables are perfectly structured with 9 columns per row!")
    else:
        print("\nFAILURE: Structural element counts mismatch!")
        
    pdf.close()

if __name__ == '__main__':
    main()
