"""
Inspect the structure tree of OCR Stormwater_Master_Plan_1993-2_Part7.pdf
to understand what tags exist and what text they contain.
Focus on the first 10 pages.
"""
import pikepdf
import sys

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

def get_text_from_mcid(page, mcid):
    """Extract text for a given MCID from a page's content stream."""
    try:
        content = b""
        if "/Contents" in page:
            contents = page["/Contents"]
            if isinstance(contents, pikepdf.Array):
                for c in contents:
                    content += bytes(c.read_raw_bytes())
            else:
                content += bytes(contents.read_raw_bytes())
        
        # Simple extraction - look for BDC markers with matching MCID
        import re
        text_chunks = []
        # Decode content
        try:
            text = content.decode('latin-1')
        except:
            text = content.decode('utf-8', errors='replace')
        
        # Find MCID sections
        pattern = rf'/[A-Za-z]+ <</MCID {mcid}>>BDC(.*?)EMC'
        matches = re.findall(pattern, text, re.DOTALL)
        for match in matches:
            # Extract text from Tj/TJ operators
            tj_matches = re.findall(r'\(((?:[^\\)]|\\.)*)\)\s*Tj', match)
            for tm in tj_matches:
                try:
                    text_chunks.append(tm.encode('latin-1').decode('latin-1'))
                except:
                    text_chunks.append(tm)
            
            tj_array_matches = re.findall(r'\[((?:[^\]])*)\]\s*TJ', match)
            for tam in tj_array_matches:
                strings = re.findall(r'\(((?:[^\\)]|\\.)*)\)', tam)
                for s in strings:
                    try:
                        text_chunks.append(s.encode('latin-1').decode('latin-1'))
                    except:
                        text_chunks.append(s)
        
        return ' '.join(text_chunks)
    except Exception as e:
        return f"ERROR: {e}"

def walk_struct(elem, pages, depth=0, max_depth=10):
    """Walk the structure tree and print elements with their text."""
    if depth > max_depth:
        return
    
    try:
        s_type = str(elem.get("/S", ""))
        actual_text = elem.get("/ActualText", None)
        alt_text = elem.get("/Alt", None)
        
        indent = "  " * depth
        
        # Check for MCID reference
        mcid_ref = None
        if "/K" in elem:
            k = elem["/K"]
            if isinstance(k, pikepdf.Object) and k.type_code == pikepdf.ObjectType.integer:
                mcid_ref = int(k)
        
        # Get page reference
        page_ref = elem.get("/Pg", None)
        page_num = None
        if page_ref is not None:
            for i, p in enumerate(pages):
                if p.objgen == page_ref.objgen:
                    page_num = i
                    break
        
        txt = ""
        if mcid_ref is not None and page_num is not None and page_num < 10:
            txt = get_text_from_mcid(pages[page_num], mcid_ref)
        
        at_str = f' [ActualText: {str(actual_text)[:50]}]' if actual_text else ''
        pg_str = f' (page {page_num + 1})' if page_num is not None else ''
        mcid_str = f' MCID={mcid_ref}' if mcid_ref is not None else ''
        txt_str = f' TEXT: {txt[:80]}' if txt else ''
        
        print(f"{indent}{s_type}{pg_str}{mcid_str}{at_str}{txt_str}")
        
        # Walk children
        if "/K" in elem:
            k = elem["/K"]
            if isinstance(k, pikepdf.Array):
                for child in k:
                    if hasattr(child, 'get'):
                        walk_struct(child, pages, depth + 1, max_depth)
    except Exception as e:
        print(f"{'  ' * depth}ERROR: {e}")

print(f"Opening: {pdf_path}")
with pikepdf.open(pdf_path) as pdf:
    print(f"Total pages: {len(pdf.pages)}")
    pages = list(pdf.pages)
    
    struct_root = pdf.Root.get("/StructTreeRoot")
    if struct_root is None:
        print("NO STRUCT TREE ROOT FOUND")
        sys.exit(1)
    
    print(f"\nStructure tree root found")
    kids = struct_root.get("/K")
    if kids is None:
        print("No kids in StructTreeRoot")
        sys.exit(1)
    
    if isinstance(kids, pikepdf.Array):
        print(f"Top-level elements: {len(kids)}")
        for i, kid in enumerate(kids):
            print(f"\n=== TOP-LEVEL ELEMENT {i} ===")
            if hasattr(kid, 'get'):
                walk_struct(kid, pages, depth=0, max_depth=4)
    else:
        print("Kids is not an array")
        walk_struct(kids, pages, depth=0, max_depth=4)
