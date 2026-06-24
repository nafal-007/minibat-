"""
Deep-dive inspection of OCR Stormwater PDF structure.
"""
import pikepdf
import re

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

def get_page_bytes(page):
    contents = page.get("/Contents")
    if contents is None:
        return b""
    if isinstance(contents, pikepdf.Array):
        data = b""
        for c in contents:
            data += c.read_raw_bytes()
        return data
    return contents.read_raw_bytes()

def extract_all_mcids_text(page_bytes):
    """Extract mapping of MCID -> text from page content bytes."""
    text = page_bytes.decode('latin-1', errors='replace')
    mcid_texts = {}
    
    # Find all BDC/BMC blocks
    pattern = r'(?:/(\w+)\s+)?<<(?:[^>]*)MCID\s+(\d+)(?:[^>]*)>>\s*BDC(.*?)EMC'
    for match in re.finditer(pattern, text, re.DOTALL):
        tag_name = match.group(1) or 'Unknown'
        mcid = int(match.group(2))
        block = match.group(3)
        
        words = []
        for m in re.finditer(r'\(([^)]*)\)\s*Tj', block):
            words.append(m.group(1))
        for m in re.finditer(r'\[([^\]]*)\]\s*TJ', block):
            arr = m.group(1)
            for sm in re.finditer(r'\(([^)]*)\)', arr):
                words.append(sm.group(1))
        
        mcid_texts[mcid] = ' '.join(w for w in words if w.strip())
    
    return mcid_texts

with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    print(f"Total pages: {len(pages)}")
    
    # Direct inspection of StructTreeRoot
    struct_root = pdf.Root["/StructTreeRoot"]
    print(f"\nStructTreeRoot keys: {list(struct_root.keys())}")
    
    k = struct_root["/K"]
    print(f"\nK object repr (first 500 chars):")
    print(repr(str(k))[:500])
    
    # Try to iterate K
    print(f"\nK length: {len(k)}")
    print(f"\nFirst few elements of K:")
    for i in range(min(3, len(k))):
        elem = k[i]
        print(f"  k[{i}] type: {type(elem)}")
        try:
            print(f"  k[{i}] keys: {list(elem.keys())}")
            s = elem.get("/S")
            print(f"  k[{i}] /S = {s}")
            pg = elem.get("/Pg")
            if pg:
                for pi, page in enumerate(pages):
                    if page.objgen == pg.objgen:
                        print(f"  k[{i}] page = {pi+1}")
                        break
        except Exception as e:
            print(f"  k[{i}] error: {e}")
    
    # Now extract text for first 10 pages
    print("\n\n=== TEXT EXTRACTION FOR PAGES 1-10 ===")
    for pi in range(min(10, len(pages))):
        page = pages[pi]
        pb = get_page_bytes(page)
        mcid_texts = extract_all_mcids_text(pb)
        print(f"\n--- Page {pi+1} ---")
        for mcid, text in sorted(mcid_texts.items()):
            if text.strip():
                print(f"  MCID {mcid}: {repr(text[:120])}")
