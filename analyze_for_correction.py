"""
Add /ActualText corrections to the OCR Stormwater PDF.

For each structure element (/P, /Figure, /TD, /TH) on pages 1-10:
- If the OCR text (read by fitz) differs from the correct text,
  add /ActualText to the element with the correct text.
- If the element already has /Span children with /ActualText,
  update those Span's /ActualText values.

Approach:
1. Use fitz to get all text blocks per page with their bounding boxes
2. For each structure element, find its MCID, get the bounding box from page content
3. Match OCR text to correct text using sequence alignment
4. Add /ActualText where needed

SIMPLIFIED APPROACH:
Since the text is OCR-encoded (custom font encoding), we use fitz to read each
element's text and compare against the corrected text. For elements with wrong
text, we add /ActualText to the structure element itself.

This is the correct PDF/UA approach: ActualText on a structure element provides
the actual text that screen readers should use instead of the encoded glyph text.
"""
import pikepdf
import fitz
import re
import difflib

pdf_input  = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7.pdf"
corrected_path = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\compelx_corrected.txt"
pdf_output = r"C:\Users\shahi\OneDrive\Desktop\antigravity\new pdf\OCR Stormwater_Master_Plan_1993-2_Part7_spelled.pdf"

# ── Parse corrected text ──────────────────────────────────────────────────────
def parse_corrected_text(path):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    pages = {}
    parts = re.split(r'===\s*PAGE\s+(\d+)\s*===', content)
    for i in range(1, len(parts), 2):
        page_num = int(parts[i])
        page_text = parts[i+1].strip()
        pages[page_num] = page_text
    return pages

corrected_pages = parse_corrected_text(corrected_path)
print(f"Loaded corrections for pages: {sorted(corrected_pages.keys())}")

# ── Helper: encode string as PDF UTF-16BE ─────────────────────────────────────
def to_pdf_string(text):
    """Convert Python string to pikepdf String (UTF-16-BE with BOM)."""
    return pikepdf.String(text)

# ── Helper: get decoded page bytes ────────────────────────────────────────────
def get_decoded_page_bytes(page_obj):
    contents = page_obj.get("/Contents")
    if contents is None:
        return b""
    if isinstance(contents, pikepdf.Array):
        data = b""
        for c in contents:
            data += c.read_bytes()
        return data
    return contents.read_bytes()

# ── Helper: get MCID bounding boxes from page ─────────────────────────────────
def get_mcid_bboxes_fitz(fitz_page):
    """
    Use fitz to get bounding box and text for each MCID on a page.
    Returns dict: mcid -> {"bbox": (x0,y0,x1,y1), "text": "..."}
    """
    # Get text with detailed span info
    raw = fitz_page.get_text("rawdict", flags=fitz.TEXT_PRESERVE_WHITESPACE)
    
    mcid_data = {}
    for block in raw.get("blocks", []):
        if block.get("type") != 0:  # text blocks only
            continue
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                # In fitz rawdict, spans don't directly give MCID
                # We need to use the "dict" mode with structure
                pass
    
    # Better: use fitz's XML output which includes structure tags
    return mcid_data

# ── Get MCID -> text from fitz using structured text ─────────────────────────
def get_mcid_text_map(fitz_page):
    """
    Get all text on a page grouped by approximate y-position (line).
    """
    words = fitz_page.get_text("words")
    # words: (x0, y0, x1, y1, "text", block_no, line_no, word_no)
    
    lines = {}
    for w in words:
        key = (round(w[1]/5)*5, w[5], w[6])  # quantize y to 5px
        if key not in lines:
            lines[key] = {"words": [], "bbox": [w[0], w[1], w[2], w[3]]}
        lines[key]["words"].append(w[4])
        lines[key]["bbox"][0] = min(lines[key]["bbox"][0], w[0])
        lines[key]["bbox"][1] = min(lines[key]["bbox"][1], w[1])
        lines[key]["bbox"][2] = max(lines[key]["bbox"][2], w[2])
        lines[key]["bbox"][3] = max(lines[key]["bbox"][3], w[3])
    
    result = []
    for key in sorted(lines.keys()):
        text = " ".join(lines[key]["words"])
        result.append({"text": text, "bbox": lines[key]["bbox"]})
    
    return result

# ── Get MCID from structure element ──────────────────────────────────────────
def get_mcid_from_elem(elem):
    """Get MCID integer from a structure element's /K value."""
    k = elem.get("/K")
    if k is None:
        return None
    # In pikepdf, if K is a bare int, it comes as int
    if isinstance(k, int):
        return k
    # Try to convert pikepdf integer object
    try:
        return int(k)
    except:
        return None

# ── Get MCID bounding box from pikepdf content stream ─────────────────────────
def get_mcid_bbox_from_stream(page_bytes_text, mcid):
    """
    Extract approximate bounding box for a MCID block from page content stream.
    Looks for Tm (text matrix) operators within the BDC block.
    """
    pattern = rf'(?:/\w+\s+)?<<[^>]*?/MCID\s+{mcid}[^>]*?>>\s*BDC(.*?)EMC'
    m = re.search(pattern, page_bytes_text, re.DOTALL)
    if not m:
        return None
    block = m.group(1)
    
    # Find Tm operators: a b c d e f Tm
    # e and f are tx and ty (position)
    tm_matches = list(re.finditer(
        r'([\d\.\-]+)\s+([\d\.\-]+)\s+([\d\.\-]+)\s+([\d\.\-]+)\s+([\d\.\-]+)\s+([\d\.\-]+)\s+Tm',
        block
    ))
    if not tm_matches:
        return None
    
    # Get y position from last Tm (most reliable)
    last_tm = tm_matches[0]
    ty = float(last_tm.group(6))
    tx = float(last_tm.group(5))
    
    return (tx, ty)  # approximate position

# ── Process PDF ───────────────────────────────────────────────────────────────
print("\nOpening PDF with both fitz and pikepdf...")
fitz_doc = fitz.open(pdf_input)

def clean_text(t):
    """Clean text for comparison - remove extra whitespace."""
    return ' '.join(t.split())

def texts_differ(ocr_text, correct_text):
    """Check if two texts meaningfully differ."""
    ocr_clean = clean_text(ocr_text).lower()
    cor_clean = clean_text(correct_text).lower()
    return ocr_clean != cor_clean

# Build a page-level text index: page_idx -> [corrected_lines]
def get_corrected_lines(page_num):
    """Get list of non-empty lines from corrected text for this page."""
    if page_num not in corrected_pages:
        return []
    text = corrected_pages[page_num]
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    return lines

print("\nAnalyzing pages 1-10...")
page_analysis = {}

for page_idx in range(min(10, fitz_doc.page_count)):
    page_num = page_idx + 1
    fitz_page = fitz_doc[page_idx]
    
    # Get all lines from fitz on this page
    fitz_text = fitz_page.get_text("text")
    fitz_lines = [l.strip() for l in fitz_text.split('\n') if l.strip()]
    
    # Get corrected lines
    corr_lines = get_corrected_lines(page_num)
    
    page_analysis[page_idx] = {
        "fitz_text": fitz_text,
        "fitz_lines": fitz_lines,
        "corrected_lines": corr_lines,
    }
    
    print(f"\nPage {page_num}:")
    print(f"  OCR lines: {len(fitz_lines)}, Corrected lines: {len(corr_lines)}")
    print(f"  OCR (first 200): {fitz_text[:200].replace(chr(10), '|')}")
    print(f"  Correct (first 200): {' '.join(corr_lines[:5])[:200]}")

fitz_doc.close()

# ── Now work with pikepdf to add structure corrections ────────────────────────
print("\n\nOpening with pikepdf to modify structure...")

with pikepdf.open(pdf_input) as pdf:
    pages = list(pdf.pages)
    struct_root = pdf.Root["/StructTreeRoot"]
    doc_elem = struct_root["/K"]  # The Document element
    doc_k = doc_elem["/K"]        # Array of all structure elements
    
    print(f"Total structure elements: {len(doc_k)}")
    
    # Walk all elements and collect info about elements on pages 1-10
    elements_by_page = {}  # page_idx -> list of (elem_idx, elem, mcid)
    
    for i, elem in enumerate(doc_k):
        if not hasattr(elem, 'keys'):
            continue
        
        pg = elem.get("/Pg")
        if pg is None:
            continue
        
        page_idx = None
        for pi, p in enumerate(pages):
            if p.objgen == pg.objgen:
                page_idx = pi
                break
        
        if page_idx is None or page_idx >= 10:
            continue
        
        # Get MCID
        k = elem.get("/K")
        mcid = None
        if k is not None:
            if isinstance(k, int):
                mcid = k
            else:
                try:
                    mcid = int(k)
                except:
                    # Might be a dict (Span child) or array
                    pass
        
        if page_idx not in elements_by_page:
            elements_by_page[page_idx] = []
        elements_by_page[page_idx].append((i, elem, mcid))
    
    print(f"\nElements found on pages 1-10:")
    for pi in sorted(elements_by_page.keys()):
        count = len(elements_by_page[pi])
        print(f"  Page {pi+1}: {count} elements")
    
    # Print details for page 1
    print(f"\nPage 1 elements (first 10):")
    for i, elem, mcid in elements_by_page.get(0, [])[:10]:
        s_type = str(elem.get("/S", "?"))
        at = elem.get("/ActualText")
        at_str = " [HAS ActualText]" if at else ""
        k = elem.get("/K")
        k_type = type(k).__name__
        print(f"  [{i}] {s_type} MCID={mcid} K-type={k_type}{at_str}")

print("\nDone with analysis. Will now build the correction mapping.")
