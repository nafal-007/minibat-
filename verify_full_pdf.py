import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\FULL PDF.pdf"
    
    print("Opening tagged PDF and inspecting StructTreeRoot...")
    pdf = pikepdf.Pdf.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot not found in pdf.Root!")
        return
        
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    # Map page object references to page index
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
        
    # Traverse and gather all structure elements
    tables = []
    invalid_tags = []
    
    def traverse(elem):
        if isinstance(elem, pikepdf.Array):
            for x in elem:
                traverse(x)
        elif isinstance(elem, pikepdf.Dictionary):
            s = elem.get('/S')
            s_str = str(s).replace('/', '')
            if s_str == 'Table':
                tables.append(elem)
            elif s_str in ('P', 'Figure'):
                invalid_tags.append((s_str, elem))
            if '/K' in elem:
                traverse(elem.K)
                
    traverse(doc_ref)
    
    print(f"\nFound {len(tables)} Table elements under Document")
    if invalid_tags:
        print(f"ERROR: Found {len(invalid_tags)} invalid tags in structure tree: {[t[0] for t in invalid_tags]}")
    else:
        print("PASS: No P or Figure tags found in the structure tree.")
        
    total_tr = 0
    total_th = 0
    total_td = 0
    irregular_rows = 0
    
    # Validation schemas for each page index
    # (Page Index, Number of Columns)
    # Quarterly Transactions has 2 tables: first is 11, second is 2.
    # Page 0 has 2 tables: both are 3.
    
    for t_idx, table in enumerate(tables):
        pg = table.get('/Pg')
        pg_idx = -1
        if pg is not None:
            pg_idx = page_map.get(pg.objgen, -1)
            
        rows = table.get('/K', [])
        if not isinstance(rows, pikepdf.Array):
            print(f"  Table {t_idx} (Page {pg_idx}) has no rows array!")
            continue
            
        # Expected column count based on page index
        expected_cols = 0
        if pg_idx == 0:
            expected_cols = 3
        elif pg_idx in (1, 2):
            expected_cols = 7
        elif pg_idx in (3, 4):
            # First table is 11, second is 2
            # Let's inspect the first row cell count
            if len(rows) > 0:
                cells = rows[0].get('/K', [])
                if isinstance(cells, pikepdf.Array):
                    expected_cols = len(cells)
        elif pg_idx in (9, 10, 11, 12, 13):
            expected_cols = 8
        elif pg_idx in (14, 15, 16):
            expected_cols = 10
        elif pg_idx in (17, 18, 19):
            expected_cols = 9
        elif pg_idx in range(20, 36):
            expected_cols = 14
        else:
            print(f"  WARNING: Table {t_idx} on unexpected page {pg_idx}!")
            
        print(f"  Table {t_idx:02d} (Page {pg_idx:02d}): Rows Count: {len(rows)}, Expected Columns: {expected_cols}")
        total_tr += len(rows)
        
        for r_idx, row in enumerate(rows):
            row_type = str(row.get('/S', ''))
            if row_type != '/TR':
                print(f"    ERROR: Row {r_idx} is not TR!")
                continue
                
            cells = row.get('/K', [])
            if not isinstance(cells, pikepdf.Array):
                print(f"    ERROR: Row {r_idx} cells is not array!")
                continue
                
            if len(cells) != expected_cols:
                print(f"    ERROR: Row {r_idx} has irregular cell count! Got {len(cells)}, expected {expected_cols}")
                irregular_rows += 1
                
            for c_idx, cell in enumerate(cells):
                cell_type = str(cell.get('/S', ''))
                if cell_type == '/TH':
                    total_th += 1
                elif cell_type == '/TD':
                    total_td += 1
                else:
                    print(f"    ERROR: Cell {c_idx} has invalid type: {cell_type}")
                    
    print(f"\nValidation Summary:")
    print(f"- Total tables: {len(tables)}")
    print(f"- Total rows (TR): {total_tr}")
    print(f"- Total headers (TH): {total_th}")
    print(f"- Total data cells (TD): {total_td}")
    print(f"- Total irregular rows: {irregular_rows}")
    
    if irregular_rows == 0 and not invalid_tags:
        print("\nSUCCESS: All structural and table regularity checks passed!")
    else:
        print("\nFAILURE: Irregularities or invalid tags were found.")
        
    pdf.close()

if __name__ == '__main__':
    main()
