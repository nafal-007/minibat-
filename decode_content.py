"""
Use pikepdf's decode_all_streams to get decompressed content.
Then extract text from the first 10 pages.
"""
import pikepdf
import re
import io

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

def get_decoded_page_bytes(page):
    """Get decoded (decompressed) content stream bytes for a page."""
    contents = page.get("/Contents")
    if contents is None:
        return b""
    
    data = b""
    if isinstance(contents, pikepdf.Array):
        for c in contents:
            # Access the uncompressed bytes
            stream_obj = c
            data += stream_obj.read_bytes()  # pikepdf decodes filters automatically
    else:
        data = contents.read_bytes()
    
    return data

def extract_all_mcids_text(page_bytes):
    """Extract mapping of MCID -> text from decoded page content bytes."""
    try:
        text = page_bytes.decode('latin-1', errors='replace')
    except:
        text = page_bytes.decode('utf-8', errors='replace')
    
    mcid_texts = {}
    
    # Find all BDC blocks with MCID  
    pattern = r'(?:/\w+\s+)?<<[^>]*?/MCID\s+(\d+)[^>]*?>>\s*BDC(.*?)EMC'
    for match in re.finditer(pattern, text, re.DOTALL):
        mcid = int(match.group(1))
        block = match.group(2)
        
        words = []
        # Tj operator
        for m in re.finditer(r'\(([^)]*)\)\s*Tj', block):
            words.append(m.group(1))
        # TJ operator
        for m in re.finditer(r'\[([^\]]*)\]\s*TJ', block):
            arr = m.group(1)
            for sm in re.finditer(r'\(([^)]*)\)', arr):
                words.append(sm.group(1))
        
        raw = ''.join(w for w in words)
        if raw.strip():
            mcid_texts[mcid] = raw
    
    return mcid_texts

print("Opening PDF...")
with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    print(f"Total pages: {len(pages)}")
    
    # Try page 0 first
    page = pages[0]
    print(f"\nPage 0 StructParents: {page.get('/StructParents')}")
    
    contents = page.get("/Contents")
    print(f"Contents type: {type(contents)}")
    
    # Read decoded bytes
    raw = contents.read_bytes()
    print(f"Decoded size: {len(raw)}")
    print(f"First 500 chars: {repr(raw[:500])}")
    
    # Try to find MCID patterns
    text = raw.decode('latin-1', errors='replace')
    print(f"\nSearching for MCID patterns...")
    mcid_matches = list(re.finditer(r'MCID\s+(\d+)', text))
    print(f"Found {len(mcid_matches)} MCID references")
    
    if mcid_matches:
        # Show context around first few
        for i, m in enumerate(mcid_matches[:3]):
            start = max(0, m.start()-50)
            end = min(len(text), m.end()+200)
            print(f"\nMCID match {i}: ...{repr(text[start:end])}...")
    
    # Search for BDC
    bdc_count = text.count('BDC')
    print(f"\nBDC count: {bdc_count}")
    
    # Show content around first BDC
    if bdc_count:
        idx = text.find('BDC')
        print(f"First BDC context: {repr(text[max(0,idx-100):idx+200])}")
