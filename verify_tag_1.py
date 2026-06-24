import pikepdf
import fitz

def print_structure_element(elem, indent=0):
    s_type = str(elem.get('/S', '/Unknown'))
    print('  ' * indent + f"- Element Type: {s_type}")
    
    # Resolve kids
    if '/K' in elem:
        kids = elem.K
        if isinstance(kids, pikepdf.Array):
            for kid in kids:
                if isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                    print_structure_element(kid, indent + 1)
                else:
                    print('  ' * (indent + 1) + f"- MCID: {kid}")
        elif isinstance(kids, (pikepdf.Dictionary, pikepdf.Object)):
            print_structure_element(kids, indent + 1)
        else:
            print('  ' * (indent + 1) + f"- MCID: {kids}")

def main():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\1_tagged.pdf"
    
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
    for idx, kid in enumerate(doc_kids):
        print(f"  Kid {idx}: Type={str(kid.get('/S', ''))}")
        
    # Find the table element
    table_ref = None
    for kid in doc_kids:
        if str(kid.get('/S', '')) == '/Table':
            table_ref = kid
            break
            
    if not table_ref:
        print("ERROR: Table element not found under Document!")
        return
        
    rows = table_ref.K
    print(f"\nTable Rows Count: {len(rows)}")
    
    th_count = 0
    td_count = 0
    tr_count = len(rows)
    
    for r_idx, row in enumerate(rows):
        row_type = str(row.get('/S', ''))
        if row_type != '/TR':
            print(f"ERROR: Row {r_idx} is not of type TR! Got {row_type}")
            continue
            
        cells = row.K
        if len(cells) != 8:
            print(f"ERROR: Row {r_idx} does not have exactly 8 cells! Got {len(cells)}")
            
        for c_idx, cell in enumerate(cells):
            cell_type = str(cell.get('/S', ''))
            if cell_type == '/TH':
                th_count += 1
            elif cell_type == '/TD':
                td_count += 1
            else:
                print(f"ERROR: Cell {c_idx} in Row {r_idx} has invalid type: {cell_type}")
                
    print(f"\nValidation Summary:")
    print(f"- Total rows (TR) in Table: {tr_count} (Expected: 68)")
    print(f"- Total headers (TH) counted: {th_count} (Expected: 32)")
    print(f"- Total cells (TD) counted: {td_count} (Expected: 512)")
    
    if tr_count == 68 and th_count == 32 and td_count == 512:
        print("\nSUCCESS: Table is perfectly structured with 4 header rows, 64 data rows, and 8 columns per row!")
    else:
        print("\nFAILURE: Structural element counts mismatch!")
        
    pdf.close()

if __name__ == '__main__':
    main()
