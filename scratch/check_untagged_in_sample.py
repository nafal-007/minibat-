import fitz
import pikepdf

def check_untagged():
    p_sample = "new pdf/sample tagged pdf.pdf"
    
    # 1. Parse structure tree MCIDs
    pdf = pikepdf.Pdf.open(p_sample)
    page_map = {p.obj.objgen: idx for idx, p in enumerate(pdf.pages)}
    
    struct_mcids = {i: set() for i in range(len(pdf.pages))}
    
    def collect_mcids(elem):
        if isinstance(elem, pikepdf.Array):
            for x in elem:
                collect_mcids(x)
        elif isinstance(elem, pikepdf.Dictionary):
            k = elem.get('/K')
            pg = elem.get('/Pg')
            pg_idx = page_map.get(pg.objgen, -1) if pg is not None else -1
            
            if isinstance(k, (int, pikepdf.Integer)) and pg_idx != -1:
                struct_mcids[pg_idx].add(int(k))
            elif isinstance(k, pikepdf.Array):
                for x in k:
                    if isinstance(x, (int, pikepdf.Integer)) and pg_idx != -1:
                        struct_mcids[pg_idx].add(int(x))
                    else:
                        collect_mcids(x)
            elif isinstance(k, pikepdf.Dictionary):
                collect_mcids(k)
                
    if '/StructTreeRoot' in pdf.Root:
        collect_mcids(pdf.Root.StructTreeRoot.K)
        
    print("MCIDs found in StructTree:")
    for pg_idx, mcids in struct_mcids.items():
        print(f"  Page {pg_idx}: {len(mcids)} MCIDs")
        
    # 2. Extract words and their MCIDs from PyMuPDF
    doc = fitz.open(p_sample)
    for pg_idx in range(len(doc)):
        print(f"\n--- Checking Page {pg_idx} ---")
        page = doc[pg_idx]
        # We can extract text with structural tags
        # Let's get draw/text commands using get_text("blocks") or look at words
        words = page.get_text("words")
        print(f"Total words: {len(words)}")
        
        # Let's also check if there are any words in get_text("words") that are not part of the structure.
        # But fitz word extraction doesn't directly give us MCID. Let's see if we can find it via page XML/drawings
        # or we can check the MCIDs in the content stream commands.
        
    pdf.close()
    doc.close()

if __name__ == "__main__":
    check_untagged()
