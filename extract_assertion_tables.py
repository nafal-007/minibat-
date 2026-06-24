import pikepdf

def extract_tables():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    # We want to extract the Table structure elements for pages 4 and 5 (0-indexed)
    root = pdf.Root
    if '/StructTreeRoot' not in root:
        print("No StructTreeRoot found")
        return
        
    tree = root.StructTreeRoot
    doc_elem = tree.K
    
    # Let's find all tables and print their cell Alt texts
    tables = []
    
    def find_tables(elem):
        s = elem.get('/S')
        if s == '/Table':
            tables.append(elem)
        elif '/K' in elem:
            k = elem.K
            if isinstance(k, pikepdf.Array):
                for kid in k:
                    if isinstance(kid, (pikepdf.Dictionary, pikepdf.Object)):
                        find_tables(kid)
            elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                find_tables(k)
                
    find_tables(doc_elem)
    print(f"Found {len(tables)} tables in StructTreeRoot")
    
    # Let's inspect the last two tables (which correspond to Travel Summary Page 1 and Page 2)
    # Note: there might be 12 worksheet tables (3 per page for 4 pages = 12 tables) + 2 travel summary tables = 14 tables total.
    for i, table in enumerate(tables):
        # We can look at the page of the table kids to see which page it belongs to
        first_tr = table.K[0]
        first_th_or_td = first_tr.K[0]
        page_obj = first_th_or_td.get('/Pg')
        # Find page index
        page_idx = -1
        for idx, p in enumerate(pdf.pages):
            if p.obj == page_obj:
                page_idx = idx
                break
        
        # Only print for pages 4 and 5 (Travel Summary)
        if page_idx in [4, 5]:
            print(f"\n--- Table {i} on Page {page_idx} ---")
            for tr_idx, tr in enumerate(table.K):
                cells_str = []
                for cell in tr.K:
                    cell_tag = str(cell.get('/S'))
                    cell_txt = ""
                    if '/Alt' in cell:
                        cell_txt = str(cell.Alt)
                    elif '/K' in cell:
                        k = cell.K
                        if isinstance(k, pikepdf.Integer):
                            # It's an MCID. Let's find if it has Alt text inside a Span
                            pass
                        elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                            if k.get('/S') == '/Span' and '/Alt' in k:
                                cell_txt = str(k.Alt)
                    cells_str.append(f"{cell_tag}: '{cell_txt}'")
                print(f"  Row {tr_idx}: " + " | ".join(cells_str))
                
    pdf.close()

if __name__ == '__main__':
    extract_tables()
