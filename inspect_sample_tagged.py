import pikepdf
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pdf_path = r"c:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\sample tagged pdf.pdf"
    
    print(f"Opening {pdf_path}...")
    pdf = pikepdf.Pdf.open(pdf_path)
    
    if '/StructTreeRoot' not in pdf.Root:
        print("StructTreeRoot not found!")
        return
        
    root = pdf.Root.StructTreeRoot
    doc_ref = root.K
    
    # Map page object references to page index
    page_map = {}
    for idx, page in enumerate(pdf.pages):
        page_map[page.obj.objgen] = idx
        
    def dump_elem(elem, indent=0):
        prefix = "  " * indent
        if isinstance(elem, pikepdf.Array):
            for x in elem:
                dump_elem(x, indent)
        elif isinstance(elem, pikepdf.Dictionary):
            s = elem.get('/S')
            s_str = str(s).replace('/', '') if s else 'None'
            pg = elem.get('/Pg')
            pg_idx = page_map.get(pg.objgen, -1) if pg is not None else -1
            
            # Print tag type and pg index
            alt = elem.get('/Alt')
            alt_str = f" [Alt: {alt}]" if alt else ""
            colspan = ""
            if '/A' in elem:
                attr = elem.A
                if '/ColSpan' in attr:
                    colspan = f" [ColSpan: {attr.ColSpan}]"
            
            k = elem.get('/K')
            k_desc = ""
            if isinstance(k, pikepdf.Integer):
                k_desc = f" (MCID {k})"
            elif isinstance(k, pikepdf.Array):
                k_desc = f" (Array with {len(k)} kids)"
            
            print(f"{prefix}<{s_str}>{alt_str}{colspan}{k_desc} on Page {pg_idx}")
            
            if '/K' in elem:
                if not isinstance(elem.K, pikepdf.Integer):
                    dump_elem(elem.K, indent + 1)
        elif isinstance(elem, pikepdf.Integer):
            print(f"{prefix}MCID {elem}")
            
    dump_elem(doc_ref)
    pdf.close()

if __name__ == '__main__':
    main()
