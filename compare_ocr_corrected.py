"""
Extract the OCR text from all pages of the PDF and map it to structure elements.
Then compare with compelx_corrected.txt to find misspellings.
"""
import pikepdf
import re

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
corrected_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\compelx_corrected.txt"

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
        raw = ''.join(w for w in words)
        mcid_texts[mcid] = raw
    return mcid_texts

print("Opening PDF and extracting text per page...")
with pikepdf.open(pdf_path) as pdf:
    pages = list(pdf.pages)
    print(f"Total pages: {len(pages)}")
    
    for pi in range(min(10, len(pages))):
        page = pages[pi]
        pb = get_page_bytes(page)
        mcid_map = extract_all_mcids_text(pb)
        
        print(f"\n=== PAGE {pi+1} TEXT ===")
        all_text = []
        for mcid in sorted(mcid_map.keys()):
            t = mcid_map[mcid]
            if t.strip():
                all_text.append(f"MCID{mcid}: {repr(t[:120])}")
        for t in all_text:
            print(t)

print("\n\n=== CORRECTED TEXT (first 10 pages) ===")
with open(corrected_path, 'r', encoding='utf-8') as f:
    content = f.read()
print(content[:5000])
