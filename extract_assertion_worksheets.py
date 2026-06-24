import pikepdf

def extract_worksheets():
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\Pages from Assertion 21-2_tagged_fixed.pdf"
    pdf = pikepdf.Pdf.open(pdf_path)
    
    root = pdf.Root
    if '/StructTreeRoot' not in root:
        print("No StructTreeRoot found")
        return
        
    tree = root.StructTreeRoot
    doc_elem = tree.K
    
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
    
    with open("worksheets_clean_data.py", "w", encoding="utf-8") as f:
        f.write("# Clean worksheets data extracted from Pages from Assertion 21-2_tagged_fixed.pdf\n\n")
        
        # We want to extract for pages 0 and 1 (worksheets)
        # Table indices are 0 to 5 for Page 0 (3 worksheets), Page 1 (3 worksheets)
        f.write("WORKSHEETS_DATA = {\n")
        
        for i in range(6):
            table = tables[i]
            first_tr = table.K[0]
            first_th_or_td = first_tr.K[0]
            page_obj = first_th_or_td.get('/Pg')
            
            # Find page index
            page_idx = -1
            for idx, p in enumerate(pdf.pages):
                if p.obj == page_obj:
                    page_idx = idx
                    break
            
            f.write(f"    # Table {i} on Page {page_idx}\n")
            f.write(f"    {i}: [\n")
            
            for tr_idx, tr in enumerate(table.K):
                cells = []
                for cell in tr.K:
                    cell_tag = str(cell.get('/S'))
                    cell_txt = ""
                    if '/Alt' in cell:
                        cell_txt = str(cell.Alt)
                    elif '/K' in cell:
                        k = cell.K
                        if isinstance(k, pikepdf.Integer):
                            # We need to find the text of this MCID in the page contents or clean text
                            pass
                        elif isinstance(k, (pikepdf.Dictionary, pikepdf.Object)):
                            if k.get('/S') == '/Span' and '/Alt' in k:
                                cell_txt = str(k.Alt)
                    
                    # For cell values, since they are simple strings, we will look up the text in the rendered text
                    cells.append((cell_tag, cell_txt))
                f.write(f"        {cells},\n")
            f.write("    ],\n")
        f.write("}\n")
        
    pdf.close()

if __name__ == '__main__':
    extract_worksheets()
