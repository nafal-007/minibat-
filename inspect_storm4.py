"""
Deep-dive inspection of OCR Stormwater PDF structure.
The StructTreeRoot /K is a Dictionary (single Document element), not an Array.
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
    pattern = r'(?:/(\w+)\s+)?<<[^>]*MCID\s+(\d+)[^>]*>>\s*BDC(.*?)EMC'
    for match in re.finditer(pattern, text, re.DOTALL):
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

def walk_elem(elem, pages, page_bytes_cache, depth=0, page_limit=10):
    """Recursively walk a structure element."""
    try:
        s_type = str(elem.get("/S", "?"))
        pg = elem.get("/Pg")
        page_num = None
        if pg is not None:
            for i, p in enumerate(pages):
                if p.objgen == pg.objgen:
                    page_num = i
                    break
        
        # Skip elements beyond page limit
        if page_num is not None and page_num >= page_limit:
            return
        
        actual_text = elem.get("/ActualText")
        at_str = f' [ActualText="{bytes(actual_text).decode("utf-16-be","replace") if bytes(actual_text).startswith(b"\\xfe\\xff") else bytes(actual_text).decode("latin-1","replace")}"]' if actual_text is not None else ''
        
        k = elem.get("/K")
        
        if k is None:
            pg_str = f'pg{page_num+1}' if page_num is not None else 'pg?'
            print(f"{'  '*depth}[{s_type}] {pg_str}{at_str} (empty)")
            return
        
        # K can be: integer (MCID), dict (child elem), or array (list of children/MCIDs)
        if isinstance(k, pikepdf.Object):
            try:
                # Check if it's an integer (MCID)
                mcid = int(k)
                pg_str = f'pg{page_num+1}' if page_num is not None else 'pg?'
                if page_num is not None and page_num < page_limit:
                    pb = page_bytes_cache.setdefault(page_num, get_page_bytes(pages[page_num]))
                    mcid_map = extract_all_mcids_text(pb)
                    text = mcid_map.get(mcid, '')
                    print(f"{'  '*depth}[{s_type}] {pg_str} MCID={mcid}{at_str} => {repr(text[:100])}")
                return
            except (TypeError, ValueError):
                pass
        
        # k is a dict (single child element)?
        if hasattr(k, 'keys') and '/S' in k:
            print(f"{'  '*depth}[{s_type}]")
            walk_elem(k, pages, page_bytes_cache, depth+1, page_limit)
            return
        
        # k is an array
        if hasattr(k, '__len__'):
            pg_str = f'pg{page_num+1}' if page_num is not None else 'pg?'
            print(f"{'  '*depth}[{s_type}] {pg_str}{at_str} ({len(k)} children)")
            for child in k:
                if hasattr(child, 'keys'):
                    # It's a dict/stream element
                    walk_elem(child, pages, page_bytes_cache, depth+1, page_limit)
                else:
                    # Bare integer MCID
                    try:
                        mcid = int(child)
                        if page_num is not None and page_num < page_limit:
                            pb = page_bytes_cache.setdefault(page_num, get_page_bytes(pages[page_num]))
                            mcid_map = extract_all_mcids_text(pb)
                            text = mcid_map.get(mcid, '')
                            print(f"{'  '*(depth+1)}MCID={mcid} => {repr(text[:80])}")
                    except (TypeError, ValueError):
                        print(f"{'  '*(depth+1)}Unknown child: {type(child)}")
        else:
            print(f"{'  '*depth}[{s_type}] unknown K type: {type(k)}")
    
    except Exception as e:
        import traceback
        print(f"{'  '*depth}ERROR: {e}")
        traceback.print_exc()

with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    print(f"Total pages: {len(pages)}")
    
    struct_root = pdf.Root["/StructTreeRoot"]
    # The K of struct_root is the Document element (a dict)
    doc_elem = struct_root["/K"]
    print(f"Document element type: {type(doc_elem)}")
    print(f"Document element keys: {list(doc_elem.keys()) if hasattr(doc_elem, 'keys') else 'N/A'}")
    
    page_bytes_cache = {}
    
    # doc_elem /K contains the actual page elements (array)
    doc_k = doc_elem["/K"]
    print(f"Doc K type: {type(doc_k)}, length: {len(doc_k)}")
    
    print("\n=== STRUCTURE TREE (first 10 pages) ===")
    for i, child in enumerate(doc_k):
        if hasattr(child, 'keys'):
            walk_elem(child, pages, page_bytes_cache, 0, 10)
        else:
            print(f"Child {i}: bare value {child}")
