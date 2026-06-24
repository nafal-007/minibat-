"""
Dump raw content stream for page 1 of the OCR PDF to see its format.
"""
import pikepdf
import re

pdf_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"

with pikepdf.open(pdf_path) as pdf:
    page = pdf.pages[0]
    print("Page 0 keys:", list(page.keys()))
    
    contents = page.get("/Contents")
    print(f"Contents type: {type(contents)}")
    
    if isinstance(contents, pikepdf.Array):
        print(f"Contents array length: {len(contents)}")
        for i, c in enumerate(contents):
            print(f"  Contents[{i}] type: {type(c)}, size: {len(c.read_raw_bytes())}")
            raw = c.read_raw_bytes()
            # Try to decode - might be compressed
            sample = raw[:200]
            print(f"  First 200 bytes: {repr(sample)}")
    elif contents is not None:
        raw = contents.read_raw_bytes()
        print(f"Contents size: {len(raw)}")
        sample = raw[:500]
        print(f"First 500 bytes: {repr(sample)}")
    
    # Check StructParents
    sp = page.get("/StructParents")
    print(f"\nStructParents: {sp}")
    
    # Check Resources
    res = page.get("/Resources")
    if res:
        print(f"Resources keys: {list(res.keys())}")
