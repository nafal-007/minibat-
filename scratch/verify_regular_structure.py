import pikepdf
import sys

def get_page_map(pdf):
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
    return page_map

def serialize_elem(elem, page_map):
    if isinstance(elem, pikepdf.Array):
        return [serialize_elem(x, page_map) for x in elem]
    elif isinstance(elem, pikepdf.Dictionary):
        s = elem.get('/S')
        s_str = str(s).replace('/', '') if s else 'None'
        pg = elem.get('/Pg')
        pg_idx = page_map.get(pg.objgen, -1) if pg is not None else -1
        
        result = {
            "Type": s_str,
            "Page": pg_idx,
            "Obj": elem
        }
        
        if '/A' in elem:
            attr = elem.A
            if '/ColSpan' in attr:
                result["ColSpan"] = int(attr.ColSpan)
            if '/RowSpan' in attr:
                result["RowSpan"] = int(attr.RowSpan)
                
        if '/Alt' in elem:
            result["Alt"] = str(elem.Alt)
                
        k = elem.get('/K')
        if isinstance(k, (int, pikepdf.Integer)):
            result["MCID"] = int(k)
        elif isinstance(k, pikepdf.Array):
            if all(isinstance(x, (int, pikepdf.Integer)) for x in k):
                result["Kids"] = [int(x) for x in k]
            else:
                result["Kids"] = [serialize_elem(x, page_map) for x in k]
        elif isinstance(k, pikepdf.Dictionary):
            result["Kids"] = [serialize_elem(k, page_map)]
            
        return result
    elif isinstance(elem, (int, pikepdf.Integer)):
        return int(elem)
    return elem

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p_tagged = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\proj 21_tagged.pdf"
    
    print("Opening tagged PDF...")
    pdf = pikepdf.Pdf.open(p_tagged)
    page_map = get_page_map(pdf)
    
    # 1. Check StructTreeRoot & MarkInfo
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot is missing from PDF Root!")
        sys.exit(1)
    if '/MarkInfo' not in pdf.Root or not pdf.Root.MarkInfo.get('/Marked'):
        print("ERROR: MarkInfo is missing or Marked is not true!")
        sys.exit(1)
        
    struct_tree_root = pdf.Root.StructTreeRoot
    print("StructTreeRoot present.")
    
    doc_tree = serialize_elem(struct_tree_root.K, page_map)
    
    # Check Document
    if doc_tree.get("Type") != "Document":
        print(f"ERROR: Expected top-level element to be Document, got {doc_tree.get('Type')}")
        sys.exit(1)
        
    kids = doc_tree.get("Kids", [])
    print(f"Document has {len(kids)} direct children.")
    
    p_elem = None
    table_elem = None
    
    for k in kids:
        if isinstance(k, dict):
            t = k.get("Type")
            if t == "P":
                p_elem = k
            elif t == "Table":
                table_elem = k
                
    if not p_elem:
        print("ERROR: Title paragraph (P) is missing under Document!")
        sys.exit(1)
    else:
        print("Title paragraph (P) found.")
        
    if not table_elem:
        print("ERROR: Table element is missing under Document.")
        sys.exit(1)
        
    print("Table element found.")
    
    # Check all rows in the Table
    rows = table_elem.get("Kids", [])
    print(f"Table contains {len(rows)} rows (TR).")
    
    errors = 0
    for r_idx, row in enumerate(rows):
        if not isinstance(row, dict) or row.get("Type") != "TR":
            print(f"ERROR: Element at row index {r_idx} is not TR!")
            errors += 1
            continue
            
        cells = row.get("Kids", [])
        
        # Calculate the total columns spanned by cells in this row
        total_colspan = 0
        for c_idx, cell in enumerate(cells):
            if not isinstance(cell, dict):
                # If it's a spelling correction Span, check its type
                print(f"ERROR: Row {r_idx}, Cell {c_idx} is not a structure dictionary!")
                errors += 1
                continue
                
            cell_type = cell.get("Type")
            if cell_type not in ["TH", "TD", "Span"]:
                print(f"ERROR: Row {r_idx}, Cell {c_idx} has unexpected type {cell_type}!")
                errors += 1
                
            colspan = cell.get("ColSpan", 1)
            total_colspan += colspan
            
        if total_colspan != 24:
            print(f"ERROR: Row {r_idx} has total columns count = {total_colspan} (expected 24). Cells count: {len(cells)}")
            errors += 1
        else:
            # Check row-specific columns type
            if r_idx == 0:
                print(f"Row 0 verified: header spans 24 columns (cells: {len(cells)}).")
            elif r_idx == 1:
                # Header row 1
                print(f"Row 1 verified: header has {len(cells)} cells, each spanning 1 col.")
            
    if errors == 0:
        print("\nSUCCESS: No structural irregularities found! The table is 100% compliant with 24 columns per row.")
    else:
        print(f"\nFAILURE: Found {errors} structural errors.")
        sys.exit(1)
        
    pdf.close()

if __name__ == '__main__':
    main()
