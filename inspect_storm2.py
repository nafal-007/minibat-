"""
Inspect the OCR Stormwater PDF - list all structure elements and their text content
for the first 10 pages.
"""
import pikepdf
import re

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

def decode_text(raw):
    """Try to decode PDF text string."""
    try:
        if isinstance(raw, bytes):
            # Try UTF-16 BE (PDF standard for wide strings)
            if raw.startswith(b'\xfe\xff'):
                return raw[2:].decode('utf-16-be', errors='replace')
            return raw.decode('latin-1', errors='replace')
        return str(raw)
    except:
        return repr(raw)

def extract_text_for_mcid(page_content_bytes, mcid):
    """Extract text for a specific MCID from page content bytes."""
    try:
        text = page_content_bytes.decode('latin-1', errors='replace')
        # Find BDC blocks with this MCID
        pattern = rf'(?:/\w+\s+)?<</MCID\s+{mcid}(?:\s*/[^>]*)?>>\s*BDC(.*?)EMC'
        matches = re.findall(pattern, text, re.DOTALL)
        words = []
        for match in matches:
            # Extract Tj strings
            for m in re.finditer(r'\(([^)]*)\)\s*Tj', match):
                words.append(m.group(1))
            # Extract TJ arrays
            for m in re.finditer(r'\[([^\]]*)\]\s*TJ', match):
                arr_content = m.group(1)
                for sm in re.finditer(r'\(([^)]*)\)', arr_content):
                    words.append(sm.group(1))
        return ' '.join(w for w in words if w.strip())
    except Exception as e:
        return f"ERR:{e}"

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

def walk_struct(elem, pages, page_bytes_cache, depth=0, page_filter=range(10)):
    """Walk structure tree, print elem type, page, MCID, text."""
    try:
        s_type = str(elem.get("/S", "?"))
        
        # Get page
        pg = elem.get("/Pg")
        page_num = None
        if pg is not None:
            for i, p in enumerate(pages):
                if p.objgen == pg.objgen:
                    page_num = i
                    break
        
        # Get K (children or MCID)
        k = elem.get("/K")
        
        actual_text = elem.get("/ActualText")
        at_str = f' [AT:{decode_text(bytes(actual_text))}]' if actual_text is not None else ''
        
        if isinstance(k, pikepdf.Object) and k.type_code == pikepdf.ObjectType.integer:
            mcid = int(k)
            if page_num is not None and page_num in page_filter:
                pb = page_bytes_cache.get(page_num)
                if pb is None:
                    pb = get_page_bytes(pages[page_num])
                    page_bytes_cache[page_num] = pb
                text = extract_text_for_mcid(pb, mcid)
                print(f"{'  '*depth}[{s_type}] pg{page_num+1} MCID={mcid}{at_str} => {repr(text[:100])}")
            elif page_num is not None and page_num >= 10:
                pass  # skip pages > 10
        elif isinstance(k, pikepdf.Array):
            print(f"{'  '*depth}[{s_type}] pg={page_num+1 if page_num is not None else '?'}{at_str} children={len(k)}")
            for child in k:
                if hasattr(child, 'get'):
                    walk_struct(child, pages, page_bytes_cache, depth+1, page_filter)
                elif isinstance(child, pikepdf.Object) and child.type_code == pikepdf.ObjectType.integer:
                    # Bare MCID
                    mcid = int(child)
                    if page_num is not None and page_num in page_filter:
                        pb = page_bytes_cache.get(page_num)
                        if pb is None:
                            pb = get_page_bytes(pages[page_num])
                            page_bytes_cache[page_num] = pb
                        text = extract_text_for_mcid(pb, mcid)
                        print(f"{'  '*(depth+1)}MCID={mcid} => {repr(text[:80])}")
        elif k is None:
            if page_num is not None and page_num in page_filter:
                print(f"{'  '*depth}[{s_type}] pg{page_num+1} (no K){at_str}")
        else:
            print(f"{'  '*depth}[{s_type}] pg={page_num+1 if page_num is not None else '?'} K-type={type(k)}{at_str}")
    except Exception as e:
        print(f"{'  '*depth}ERROR: {e}")

print(f"Opening PDF...")
with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    print(f"Total pages: {len(pages)}")
    
    struct_root = pdf.Root.get("/StructTreeRoot")
    if struct_root is None:
        print("NO STRUCT TREE - not tagged!")
        exit(1)
    
    k = struct_root.get("/K")
    print(f"StructTreeRoot K type: {type(k)}, type_code: {k.type_code if hasattr(k, 'type_code') else 'N/A'}")
    
    page_bytes_cache = {}
    page_filter = set(range(10))  # pages 0..9 = first 10
    
    if isinstance(k, pikepdf.Array):
        print(f"Top-level kids: {len(k)}")
        for i, kid in enumerate(k):
            print(f"\n--- TOP ELEM {i} ---")
            if hasattr(kid, 'get'):
                walk_struct(kid, pages, page_bytes_cache, 0, page_filter)
    elif hasattr(k, 'get'):
        walk_struct(k, pages, page_bytes_cache, 0, page_filter)
    else:
        print(f"Unexpected K structure: {k}")
