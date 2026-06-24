"""
FINAL SCRIPT: Add /ActualText corrections to OCR Stormwater PDF.

For each structure element (/P, /Span, etc.) on pages 1-10 with misspelled text:
- Add /ActualText with the correct text from compelx_corrected.txt
- NEVER change existing tags, only ADD /ActualText
"""
import pikepdf
import fitz
import re
import difflib
import sys

# Fix stdout encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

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
        pages[page_num] = parts[i+1].strip()
    return pages

corrected_pages = parse_corrected_text(corrected_path)
print(f"Loaded corrections for pages: {sorted(corrected_pages.keys())}")

# Build flat list of all corrected lines from pages 1-10
all_corrected_lines = []
for pn in sorted(corrected_pages.keys()):
    if pn > 10:
        continue
    for line in corrected_pages[pn].split('\n'):
        s = line.strip()
        if s:
            all_corrected_lines.append(s)
print(f"Total corrected lines: {len(all_corrected_lines)}")

# ── Helpers ────────────────────────────────────────────────────────────────────
def get_decoded_page_bytes(page_obj):
    contents = page_obj.get("/Contents")
    if contents is None:
        return b""
    if isinstance(contents, pikepdf.Array):
        return b"".join(c.read_bytes() for c in contents)
    return contents.read_bytes()

def get_mcid_position(stream_text, mcid):
    """Return (tx, ty) of MCID block or None."""
    pat = rf'(?:/\w+\s+)?<<[^>]*?/MCID\s+{mcid}[^>]*?>>\s*BDC(.*?)EMC'
    m = re.search(pat, stream_text, re.DOTALL)
    if not m:
        return None
    block = m.group(1)
    tms = list(re.finditer(
        r'([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+([\d.\-]+)\s+Tm',
        block))
    if not tms:
        return None
    last = tms[-1]
    return float(last.group(5)), float(last.group(6))

def get_text_near(fitz_page, tx, ty, radius=20):
    """Get text at PDF coordinate (tx, ty) using fitz."""
    h = fitz_page.rect.height
    fy = h - ty
    rect = fitz.Rect(tx - radius, fy - radius, tx + 400, fy + radius)
    words = fitz_page.get_text("words", clip=rect)
    if not words:
        rect2 = fitz.Rect(0, fy - 15, fitz_page.rect.width, fy + 15)
        words = fitz_page.get_text("words", clip=rect2)
    return ' '.join(w[4] for w in words)

def clean(t):
    return ' '.join(t.split()).strip() if t else ""

def find_best_match(ocr_text):
    """Find best matching corrected line. Returns (match, score) or (None, 0)."""
    if not ocr_text or len(clean(ocr_text)) < 3:
        return None, 0.0
    ocr_c = clean(ocr_text).lower()
    best, best_s = None, 0.0
    for line in all_corrected_lines:
        lc = clean(line).lower()
        if not lc:
            continue
        s = difflib.SequenceMatcher(None, ocr_c, lc).ratio()
        if s > best_s:
            best_s, best = s, line
    if best_s >= 0.55:  # require at least 55% similarity
        return best, best_s
    return None, best_s

def meaningfully_differs(ocr, correct):
    """True if texts are meaningfully different."""
    a, b = clean(ocr).lower(), clean(correct).lower()
    if a == b:
        return False
    return difflib.SequenceMatcher(None, a, b).ratio() < 0.98

def safe_print(label, text):
    try:
        print(f"    {label}: {repr(text[:70])}")
    except Exception:
        print(f"    {label}: [unprintable]")

# ── Main processing ───────────────────────────────────────────────────────────
stats = {
    "changes":    0,
    "good_at":    0,
    "no_pos":     0,
    "no_match":   0,
    "no_diff":    0,
}

print("\nOpening PDF files...")
fitz_doc = fitz.open(pdf_input)

with pikepdf.open(pdf_input) as pdf:
    pages = list(pdf.pages)
    struct_root = pdf.Root["/StructTreeRoot"]
    doc_elem    = struct_root["/K"]
    doc_k       = doc_elem["/K"]
    print(f"Total structure elements: {len(doc_k)}")
    
    # Pre-decode page content streams
    page_stream_cache = {}
    for pi in range(min(10, len(pages))):
        raw = get_decoded_page_bytes(pages[pi])
        page_stream_cache[pi] = raw.decode('latin-1', errors='replace')
    
    def process_elem(elem_obj, mcid_val, fitz_pg, stream, pg_idx, stype):
        """Apply ActualText correction if needed."""
        pos = get_mcid_position(stream, mcid_val)
        if pos is None:
            stats["no_pos"] += 1
            return
        tx, ty = pos
        ocr_text = get_text_near(fitz_pg, tx, ty)
        if not ocr_text.strip():
            stats["no_pos"] += 1
            return
        
        # Check existing ActualText
        existing = elem_obj.get("/ActualText")
        if existing is not None:
            at_bytes = bytes(existing)
            if at_bytes.startswith(b'\xfe\xff'):
                existing_str = at_bytes[2:].decode('utf-16-be', errors='replace')
            else:
                existing_str = at_bytes.decode('latin-1', errors='replace')
            best, score = find_best_match(existing_str)
            if score >= 0.9:
                stats["good_at"] += 1
                return  # Already correct
            # Try with OCR text instead
            best, score = find_best_match(ocr_text)
        else:
            best, score = find_best_match(ocr_text)
        
        if best is None:
            stats["no_match"] += 1
            return
        if not meaningfully_differs(ocr_text, best):
            stats["no_diff"] += 1
            return
        
        print(f"  Pg{pg_idx+1} [{stype}] MCID={mcid_val} (score={score:.2f})")
        safe_print("OCR", ocr_text)
        safe_print("COR", best)
        
        elem_obj["/ActualText"] = pikepdf.String(best)
        stats["changes"] += 1
    
    # Walk all structure elements
    for elem in doc_k:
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
        
        s_type   = str(elem.get("/S", "?"))
        fitz_pg  = fitz_doc[page_idx]
        stream   = page_stream_cache[page_idx]
        k_val    = elem.get("/K")
        
        if isinstance(k_val, int):
            process_elem(elem, k_val, fitz_pg, stream, page_idx, s_type)
        
        elif k_val is not None:
            # Could be array of children (Spans) or a single dict child
            try:
                for child in k_val:
                    if hasattr(child, 'keys'):
                        cs = str(child.get("/S", "?"))
                        ck = child.get("/K")
                        if isinstance(ck, int):
                            process_elem(child, ck, fitz_pg, stream, page_idx, cs)
                        else:
                            try:
                                process_elem(child, int(ck), fitz_pg, stream, page_idx, cs)
                            except (TypeError, ValueError):
                                pass
                    elif isinstance(child, int):
                        process_elem(elem, child, fitz_pg, stream, page_idx, s_type)
            except TypeError:
                try:
                    ck = k_val.get("/K")
                    if isinstance(ck, int):
                        process_elem(elem, ck, fitz_pg, stream, page_idx, s_type)
                    else:
                        try:
                            process_elem(elem, int(ck), fitz_pg, stream, page_idx, s_type)
                        except Exception:
                            pass
                except Exception:
                    pass
    
    fitz_doc.close()
    
    print(f"\n{'='*60}")
    print(f"ActualText corrections added:  {stats['changes']}")
    print(f"Already had good ActualText:   {stats['good_at']}")
    print(f"No position in stream:         {stats['no_pos']}")
    print(f"No corrected match found:      {stats['no_match']}")
    print(f"Text already correct:          {stats['no_diff']}")
    print(f"{'='*60}")
    
    if stats["changes"] > 0:
        print(f"\nSaving to: {pdf_output}")
        pdf.save(pdf_output)
        print("Saved successfully!")
    else:
        print("\nNo changes needed.")

print("\nDone!")
