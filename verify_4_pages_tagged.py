import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\4 pages_tagged.pdf"
    
    print("Opening PDF and inspecting StructTreeRoot...")
    pdf = pikepdf.Pdf.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("ERROR: StructTreeRoot not found in pdf.Root!")
        sys.exit(1)
        
    root = pdf.Root.StructTreeRoot
    
    # 1. Verify MarkInfo
    if '/MarkInfo' not in pdf.Root:
        print("ERROR: MarkInfo not found in pdf.Root!")
        sys.exit(1)
    mark_info = pdf.Root.MarkInfo
    if not mark_info.get('/Marked'):
        print("ERROR: Marked is not True in MarkInfo!")
        sys.exit(1)
    print("MarkInfo verified: Marked is True.")
    
    # 2. Verify Root is Document
    doc_ref = root.K
    doc_type = str(doc_ref.get('/S', ''))
    print(f"Root element type: {doc_type}")
    if doc_type != '/Document':
        print(f"ERROR: Root element is not Document! Got {doc_type}")
        sys.exit(1)
        
    doc_kids = doc_ref.K
    print(f"Document kids count: {len(doc_kids)}")
    
    # Count structural elements
    num_tables = 0
    num_paragraphs = 0
    num_headings = 0
    
    spelling_corrections_checked = 0
    visited_objs = set()
    
    def traverse(elem, path=""):
        nonlocal num_tables, num_paragraphs, num_headings, spelling_corrections_checked
        
        if not isinstance(elem, pikepdf.Dictionary):
            return
            
        obj_repr = repr(elem)
        if elem.is_indirect:
            obj_repr = f"Obj({elem.objgen})"
            
        current_path = f"{path} -> {str(elem.get('/S', ''))}({obj_repr})"
        
        if obj_repr in visited_objs:
            print(f"ERROR: Structure tree cycle detected: {current_path}")
            sys.exit(1)
            
        if elem.is_indirect:
            visited_objs.add(obj_repr)
            
        elem_type = str(elem.get('/S', ''))
        
        # Verify page reference Pg
        if '/Pg' in elem:
            pg = elem.Pg
            if not isinstance(pg, pikepdf.Dictionary) or pg.get('/Type') != '/Page':
                print(f"ERROR: Element has invalid /Pg ref: {pg}")
                sys.exit(1)
                
        # Check for ActualText
        if '/ActualText' in elem:
            actual_text = str(elem.ActualText)
            spelling_corrections_checked += 1
            if spelling_corrections_checked <= 15:
                print(f"  Correction found: ActualText='{actual_text}'")
                
        if elem_type == '/Table':
            num_tables += 1
            rows = elem.K
            if not isinstance(rows, pikepdf.Array):
                rows = [rows]
            for r_idx, row in enumerate(rows):
                row_type = str(row.get('/S', ''))
                if row_type != '/TR':
                    print(f"ERROR: Table row {r_idx} is not TR! Got {row_type}")
                    sys.exit(1)
                cells = row.K
                if not isinstance(cells, pikepdf.Array):
                    cells = [cells]
                
                cell_types = [str(c.get('/S', '')) for c in cells]
                if '/TH' in cell_types:
                    if len(cells) != 8:
                        print(f"ERROR: Header row {r_idx} does not have exactly 8 cells! Got {len(cells)}")
                        sys.exit(1)
                elif '/TD' in cell_types:
                    if len(cells) not in (7, 8):
                        print(f"ERROR: Data row {r_idx} has invalid cell count! Got {len(cells)}")
                        sys.exit(1)
                    
                    # Verify RowSpan and ColSpan attribute dictionaries
                    for cell in cells:
                        if '/A' in cell:
                            attr = cell.A
                            if '/RowSpan' in attr:
                                row_span = int(attr.RowSpan)
                                col_span = int(attr.ColSpan)
                                if row_span > 1:
                                    print(f"  Found RowSpan={row_span} in TD of row {r_idx}")
                                    
        elif elem_type in ('/P', '/Span'):
            num_paragraphs += 1
        elif elem_type in ('/H1', '/H2', '/H3', '/H4'):
            num_headings += 1
            
        if '/K' in elem:
            kids = elem.K
            if isinstance(kids, pikepdf.Array):
                for kid in kids:
                    traverse(kid, current_path)
            else:
                traverse(kids, current_path)
                
        if elem.is_indirect:
            visited_objs.remove(obj_repr)
            
    for kid in doc_kids:
        traverse(kid)
        
    print(f"\nStructure Traversal Summary:")
    print(f"- Tables found: {num_tables} (Expected: 4)")
    print(f"- Headings found: {num_headings}")
    print(f"- Paragraphs/Spans: {num_paragraphs}")
    print(f"- Spelling corrections found with ActualText: {spelling_corrections_checked}")
    
    if num_tables != 4:
        print(f"ERROR: Tables count mismatch! Expected 4, got {num_tables}")
        sys.exit(1)
        
    print("\nSUCCESS: Tag structure is logically verified, cycle-free and correct!")
    pdf.close()

if __name__ == '__main__':
    main()
